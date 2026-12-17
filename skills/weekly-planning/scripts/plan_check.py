#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

PLACEHOLDER_RE = re.compile(r"\b(?:TBD|TODO|PLACEHOLDER|FIXME)\b|\{\{[^}]+\}\}|<!--[\s\S]*?-->", re.I)
PRIVATE_LEAK_RE = re.compile(
    "/" + r"Users/[^/\s]+/|" + "~" + r"/Documents/|" + "PVT" + r"(?:I|SSF)?_"
)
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
EMPTY_VALUES = {"", "-", "—", "n/a", "none", "#n"}

CANONICAL_AREAS = (
    ("Delivery", "Обучение и проведение"),
    ("Sales", "Продажи, деньги и партнёрства"),
    ("Systems", "Системы, агенты и операции"),
    ("Content", "Контент и публичное знание"),
    ("People", "Люди и обязательства"),
    ("Strategy", "Продукт и стратегия"),
    ("Research", "Ресёрч"),
    ("Wealth", "Wealth"),
)
AREA_MAP = {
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


def split_md_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [cell.strip() for cell in s.split("|")]


def parse_week(week_arg: str, year_arg: int | None) -> tuple[int, int, date, date]:
    m = re.match(r"^[Ww]?(\d{1,2})$", week_arg.strip())
    if not m:
        raise SystemExit(f"Invalid --week: {week_arg}")
    week = int(m.group(1))
    year = year_arg or date.today().isocalendar()[0]
    start = date.fromisocalendar(year, week, 1)
    return year, week, start, start + timedelta(days=6)


def scaffold_markdown(year: int, week: int, start: date, end: date, lang: str) -> str:
    w_label = f"W{week:02d}"
    if lang == "ru":
        area_rows = "\n".join(f"| {ru} | <!-- цель области --> |" for _, ru in CANONICAL_AREAS)
        return (
            f"# Обещания недели {w_label} ({start.isoformat()}..{end.isoformat()}, {year})\n\n"
            "## Outcomes\n\n"
            "| ID | Обещание | Критерий проверки | Issues |\n"
            "|---|---|---|---|\n"
            "| O1 | <!-- измеримый итог --> | <!-- артефакт/Proof --> | #N |\n\n"
            "## Цели Областей\n\n"
            "| Область | Цель на неделю |\n"
            "|---|---|\n"
            f"{area_rows}\n\n"
            "## Hard-block decisions\n\n"
            "- <!-- что сознательно не берём на этой неделе -->\n\n"
            "## Status\n\n"
            "| ID | Статус | Доказательство | Заметки |\n"
            "|---|---|---|---|\n"
            "| O1 | pending | — | — |\n"
        )
    area_rows = "\n".join(f"| {en} | <!-- weekly area goal --> |" for en, _ in CANONICAL_AREAS)
    return (
        f"# Weekly Outcomes {w_label} ({start.isoformat()}..{end.isoformat()}, {year})\n\n"
        "## Outcomes\n\n"
        "| ID | Outcome | Check criteria | Issues |\n"
        "|---|---|---|---|\n"
        "| O1 | <!-- measurable result --> | <!-- proof/artifact --> | #N |\n\n"
        "## Area Goals\n\n"
        "| Area | Weekly goal |\n"
        "|---|---|\n"
        f"{area_rows}\n\n"
        "## Hard-block decisions\n\n"
        "- <!-- explicitly deferred work -->\n\n"
        "## Status\n\n"
        "| ID | Status | Evidence | Notes |\n"
        "|---|---|---|---|\n"
        "| O1 | pending | — | — |\n"
    )


def check_outcomes_file(path: Path, expected_year: int | None = None, expected_week: int | None = None) -> list[str]:
    fails: list[str] = []
    if not path.is_file():
        return [f"Missing file: {path}"]
    text = path.read_text(encoding="utf-8")
    if PLACEHOLDER_RE.search(text):
        fails.append("Unresolved placeholder or HTML comment template marker found")
    if PRIVATE_LEAK_RE.search(text):
        fails.append("Private workspace path or internal Project ID detected")
    if SECRET_RE.search(text):
        fails.append("Secret or token detected in outcomes file")

    header_line = next((ln.strip() for ln in text.splitlines() if ln.strip().startswith("# ")), "")
    if expected_week is not None:
        w_pat = rf"\bW0?{expected_week}\b"
        if not re.search(w_pat, header_line, re.I):
            fails.append(f"Header does not match expected week W{expected_week:02d}")
    if expected_year is not None:
        header_no_dates = re.sub(r"\b\d{4}-\d{2}-\d{2}\b", "", header_line)
        year_tokens = re.findall(r"\b(20\d{2})\b", header_no_dates)
        if year_tokens:
            if set(year_tokens) != {str(expected_year)}:
                fails.append(f"Header ISO year does not match expected year {expected_year}")
        else:
            date_tokens = re.findall(r"\b(\d{4}-\d{2}-\d{2})\b", header_line)
            matched_iso_year = False
            for dt_str in date_tokens:
                try:
                    if date.fromisoformat(dt_str).isocalendar()[0] == expected_year:
                        matched_iso_year = True
                except ValueError:
                    continue
            if not matched_iso_year:
                fails.append(f"Header does not match expected ISO year {expected_year}")

    section = ""
    outcomes: list[str] = []
    status_ids: list[str] = []
    areas: list[str] = []
    unknown_areas: list[str] = []
    hard_block_items = 0
    seen_hard_block = False
    seen_status = False

    for line in text.splitlines():
        if line.startswith("## "):
            section = line[3:].strip().lower()
            if "hard-block" in section or "hard block" in section or "не бер" in section:
                seen_hard_block = True
            if "status" in section or "статус" in section:
                seen_status = True
            continue
        if ("hard-block" in section or "hard block" in section or "не бер" in section) and re.match(r"^\s*[-*]\s+\S+", line):
            bullet = re.sub(r"^\s*[-*]\s+", "", line).strip()
            if bullet.lower() not in EMPTY_VALUES:
                hard_block_items += 1
            continue
        if not line.strip().startswith("|") or re.match(r"^\|[\s:|-]+\|$", line.strip()):
            continue
        cells = split_md_row(line)
        if not cells:
            continue
        first_low = cells[0].lower()
        if first_low in ("id", "area", "область", "области"):
            continue
        if "status" in section or "статус" in section:
            if not re.match(r"^O\d+$", cells[0], re.I):
                fails.append(f"Invalid Status ID: {cells[0]!r}")
            else:
                status_ids.append(cells[0].upper())
        elif "outcome" in section or "обещан" in section:
            if not re.match(r"^O\d+$", cells[0], re.I):
                fails.append(f"Invalid outcome ID: {cells[0]!r}")
            else:
                outcomes.append(cells[0].upper())
                if len(cells) < 2 or cells[1].strip().lower() in EMPTY_VALUES:
                    fails.append(f"Empty outcome description for {cells[0]}")
                if len(cells) < 3 or cells[2].strip().lower() in EMPTY_VALUES:
                    fails.append(f"Empty check criteria for {cells[0]}")
                if len(cells) < 4 or cells[3].strip().lower() in EMPTY_VALUES:
                    fails.append(f"Missing or placeholder issue reference for {cells[0]}")
        elif "area" in section or "област" in section:
            raw = cells[0].strip().strip("*` ")
            canon = AREA_MAP.get(raw.lower())
            if not canon:
                unknown_areas.append(raw)
            else:
                areas.append(canon)
                if len(cells) < 2 or cells[1].strip().lower() in EMPTY_VALUES:
                    fails.append(f"Empty goal for area {raw}")

    if not outcomes:
        fails.append("No outcomes defined in ## Outcomes")
    if len(outcomes) != len(set(outcomes)):
        fails.append(f"Duplicate outcome IDs: {outcomes}")
    if not seen_hard_block or hard_block_items == 0:
        fails.append("Missing ## Hard-block decisions entries")
    if not seen_status or not status_ids:
        fails.append("Missing ## Status rows")
    elif len(status_ids) != len(set(status_ids)):
        fails.append(f"Duplicate Status IDs: {status_ids}")
    elif outcomes and set(outcomes) != set(status_ids):
        fails.append(f"Outcomes {sorted(set(outcomes))} do not match Status {sorted(set(status_ids))}")
    if unknown_areas:
        fails.append(f"Unknown work areas: {unknown_areas}")
    if len(areas) != len(set(areas)):
        fails.append(f"Duplicate work areas: {areas}")
    missing = sorted(set(AREA_MAP.values()) - set(areas))
    if missing:
        fails.append(f"Missing canonical work areas ({len(missing)}): {', '.join(missing)}")
    return fails


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Scaffold and validate 8-area weekly outcomes.")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--scaffold", action="store_true")
    mode.add_argument("--check", action="store_true")
    p.add_argument("--week", required=True)
    p.add_argument("--year", type=int)
    p.add_argument("--file", required=True)
    p.add_argument("--lang", choices=("en", "ru"), default="en")
    p.add_argument("--force", action="store_true")
    p.add_argument("--json", action="store_true", dest="as_json")
    return p


def main() -> int:
    args = build_parser().parse_args()
    year, week, start, end = parse_week(args.week, args.year)
    target = Path(args.file)
    if args.scaffold:
        if target.exists() and not args.force:
            raise SystemExit(f"Refusing to overwrite existing file: {target}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(scaffold_markdown(year, week, start, end, args.lang), encoding="utf-8")
        print(target)
        return 0

    fails = check_outcomes_file(target, expected_year=year, expected_week=week)
    ok = len(fails) == 0
    if args.as_json:
        print(json.dumps({"ok": ok, "week": f"W{week:02d}", "year": year, "failures": fails}, ensure_ascii=False, indent=2))
    else:
        print(f"PLAN CHECK {year}-W{week:02d}: {'PASS' if ok else 'FAIL'} ({len(fails)} failures)")
        for f in fails:
            print(f"- {f}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
