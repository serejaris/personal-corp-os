#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SECRET_RE = re.compile(
    r"(?i)("
    r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{12,}\b|"
    r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{16,}\b|"
    r"\bBearer\s+[A-Za-z0-9._~+/=-]{12,}|"
    r"(?:[?&](?:token|access_token|api_key|key|secret|password)=[^&\s\"'<>]+)|"
    r"\b(?:password|passwd|secret|api_key|access_token|token)\s*[:=]\s*(?:\"[^\"\n]*\"?|'[^'\n]*'?|[^\s&\"'<>]+)"
    r")"
)
MEETING_URL_RE = re.compile(r"https?://(?:meet\.google\.com|[\w.-]*zoom\.us)/[^\s)]+", re.I)
HEADING_NOW_RE = re.compile(r"(?im)^##\s+(?:Сейчас|Now)\s*$")
NEXT_HEADING_RE = re.compile(r"(?m)^##\s+")


def redact(text: str | None, limit: int = 200) -> str:
    if not text:
        return ""
    s = SECRET_RE.sub("[redacted]", str(text))
    s = MEETING_URL_RE.sub("[meeting-link]", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[: limit - 1] + "…" if limit > 0 and len(s) > limit else s


def parse_now(body: str | None) -> tuple[str, str]:
    if not body:
        return "", ""
    m = HEADING_NOW_RE.search(body)
    if not m:
        return "", ""
    tail = body[m.end() :]
    nxt = NEXT_HEADING_RE.search(tail)
    sec = tail[: nxt.start()] if nxt else tail
    where, wait = "", ""
    for line in sec.splitlines():
        st = line.strip().lstrip("-* ").strip()
        low = st.lower()
        if low.startswith(("где:", "where:")):
            where = redact(st.split(":", 1)[1], 140)
        elif low.startswith(("ждёт:", "ждет:", "waiting:")):
            wait = redact(st.split(":", 1)[1], 140)
    return where, wait


def discover_repos(workspace: Path, explicit: list[str]) -> list[Path]:
    if explicit:
        return [Path(p).expanduser().resolve() for p in explicit if (Path(p).expanduser() / ".git").exists()]
    repos = []
    if (workspace / ".git").exists():
        repos.append(workspace)
    for child in sorted(workspace.iterdir()) if workspace.is_dir() else []:
        if child.is_dir() and not child.name.startswith(".") and (child / ".git").exists():
            repos.append(child)
    return repos[:30]


def git_recent(repo: Path, since_iso: str) -> dict:
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "log", f"--since={since_iso}", "--oneline", "-n", "12"],
            capture_output=True,
            text=True,
            timeout=10,
        )
        if proc.returncode != 0:
            return {"repo": repo.name, "commits": [], "error": f"git rc={proc.returncode}"}
        lines = [redact(l, 120) for l in proc.stdout.splitlines() if l.strip()]
        return {"repo": repo.name, "commits": lines, "error": None}
    except subprocess.TimeoutExpired:
        return {"repo": repo.name, "commits": [], "error": "git timeout"}


def fetch_github(owner: str, week_label: str) -> dict:
    if not owner:
        return {"status": "skipped", "issues": [], "prs": [], "truncated": False, "error": None}
    q_issues = f"user:{owner} is:issue is:open label:{week_label}"
    q_prs = f"user:{owner} is:pr is:open"
    query = """
    query($qi: String!, $qp: String!, $cursor: String) {
      issues: search(query: $qi, type: ISSUE, first: 100, after: $cursor) {
        issueCount
        pageInfo { hasNextPage endCursor }
        nodes {
          ... on Issue {
            number title state url body updatedAt
            repository { nameWithOwner }
            labels(first: 10) { nodes { name } }
          }
        }
      }
      prs: search(query: $qp, type: ISSUE, first: 30) {
        issueCount
        pageInfo { hasNextPage }
        nodes {
          ... on PullRequest {
            number title url updatedAt isDraft reviewDecision
            repository { nameWithOwner }
          }
        }
      }
    }
    """
    issues: list[dict] = []
    prs: list[dict] = []
    cursor: str | None = None
    truncated = False
    for page in range(3):
        cmd = ["gh", "api", "graphql", "-f", f"query={query}", "-f", f"qi={q_issues}", "-f", f"qp={q_prs}"]
        if cursor:
            cmd.extend(["-f", f"cursor={cursor}"])
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            return {"status": "error", "issues": issues, "prs": prs, "truncated": True, "error": type(exc).__name__}
        try:
            payload = json.loads(proc.stdout) if proc.stdout.strip() else {}
        except json.JSONDecodeError:
            return {"status": "error", "issues": issues, "prs": prs, "truncated": True, "error": "invalid json"}
        data = payload.get("data") or {}
        if page == 0:
            pr_block = data.get("prs") or {}
            if (pr_block.get("pageInfo") or {}).get("hasNextPage"):
                truncated = True
            for n in pr_block.get("nodes") or []:
                if isinstance(n, dict) and n.get("number") is not None:
                    prs.append({
                        "ref": f"{(n.get('repository') or {}).get('nameWithOwner','')}#{n['number']}",
                        "title": redact(n.get("title"), 120),
                        "draft": bool(n.get("isDraft")),
                        "review": n.get("reviewDecision") or "",
                        "updated_at": n.get("updatedAt") or "",
                    })
        ib = data.get("issues") or {}
        for n in ib.get("nodes") or []:
            if isinstance(n, dict) and n.get("number") is not None:
                where, wait = parse_now(n.get("body"))
                issues.append({
                    "ref": f"{(n.get('repository') or {}).get('nameWithOwner','')}#{n['number']}",
                    "title": redact(n.get("title"), 120),
                    "labels": [l["name"] for l in ((n.get("labels") or {}).get("nodes") or []) if isinstance(l, dict) and l.get("name")],
                    "where": where,
                    "waiting": wait,
                    "updated_at": n.get("updatedAt") or "",
                })
        pi = ib.get("pageInfo") or {}
        if not pi.get("hasNextPage"):
            break
        cursor = pi.get("endCursor")
        if page == 2:
            truncated = True
    err = None
    if payload.get("errors"):
        err = redact(str(payload["errors"][0].get("message", "graphql error")), 140)
    return {
        "status": "partial" if (err or truncated) else "ok",
        "issues": issues,
        "prs": prs,
        "truncated": truncated,
        "error": err,
    }


def read_local_files(workspace: Path, today: date, week_label: str) -> dict:
    yesterday = today - timedelta(days=1)
    candidates = {
        "today_file": [workspace / "tasks" / week_label / f"{today.isoformat()}.md", workspace / "daily" / f"{today.isoformat()}.md"],
        "yesterday_file": [workspace / "tasks" / f"W{yesterday.isocalendar()[1]:02d}" / f"{yesterday.isoformat()}.md", workspace / "daily" / f"{yesterday.isoformat()}.md"],
        "outcomes_file": [workspace / "retros" / f"{week_label}-outcomes.md", workspace / "reports" / f"{week_label}-outcomes.md"],
        "plan_html": [workspace / "reports" / f"{week_label}-plan.html"],
    }
    found = {}
    for key, paths in candidates.items():
        match = next((p for p in paths if p.is_file()), None)
        found[key] = str(match.relative_to(workspace)) if match else None
    return found


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Fast parallel daily snapshot for Personal Corp daily skill.")
    p.add_argument("--date", help="ISO date YYYY-MM-DD (default: local today).")
    p.add_argument("--workspace", default=".", help="Workspace root directory.")
    p.add_argument("--owner", default=os.environ.get("PERSONAL_CORP_OWNER", ""), help="GitHub owner handle.")
    p.add_argument("--repo", action="append", default=[], help="Explicit git repo path (repeatable).")
    p.add_argument("--json", action="store_true", dest="as_json")
    return p


def main() -> int:
    args = build_parser().parse_args()
    today = date.fromisoformat(args.date) if args.date else date.today()
    iso_year, week_num, _ = today.isocalendar()
    week_label = f"W{week_num:02d}"
    workspace = Path(args.workspace).expanduser().resolve()
    since_iso = (datetime(today.year, today.month, today.day, tzinfo=timezone.utc) - timedelta(days=2)).isoformat()
    repos = discover_repos(workspace, args.repo)

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        gh_fut = pool.submit(fetch_github, args.owner.strip(), week_label)
        loc_fut = pool.submit(read_local_files, workspace, today, week_label)
        git_futs = [pool.submit(git_recent, r, since_iso) for r in repos]
        gh = gh_fut.result()
        local = loc_fut.result()
        git_rows = [f.result() for f in git_futs]

    active_git = [g for g in git_rows if g["commits"] or g["error"]]
    out = {
        "date": today.isoformat(),
        "iso_year": iso_year,
        "week": week_label,
        "local": local,
        "github": gh,
        "git_recent": active_git,
    }
    if args.as_json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0

    print(f"# Daily Snapshot · {today.isoformat()} ({iso_year}-{week_label})")
    print(f"Files: today={local['today_file'] or 'missing'} | yesterday={local['yesterday_file'] or 'missing'} | outcomes={local['outcomes_file'] or 'missing'} | html={local['plan_html'] or 'missing'}")
    print(f"GitHub ({gh['status']}): {len(gh['issues'])} open {week_label} issues, {len(gh['prs'])} open PRs" + (" [truncated]" if gh["truncated"] else ""))
    for it in gh["issues"][:25]:
        print(f"- {it['ref']} «{it['title']}» | wait: {it['waiting'] or '-'}")
    if gh["prs"]:
        print("Open PRs:")
        for pr in gh["prs"][:15]:
            print(f"- {pr['ref']} «{pr['title']}» [{pr['review'] or ('DRAFT' if pr['draft'] else 'OPEN')}]")
    if active_git:
        print("Recent Git (48h):")
        for g in active_git:
            print(f"- {g['repo']}: {len(g['commits'])} commits" + (f" (err: {g['error']})" if g["error"] else ""))
            for c in g["commits"][:5]:
                print(f"  - {c}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
