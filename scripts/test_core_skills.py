#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import tokenize
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True


def load_module(rel_path: str, name: str):
    path = ROOT / rel_path
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def require(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def test_zero_code_comments() -> None:
    new_scripts = (
        "skills/manager/scripts/manager_fast.py",
        "skills/daily/scripts/daily_snapshot.py",
        "skills/weekly-retro/scripts/retro_snapshot.py",
        "skills/weekly-retro/scripts/retro_gate.py",
        "skills/weekly-planning/scripts/plan_check.py",
    )
    for rel in new_scripts:
        text = (ROOT / rel).read_text(encoding="utf-8")
        comments = []
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT:
                if tok.start[0] == 1 and tok.string.startswith("#!"):
                    continue
                comments.append((tok.start[0], tok.string))
        require(not comments, f"{rel} has unexpected comments: {comments}")


def test_manager_fast() -> None:
    mf = load_module("skills/manager/scripts/manager_fast.py", "pcos_manager_fast")

    for raw in (
        'password="alpha beta"',
        'password="unclosed',
        "https://example.com/a?key=SECRET123&access_token=TOK999",
        "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9",
        "ghp_1234567890abcdef123456",
    ):
        red = mf.redact_text(raw)
        for leak in ("alpha", "beta", "unclosed", "SECRET123", "TOK999", "eyJhbG", "ghp_"):
            require(leak not in red, f"Leak {leak!r} survived in {red!r}")

    ru_body = "Intro\n## Сейчас\nГде: PR открыт\nЖдёт: ревью владельца\nОбновлено: 2026-12-16 10:00 UTC\n## Other\n"
    en_body = "## Now\nWhere: draft ready\nWaiting: founder approval\nUpdated: 2026-12-16 10:00 UTC\n"
    p_ru = mf.parse_now_block(ru_body)
    p_en = mf.parse_now_block(en_body)
    require(p_ru["where"] == "PR открыт" and p_ru["waiting"] == "ревью владельца", f"RU parse failed: {p_ru}")
    require(p_en["where"] == "draft ready" and p_en["waiting"] == "founder approval", f"EN parse failed: {p_en}")
    require(mf.compute_stale_now("OPEN", "2026-12-16 10:00 UTC", "2026-12-16T10:01:00Z") is False, "within 120s must not be stale")
    require(mf.compute_stale_now("OPEN", "2026-12-16 10:00 UTC", "2026-12-16T10:05:00Z") is True, "later comment must be stale")
    require(mf.compute_stale_now("CLOSED", "2026-12-16 10:00 UTC", "2026-12-16T12:00:00Z") is False, "closed must not be stale")

    fake_payload = {
        "data": {
            "s1": {
                "issueCount": 1,
                "pageInfo": {"hasNextPage": False, "endCursor": None},
                "nodes": [
                    {
                        "number": 42,
                        "title": "Fix token password=\"secret val\"",
                        "state": "OPEN",
                        "url": "https://github.com/your-github-handle/app/issues/42",
                        "body": en_body,
                        "updatedAt": "2026-12-16T10:00:00Z",
                        "repository": {"nameWithOwner": "your-github-handle/app"},
                        "labels": {"nodes": [{"name": "W51"}]},
                        "parent": {"number": 10, "repository": {"nameWithOwner": "your-github-handle/app"}},
                        "subIssuesSummary": {"total": 92, "completed": 50},
                        "projectItems": {"nodes": []},
                        "comments": {"nodes": [{"createdAt": "2026-12-16T10:10:00Z"}]},
                    }
                ],
            }
        },
        "errors": [{"message": "partial error token=TOPSECRET"}],
    }
    fake_proc = subprocess.CompletedProcess(args=["gh"], returncode=1, stdout=json.dumps(fake_payload), stderr="raw stderr secret")
    with mock.patch.object(subprocess, "run", return_value=fake_proc):
        res = mf.cmd_search("your-github-handle", ["fix"], None, "all", 20)
    require(res["ok"] is False, "partial error with rc=1 must report ok=False")
    require(len(res["issues"]) == 1, "partial data must still be parsed on rc=1")
    it = res["issues"][0]
    require("secret" not in it["title"] and "TOPSECRET" not in json.dumps(res), "secrets leaked in search output")
    require(it["stale_now"] is True and it["epic_limit_warning"] is True and it["epic_limit_reached"] is False, f"unexpected flags: {it}")


def test_daily_snapshot() -> None:
    ds = load_module("skills/daily/scripts/daily_snapshot.py", "pcos_daily_snapshot")
    clean = ds.redact("Join https://zoom.us/j/123456 password=\"top secret\"")
    require("123456" not in clean and "top" not in clean and "[meeting-link]" in clean, f"daily redact failed: {clean}")

    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        (ws / "tasks" / "W51").mkdir(parents=True)
        (ws / "tasks" / "W51" / "2026-12-16.md").write_text("# Day\n", encoding="utf-8")
        loc = ds.read_local_files(ws, ds.date(2026, 12, 16), "W51")
        require(loc["today_file"] == "tasks/W51/2026-12-16.md", f"today_file mismatch: {loc}")


def test_retro_snapshot_and_gate() -> None:
    rs = load_module("skills/weekly-retro/scripts/retro_snapshot.py", "pcos_retro_snapshot")
    rg = load_module("skills/weekly-retro/scripts/retro_gate.py", "pcos_retro_gate")

    y, w, s, e = rs.parse_week_bounds("W53", 2026)
    require((y, w, s.isoformat(), e.isoformat()) == (2026, 53, "2026-12-28", "2027-01-03"), "W53 2026 bounds wrong")
    aged = rs.compute_carryover_age({"labels": ["retro:W49", "retro:W50"]}, 51)
    require(aged["weeks_open"] == 2 and aged["stale_rollover"] is True, f"carryover aging wrong: {aged}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        good_outcomes = tmp / "W51-outcomes.md"
        good_retro = tmp / "W51.md"
        good_outcomes.write_text(
            "# Outcomes W51\n\n"
            "## Outcomes\n"
            "| ID | Outcome | Criteria | Issues |\n"
            "|---|---|---|---|\n"
            "| O1 | Ship release | Tag live | #1 |\n"
            "| O2 | Close deal | Paid | #2 |\n\n"
            "## Area Goals\n"
            "| Area | Goal |\n"
            "|---|---|\n"
            "| Delivery | Ship cohort |\n"
            "| Sales | Follow up leads |\n"
            "| Systems | Automate gate |\n"
            "| Content | Publish post |\n"
            "| People | Reply all |\n"
            "| Strategy | Lock Q1 |\n"
            "| Research | Benchmark tokens |\n"
            "| Wealth | Sport 5x |\n\n"
            "## Status\n"
            "| ID | Status | Evidence | Notes |\n"
            "|---|---|---|---|\n"
            "| O1 | done | #1 closed | ok |\n"
            "| O2 | miss | open | next week |\n",
            encoding="utf-8",
        )
        good_retro.write_text("## Plain-language summary\nGood week.\n", encoding="utf-8")
        require(rg.validate_outcomes(good_outcomes) == [], f"valid outcomes failed: {rg.validate_outcomes(good_outcomes)}")
        require(rg.validate_retro_log(good_retro) == [], f"valid retro failed: {rg.validate_retro_log(good_retro)}")

        bad_dup = tmp / "dup-outcomes.md"
        bad_dup.write_text(good_outcomes.read_text(encoding="utf-8") + "| O1 | done |||\n", encoding="utf-8")
        require(len(rg.validate_outcomes(bad_dup)) > 0, "duplicate trailing-pipe row must fail gate")

        bad_placeholder = tmp / "ph-outcomes.md"
        bad_placeholder.write_text(good_outcomes.read_text(encoding="utf-8") + "\n<!-- PLACEHOLDER -->\n", encoding="utf-8")
        require(len(rg.validate_outcomes(bad_placeholder)) > 0, "HTML comment placeholder must fail gate")

        bad_7areas = tmp / "seven-outcomes.md"
        bad_7areas.write_text(good_outcomes.read_text(encoding="utf-8").replace("| Research | Benchmark tokens |\n", ""), encoding="utf-8")
        fails_7 = rg.validate_outcomes(bad_7areas)
        require(any("research" in f.lower() for f in fails_7), f"missing Research must fail gate: {fails_7}")


def test_plan_check() -> None:
    pc = load_module("skills/weekly-planning/scripts/plan_check.py", "pcos_plan_check")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        out_ru = tmp / "W52-outcomes.md"
        y, w, s, e = pc.parse_week("W52", 2026)
        out_ru.write_text(pc.scaffold_markdown(y, w, s, e, "ru"), encoding="utf-8")
        require(len(pc.check_outcomes_file(out_ru)) > 0, "unfilled scaffold must fail check")

        filled = out_ru.read_text(encoding="utf-8")
        filled = filled.replace("<!-- измеримый итог -->", "Выпустить релиз")
        filled = filled.replace("<!-- артефакт/Proof -->", "PR merged")
        filled = filled.replace("<!-- цель области -->", "Сделать шаг недели")
        filled = filled.replace("<!-- что сознательно не берём на этой неделе -->", "Без новых экспериментов")
        out_ru.write_text(filled, encoding="utf-8")
        require(pc.check_outcomes_file(out_ru) == [], f"filled RU 8-area plan failed: {pc.check_outcomes_file(out_ru)}")

        leaked = tmp / "leaked.md"
        leaked.write_text(filled + "\nSee " + "/" + "Users/alice/secret.md\n", encoding="utf-8")
        require(any("Private" in f for f in pc.check_outcomes_file(leaked)), "private path leak must fail plan_check")


def main() -> None:
    test_zero_code_comments()
    test_manager_fast()
    test_daily_snapshot()
    test_retro_snapshot_and_gate()
    test_plan_check()
    print("OK: core skills tests passed (manager_fast, daily_snapshot, retro_snapshot, retro_gate, plan_check, 0 comments)")


if __name__ == "__main__":
    main()
