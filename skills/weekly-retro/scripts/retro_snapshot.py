#!/usr/bin/env python3
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
from datetime import date, timedelta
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
RETRO_LABEL_RE = re.compile(r"^retro:W(\d{1,2})$", re.I)


def redact(text: str | None, limit: int = 180) -> str:
    if not text:
        return ""
    s = SECRET_RE.sub("[redacted]", str(text))
    s = re.sub(r"\s+", " ", s).strip()
    return s[: limit - 1] + "…" if limit > 0 and len(s) > limit else s


def parse_week_bounds(week_arg: str | None, year_arg: int | None) -> tuple[int, int, date, date]:
    today = date.today()
    iso_y, iso_w, _ = today.isocalendar()
    if week_arg:
        m = re.match(r"^[Ww]?(\d{1,2})$", week_arg.strip())
        if not m:
            raise SystemExit(f"Invalid --week value: {week_arg}")
        week = int(m.group(1))
    else:
        week = iso_w
    year = year_arg or iso_y
    start = date.fromisocalendar(year, week, 1)
    end = start + timedelta(days=6)
    return year, week, start, end


def split_md_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in s.split("|")]


def parse_outcomes_file(path: Path | None) -> dict:
    if not path or not path.is_file():
        return {"exists": False, "path": str(path) if path else None, "outcomes": [], "areas": []}
    text = path.read_text(encoding="utf-8", errors="ignore")
    outcomes = []
    areas = []
    section = ""
    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            continue
        if not line.strip().startswith("|") or re.match(r"^\|[\s:|-]+\|$", line.strip()):
            continue
        cells = split_md_row(line)
        if not cells:
            continue
        if "outcome" in section and re.match(r"^O\d+$", cells[0], re.I):
            outcomes.append({"id": cells[0], "text": redact(cells[1] if len(cells) > 1 else "", 140)})
        elif any(k in section for k in ("area", "област")) and cells[0].lower() not in ("area", "область", "области"):
            areas.append({"area": cells[0], "goal": redact(cells[1] if len(cells) > 1 else "", 140)})
    return {"exists": True, "path": str(path), "outcomes": outcomes, "areas": areas}


def git_week_commits(repo: Path, start: date, end: date) -> dict:
    after = f"{start.isoformat()} 00:00:00"
    before = f"{(end + timedelta(days=1)).isoformat()} 00:00:00"
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo), "log", f"--after={after}", f"--before={before}", "--oneline", "-n", "30"],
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


def paginated_search(query_str: str, max_pages: int = 3) -> tuple[list[dict], bool, list[str]]:
    gql = """
    query($q: String!, $cursor: String) {
      search(query: $q, type: ISSUE, first: 100, after: $cursor) {
        pageInfo { hasNextPage endCursor }
        nodes {
          ... on Issue {
            number title state url createdAt updatedAt
            repository { nameWithOwner }
            labels(first: 15) { nodes { name } }
          }
        }
      }
    }
    """
    items: list[dict] = []
    errors: list[str] = []
    cursor: str | None = None
    truncated = False
    for page in range(max_pages):
        cmd = ["gh", "api", "graphql", "-f", f"query={gql}", "-f", f"q={query_str}"]
        if cursor:
            cmd.extend(["-f", f"cursor={cursor}"])
        try:
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
            errors.append(type(exc).__name__)
            return items, True, errors
        raw_out = proc.stdout.strip()
        if not raw_out:
            errors.append(f"gh graphql failed (rc={proc.returncode}, empty stdout)")
            return items, True, errors
        try:
            payload = json.loads(raw_out)
        except json.JSONDecodeError:
            errors.append(f"invalid json (rc={proc.returncode})")
            return items, True, errors
        if isinstance(payload.get("errors"), list) and payload["errors"]:
            for e in payload["errors"]:
                msg = e.get("message") if isinstance(e, dict) else str(e)
                errors.append(redact(str(msg or "graphql error"), 140))
        elif proc.returncode != 0:
            errors.append(f"gh graphql failed (rc={proc.returncode})")
        data = payload.get("data")
        if not isinstance(data, dict) or not isinstance(data.get("search"), dict):
            if not errors:
                errors.append("gh graphql returned null data")
            return items, True, errors
        sb = data["search"]
        for n in sb.get("nodes") or []:
            if isinstance(n, dict) and n.get("number") is not None:
                items.append({
                    "ref": f"{(n.get('repository') or {}).get('nameWithOwner','')}#{n['number']}",
                    "title": redact(n.get("title"), 120),
                    "state": (n.get("state") or "").upper(),
                    "labels": [redact(l["name"], 60) for l in ((n.get("labels") or {}).get("nodes") or []) if isinstance(l, dict) and l.get("name")],
                    "created_at": n.get("createdAt") or "",
                    "updated_at": n.get("updatedAt") or "",
                })
        pi = sb.get("pageInfo") or {}
        if not pi.get("hasNextPage"):
            break
        cursor = pi.get("endCursor")
        if page == max_pages - 1:
            truncated = True
    return items, truncated, errors


def resolve_label_monday(label_week: int, current_year: int, current_week: int) -> date | None:
    if label_week <= 0 or label_week > 53:
        return None
    cur_monday = date.fromisocalendar(current_year, current_week, 1)
    for year_candidate in (current_year, current_year - 1, current_year - 2):
        try:
            cand = date.fromisocalendar(year_candidate, label_week, 1)
        except ValueError:
            continue
        if cand <= cur_monday:
            return cand
    return None


def compute_carryover_age(issue: dict, current_year: int, current_week: int) -> dict:
    cur_monday = date.fromisocalendar(current_year, current_week, 1)
    ages: list[int] = []
    for lbl in issue.get("labels") or []:
        m = RETRO_LABEL_RE.match(lbl)
        if not m:
            continue
        lw = int(m.group(1))
        lbl_monday = resolve_label_monday(lw, current_year, current_week)
        if lbl_monday is not None:
            ages.append((cur_monday - lbl_monday).days // 7)
    if not ages:
        return {**issue, "weeks_open": 0, "stale_rollover": False}
    age = max(ages)
    return {**issue, "weeks_open": age, "stale_rollover": age >= 2}


def discover_repos(workspace: Path, explicit: list[str]) -> list[Path]:
    if explicit:
        return [Path(p).expanduser().resolve() for p in explicit if (Path(p).expanduser() / ".git").exists()]
    repos = [workspace] if (workspace / ".git").exists() else []
    if workspace.is_dir():
        for child in sorted(workspace.iterdir()):
            if child.is_dir() and not child.name.startswith(".") and (child / ".git").exists():
                repos.append(child)
    return repos[:30]


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Fast parallel weekly retro snapshot.")
    p.add_argument("--week", help="ISO week like W51 or 51.")
    p.add_argument("--year", type=int, help="ISO year (default: current ISO year).")
    p.add_argument("--owner", default=os.environ.get("PERSONAL_CORP_OWNER", ""))
    p.add_argument("--workspace", default=".")
    p.add_argument("--retro-dir", default="reports")
    p.add_argument("--repo", action="append", default=[])
    p.add_argument("--json", action="store_true", dest="as_json")
    return p


def main() -> int:
    args = build_parser().parse_args()
    iso_year, week_num, start, end = parse_week_bounds(args.week, args.year)
    w_pad = f"W{week_num:02d}"
    w_raw = f"W{week_num}"
    workspace = Path(args.workspace).expanduser().resolve()
    outcomes_candidates = [
        workspace / args.retro_dir / f"{w_pad}-outcomes.md",
        workspace / args.retro_dir / f"{w_raw}-outcomes.md",
        workspace / "reports" / f"{w_pad}-outcomes.md",
        workspace / "reports" / f"{w_raw}-outcomes.md",
        workspace / "retros" / f"{w_pad}-outcomes.md",
        workspace / "retros" / f"{w_raw}-outcomes.md",
    ]
    outcomes_path = next((p for p in outcomes_candidates if p.is_file()), outcomes_candidates[0])
    repos = discover_repos(workspace, args.repo)
    owner = args.owner.strip()

    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        git_futs = [pool.submit(git_week_commits, r, start, end) for r in repos]
        out_fut = pool.submit(parse_outcomes_file, outcomes_path)
        if owner:
            labels_q = f"label:{w_pad},retro:{w_pad},{w_raw},retro:{w_raw}" if w_pad != w_raw else f"label:{w_pad},retro:{w_pad}"
            open_w_fut = pool.submit(paginated_search, f"user:{owner} is:issue is:open {labels_q}")
            upd_fut = pool.submit(paginated_search, f"user:{owner} is:issue updated:{start.isoformat()}..{end.isoformat()}")
            carry_fut = pool.submit(paginated_search, f"user:{owner} is:issue is:open retro:W in:labels")
        else:
            open_w_fut = upd_fut = carry_fut = None

        git_rows = [f.result() for f in git_futs]
        outcomes = out_fut.result()
        open_w, ow_trunc, ow_errs = open_w_fut.result() if open_w_fut else ([], False, [])
        updated, up_trunc, up_errs = upd_fut.result() if upd_fut else ([], False, [])
        carry_raw, ca_trunc, ca_errs = carry_fut.result() if carry_fut else ([], False, [])

    carryover = [
        compute_carryover_age(it, iso_year, week_num)
        for it in carry_raw
        if any(RETRO_LABEL_RE.match(l) for l in it["labels"])
    ]
    active_git = [g for g in git_rows if g["commits"] or g["error"]]
    all_errors = [*ow_errs, *up_errs, *ca_errs]
    truncated = ow_trunc or up_trunc or ca_trunc
    gh_status = "skipped" if not owner else ("partial" if (all_errors or truncated) else "ok")
    result = {
        "iso_year": iso_year,
        "week": w_pad,
        "range": f"{start.isoformat()}..{end.isoformat()}",
        "outcomes": outcomes,
        "github": {
            "status": gh_status,
            "owner": redact(owner, 80) or None,
            "open_week": open_w,
            "updated_in_week": updated,
            "carryover": carryover,
            "stale_rollover_count": sum(1 for c in carryover if c["stale_rollover"]),
            "truncated": truncated,
            "errors": all_errors,
        },
        "git": active_git,
    }
    if args.as_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0

    print(f"# Retro Snapshot · {iso_year}-{w_pad} ({start.isoformat()}..{end.isoformat()})")
    print(f"Outcomes file: {outcomes['path']} ({'found' if outcomes['exists'] else 'MISSING'}, {len(outcomes['outcomes'])} outcomes, {len(outcomes['areas'])} areas)")
    trunc_note = " [truncated]" if truncated else ""
    print(f"GitHub ({gh_status}): open {w_pad}={len(open_w)}, updated={len(updated)}, carryover={len(carryover)} (stale 2+w={result['github']['stale_rollover_count']}){trunc_note}")
    if all_errors:
        print("GitHub errors: " + "; ".join(all_errors))
    if active_git:
        print("Git commits in week:")
        for g in active_git:
            print(f"- {g['repo']}: {len(g['commits'])} commits" + (f" (err: {g['error']})" if g["error"] else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
