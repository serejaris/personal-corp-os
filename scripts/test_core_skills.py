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
    scripts = (
        "scripts/validate_repo.py",
        "scripts/test_weekly_rhythm.py",
        "scripts/test_core_skills.py",
        "skills/manager/scripts/manager_fast.py",
        "skills/daily/scripts/daily_snapshot.py",
        "skills/weekly-retro/scripts/retro_snapshot.py",
        "skills/weekly-retro/scripts/retro_gate.py",
        "skills/weekly-planning/scripts/plan_check.py",
    )
    for rel in scripts:
        text = (ROOT / rel).read_text(encoding="utf-8")
        comments = []
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT:
                if tok.start[0] == 1 and tok.string.startswith("#!"):
                    continue
                comments.append((tok.start[0], tok.string))
        require(not comments, f"{rel} has unexpected comments: {comments}")


def test_unified_secret_redaction() -> None:
    mf = load_module("skills/manager/scripts/manager_fast.py", "pcos_mf_sec")
    ds = load_module("skills/daily/scripts/daily_snapshot.py", "pcos_ds_sec")
    rs = load_module("skills/weekly-retro/scripts/retro_snapshot.py", "pcos_rs_sec")

    samples = [
        ('password="RED FLAG"', ("RED", "FLAG")),
        ('password="RED FLAG', ("RED", "FLAG")),
        ("password=RED FLAG", ("RED", "FLAG")),
        ("https://example.com/a?key=RED&access_token=FLAG", ("RED", "FLAG")),
        ('https://example.com/a?key="RED FLAG"', ("RED", "FLAG")),
        ('{"access_token":"CANARY"}', ("CANARY",)),
        ("github_pat_11ABCDEF0123456789_CANARY", ("CANARY", "github_pat_")),
        ("123456789:AAH0123456789abcdef_CANARY1234567", ("CANARY", "123456789:")),
        ("https://api.telegram.org/bot123456789:AAH0123456789abcdef_CANARY1234567/getMe", ("CANARY", "123456789:")),
        ("Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9", ("eyJhbG",)),
    ]
    for label, fn in (("manager", mf.redact_text), ("daily", ds.redact), ("retro", rs.redact)):
        for raw, leaks in samples:
            out = fn(raw)
            for leak in leaks:
                require(leak not in out, f"{label} leaked {leak!r} from {raw!r} -> {out!r}")


def test_manager_fast() -> None:
    mf = load_module("skills/manager/scripts/manager_fast.py", "pcos_manager_fast")

    ru_body = "Intro\n## Сейчас\nГде: PR открыт\nЖдёт: ревью владельца\nОбновлено: 2026-12-16 10:00 UTC token=CANARY\n## Other\n"
    en_body = "## Now\nWhere: draft ready\nWaiting: founder approval\nUpdated: 2026-12-16 10:00 UTC\n"
    p_ru = mf.parse_now_block(ru_body)
    p_en = mf.parse_now_block(en_body)
    require(p_ru["where"] == "PR открыт" and p_ru["waiting"] == "ревью владельца", f"RU parse failed: {p_ru}")
    require("CANARY" not in p_ru["updated"], f"now_updated leaked secret: {p_ru['updated']!r}")
    require(p_en["where"] == "draft ready" and p_en["waiting"] == "founder approval", f"EN parse failed: {p_en}")
    require(mf.compute_stale_now("OPEN", "2026-12-16 10:00 UTC", "2026-12-16T10:01:00Z") is False, "within 120s must not be stale")
    require(mf.compute_stale_now("OPEN", "2026-12-16 10:00 UTC", "2026-12-16T10:05:00Z") is True, "later comment must be stale")
    require(mf.compute_stale_now("CLOSED", "2026-12-16 10:00 UTC", "2026-12-16T12:00:00Z") is False, "closed must not be stale")
    require(mf.parse_iso_dt("2026-02-30 10:00 UTC") is None, "invalid calendar date must return None")
    require(mf.compute_stale_now("OPEN", "2026-02-30 10:00 UTC", "2026-12-16T10:00:00Z") is True, "invalid date must not crash")

    parser = mf.build_parser()
    a1 = parser.parse_args(["--owner", "alice", "--json", "search", "foo"])
    a2 = parser.parse_args(["search", "foo", "--owner", "alice", "--json"])
    a3 = parser.parse_args(["read", "alice/app#1", "--json"])
    require(getattr(a1, "owner", None) == "alice" and getattr(a1, "as_json", False) is True, "prefix flags failed")
    require(getattr(a2, "owner", None) == "alice" and getattr(a2, "as_json", False) is True, "suffix flags failed")
    require(getattr(a3, "as_json", False) is True, "read suffix --json failed")

    fake_payload = {
        "data": {
            "s1": {
                "issueCount": 1,
                "pageInfo": {"hasNextPage": False, "endCursor": None},
                "nodes": [
                    {
                        "number": 42,
                        "title": 'Fix token password="secret val"',
                        "state": "OPEN",
                        "url": "https://github.com/your-github-handle/app/issues/42",
                        "body": ru_body,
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
        res = mf.cmd_search("your-github-handle", ['fix token=QUERYSECRET'], None, "all", 20)
    blob = json.dumps(res, ensure_ascii=False)
    require(res["ok"] is False, "partial error with rc=1 must report ok=False")
    require(len(res["issues"]) == 1, "partial data must still be parsed on rc=1")
    for leak in ("secret", "TOPSECRET", "QUERYSECRET", "CANARY"):
        require(leak not in blob, f"secret {leak!r} leaked in search output: {blob}")
    it = res["issues"][0]
    require(it["stale_now"] is True and it["epic_limit_warning"] is True and it["epic_limit_reached"] is False, f"unexpected flags: {it}")


def test_daily_snapshot() -> None:
    ds = load_module("skills/daily/scripts/daily_snapshot.py", "pcos_daily_snapshot")
    clean = ds.redact('Join https://zoom.us/j/123456 password="top secret"')
    require("123456" not in clean and "top" not in clean and "[meeting-link]" in clean, f"daily redact failed: {clean}")

    with tempfile.TemporaryDirectory() as td:
        ws = Path(td)
        (ws / "tasks").mkdir(parents=True)
        (ws / "reports").mkdir(parents=True)
        (ws / "tasks" / "2027-01-04.md").write_text("# Day\n", encoding="utf-8")
        (ws / "reports" / "W1-plan.html").write_text("<html/>\n", encoding="utf-8")
        loc = ds.read_local_files(ws, ds.date(2027, 1, 4), 1)
        require(loc["today_file"] == "tasks/2027-01-04.md", f"today_file mismatch: {loc}")
        require(loc["plan_html"] == "reports/W1-plan.html", f"W1-plan.html not found: {loc}")

    empty_err = subprocess.CompletedProcess(args=["gh"], returncode=1, stdout="", stderr="auth failed")
    with mock.patch.object(subprocess, "run", return_value=empty_err):
        res_err = ds.fetch_github("alice", 1)
    require(res_err["status"] == "error" and res_err["errors"], f"empty stdout rc=1 must error: {res_err}")

    p1 = {
        "data": {
            "prs": {"issueCount": 0, "pageInfo": {"hasNextPage": False}, "nodes": []},
            "issues": {
                "issueCount": 2,
                "pageInfo": {"hasNextPage": True, "endCursor": "c1"},
                "nodes": [
                    {
                        "number": 1,
                        "title": "Issue 1",
                        "state": "OPEN",
                        "url": "https://github.com/your-github-handle/app/issues/1",
                        "body": "## Now\nWhere: wip\nWaiting: review\nUpdated: 2026-12-16 10:00 UTC\n",
                        "updatedAt": "2026-12-16T10:00:00Z",
                        "repository": {"nameWithOwner": "your-github-handle/app"},
                        "labels": {"nodes": [{"name": "W51"}]},
                        "comments": {"nodes": [{"createdAt": "2026-12-16T11:00:00Z"}]},
                    }
                ],
            },
        },
        "errors": [{"message": "page1 partial err"}],
    }
    p2 = {
        "data": {
            "prs": {"issueCount": 0, "pageInfo": {"hasNextPage": False}, "nodes": []},
            "issues": {"issueCount": 2, "pageInfo": {"hasNextPage": False, "endCursor": None}, "nodes": []},
        }
    }
    procs = [
        subprocess.CompletedProcess(args=["gh"], returncode=1, stdout=json.dumps(p1), stderr=""),
        subprocess.CompletedProcess(args=["gh"], returncode=0, stdout=json.dumps(p2), stderr=""),
    ]
    with mock.patch.object(subprocess, "run", side_effect=procs):
        res_p = ds.fetch_github("alice", 51)
    require(res_p["status"] == "partial" and len(res_p["errors"]) == 1, f"page1 error lost: {res_p}")
    require(res_p["issues"][0]["stale_now"] is True, f"stale_now not computed: {res_p['issues'][0]}")
    require(ds.parse_iso_dt("2026-02-30 10:00 UTC") is None, "daily invalid date must return None")


def test_retro_snapshot_and_gate() -> None:
    rs = load_module("skills/weekly-retro/scripts/retro_snapshot.py", "pcos_retro_snapshot")
    rg = load_module("skills/weekly-retro/scripts/retro_gate.py", "pcos_retro_gate")

    y, w, s, e = rs.parse_week_bounds("W53", 2026)
    require((y, w, s.isoformat(), e.isoformat()) == (2026, 53, "2026-12-28", "2027-01-03"), "W53 2026 bounds wrong")

    c1 = rs.compute_carryover_age({"labels": ["retro:W53"]}, 2027, 1)
    c2 = rs.compute_carryover_age({"labels": ["retro:W52", "retro:W53"]}, 2027, 1)
    c3 = rs.compute_carryover_age({"labels": ["retro:W53", "retro:W01"]}, 2027, 2)
    require(c1["weeks_open"] == 1 and c1["stale_rollover"] is False, f"2027-W01/[W53] wrong: {c1}")
    require(c2["weeks_open"] == 2 and c2["stale_rollover"] is True, f"2027-W01/[W52,W53] wrong: {c2}")
    require(c3["weeks_open"] == 2 and c3["stale_rollover"] is True, f"2027-W02/[W53,W01] wrong: {c3}")

    empty_err = subprocess.CompletedProcess(args=["gh"], returncode=1, stdout="", stderr="auth failed")
    with mock.patch.object(subprocess, "run", return_value=empty_err):
        items, trunc, errs = rs.paginated_search("user:alice is:issue")
    require(items == [] and trunc is True and len(errs) == 1, f"retro empty stdout must fail: {(items, trunc, errs)}")

    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        base_head = (
            "# Outcomes W51\n\n"
            "## Outcomes\n"
            "| ID | Outcome | Criteria | Issues |\n"
            "|---|---|---|---|\n"
            "| O1 | Ship release | Tag live | #1 |\n\n"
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
        )
        good_outcomes = tmp / "W51-outcomes.md"
        good_outcomes.write_text(base_head + "| O1 | done | #1 closed | ok |\n", encoding="utf-8")
        good_retro = tmp / "W51.md"
        good_retro.write_text("## Plain-language summary\nShipped release cleanly.\n", encoding="utf-8")
        require(rg.validate_outcomes(good_outcomes) == [], f"valid outcomes failed: {rg.validate_outcomes(good_outcomes)}")
        require(rg.validate_retro_log(good_retro) == [], f"valid retro failed: {rg.validate_retro_log(good_retro)}")

        for bad_row in ("| O1 | done |||\n", "| O1 | | missing | ok |\n", "| O1 | undone | #1 | ok |\n"):
            p_bad = tmp / "bad-row.md"
            p_bad.write_text(base_head + bad_row, encoding="utf-8")
            require(len(rg.validate_outcomes(p_bad)) > 0, f"bad row passed gate: {bad_row!r}")

        p_html = tmp / "bad-html.md"
        p_html.write_text(good_outcomes.read_text(encoding="utf-8") + "\n<!-- weekly area goal -->\n", encoding="utf-8")
        require(len(rg.validate_outcomes(p_html)) > 0, "HTML template comment must fail gate")

        p_empty_log = tmp / "empty-retro.md"
        p_empty_log.write_text("## Retro W53\n", encoding="utf-8")
        require(len(rg.validate_retro_log(p_empty_log)) > 0, "heading-only retro log must fail gate")

        p_empty_summary_next = tmp / "empty-sum-next.md"
        p_empty_summary_next.write_text("## Plain-language summary\n\n## Lessons\nSomething happened.\n", encoding="utf-8")
        require(len(rg.validate_retro_log(p_empty_summary_next)) > 0, "empty summary before next heading must fail gate")

        require(len(rg.check_open_week_issues("", 53)) > 0, "missing owner must fail online gate")
        null_proc = subprocess.CompletedProcess(args=["gh"], returncode=0, stdout='{"data":null}', stderr="")
        with mock.patch.object(subprocess, "run", return_value=null_proc):
            require(len(rg.check_open_week_issues("alice", 53)) > 0, "null GraphQL data must fail online gate")


def test_plan_check() -> None:
    pc = load_module("skills/weekly-planning/scripts/plan_check.py", "pcos_plan_check")
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        out_ru = tmp / "W52-outcomes.md"
        y, w, s, e = pc.parse_week("W52", 2026)
        out_ru.write_text(pc.scaffold_markdown(y, w, s, e, "ru"), encoding="utf-8")
        require(len(pc.check_outcomes_file(out_ru, expected_year=2026, expected_week=52)) > 0, "unfilled scaffold must fail")

        filled = out_ru.read_text(encoding="utf-8")
        filled = filled.replace("<!-- измеримый итог -->", "Выпустить релиз")
        filled = filled.replace("<!-- артефакт/Proof -->", "PR merged")
        filled = filled.replace("| #N |", "| #42 |")
        filled = filled.replace("<!-- цель области -->", "Сделать шаг недели")
        filled = filled.replace("<!-- что сознательно не берём на этой неделе -->", "Без новых экспериментов")
        out_ru.write_text(filled, encoding="utf-8")
        require(pc.check_outcomes_file(out_ru, expected_year=2026, expected_week=52) == [], f"filled RU failed: {pc.check_outcomes_file(out_ru, 2026, 52)}")

        require(len(pc.check_outcomes_file(out_ru, expected_year=2027, expected_week=1)) > 0, "wrong week/year must fail")

        w01_2026 = tmp / "W01-2026.md"
        w01_2026.write_text(
            filled.replace("# Обещания недели W52 (2026-12-21..2026-12-27, 2026)", "# Weekly Outcomes W01 (2025-12-29..2026-01-04, 2026)"),
            encoding="utf-8",
        )
        require(pc.check_outcomes_file(w01_2026, expected_year=2026, expected_week=1) == [], "W01 2026 must pass for 2026")
        require(len(pc.check_outcomes_file(w01_2026, expected_year=2025, expected_week=1)) > 0, "W01 2026 must fail for 2025")

        bad_hdr_sec = tmp / "bad-hdr-sec.md"
        bad_hdr_sec.write_text(
            filled.replace("# Обещания недели W52 (2026-12-21..2026-12-27, 2026)", "# Plan W99 https://ex.com/?access_token=HEADER_CANARY"),
            encoding="utf-8",
        )
        hdr_fails = pc.check_outcomes_file(bad_hdr_sec, expected_year=2026, expected_week=52)
        require(len(hdr_fails) > 0 and "HEADER_CANARY" not in " ".join(hdr_fails), f"header secret leaked in diagnostic: {hdr_fails}")

        tg_url_sec = tmp / "tg-url-sec.md"
        tg_url_sec.write_text(filled + "\nhttps://api.telegram.org/bot123456789:AAH0123456789abcdef_CANARY1234567/getMe\n", encoding="utf-8")
        require(len(pc.check_outcomes_file(tg_url_sec, expected_year=2026, expected_week=52)) > 0, "TG bot URL token must fail plan_check")

        bad_n = tmp / "bad-n.md"
        bad_n.write_text(filled.replace("| #42 |", "| #N |"), encoding="utf-8")
        require(len(pc.check_outcomes_file(bad_n, 2026, 52)) > 0, "#N placeholder must fail")

        bad_sec = tmp / "bad-sec.md"
        bad_sec.write_text(filled + "\nhttps://example.com/?access_token=CANARY\n", encoding="utf-8")
        require(len(pc.check_outcomes_file(bad_sec, 2026, 52)) > 0, "secret in outcomes must fail")

        bad_no_hb = tmp / "bad-hb.md"
        bad_no_hb.write_text(filled.split("## Hard-block decisions")[0], encoding="utf-8")
        require(len(pc.check_outcomes_file(bad_no_hb, 2026, 52)) > 0, "missing Hard-block & Status must fail")

        leaked = tmp / "leaked.md"
        leaked.write_text(filled + "\nSee " + "/" + "Users/alice/secret.md\n", encoding="utf-8")
        require(any("Private" in f for f in pc.check_outcomes_file(leaked, 2026, 52)), "private path leak must fail")


def test_validate_repo_guards() -> None:
    vr = load_module("scripts/validate_repo.py", "pcos_validate_repo")
    for bad in (
        "See " + "/" + "Users/alice/secret.md",
        '"' + "/" + 'Users/Alice"',
        "-I" + "/" + "Users/Alice/repo",
        "/System/Volumes/Data" + "/" + "Users/Alice/repo",
        "/" + "Users/Алиса/repo",
        "Path " + "~" + "/Documents/hq",
        "Path " + "~" + "/documents/hq",
        "Board PVT_kwDO123",
        "Token ghp_" + "X" * 36,
        "Token ghs_" + "X" * 36,
        "Token sk-proj-" + "X" * 24,
        "Token github_pat_11ABCDEF0123456789_CANARY",
        "https://api.telegram.org/bot123456789:AAH0123456789abcdef_CANARY1234567/getMe",
        "-----BEGIN OPENSSH PRIVATE KEY-----",
    ):
        require(bool(vr.check_skill_text_privacy(bad, strict=False)), f"active skill guard missed: {bad!r}")
        require(bool(vr.check_skill_text_privacy(bad, strict=True)), f"strict skill guard missed: {bad!r}")
    for bad_repo in (
        "Repo " + "sereja" + "ris/hq#1",
        "Repo https://github.com/" + "sereja" + "ris/personal-corp-os-private",
    ):
        require(bool(vr.check_skill_text_privacy(bad_repo, strict=False)), f"active repo guard missed: {bad_repo!r}")
        require(bool(vr.check_skill_text_privacy(bad_repo, strict=True)), f"strict repo guard missed: {bad_repo!r}")
    for ok in (
        "git clone https://github.com/" + "sereja" + "ris/personal-corp-os.git",
        "git clone https://github.com/" + "sereja" + "ris/agent-starter.git",
        "See https://github.com/" + "sereja" + "ris/visual-grammar)",
        "rg -n '(/Users/|/home/)' .",
    ):
        require(not vr.check_skill_text_privacy(ok, strict=False), f"active skill guard false positive: {ok!r}")
    dead = vr.find_dead_readme_skill_links(
        "[ok](./skills/daily/) [exp](./experimental/skills/avatar/) [a](skills/ghost-a/) [b](./skills/ghost-b/) https://example.com/tree/main/skills/old-one",
        ["daily", "manager"],
    )
    require(dead == ["ghost-b", "old-one", "ghost-a"], f"dead readme link check wrong: {dead}")
    dead_exp = vr.find_dead_experimental_links(
        "[ok](skills/avatar/) [a](./skills/ghost-a/) [b](skills/ghost-b)",
        ["avatar"],
    )
    require(dead_exp == ["ghost-a", "ghost-b"], f"dead experimental link check wrong: {dead_exp}")
    with tempfile.TemporaryDirectory() as td:
        sdir = Path(td) / "demo"
        (sdir / "assets" / "templates" / "a").mkdir(parents=True)
        (sdir / "SKILL.md").write_text("---\nname: demo\ndescription: ok\n---\n", encoding="utf-8")
        (sdir / "assets" / "templates" / "a" / "SKILL.md").write_text("nested", encoding="utf-8")
        nested = vr.find_nested_skill_files(sdir)
        require(len(nested) == 1, f"nested SKILL.md check missed assets/templates: {nested}")
        broken = vr.find_broken_skill_links(
            '[x](../ghost/SKILL.md "title")\n\n[ref]: references/missing.md\n',
            sdir,
        )
        require(broken == ["../ghost/SKILL.md", "references/missing.md"], f"broken skill link check wrong: {broken}")


def main() -> None:
    test_zero_code_comments()
    test_validate_repo_guards()
    test_unified_secret_redaction()
    test_manager_fast()
    test_daily_snapshot()
    test_retro_snapshot_and_gate()
    test_plan_check()
    print("OK: core skills tests passed (redaction, CLI flags, GraphQL errors, ISO W53/W01, retro_gate, plan_check, validate_repo guards, 0 comments)")


if __name__ == "__main__":
    main()
