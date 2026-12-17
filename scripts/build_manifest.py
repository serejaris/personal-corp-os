#!/usr/bin/env python3
"""Build or verify templates/hq.manifest.json from templates/hq/."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE_DIR = ROOT / "templates" / "hq"
MANIFEST_PATH = ROOT / "templates" / "hq.manifest.json"


def build_manifest() -> dict:
    hq_meta = json.loads((TEMPLATE_DIR / "hq.json").read_text(encoding="utf-8"))
    files = []
    for path in sorted(TEMPLATE_DIR.rglob("*"), key=lambda p: p.relative_to(TEMPLATE_DIR).as_posix()):
        if not path.is_file():
            continue
        rel = path.relative_to(TEMPLATE_DIR).as_posix()
        if "__pycache__" in rel or path.name == ".DS_Store":
            continue
        content = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        raw = content.encode("utf-8")
        files.append({
            "path": rel,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "content": content,
        })
    return {
        "schema": 1,
        "template_version": hq_meta.get("template_version", "1.0.0"),
        "source": "templates/hq",
        "files": files,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Build or check templates/hq.manifest.json")
    ap.add_argument("--check", action="store_true", help="Exit 1 if manifest is missing or out of sync")
    args = ap.parse_args()

    rendered = json.dumps(build_manifest(), ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if not MANIFEST_PATH.exists():
            print("ERROR: templates/hq.manifest.json is missing; run python3 scripts/build_manifest.py", file=sys.stderr)
            return 1
        current = MANIFEST_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")
        if current != rendered:
            print("ERROR: templates/hq.manifest.json is out of sync with templates/hq/; run python3 scripts/build_manifest.py", file=sys.stderr)
            return 1
        print(f"OK: {MANIFEST_PATH.relative_to(ROOT)} matches templates/hq/")
        return 0

    with MANIFEST_PATH.open("w", encoding="utf-8", newline="\n") as f:
        f.write(rendered)
    print(f"WROTE {MANIFEST_PATH.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
