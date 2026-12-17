#!/usr/bin/env python3
"""Cross-platform E2E tests for templates/hq.manifest.json, bench-audit scripts, and Windows compatibility."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def require(cond: bool, msg: str) -> None:
    if not cond:
        print(f"FAIL: {msg}", file=sys.stderr)
        raise SystemExit(1)


def test_manifest_bootstrap_cyrillic_spaces() -> None:
    manifest = json.loads((ROOT / "templates" / "hq.manifest.json").read_text(encoding="utf-8"))
    require(manifest.get("schema") == 1, "manifest schema must be 1")
    files = manifest.get("files") or []
    require(len(files) >= 10, f"expected >=10 files in manifest, got {len(files)}")

    with tempfile.TemporaryDirectory(prefix="pcos_") as tmp:
        hq = Path(tmp) / "Мой Штаб 2026"
        hq.mkdir(parents=True, exist_ok=True)
        for item in files:
            target = hq / item["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            data = item["content"].encode("utf-8")
            require(hashlib.sha256(data).hexdigest() == item["sha256"], f"sha256 mismatch for {item['path']}")
            target.write_bytes(data)

        for p in hq.rglob("*"):
            require(not p.is_symlink(), f"symlink not allowed in materialized hq: {p}")

        require((hq / "CLAUDE.md").read_text(encoding="utf-8").strip() == "@AGENTS.md", "CLAUDE.md must be @AGENTS.md")
        require((hq / ".gitignore").is_file(), ".gitignore missing")
        hq_json = json.loads((hq / "hq.json").read_text(encoding="utf-8"))
        require(hq_json["tasks"] == "L0", "default task level must be L0")

        # Test discover_env.py from nested folder inside Cyrillic+spaces HQ
        nested = hq / "bench" / "runs"
        discover = ROOT / "skills" / "bench-audit" / "scripts" / "discover_env.py"
        p = subprocess.run(
            [sys.executable, str(discover), "--cwd", str(nested), "--json", "--save", str(hq / "stack" / "capabilities.md")],
            capture_output=True, text=True, encoding="utf-8",
        )
        require(p.returncode == 0, f"discover_env failed rc={p.returncode}: stdout={p.stdout} stderr={p.stderr}")
        env_doc = json.loads(p.stdout)
        require(Path(env_doc["hq"]).resolve() == hq.resolve(), f"discover_env missed hq: {env_doc}")
        require(Path(env_doc["bench"]).resolve() == (hq / "bench").resolve(), f"discover_env missed bench: {env_doc}")
        require((hq / "stack" / "capabilities.md").is_file(), "capabilities.md not written")

        # Test log_run.py immutable run_id and duplicate guard
        logger = ROOT / "skills" / "bench-audit" / "scripts" / "log_run.py"
        sample = {
            "run_id": "2026-12-17-smoke-sample-01",
            "batch_id": "2026-12-17-smoke",
            "date": "2026-12-17",
            "suite": "smoke",
            "suite_mode": "lean",
            "task_ref": "demo@abc1234",
            "brief_sha256": "deadbeef12345678",
            "model": {
                "id": "demo-model",
                "channel": "local",
                "vendor": "Demo",
                "harness": "demo",
                "harness_version": "1.0.0",
                "effort": "medium",
            },
            "host": "test-host",
            "result": {"status": "ok", "score_passed": 5, "score_total": 5, "wall_seconds": 12.3},
            "usage": {"output_tokens": 1200, "cost_usd": 0.05},
            "artifacts_path": "bench/runs/2026-12-17/sample",
        }
        idx = hq / "bench" / "runs" / "index.jsonl"
        models = hq / "bench" / "models.yml"
        r1 = subprocess.run(
            [sys.executable, str(logger), "--index", str(idx), "--models", str(models), "--allow-unregistered", "--record", "-"],
            input=json.dumps(sample), capture_output=True, text=True, encoding="utf-8",
        )
        require(r1.returncode == 0, f"log_run record failed: {r1.stderr}")

        r_dup = subprocess.run(
            [sys.executable, str(logger), "--index", str(idx), "--models", str(models), "--allow-unregistered", "--record", "-"],
            input=json.dumps(sample), capture_output=True, text=True, encoding="utf-8",
        )
        require(r_dup.returncode == 1, "duplicate run_id must be rejected")

        r_val = subprocess.run(
            [sys.executable, str(logger), "--index", str(idx), "--models", str(models), "--allow-unregistered", "--validate"],
            capture_output=True, text=True, encoding="utf-8",
        )
        require(r_val.returncode == 0, f"log_run validate failed: {r_val.stderr}")


def test_benchmark_common_without_resource() -> None:
    spec = importlib.util.spec_from_file_location("bench_common", ROOT / "skills" / "benchmark" / "scripts" / "common.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    orig = mod.resource
    try:
        mod.resource = None
        with mod.Meter() as m:
            _ = sum(range(1000))
        require(m.wall_s >= 0 and m.cpu_s >= 0, "Meter failed with resource=None (Windows fallback)")
    finally:
        mod.resource = orig


def main() -> None:
    test_manifest_bootstrap_cyrillic_spaces()
    test_benchmark_common_without_resource()
    print("OK: hq manifest bootstrap (Cyrillic+spaces), bench-audit scripts, and Windows Meter fallback passed")


if __name__ == "__main__":
    main()
