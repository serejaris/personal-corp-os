#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

SECRET_RE = re.compile(
    r"(?i)("
    r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{12,}\b|"
    r"\bgithub_pat_[A-Za-z0-9_]{16,}\b|"
    r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{16,}\b|"
    r"\bBearer\s+[A-Za-z0-9._~+/=-]{12,}|"
    r"(?:\bbot|\b)\d{8,11}:[A-Za-z0-9_-]{30,}\b|"
    r"[?&](?:token|access_token|api_key|apikey|key|secret|password|passwd|sig|signature|auth)\s*=\s*(?:\"[^\"\n]*\"?|'[^'\n]*'?|[^&\s\"'<>]+)|"
    r"(?:[\"']?(?:password|passwd|secret|api_key|apikey|access_token|token)[\"']?)\s*[:=]\s*(?:\"[^\"\n]*\"?|'[^'\n]*'?|[^,&;\n\}\]\)]+)"
    r")"
)
MEETING_URL_RE = re.compile(r"https?://(?:meet\.google\.com|[\w.-]*zoom\.us)/[^\s)]+", re.I)
HEADING_NOW_RE = re.compile(r"(?im)^##\s+(?:Сейчас|Now)\s*$")
NEXT_HEADING_RE = re.compile(r"(?m)^##\s+")
UTC_TS_RE = re.compile(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})(?::(\d{2}))?\s*(?:UTC|Z)?", re.I)


def redact(text: str | None, limit: int = 200) -> str:
    if not text:
        return ""
    s = SECRET_RE.sub("[redacted]", str(text))
    s = MEETING_URL_RE.sub("[meeting-link]", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s[: limit - 1] + "…" if limit > 0 and len(s) > limit else s


def parse_iso_dt(value: str | None) -> datetime | None:
    if not value:
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    except ValueError:
        m = UTC_TS_RE.search(text)
        if not m:
            return None
        sec = m.group(3) or "00"
        try:
            return datetime.fromisoformat(f"{m.group(1)}T{m.group(2)}:{sec}+00:00")
        except ValueError:
            return None


def compute_stale_now(state: str, now_updated: str, last_comment_at: str | None) -> bool:
    if (state or "").upper() != "OPEN":
        return False
    now_dt = parse_iso_dt(now_updated)
    if now_dt is None:
        return True
    cmt_dt = parse_iso_dt(last_comment_at)
    if cmt_dt is None:
        return False
    return (cmt_dt - now_dt).total_seconds() > 120


def parse_now(body: str | None) -> tuple[str, str, str]:
    if not body:
        return "", "", ""
    m = HEADING_NOW_RE.search(body)
    if not m:
        return "", "", ""
    tail = body[m.end() :]
    nxt = NEXT_HEADING_RE.search(tail)
    sec = tail[: nxt.start()] if nxt else tail
    where, wait, updated = "", "", ""
    for line in sec.splitlines():
        st = line.strip().lstrip("-* ").strip()
        low = st.lower()
        if low.startswith(("где:", "where:")):
            where = redact(st.split(":", 1)[1], 140)
        elif low.startswith(("ждёт:", "ждет:", "waiting:")):
            wait = redact(st.split(":", 1)[1], 140)
        elif low.startswith(("обновлено:", "updated:")):
            updated = redact(st.split(":", 1)[1], 64)
    return where, wait, updated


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


def fetch_github(owner: str, week_num: int) -> dict:
    if not owner:
        return {"status": "skipped", "issues": [], "prs": [], "truncated": False, "errors": [], "error": None}
    w_pad = f"W{week_num:02d}"
    w_raw = f"W{week_num}"
    label_expr = f"label:{w_pad},{w_raw}" if w_pad != w_raw else f"label:{w_pad}"
    q_issues = f"user:{owner} is:issue is:open {label_expr}"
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
            comments(last: 1) { nodes { createdAt updatedAt } }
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
    errors: list[str] = []
    cursor: str | None = None
    truncated = False
    had_data = False
    for page in range(3):
        cmd = ["gh", "api", "graphql", "-f", f"query={query}", "-f", f"qi={q_issues}", "-f", f"qp={q_prs}"]
        if cursor:
            cmd.extend(["-f", f"cursor={cursor}"])
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            errors.append(type(exc).__name__)
            truncated = True
            break
        raw_out = proc.stdout.strip()
        if not raw_out:
            errors.append(f"gh graphql failed (rc={proc.returncode}, empty stdout)")
            truncated = True
            break
        try:
            payload = json.loads(raw_out)
        except json.JSONDecodeError:
            errors.append(f"invalid json (rc={proc.returncode})")
            truncated = True
            break
        if isinstance(payload.get("errors"), list) and payload["errors"]:
            for e in payload["errors"]:
                msg = e.get("message") if isinstance(e, dict) else str(e)
                errors.append(redact(str(msg or "graphql error"), 140))
        elif proc.returncode != 0:
            errors.append(f"gh graphql failed (rc={proc.returncode})")
        data = payload.get("data")
        if not isinstance(data, dict):
            if not errors:
                errors.append("gh graphql returned null data")
            truncated = True
            break
        had_data = True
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
                where, wait, now_upd = parse_now(n.get("body"))
                cmts = ((n.get("comments") or {}).get("nodes")) or []
                last_cmt_at = (cmts[-1].get("updatedAt") or cmts[-1].get("createdAt")) if cmts else None
                issues.append({
                    "ref": f"{(n.get('repository') or {}).get('nameWithOwner','')}#{n['number']}",
                    "title": redact(n.get("title"), 120),
                    "labels": [redact(l["name"], 60) for l in ((n.get("labels") or {}).get("nodes") or []) if isinstance(l, dict) and l.get("name")],
                    "where": where,
                    "waiting": wait,
                    "now_updated": now_upd,
                    "stale_now": compute_stale_now(n.get("state") or "OPEN", now_upd, last_cmt_at),
                    "updated_at": n.get("updatedAt") or "",
                })
        pi = ib.get("pageInfo") or {}
        if not pi.get("hasNextPage"):
            break
        cursor = pi.get("endCursor")
        if page == 2:
            truncated = True
    if errors and not had_data:
        status = "error"
    elif errors or truncated:
        status = "partial"
    else:
        status = "ok"
    return {
        "status": status,
        "issues": issues,
        "prs": prs,
        "truncated": truncated,
        "errors": errors,
        "error": errors[0] if errors else None,
    }


def week_variants(week_num: int) -> list[str]:
    w_pad = f"W{week_num:02d}"
    w_raw = f"W{week_num}"
    return [w_pad] if w_pad == w_raw else [w_pad, w_raw]


def read_local_files(workspace: Path, today: date, week_num: int) -> dict:
    yesterday = today - timedelta(days=1)
    y_week = yesterday.isocalendar()[1]
    w_vars = week_variants(week_num)
    yw_vars = week_variants(y_week)

    today_cands = [workspace / "tasks" / f"{today.isoformat()}.md"]
    today_cands.extend(workspace / "tasks" / w / f"{today.isoformat()}.md" for w in w_vars)
    today_cands.append(workspace / "daily" / f"{today.isoformat()}.md")

    yest_cands = [workspace / "tasks" / f"{yesterday.isoformat()}.md"]
    yest_cands.extend(workspace / "tasks" / w / f"{yesterday.isoformat()}.md" for w in yw_vars)
    yest_cands.append(workspace / "daily" / f"{yesterday.isoformat()}.md")

    out_cands = []
    for base in ("reports", "retros"):
        for w in w_vars:
            out_cands.append(workspace / base / f"{w}-outcomes.md")

    html_cands = [workspace / "reports" / f"{w}-plan.html" for w in w_vars]

    candidates = {
        "today_file": today_cands,
        "yesterday_file": yest_cands,
        "outcomes_file": out_cands,
        "plan_html": html_cands,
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
        gh_fut = pool.submit(fetch_github, args.owner.strip(), week_num)
        loc_fut = pool.submit(read_local_files, workspace, today, week_num)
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
    if gh["errors"]:
        print("GitHub errors: " + "; ".join(gh["errors"]))
    for it in gh["issues"][:25]:
        stale_tag = " [STALE_NOW]" if it.get("stale_now") else ""
        print(f"- {it['ref']} «{it['title']}»{stale_tag} | wait: {it['waiting'] or '-'}")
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
