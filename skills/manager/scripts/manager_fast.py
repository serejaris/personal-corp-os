#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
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
ISSUE_REF_RE = re.compile(r"^(?:https://github\.com/)?([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)(?:/issues/|#)(\d+)/?$")
HEADING_NOW_RE = re.compile(r"(?im)^##\s+(?:Сейчас|Now)\s*$")
NEXT_HEADING_RE = re.compile(r"(?m)^##\s+")
UTC_TS_RE = re.compile(r"(\d{4}-\d{2}-\d{2})[ T](\d{2}:\d{2})(?::(\d{2}))?\s*(?:UTC|Z)?", re.I)


def redact_text(value: str | None, limit: int = 240) -> str:
    if not value:
        return ""
    cleaned = SECRET_RE.sub("[redacted]", str(value))
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if limit > 0 and len(cleaned) > limit:
        return cleaned[: limit - 1] + "…"
    return cleaned


def normalize_ref(raw: str, default_owner: str = "") -> tuple[str, str, int] | None:
    text = (raw or "").strip()
    m = ISSUE_REF_RE.match(text)
    if m:
        owner, repo = m.group(1).split("/", 1)
        return owner, repo, int(m.group(2))
    m_short = re.match(r"^([A-Za-z0-9_.-]+)#(\d+)$", text)
    if m_short and default_owner:
        return default_owner, m_short.group(1), int(m_short.group(2))
    return None


def parse_now_block(body: str | None) -> dict[str, str]:
    result = {"where": "", "waiting": "", "updated": ""}
    if not body:
        return result
    m = HEADING_NOW_RE.search(body)
    if not m:
        return result
    tail = body[m.end() :]
    nxt = NEXT_HEADING_RE.search(tail)
    section = tail[: nxt.start()] if nxt else tail
    for line in section.splitlines():
        stripped = line.strip().lstrip("-* ").strip()
        low = stripped.lower()
        if low.startswith(("где:", "where:")):
            result["where"] = redact_text(stripped.split(":", 1)[1].strip(), 180)
        elif low.startswith(("ждёт:", "ждет:", "waiting:")):
            result["waiting"] = redact_text(stripped.split(":", 1)[1].strip(), 180)
        elif low.startswith(("обновлено:", "updated:")):
            result["updated"] = redact_text(stripped.split(":", 1)[1].strip(), 64)
    return result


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
    if not now_updated:
        return True
    now_dt = parse_iso_dt(now_updated)
    if now_dt is None:
        return True
    cmt_dt = parse_iso_dt(last_comment_at)
    if cmt_dt is None:
        return False
    return (cmt_dt - now_dt).total_seconds() > 120


def run_gh_graphql(query: str, variables: dict[str, object] | None = None, timeout: int = 30) -> dict:
    cmd = ["gh", "api", "graphql", "-f", f"query={query}"]
    for key, val in (variables or {}).items():
        if val is None:
            continue
        if isinstance(val, int):
            cmd.extend(["-F", f"{key}={val}"])
        else:
            cmd.extend(["-f", f"{key}={val}"])
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"data": None, "errors": [{"message": f"gh graphql timed out after {timeout}s"}], "rc": 124}
    except FileNotFoundError:
        return {"data": None, "errors": [{"message": "gh CLI not found"}], "rc": 127}
    payload: dict = {}
    if proc.stdout.strip():
        try:
            payload = json.loads(proc.stdout)
        except json.JSONDecodeError:
            payload = {}
    errors = payload.get("errors") if isinstance(payload.get("errors"), list) else []
    safe_errors = [{"message": redact_text(str(e.get("message") if isinstance(e, dict) else e), 180)} for e in errors]
    if proc.returncode != 0 and not safe_errors:
        safe_errors = [{"message": f"gh graphql failed with exit code {proc.returncode}"}]
    if proc.returncode == 0 and payload.get("data") is None and not safe_errors:
        safe_errors = [{"message": "gh graphql returned null data"}]
    return {"data": payload.get("data"), "errors": safe_errors, "rc": proc.returncode}


def detect_owner(explicit: str | None) -> str:
    if explicit:
        return explicit.strip()
    env_owner = os.environ.get("PERSONAL_CORP_OWNER", "").strip()
    if env_owner:
        return env_owner
    try:
        proc = subprocess.run(["gh", "api", "user", "--jq", ".login"], capture_output=True, text=True, timeout=15)
        if proc.returncode == 0 and proc.stdout.strip():
            return proc.stdout.strip()
    except (subprocess.TimeoutExpired, FileNotFoundError):
        pass
    raise SystemExit("Unable to detect GitHub owner. Pass --owner <handle> or set PERSONAL_CORP_OWNER.")


def normalize_issue_node(node: dict) -> dict | None:
    if not isinstance(node, dict) or node.get("number") is None:
        return None
    repo = (node.get("repository") or {}).get("nameWithOwner") or ""
    number = int(node["number"])
    state = (node.get("state") or "").upper()
    now = parse_now_block(node.get("body"))
    comments = ((node.get("comments") or {}).get("nodes")) or []
    last_cmt = comments[-1] if comments else {}
    last_cmt_at = last_cmt.get("updatedAt") or last_cmt.get("createdAt")
    sub_total = ((node.get("subIssuesSummary") or {}).get("total"))
    sub_done = ((node.get("subIssuesSummary") or {}).get("completed"))
    parent = node.get("parent") or {}
    parent_ref = ""
    if parent.get("number") and (parent.get("repository") or {}).get("nameWithOwner"):
        parent_ref = f"{parent['repository']['nameWithOwner']}#{parent['number']}"
    projects = []
    for item in ((node.get("projectItems") or {}).get("nodes")) or []:
        if not isinstance(item, dict):
            continue
        proj = item.get("project") or {}
        status = (item.get("fieldValueByName") or {}).get("name") or ""
        if proj.get("title") or proj.get("number"):
            projects.append(redact_text(f"{proj.get('title') or '#' + str(proj.get('number'))}:{status or 'empty'}", 120))
    labels = [
        redact_text(lbl.get("name"), 60)
        for lbl in (((node.get("labels") or {}).get("nodes")) or [])
        if isinstance(lbl, dict) and lbl.get("name")
    ]
    epic_warn = bool(isinstance(sub_total, int) and sub_total >= 90)
    epic_cap = bool(isinstance(sub_total, int) and sub_total >= 100)
    return {
        "ref": f"{repo}#{number}" if repo else f"#{number}",
        "repo": repo,
        "number": number,
        "title": redact_text(node.get("title"), 160),
        "state": state,
        "url": redact_text(node.get("url") or "", 240),
        "labels": labels,
        "parent": parent_ref,
        "sub_total": sub_total,
        "sub_completed": sub_done,
        "epic_limit_warning": epic_warn,
        "epic_limit_reached": epic_cap,
        "projects": projects,
        "updated_at": node.get("updatedAt") or "",
        "now_where": now["where"],
        "now_wait": now["waiting"],
        "now_updated": now["updated"],
        "stale_now": compute_stale_now(state, now["updated"], last_cmt_at),
        "last_comment_at": last_cmt_at or "",
    }


ISSUE_FRAGMENT = """
fragment IssueFields on Issue {
  number title state url body updatedAt
  repository { nameWithOwner }
  labels(first: 20) { nodes { name } }
  parent { number repository { nameWithOwner } }
  subIssuesSummary { total completed }
  projectItems(first: 10) {
    nodes {
      project { number title }
      fieldValueByName(name: "Status") {
        ... on ProjectV2ItemFieldSingleSelectValue { name }
      }
    }
  }
  comments(last: 1) { nodes { createdAt updatedAt } }
}
"""


def cmd_search(owner: str, terms: list[str], repo: str | None, state: str, limit: int) -> dict:
    capped_terms = terms[:8]
    aliases = []
    variables: dict[str, object] = {}
    var_defs = []
    for idx, term in enumerate(capped_terms, start=1):
        scope = f"repo:{owner}/{repo}" if repo and "/" not in repo else (f"repo:{repo}" if repo else f"user:{owner}")
        st = " is:open" if state == "open" else (" is:closed" if state == "closed" else "")
        q = f"{scope} is:issue{st} {term}".strip()
        var_name = f"q{idx}"
        var_defs.append(f"${var_name}: String!")
        variables[var_name] = q
        aliases.append(
            f"s{idx}: search(query: ${var_name}, type: ISSUE, first: {min(max(limit, 1), 100)}) "
            "{ issueCount pageInfo { hasNextPage endCursor } nodes { ... on Issue { ...IssueFields } } }"
        )
    query = f"query({', '.join(var_defs)}) {{\n  " + "\n  ".join(aliases) + "\n}\n" + ISSUE_FRAGMENT
    res = run_gh_graphql(query, variables)
    data = res.get("data") or {}
    grouped = {}
    dedup: dict[str, dict] = {}
    truncated = False
    for idx, term in enumerate(capped_terms, start=1):
        block = data.get(f"s{idx}") or {}
        if (block.get("pageInfo") or {}).get("hasNextPage"):
            truncated = True
        items = []
        for node in block.get("nodes") or []:
            norm = normalize_issue_node(node)
            if norm:
                items.append(norm)
                dedup[norm["ref"]] = norm
        safe_key = redact_text(term, 120) or f"q{idx}"
        if safe_key in grouped:
            safe_key = f"{safe_key}#{idx}"
        grouped[safe_key] = {"count": block.get("issueCount", len(items)), "items": items}
    return {
        "ok": res["rc"] == 0 and not res["errors"] and res.get("data") is not None,
        "owner": redact_text(owner, 80),
        "truncated": truncated,
        "errors": res["errors"],
        "total_unique": len(dedup),
        "queries": grouped,
        "issues": list(dedup.values()),
    }


def cmd_read(owner: str, refs: list[str]) -> dict:
    parsed = []
    invalid = []
    for r in refs[:20]:
        nr = normalize_ref(r, owner)
        if nr:
            parsed.append(nr)
        else:
            invalid.append(redact_text(r, 80))
    if not parsed:
        return {"ok": False, "errors": [{"message": "No valid issue references provided"}], "invalid": invalid, "issues": []}
    var_defs = []
    variables: dict[str, object] = {}
    aliases = []
    for idx, (o, r, num) in enumerate(parsed, start=1):
        var_defs.extend([f"$o{idx}: String!", f"$r{idx}: String!", f"$n{idx}: Int!"])
        variables[f"o{idx}"] = o
        variables[f"r{idx}"] = r
        variables[f"n{idx}"] = num
        aliases.append(
            f"i{idx}: repository(owner: $o{idx}, name: $r{idx}) {{ issue(number: $n{idx}) {{ ...IssueFields }} }}"
        )
    query = f"query({', '.join(var_defs)}) {{\n  " + "\n  ".join(aliases) + "\n}\n" + ISSUE_FRAGMENT
    res = run_gh_graphql(query, variables)
    data = res.get("data") or {}
    issues = []
    for idx in range(1, len(parsed) + 1):
        node = (data.get(f"i{idx}") or {}).get("issue")
        norm = normalize_issue_node(node)
        if norm:
            issues.append(norm)
    return {
        "ok": res["rc"] == 0 and not res["errors"] and not invalid and res.get("data") is not None,
        "invalid": invalid,
        "errors": res["errors"],
        "issues": issues,
    }


def scan_workspace_mentions(workspace: Path, needle: str) -> list[dict[str, object]]:
    if not workspace.is_dir() or not needle:
        return []
    hits: list[dict[str, object]] = []
    low_needle = needle.lower()
    for sub in ("tasks", "reports", "retros", "daily"):
        base = workspace / sub
        if not base.is_dir():
            continue
        for md in sorted(base.rglob("*.md"))[-40:]:
            try:
                text = md.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for lineno, line in enumerate(text.splitlines(), start=1):
                if low_needle in line.lower():
                    hits.append({"file": str(md.relative_to(workspace)), "line": lineno, "text": redact_text(line, 140)})
                    if len(hits) >= 20:
                        return hits
    return hits


def cmd_track(owner: str, target: str, workspace: Path | None) -> dict:
    ref = normalize_ref(target, owner)
    if ref:
        o, r, num = ref
        query = (
            "query($o: String!, $r: String!, $n: Int!) {"
            "  repository(owner: $o, name: $r) {"
            "    issue(number: $n) {"
            "      ...IssueFields"
            "      subIssues(first: 100) { pageInfo { hasNextPage } nodes { ...IssueFields } }"
            "    }"
            "  }"
            "}\n" + ISSUE_FRAGMENT
        )
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            g_fut = pool.submit(run_gh_graphql, query, {"o": o, "r": r, "n": num})
            m_fut = pool.submit(scan_workspace_mentions, workspace, f"#{num}") if workspace else None
            res = g_fut.result()
            mentions = m_fut.result() if m_fut else []
        root_node = ((res.get("data") or {}).get("repository") or {}).get("issue")
        root = normalize_issue_node(root_node) if root_node else None
        sub_block = (root_node or {}).get("subIssues") or {}
        children = [normalize_issue_node(c) for c in (sub_block.get("nodes") or [])]
        children = [c for c in children if c]
        return {
            "ok": res["rc"] == 0 and not res["errors"] and root is not None,
            "mode": "epic",
            "errors": res["errors"],
            "truncated": bool((sub_block.get("pageInfo") or {}).get("hasNextPage")),
            "root": root,
            "sub_issues": children,
            "workspace_mentions": mentions,
        }
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        s_fut = pool.submit(cmd_search, owner, [target], None, "all", 40)
        m_fut = pool.submit(scan_workspace_mentions, workspace, target) if workspace else None
        res = s_fut.result()
        mentions = m_fut.result() if m_fut else []
    res["mode"] = "query"
    res["workspace_mentions"] = mentions
    return res


def format_table(issues: list[dict]) -> str:
    if not issues:
        return "No matching issues."
    lines = ["| Issue | State | Parent | Labels | StaleNow | Waiting |", "|---|---|---|---|---|---|"]
    for it in issues:
        lbls = ",".join(it["labels"][:4]) or "-"
        stale = "YES" if it["stale_now"] else "no"
        wait = it["now_wait"] or "-"
        lines.append(
            f"| {it['ref']} «{it['title']}» | {it['state']} | {it['parent'] or '-'} | {lbls} | {stale} | {wait} |"
        )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--owner", default=argparse.SUPPRESS, help="GitHub owner/org handle (or env PERSONAL_CORP_OWNER / gh auth user).")
    common.add_argument("--json", action="store_true", dest="as_json", default=argparse.SUPPRESS, help="Emit JSON output.")

    p = argparse.ArgumentParser(description="Fast batched GitHub GraphQL reader for Personal Corp manager.", parents=[common])
    sub = p.add_subparsers(dest="cmd", required=True)

    ps = sub.add_parser("search", help="Batched GraphQL search across 1..8 terms.", parents=[common])
    ps.add_argument("terms", nargs="+")
    ps.add_argument("--repo", help="Optional repository filter (name or owner/name).")
    ps.add_argument("--state", choices=("open", "closed", "all"), default="all")
    ps.add_argument("--limit", type=int, default=30)

    pr = sub.add_parser("read", help="Read 1..20 issues in one GraphQL call.", parents=[common])
    pr.add_argument("refs", nargs="+")

    pt = sub.add_parser("track", help="Read full epic tree or search track + workspace mentions.", parents=[common])
    pt.add_argument("target")
    pt.add_argument("--workspace", default=".", help="Workspace directory to scan for local mentions.")
    return p


def main() -> int:
    args = build_parser().parse_args()
    owner = detect_owner(getattr(args, "owner", None))
    as_json = bool(getattr(args, "as_json", False))
    if args.cmd == "search":
        res = cmd_search(owner, args.terms, args.repo, args.state, args.limit)
    elif args.cmd == "read":
        res = cmd_read(owner, args.refs)
    else:
        ws = Path(args.workspace).expanduser().resolve() if args.workspace else None
        res = cmd_track(owner, args.target, ws)

    if as_json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        issues = res.get("issues") or ([res["root"]] if res.get("root") else []) + list(res.get("sub_issues") or [])
        print(format_table(issues))
        if res.get("errors"):
            print("Errors:", "; ".join(e["message"] for e in res["errors"]), file=sys.stderr)
    return 0 if res.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
