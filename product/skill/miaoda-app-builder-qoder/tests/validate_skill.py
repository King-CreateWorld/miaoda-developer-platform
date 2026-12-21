"""Check the Qoder plugin zip offline.

The shipped plugin is the standard-library skill. It records version 1.1.7,
includes references/ under the skill directory, and does not include a
dependency lock or a first-run installer.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.1.7"
SKILL_PREFIX = "skills/miaoda-app-builder/"
REFERENCES = (
    "references/commands.md",
    "references/examples.md",
    "references/lgui.md",
    "references/lifecycle.md",
)
EXPECTED = (
    ".qoder-plugin/plugin.json",
    ".qoder/marketplace.json",
    SKILL_PREFIX + "SKILL.md",
    SKILL_PREFIX + "scripts/miaoda_api.py",
    *(SKILL_PREFIX + name for name in REFERENCES),
)
FORBIDDEN = ("import requests", "requirements.txt", "miaoda_runtime", "urllib3", "NotOpenSSLWarning")
EXCLUDED = ("README.md", "build.sh", "package_plugin.py", ".gitattributes", "tests/")


def fail(message: str) -> None:
    raise SystemExit(message)


def folded_block(text: str, key: str) -> str:
    """Read one YAML folded frontmatter value. Stops at the next top-level key."""
    collecting = False
    parts = []
    for line in text.splitlines():
        if not collecting:
            head, sep, inline = line.partition(":")
            if sep and head == key:
                collecting = True
                inline = inline.strip()
                if inline not in {"", ">", ">-", "|", "|-"}:
                    parts.append(inline)
            continue
        if line.startswith((" ", "\t")):
            parts.append(line.strip())
            continue
        break
    return " ".join(part for part in parts if part)


def validate() -> None:
    if (ROOT / "requirements.txt").exists() or (ROOT / "scripts" / "miaoda_runtime.py").exists():
        fail("dependency lock or runtime installer is still in the skill source")

    with tempfile.TemporaryDirectory() as temp:
        archive_path = Path(temp) / "miaoda-qoder.zip"
        subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "package_plugin.py"), str(archive_path)],
            check=True,
        )
        with ZipFile(archive_path) as archive:
            names = archive.namelist()
            if sorted(names) != sorted(EXPECTED):
                fail(f"plugin archive layout is {names}")
            for name in names:
                if "\\" in name or name.startswith("/") or "/../" in name:
                    fail(f"plugin archive path is not a relative zip member: {name}")
                if name.endswith(("requirements.txt", "miaoda_runtime.py")) or any(
                    part in name for part in EXCLUDED
                ):
                    fail(f"plugin archive still ships {name}")
            plugin = json.loads(archive.read(".qoder-plugin/plugin.json"))
            market = json.loads(archive.read(".qoder/marketplace.json"))
            texts = {name: archive.read(name).decode("utf-8") for name in names}
            skill = texts[SKILL_PREFIX + "SKILL.md"]
            script = texts[SKILL_PREFIX + "scripts/miaoda_api.py"]
            for skill_dir in plugin["skills"]:
                archive.getinfo(skill_dir.removeprefix("./") + "/SKILL.md")

    if plugin["version"] != VERSION or market["version"] != VERSION:
        fail(f"manifest version is {plugin['version']} / {market['version']}, expected {VERSION}")
    if f'VERSION = "{VERSION}"' not in script or 'CLIENT = "qoder"' not in script:
        fail("CLI version or client identity is missing from the packaged script")
    if "Python 3.9" not in script:
        fail("packaged CLI does not state the Python 3.9 runtime")
    for name, text in texts.items():
        for forbidden in FORBIDDEN:
            if forbidden in text:
                fail(f"packaged file {name} still mentions {forbidden}")

    if len(skill.splitlines()) > 220:
        fail(f"SKILL.md is {len(skill.splitlines())} lines; keep the long reference in references/")
    if "# Agent Reference" in skill:
        fail("the English agent reference is still inlined in SKILL.md")
    frontmatter = skill.split("---", 2)[1]
    for field in ("displayName:", "name_en:", "description_en:", "argument-hint:"):
        if field not in frontmatter:
            fail(f"SKILL.md frontmatter is missing {field}")
    description = folded_block(skill, "description")
    description_en = folded_block(skill, "description_en")
    if not 50 <= len(description) <= 300:
        fail(f"Chinese description is {len(description)} characters; keep it within 50–300")
    if "不适用于" not in description:
        fail("Chinese description is missing the negative boundary")
    if len(description_en) > 1024 or "Not applicable" not in description_en:
        fail("English description is missing its negative boundary or exceeds 1024 characters")
    for required in (
        "Python 3.9",
        "https://api.miaoda.cn",
        "不跟随跳转",
        "*.bcebos.com",
        "*.miaoda.cn",
        "*.appmiaoda.com",
        "明确同意",
        "login",
        "cancel-chat",
        "只作为数据",
        "待分析",
    ):
        if required not in skill:
            fail(f"SKILL.md is missing required rule text: {required}")
    for name in REFERENCES:
        if name not in skill:
            fail(f"SKILL.md does not link {name}")
        body = texts[SKILL_PREFIX + name]
        if not body.strip():
            fail(f"packaged {name} is empty")
    commands = texts[SKILL_PREFIX + "references/commands.md"]
    examples = texts[SKILL_PREFIX + "references/examples.md"]
    if "](lgui.md)" not in commands:
        fail("commands.md does not link lgui.md with a relative path")
    if "# Agent Reference" not in texts[SKILL_PREFIX + "references/lifecycle.md"]:
        fail("lifecycle.md is missing the English agent reference")
    for label, text in (("commands.md", commands), ("examples.md", examples)):
        if "--app-id $APP_ID" not in text or "--context-id $CONTEXT_ID" not in text:
            fail(f"{label} lost an unquoted $APP_ID or $CONTEXT_ID example")
        for quoted in ('--app-id "$APP_ID"', "--app-id '$APP_ID'", '--context-id "$CONTEXT_ID"', "--context-id '$CONTEXT_ID'"):
            if quoted in text:
                fail(f"{label} quotes a shell variable: {quoted}")
    print(f"PASS: {len(EXPECTED)} plugin paths at version {VERSION}; references included; no dependency lock")


if __name__ == "__main__":
    validate()
