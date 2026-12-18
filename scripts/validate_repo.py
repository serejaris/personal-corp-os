#!/usr/bin/env python3

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPO_SLUG = "serejaris/personal-corp-os"
REPO_URL = f"https://github.com/{REPO_SLUG}"

CORE_FILES = (
    "LICENSE",
    "SECURITY.md",
    "CODE_OF_CONDUCT.md",
    "AGENTS.md",
    "CONTRIBUTING.md",
)

MANAGER_ALLOWED_FILES = {
    "SKILL.md",
    "agents/openai.yaml",
    "assets/illustration.png",
    "references/crm.md",
    "references/mistakes.md",
    "references/modes.md",
    "references/output.md",
    "references/parent-epic.md",
    "references/read-mode.md",
    "references/search.md",
    "references/templates.md",
    "references/titles.md",
    "references/w-labels.md",
    "references/write-mode.md",
    "scripts/manager_fast.py",
}

CORE_PRIVACY_SKILLS = ("daily", "retro", "weekly-retro", "weekly-planning", "manager")

COMMON_PRIVACY_PATTERNS = (
    r"/Users/[^/\s|`'\"\\)]+",
    r"(?i)~/Documents/",
    r"PVT(?:I|SSF)?_",
    r"process-logs/",
    r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-(?:ant|proj|live|test)-[A-Za-z0-9_-]{16,})\b",
    r"\d{7,12}:[A-Za-z0-9_-]{25,}",
    r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
)

STRICT_ONLY_PATTERNS = (
    r"github\.com/(?!your-github-handle(?:/|$))[^/\s]+/",
    r"(?i)\bsereja" + r"ris\b",
)

ACTIVE_ONLY_PATTERNS = (
    r"(?i)\bsereja" + r"ris/(?!(?:personal-corp-os(?:\.git)?|agent-starter(?:\.git)?|visual-grammar(?:\.git)?)(?=[/\s)`'\"#]|$))",
)


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def validate_json(path: Path) -> dict:
    try:
        return json.loads(read(path))
    except json.JSONDecodeError as exc:
        fail(f"{path.relative_to(ROOT)} is invalid JSON: {exc}")


def frontmatter(text: str, path: Path) -> tuple[str, str]:
    if not text.startswith("---\n"):
        fail(f"{path.relative_to(ROOT)} must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        fail(f"{path.relative_to(ROOT)} must close YAML frontmatter")
    return text[4:end], text[end + 5 :]


def validate_simple_frontmatter(block: str, path: Path) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in block.splitlines():
        if not line or line.startswith(" ") or line.startswith("\t"):
            continue
        if ":" not in line:
            fail(f"{path.relative_to(ROOT)} frontmatter line is not a key/value pair: {line}")
        key, value = line.split(":", 1)
        fields[key] = value.strip()

    for key in ("name", "description"):
        if not fields.get(key):
            fail(f"{path.relative_to(ROOT)} is missing {key}")

    description = fields["description"]
    is_quoted = len(description) >= 2 and (
        (description.startswith('"') and description.endswith('"'))
        or (description.startswith("'") and description.endswith("'"))
    )
    if description not in {">", ">-", "|", "|-"} and not is_quoted and ": " in description:
        fail(
            f"{path.relative_to(ROOT)} description must be quoted or use a block scalar "
            "when it contains ': '"
        )
    return fields


def find_broken_skill_links(body: str, skill_dir: Path) -> list[str]:
    stripped = re.sub(r"```.*?```", "", body, flags=re.DOTALL)
    stripped = re.sub(r"~~~.*?~~~", "", stripped, flags=re.DOTALL)
    stripped = re.sub(r"`[^`\n]+`", "", stripped)
    targets: list[str] = []
    for m in re.finditer(r"\[[^\]]*\]\(([^)#\s]+)(?:#[^)\s]+)?(?:\s+[^)]*)?\)", stripped):
        targets.append(m.group(1))
    for m in re.finditer(r"^\s*\[[^\]]+\]:\s*<?([^>#\s]+)>?", stripped, flags=re.MULTILINE):
        targets.append(m.group(1))
    broken: list[str] = []
    for target in targets:
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        if not (skill_dir / target).exists() and target not in broken:
            broken.append(target)
    return broken


def find_nested_skill_files(skill_dir: Path) -> list[Path]:
    root_skill = skill_dir / "SKILL.md"
    return sorted(p for p in skill_dir.rglob("SKILL.md") if p != root_skill)


def validate_skills() -> list[str]:
    skills_dir = ROOT / "skills"
    skill_names = sorted(path.name for path in skills_dir.iterdir() if path.is_dir())
    if not skill_names:
        fail("skills/ must contain at least one skill")

    for name in skill_names:
        skill_dir = skills_dir / name
        skill_path = skill_dir / "SKILL.md"
        if not skill_path.exists():
            fail(f"skills/{name} is missing SKILL.md")
        fm_block, body = frontmatter(read(skill_path), skill_path)
        fields = validate_simple_frontmatter(fm_block, skill_path)
        if fields["name"] != name:
            fail(f"{skill_path.relative_to(ROOT)} name must match its folder name")
        broken = find_broken_skill_links(body, skill_dir)
        if broken:
            fail(f"{skill_path.relative_to(ROOT)} has broken relative links: {', '.join(broken)}")
        for nested in find_nested_skill_files(skill_dir):
            fail(
                f"{nested.relative_to(ROOT)} must be named SKILL.md.tmpl inside nested directories "
                "so plugin installers do not index template skills"
            )

    return skill_names


def find_dead_readme_skill_links(text: str, skill_names: list[str]) -> list[str]:
    active = set(skill_names)
    dead: list[str] = []
    patterns = (
        r"(?<!experimental/)(?:\./|tree/main/)skills/([A-Za-z0-9._-]+)",
        r"\[[^\]]*\]\((?:\./)?skills/([A-Za-z0-9._-]+)(?:[/#?][^)]*|\s+[^)]*)?\)",
    )
    for pat in patterns:
        for m in re.finditer(pat, text):
            ref = m.group(1)
            if ref not in active and ref not in dead:
                dead.append(ref)
    return dead


def find_dead_experimental_links(text: str, exp_names: list[str]) -> list[str]:
    active = set(exp_names)
    dead: list[str] = []
    for m in re.finditer(r"\[[^\]]*\]\((?:\./)?skills/([A-Za-z0-9._-]+)(?:[/#?][^)]*|\s+[^)]*)?\)", text):
        ref = m.group(1)
        if ref not in active and ref not in dead:
            dead.append(ref)
    return dead


def validate_readme_skill_links(skill_names: list[str]) -> None:
    for filename in ("README.md", "README.ru.md"):
        text = read(ROOT / filename)
        if "```bash\n/plugin " in text:
            fail(f"{filename} must not present interactive /plugin commands as shell commands")
        for name in skill_names:
            if f"./skills/{name}/" not in text:
                fail(f"{filename} does not link to skills/{name}/")
        dead = find_dead_readme_skill_links(text, skill_names)
        if dead:
            fail(f"{filename} links to non-existent active skills: {', '.join(dead)}")

    exp_dir = ROOT / "experimental" / "skills"
    exp_readme = ROOT / "experimental" / "README.md"
    if exp_dir.is_dir():
        exp_names = sorted(p.name for p in exp_dir.iterdir() if p.is_dir())
        if exp_names and not exp_readme.exists():
            fail("experimental/README.md is required when experimental/skills/ is non-empty")
        if exp_readme.exists():
            exp_text = read(exp_readme)
            for name in exp_names:
                if not (exp_dir / name / "SKILL.md").exists():
                    fail(f"experimental/skills/{name} is missing SKILL.md")
                if f"skills/{name}/" not in exp_text:
                    fail(f"experimental/README.md does not link to skills/{name}/")
            dead_exp = find_dead_experimental_links(exp_text, exp_names)
            if dead_exp:
                fail(f"experimental/README.md links to missing experimental skills: {', '.join(dead_exp)}")


def validate_plugin_metadata() -> None:
    for rel in CORE_FILES:
        if not (ROOT / rel).exists():
            fail(f"missing required root file: {rel}")

    plugin = validate_json(ROOT / ".codex-plugin" / "plugin.json")
    codex_marketplace = validate_json(ROOT / ".agents" / "plugins" / "marketplace.json")
    claude_plugin = validate_json(ROOT / ".claude-plugin" / "plugin.json")
    claude_marketplace = validate_json(ROOT / ".claude-plugin" / "marketplace.json")

    if plugin.get("name") != "personal-corp-os":
        fail(".codex-plugin/plugin.json name must be personal-corp-os")
    version = plugin.get("version")
    if not isinstance(version, str) or not version.strip():
        fail(".codex-plugin/plugin.json version must be a non-empty string")
    if plugin.get("homepage") != REPO_URL or plugin.get("repository") != REPO_URL:
        fail(".codex-plugin/plugin.json homepage and repository must use the canonical repo URL")
    if plugin.get("license") != "MIT":
        fail(".codex-plugin/plugin.json license must be MIT")
    if plugin.get("skills") != "./skills/":
        fail(".codex-plugin/plugin.json skills must point to ./skills/")

    interface = plugin.get("interface")
    if not isinstance(interface, dict):
        fail(".codex-plugin/plugin.json must include interface metadata")
    for key in ("displayName", "shortDescription", "longDescription", "developerName", "category"):
        if not isinstance(interface.get(key), str) or not interface[key].strip():
            fail(f".codex-plugin/plugin.json interface.{key} is required")

    if codex_marketplace.get("name") != plugin["name"]:
        fail(".agents/plugins/marketplace.json name must match plugin name")
    codex_plugins = codex_marketplace.get("plugins")
    if not isinstance(codex_plugins, list) or not codex_plugins or not isinstance(codex_plugins[0], dict):
        fail(".agents/plugins/marketplace.json must list at least one plugin object")
    codex_entry = codex_plugins[0]
    if codex_entry.get("name") != plugin["name"]:
        fail(".agents/plugins/marketplace.json plugin name must match plugin name")
    source = codex_entry.get("source")
    if not isinstance(source, dict) or source.get("source") != "local" or source.get("path") != "./plugins/personal-corp-os":
        fail(".agents/plugins/marketplace.json plugin source must point to ./plugins/personal-corp-os")
    policy = codex_entry.get("policy")
    if not isinstance(policy, dict) or policy.get("installation") != "AVAILABLE" or policy.get("authentication") != "ON_INSTALL":
        fail(".agents/plugins/marketplace.json plugin policy must be AVAILABLE/ON_INSTALL")

    plugin_link = ROOT / "plugins" / "personal-corp-os"
    if not plugin_link.is_symlink() or plugin_link.resolve() != ROOT:
        fail("plugins/personal-corp-os must be a symlink to the repo root for Codex marketplace discovery")

    for key in ("name", "version", "homepage", "repository", "license"):
        if claude_plugin.get(key) != plugin.get(key):
            fail(f".claude-plugin/plugin.json {key} must match .codex-plugin/plugin.json")
    if "category" in claude_plugin:
        fail(".claude-plugin/plugin.json category is ignored by Claude Code; put it in marketplace.json")
    if claude_marketplace.get("name") != plugin["name"]:
        fail(".claude-plugin/marketplace.json name must match plugin name")
    claude_plugins = claude_marketplace.get("plugins")
    if not isinstance(claude_plugins, list) or not claude_plugins or not isinstance(claude_plugins[0], dict):
        fail(".claude-plugin/marketplace.json must list at least one plugin object")
    claude_entry = claude_plugins[0]
    if claude_entry.get("name") != plugin["name"] or claude_entry.get("category") != "productivity":
        fail(".claude-plugin/marketplace.json plugin entry is invalid")
    if claude_entry.get("version") != version:
        fail(".claude-plugin/marketplace.json plugin version must match .codex-plugin/plugin.json")


def check_skill_text_privacy(text: str, strict: bool = False) -> list[str]:
    extra = STRICT_ONLY_PATTERNS if strict else ACTIVE_ONLY_PATTERNS
    patterns = COMMON_PRIVACY_PATTERNS + extra
    return [pattern for pattern in patterns if re.search(pattern, text)]


def validate_all_skills_privacy(skill_names: list[str]) -> None:
    strict_set = set(CORE_PRIVACY_SKILLS)
    for skill_name in skill_names:
        skill_dir = ROOT / "skills" / skill_name
        if not skill_dir.is_dir():
            continue
        is_strict = skill_name in strict_set
        for path in skill_dir.rglob("*"):
            if not path.is_file():
                continue
            rel = path.relative_to(skill_dir).as_posix()
            if "__pycache__" in rel or path.suffix == ".pyc":
                continue
            if skill_name == "manager" and rel not in MANAGER_ALLOWED_FILES:
                fail(f"skills/manager contains an unreviewed distribution file: {rel}")
            if path.suffix == ".png":
                continue
            try:
                text = read(path)
            except UnicodeDecodeError:
                fail(f"skills/{skill_name}/{rel} is not valid UTF-8 text")
            if check_skill_text_privacy(text, strict=is_strict):
                fail(f"{path.relative_to(ROOT)} contains workspace-specific distribution data")


def validate_templates() -> None:
    hq_dir = ROOT / "templates" / "hq"
    if not hq_dir.is_dir():
        fail("templates/hq directory is missing")
    for required in ("hq.json", ".gitignore", "AGENTS.md", "CLAUDE.md", "README.md", "me.md", "tasks.md", "bench/README.md", "bench/models.yml", "bench/runs/index.jsonl"):
        if not (hq_dir / required).is_file():
            fail(f"templates/hq/{required} is missing")

    hq_meta = validate_json(hq_dir / "hq.json")
    if hq_meta.get("schema") != 1 or hq_meta.get("tasks") not in {"L0", "L1", "L2"}:
        fail("templates/hq/hq.json must declare schema=1 and tasks in L0|L1|L2")

    for path in hq_dir.rglob("*"):
        if path.is_symlink():
            fail(f"{path.relative_to(ROOT)} must not be a symlink (breaks Windows without Developer Mode)")
        if path.is_file():
            text = read(path)
            if check_skill_text_privacy(text, strict=False):
                fail(f"{path.relative_to(ROOT)} contains workspace-specific distribution data")

    manifest_path = ROOT / "templates" / "hq.manifest.json"
    if not manifest_path.is_file():
        fail("templates/hq.manifest.json is missing; run python3 scripts/build_manifest.py")
    import importlib.util
    spec = importlib.util.spec_from_file_location("build_manifest", ROOT / "scripts" / "build_manifest.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    expected = json.dumps(mod.build_manifest(), ensure_ascii=False, indent=2) + "\n"
    if read(manifest_path).replace("\r\n", "\n") != expected:
        fail("templates/hq.manifest.json is out of sync with templates/hq/; run python3 scripts/build_manifest.py")


def main() -> None:
    skill_names = validate_skills()
    validate_readme_skill_links(skill_names)
    validate_plugin_metadata()
    validate_all_skills_privacy(skill_names)
    validate_templates()
    print(f"OK: validated {len(skill_names)} skills, templates, and plugin metadata")


if __name__ == "__main__":
    main()
