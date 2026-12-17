#!/usr/bin/env python3
"""Append-only run registry (runs/index.jsonl) with immutable run_id and model passport validation."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

RUN_ID_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-[a-z0-9][a-z0-9._-]{2,}$")
REQUIRED_TOP = (
    "run_id", "batch_id", "date", "suite", "suite_mode",
    "task_ref", "brief_sha256", "model", "host", "result", "usage", "artifacts_path",
)
REQUIRED_MODEL = ("id", "channel", "vendor", "harness", "harness_version", "effort")
REQUIRED_RESULT = ("status", "score_passed", "score_total", "wall_seconds")
VALID_MODES = {"stress", "lean", "standard"}
VALID_STATUSES = {"ok", "fail", "timeout", "error"}


def load_registered_models(models_path: Path | None) -> set[tuple[str, str]]:
    if not models_path or not models_path.is_file():
        return set()
    pairs: set[tuple[str, str]] = set()
    cur_id = cur_ch = None
    for raw in models_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("- id:"):
            if cur_id and cur_ch:
                pairs.add((cur_id, cur_ch))
            cur_id = line.split(":", 1)[1].strip().strip('"').strip("'")
            cur_ch = None
        elif line.startswith("channel:") and cur_id:
            cur_ch = line.split(":", 1)[1].strip().strip('"').strip("'")
            pairs.add((cur_id, cur_ch))
    if cur_id and cur_ch:
        pairs.add((cur_id, cur_ch))
    return pairs


def load_records(index_path: Path) -> list[dict]:
    if not index_path.is_file():
        return []
    out = []
    for idx, line in enumerate(index_path.read_text(encoding="utf-8").splitlines(), 1):
        s = line.strip()
        if not s:
            continue
        try:
            out.append(json.loads(s))
        except json.JSONDecodeError as e:
            raise SystemExit(f"{index_path}:{idx}: invalid JSON: {e}")
    return out


def validate_record(rec: dict, registered: set[tuple[str, str]], allow_unregistered: bool = False) -> list[str]:
    errs: list[str] = []
    for k in REQUIRED_TOP:
        if k not in rec or rec[k] in (None, ""):
            errs.append(f"missing top-level field '{k}'")
    rid = str(rec.get("run_id") or "")
    if rid and not RUN_ID_RE.match(rid):
        errs.append(f"run_id '{rid}' must match YYYY-MM-DD-<slug>")
    if rec.get("suite_mode") not in VALID_MODES:
        errs.append(f"suite_mode '{rec.get('suite_mode')}' not in {sorted(VALID_MODES)}")

    model = rec.get("model")
    if not isinstance(model, dict):
        errs.append("model must be an object")
    else:
        for k in REQUIRED_MODEL:
            if k not in model or model[k] in (None, ""):
                errs.append(f"missing model.{k}")
        if not allow_unregistered and registered and model.get("id") and model.get("channel"):
            pair = (str(model["id"]), str(model["channel"]))
            if pair not in registered:
                errs.append(f"model ({pair[0]}, {pair[1]}) not found in models.yml")

    res = rec.get("result")
    if not isinstance(res, dict):
        errs.append("result must be an object")
    else:
        for k in REQUIRED_RESULT:
            if k not in res or res[k] is None:
                errs.append(f"missing result.{k}")
        if res.get("status") not in VALID_STATUSES:
            errs.append(f"result.status '{res.get('status')}' not in {sorted(VALID_STATUSES)}")

    usage = rec.get("usage")
    if not isinstance(usage, dict):
        errs.append("usage must be an object")
    elif not any(usage.get(k) is not None for k in ("cost_usd", "cli_cost_usd", "qoder_credits", "output_tokens")):
        errs.append("usage must include at least one cost/credit/token metric")

    return errs


def cmd_record(index_path: Path, models_path: Path | None, path: str, allow_unregistered: bool) -> int:
    raw = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    payload = json.loads(raw)
    recs = payload if isinstance(payload, list) else [payload]

    registered = load_registered_models(models_path)
    existing = load_records(index_path)
    seen = {r["run_id"] for r in existing if "run_id" in r}

    to_write = []
    for rec in recs:
        errs = validate_record(rec, registered, allow_unregistered=allow_unregistered)
        rid = rec.get("run_id")
        if rid in seen:
            errs.append(f"duplicate run_id '{rid}' (runs are immutable; increment suffix)")
        if errs:
            print(f"INVALID {rid or '<no-id>'}: " + "; ".join(errs), file=sys.stderr)
            return 1
        seen.add(rid)
        to_write.append(rec)

    index_path.parent.mkdir(parents=True, exist_ok=True)
    with index_path.open("a", encoding="utf-8") as f:
        for rec in to_write:
            f.write(json.dumps(rec, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(f"LOGGED {len(to_write)} run(s) -> {index_path}")
    return 0


def cmd_validate(index_path: Path, models_path: Path | None, allow_unregistered: bool) -> int:
    registered = load_registered_models(models_path)
    recs = load_records(index_path)
    seen: set[str] = set()
    bad = 0
    for idx, rec in enumerate(recs, 1):
        errs = validate_record(rec, registered, allow_unregistered=allow_unregistered)
        rid = rec.get("run_id")
        if rid in seen:
            errs.append(f"duplicate run_id '{rid}'")
        seen.add(rid)
        if errs:
            bad += 1
            print(f"{index_path}:{idx} ({rid}): " + "; ".join(errs), file=sys.stderr)
    if bad:
        return 1
    print(f"OK: {len(recs)} run(s) valid in {index_path}")
    return 0


def cmd_list(index_path: Path, suite: str | None, model: str | None) -> int:
    recs = load_records(index_path)
    print(f"{'RUN_ID':48s} {'MODE':8s} {'MODEL':30s} {'SCORE':7s} {'TIME':7s} STATUS")
    for r in recs:
        if suite and r.get("suite") != suite:
            continue
        m = r.get("model") or {}
        if model and model.lower() not in str(m.get("id", "")).lower():
            continue
        res = r.get("result") or {}
        print(
            f"{r['run_id']:48s} {r['suite_mode']:8s} "
            f"{str(m.get('id')) + ' (' + str(m.get('effort')) + ')':30s} "
            f"{str(res.get('score_passed')) + '/' + str(res.get('score_total')):7s} "
            f"{float(res.get('wall_seconds') or 0):6.1f}s {res.get('status', '')}"
        )
    return 0


def main() -> int:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Portable run registry (runs/index.jsonl)")
    ap.add_argument("--index", default="bench/runs/index.jsonl", help="Path to runs/index.jsonl")
    ap.add_argument("--models", default="bench/models.yml", help="Optional path to models.yml")
    ap.add_argument("--record", help="JSON file (or '-' for stdin) with a run record or list")
    ap.add_argument("--validate", action="store_true", help="Validate all rows in index.jsonl")
    ap.add_argument("--list", action="store_true", help="Print tabular summary of logged runs")
    ap.add_argument("--suite", help="Filter --list by suite")
    ap.add_argument("--model", help="Filter --list by model id substring")
    ap.add_argument("--allow-unregistered", action="store_true", help="Skip models.yml lookup")
    args = ap.parse_args()

    idx = Path(args.index)
    models = Path(args.models) if args.models else None
    if args.record:
        return cmd_record(idx, models, args.record, args.allow_unregistered)
    if args.validate:
        return cmd_validate(idx, models, args.allow_unregistered)
    if args.list:
        return cmd_list(idx, args.suite, args.model)
    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
