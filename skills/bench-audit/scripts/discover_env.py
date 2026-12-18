#!/usr/bin/env python3
"""Cross-platform discovery of HQ (hq.json), bench folder, model harnesses, and active repos (zero secrets)."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import socket
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


def run_first_line(cmd: list[str], timeout: int = 5, env: dict | None = None) -> str | None:
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            stdin=subprocess.DEVNULL,
            env=env,
            timeout=timeout,
        )
        out = (p.stdout or p.stderr or "").strip()
        return out.splitlines()[0] if out else None
    except Exception:
        return None


def find_hq(start: Path) -> str | None:
    # 1. Walk up parents looking for hq.json marker
    cur = start.resolve()
    for p in (cur, *cur.parents):
        if (p / "hq.json").is_file():
            return str(p)

    # 2. Check optional user pointer ~/.personal-corp/hq.json
    ptr = Path.home() / ".personal-corp" / "hq.json"
    if ptr.is_file():
        try:
            doc = json.loads(ptr.read_text(encoding="utf-8"))
            hp = Path(doc.get("path", "")).expanduser()
            if (hp / "hq.json").is_file() or (hp / "AGENTS.md").is_file():
                return str(hp.resolve())
        except Exception:
            pass

    # 3. Common workspace roots
    home = Path.home()
    roots = [
        cur,
        cur.parent,
        home.joinpath("Documents", "GitHub"),
        home / "GitHub",
        home / "projects",
        home,
    ]
    seen: set[Path] = set()
    for base in roots:
        if not base.is_dir():
            continue
        for sub in ("", "hq", "HQ"):
            cand = (base / sub).resolve() if sub else base.resolve()
            if cand in seen or not cand.is_dir():
                continue
            seen.add(cand)
            if (cand / "hq.json").is_file() or ((cand / "AGENTS.md").is_file() and (cand / "me.md").is_file()):
                return str(cand)
    return None


def find_bench(hq_path: str | None, start: Path) -> str | None:
    candidates: list[Path] = []
    if hq_path:
        hp = Path(hq_path)
        hq_json = hp / "hq.json"
        if hq_json.is_file():
            try:
                rel = json.loads(hq_json.read_text(encoding="utf-8")).get("bench")
                if rel:
                    candidates.append((hp / rel).resolve())
            except Exception:
                pass
        candidates.append(hp / "bench")
        candidates.append(hp.parent / "bench")
        candidates.append(hp.parent / "corp-bench")
    candidates.append(start.resolve() / "bench")
    candidates.append(start.resolve().parent / "bench")

    seen: set[Path] = set()
    for c in candidates:
        if c in seen or not c.is_dir():
            continue
        seen.add(c)
        if (c / "models.yml").is_file() or (c / "runs" / "index.jsonl").is_file() or (c / "AGENTS.md").is_file():
            return str(c)
    return None


def scan_harnesses() -> list[dict]:
    home = Path.home()
    specs = [
        ("claude", [str(home / ".local" / "bin" / "claude"), "claude"], ["--version"]),
        ("codex", [str(home / ".local" / "bin" / "codex"), "codex"], ["--version"]),
        ("agy", [str(home / ".local" / "bin" / "agy"), "agy"], ["--version"]),
        ("qodercli", [str(home / ".local" / "bin" / "qodercli"), "qodercli"], ["--version"]),
        ("opencode", [str(home / ".opencode" / "bin" / "opencode"), str(home / ".local" / "bin" / "opencode"), "opencode"], ["--version"]),
        ("git", ["git"], ["--version"]),
        ("gh", ["gh"], ["--version"]),
    ]
    found = []
    for name, bins, vargs in specs:
        exe = None
        for b in bins:
            if os.sep in b and Path(b).is_file():
                exe = b
                break
            w = shutil.which(b)
            if w:
                exe = w
                break
        if not exe:
            found.append({"harness": name, "evidence": "unavailable", "version": None})
            continue
        ver = run_first_line([exe, *vargs])
        entry: dict = {
            "harness": name,
            "evidence": "observed" if ver else "declared",
            "version": ver,
        }
        if name == "claude":
            entry["profiles"] = sorted(p.name for p in home.glob(".claude*") if p.is_dir())
        elif name == "codex":
            entry["has_config"] = (home / ".codex" / "config.toml").is_file()
        elif name == "qodercli":
            env = dict(os.environ)
            env.pop("QODER_PERSONAL_ACCESS_TOKEN", None)
            try:
                pr = subprocess.run(
                    [exe, "status", "-o", "json"],
                    capture_output=True, text=True, encoding="utf-8", errors="replace",
                    env=env, stdin=subprocess.DEVNULL, timeout=8,
                )
                for ln in reversed((pr.stdout or "").splitlines()):
                    if ln.strip().startswith("{"):
                        d = json.loads(ln.strip())
                        entry["logged_in"] = bool(d.get("logged_in"))
                        break
            except Exception:
                pass
        found.append(entry)
    return found


def scan_t3() -> dict:
    p = Path.home() / ".t3" / "userdata" / "settings.json"
    if not p.is_file():
        return {"present": False, "evidence": "unavailable"}
    try:
        doc = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"present": True, "evidence": "unknown"}
    providers = []
    for k, v in (doc.get("providerInstances") or doc.get("providers") or {}).items():
        if not isinstance(v, dict):
            continue
        providers.append({
            "id": k,
            "enabled": bool(v.get("enabled", True)),
            "label": v.get("label") or v.get("displayName") or k,
        })
    return {"present": True, "evidence": "observed", "providers": providers}


def scan_recent_repos(root: Path, days: int = 7, limit: int = 12) -> list[dict]:
    if not root.is_dir():
        return []
    repos = []
    for child in sorted(root.iterdir()):
        if not child.is_dir() or not (child / ".git").exists():
            continue
        try:
            r = subprocess.run(
                ["git", "-C", str(child), "log", f"--since={days} days ago", "--oneline", "-n", "30"],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
                stdin=subprocess.DEVNULL, timeout=3,
            )
            lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
            if lines:
                repos.append({"repo": child.name, "commits_recent": len(lines), "latest": lines[0][:90]})
        except Exception:
            continue
    repos.sort(key=lambda x: -x["commits_recent"])
    return repos[:limit]


def render_md(data: dict) -> str:
    lines = [
        f"# Карта возможностей для бенчей ({data['scanned_at'][:10]})",
        "",
        f"- Хост: `{data['host']}` ({data['os']})",
        f"- Штаб `hq`: `{data['hq'] or 'не найден (предложить создать приватный hq)'}`",
        f"- Контур `bench`: `{data['bench'] or 'не найден'}`",
        "",
        "## Харнесы и клиенты",
        "",
        "| Инструмент | Статус | Версия | Профили |",
        "|---|---|---|---|",
    ]
    for h in data["harnesses"]:
        extra = ""
        if h.get("profiles"):
            extra = ", ".join(h["profiles"])
        elif "logged_in" in h:
            extra = "logged_in" if h["logged_in"] else "not logged in"
        elif h.get("has_config"):
            extra = "config.toml"
        lines.append(f"| `{h['harness']}` | `{h['evidence']}` | `{h.get('version') or 'n/a'}` | {extra} |")

    if data["t3"].get("providers"):
        lines += ["", "## Провайдеры T3 Code", ""]
        for p in data["t3"]["providers"]:
            lines.append(f"- `{p['id']}` ({p['label']}): {'on' if p['enabled'] else 'off'}")

    if data["recent_repos"]:
        lines += [
            "",
            f"## Активные репозитории (последние {data['days']} дн.)",
            "",
            "| Репо | Коммитов | Последний коммит |",
            "|---|--:|---|",
        ]
        for r in data["recent_repos"]:
            lines.append(f"| `{r['repo']}` | {r['commits_recent']} | `{r['latest']}` |")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Discover HQ, bench, available harnesses, and recent repos")
    ap.add_argument("--cwd", default=".", help="Starting directory to search from")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    ap.add_argument("--days", type=int, default=7, help="Git lookback window in days")
    ap.add_argument("--workspace-root", help="Directory containing git repos")
    ap.add_argument("--save", help="Save markdown snapshot to this path")
    args = ap.parse_args()

    start = Path(args.cwd).resolve()
    hq = find_hq(start)
    bench = find_bench(hq, start)
    root = Path(args.workspace_root).resolve() if args.workspace_root else (
        Path(hq).parent if hq else start
    )
    data = {
        "scanned_at": datetime.now(timezone.utc).isoformat(),
        "host": socket.gethostname(),
        "os": platform.system(),
        "hq": hq,
        "bench": bench,
        "days": args.days,
        "harnesses": scan_harnesses(),
        "t3": scan_t3(),
        "recent_repos": scan_recent_repos(root, days=args.days),
    }
    if args.save:
        out = Path(args.save)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_md(data), encoding="utf-8")
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(render_md(data))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
