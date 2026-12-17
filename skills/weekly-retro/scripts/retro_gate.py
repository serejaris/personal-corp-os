#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

PLACEHOLDER_RE = re.compile(
    r"\b(?:TBD|TODO|PLACEHOLDER|FIXME)\b|\{\{[^}]+\}\}|<\s*(?:outcome|path|issue#|date|slug)\s*>|<!--[\s\S]*?-->",
    re.I,
)
CANONICAL_AREAS_EN = {
    "delivery",
    "sales",
    "systems",
    "content",
    "people",
    "strategy",
    "research",
    "wealth",
}
AREA_ALIASES = {
    "delivery": "delivery",
    "обучение и проведение": "delivery",
    "sales": "sales",
    "продажи, деньги и партнёрства": "sales",
    "продажи, деньги и партнерства": "sales",
    "systems": "systems",
    "системы, агенты и операции": "systems",
    "content": "content",
    "контент и публичное знание": "content",
    "people": "people",
    "люди и обязательства": "people",
    "strategy": "strategy",
    "продукт и стратегия": "strategy",
    "research": "research",
    "ресёрч": "research",
    "ресерч": "research",
    "wealth": "wealth",
}
EXACT_STATUS_RE = re.compile(
    r"^(?:✅\s*done|🔶\s*partial|❌\s*miss|⏭\s*spillover|🚫\s*dropped|"
    r"done|partial|miss|spillover|dropped|✅|🔶|❌|⏭|🚫)$",
    re.I,
)
EMPTY_CELL_VALUES = {"", "-", "—", "n/a", "none", "pending", "#n"}


def split_md_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in s.split("|")]


def parse_table_sections(text: str) -> tuple[list[list[str]], list[list[str]], list[list[str]]]:
    outcomes_rows: list[list[str]] = []
    status_rows: list[list[str]] = []
    area_rows: list[list[str]] = []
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
        first_low = cells[0].lower()
        if first_low in ("id", "area", "область", "области", "#"):
            continue
        if "status" in section or "статус" in section or "scorecard" in section:
            status_rows.append(cells)
        elif "outcome" in section or "обещан" in section:
            outcomes_rows.append(cells)
        elif "area" in section or "област" in section:
            area_rows.append(cells)
    return outcomes_rows, status_rows, area_rows


def validate_outcomes(path: Path) -> list[str]:
    fails: list[str] = []
    if not path.is_file():
        return [f"Missing outcomes file: {path}"]
    text = path.read_text(encoding="utf-8")
    if PLACEHOLDER_RE.search(text):
        fails.append("Unresolved placeholder or HTML template comment found in outcomes file")
    outcomes_rows, status_rows, area_rows = parse_table_sections(text)

    if not outcomes_rows:
        fails.append("No Outcomes rows found")
    o_ids: list[str] = []
    for row in outcomes_rows:
        oid = row[0]
        if not re.match(r"^O\d+$", oid, re.I):
            fails.append(f"Invalid outcome ID: {oid!r}")
            continue
        o_ids.append(oid.upper())
        if len(row) < 2 or row[1].strip().lower() in EMPTY_CELL_VALUES:
            fails.append(f"Empty outcome text for {oid}")
        if len(row) < 3 or row[2].strip().lower() in EMPTY_CELL_VALUES:
            fails.append(f"Empty check criteria for {oid}")
        if len(row) >= 4 and row[3].strip().lower() == "#n":
            fails.append(f"Unfilled placeholder issue ref '#N' for {oid}")
    if len(o_ids) != len(set(o_ids)):
        fails.append(f"Duplicate outcome IDs: {o_ids}")

    if not status_rows:
        fails.append("Missing Status/Scorecard rows in outcomes file")
    s_ids: list[str] = []
    for row in status_rows:
        if not row or not row[0]:
            fails.append("Empty Status row")
            continue
        sid = row[0].upper()
        s_ids.append(sid)
        if len(row) < 3:
            fails.append(f"Status row for {sid} missing status/evidence columns")
            continue
        status_cell = row[1].strip()
        evidence_cell = row[2].strip()
        if not EXACT_STATUS_RE.match(status_cell):
            fails.append(f"Invalid or unfilled status {status_cell!r} for {sid}")
        if evidence_cell.lower() in EMPTY_CELL_VALUES:
            fails.append(f"Missing evidence for {sid}")
    if len(s_ids) != len(set(s_ids)):
        fails.append(f"Duplicate status IDs: {s_ids}")
    if o_ids and set(o_ids) != set(s_ids):
        fails.append(f"Outcome IDs {sorted(set(o_ids))} do not match Status IDs {sorted(set(s_ids))}")

    seen_areas: list[str] = []
    unknown_areas: list[str] = []
    for row in area_rows:
        raw_name = row[0].strip().strip("*` ")
        canon = AREA_ALIASES.get(raw_name.lower())
        if not canon:
            unknown_areas.append(raw_name)
        else:
            seen_areas.append(canon)
            if len(row) < 2 or row[1].strip().lower() in EMPTY_CELL_VALUES:
                fails.append(f"Empty goal/verdict for area {raw_name}")
    if unknown_areas:
        fails.append(f"Unknown work areas: {unknown_areas}")
    if len(seen_areas) != len(set(seen_areas)):
        fails.append(f"Duplicate work areas: {seen_areas}")
    missing = sorted(CANONICAL_AREAS_EN - set(seen_areas))
    if missing:
        fails.append(f"Missing canonical work areas ({len(missing)}): {', '.join(missing)}")
    return fails


def validate_retro_log(path: Path) -> list[str]:
    fails: list[str] = []
    if not path.is_file():
        return [f"Missing retro log file: {path}"]
    text = path.read_text(encoding="utf-8")
    if PLACEHOLDER_RE.search(text):
        fails.append("Unresolved placeholder or HTML template comment found in retro log")
    m = re.search(
        r"(?im)^##\s+(?:Plain-language summary|Week summary|Итог недели обычными словами|Retro W\d+|Ретро W\d+).*$",
        text,
    )
    if not m:
        fails.append("Missing summary heading in retro log")
        return fails
    after_heading = text[m.end() :]
    nxt_sec = re.search(r"(?m)^##\s+", after_heading)
    summary_body = after_heading[: nxt_sec.start()] if nxt_sec else after_heading
    content_lines = [
        ln.strip()
        for ln in summary_body.splitlines()
        if ln.strip() and not ln.strip().startswith("#") and not re.match(r"^[-*_]{3,}$", ln.strip())
    ]
    if not content_lines:
        fails.append("Retro log has summary heading but no summary content")
    return fails


def check_open_week_issues(owner: str, week_num: int) -> list[str]:
    if not owner:
        return ["Missing GitHub owner for online triage check (pass --owner, set PERSONAL_CORP_OWNER, or pass --offline)"]
    w_pad = f"W{week_num:02d}"
    w_raw = f"W{week_num}"
    labels_q = f"label:{w_pad},retro:{w_pad},{w_raw},retro:{w_raw}" if w_pad != w_raw else f"label:{w_pad},retro:{w_pad}"
    q = f"user:{owner} is:issue is:open {labels_q}"
    gql = "query($q: String!) { search(query: $q, type: ISSUE, first: 20) { issueCount } }"
    try:
        proc = subprocess.run(
            ["gh", "api", "graphql", "-f", f"query={gql}", "-f", f"q={q}"],
            capture_output=True,
            text=True,
            timeout=20,
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        return [f"GitHub triage check failed: {type(exc).__name__}"]
    if proc.returncode != 0:
        return [f"GitHub triage check exited {proc.returncode}"]
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return ["GitHub triage check returned invalid JSON"]
    if payload.get("errors"):
        return ["GitHub triage check returned GraphQL errors"]
    data = payload.get("data")
    search = data.get("search") if isinstance(data, dict) else None
    cnt = search.get("issueCount") if isinstance(search, dict) else None
    if not isinstance(cnt, int):
        return ["GitHub triage check returned missing issueCount"]
    if cnt > 0:
        return [f"Open {w_pad} / retro:{w_pad} issues remaining: {cnt} (must be 0)"]
    return []


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Deterministic Phase 6 gate validator for weekly-retro.")
    p.add_argument("--week", required=True, help="ISO week like W51.")
    p.add_argument("--outcomes", help="Path to WNN-outcomes.md.")
    p.add_argument("--retro", required=True, help="Path to WNN.md retro log.")
    p.add_argument("--owner", default=os.environ.get("PERSONAL_CORP_OWNER", ""))
    p.add_argument("--offline", action="store_true", help="Skip live GitHub open-issue check.")
    p.add_argument("--allow-missing-outcomes", action="store_true", help="Allow explicit founder-approved scorecard skip.")
    p.add_argument("--json", action="store_true", dest="as_json")
    return p


def main() -> int:
    args = build_parser().parse_args()
    m = re.match(r"^[Ww]?(\d{1,2})$", args.week.strip())
    if not m:
        raise SystemExit(f"Invalid --week: {args.week}")
    week_num = int(m.group(1))
    week_label = f"W{week_num:02d}"
    fails = []
    if args.outcomes:
        fails.extend(validate_outcomes(Path(args.outcomes)))
    elif not args.allow_missing_outcomes:
        fails.append("Missing --outcomes path (or pass --allow-missing-outcomes only after explicit user skip)")
    fails.extend(validate_retro_log(Path(args.retro)))
    if not args.offline:
        fails.extend(check_open_week_issues(args.owner.strip(), week_num))
    ok = len(fails) == 0
    payload = {"ok": ok, "week": week_label, "fail_count": len(fails), "failures": fails}
    if args.as_json:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"RETRO GATE {week_label}: {'PASS' if ok else 'FAIL'} ({len(fails)} failures)")
        for f in fails:
            print(f"- {f}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
