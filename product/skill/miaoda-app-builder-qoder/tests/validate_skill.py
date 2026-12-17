"""Check the Qoder plugin zip offline.

The shipped plugin is the standard-library skill. It records version 1.1.6 and
does not include a dependency lock or a first-run installer.
"""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.1.6"
EXPECTED = (
    ".qoder-plugin/plugin.json",
    ".qoder/marketplace.json",
    "skills/miaoda-app-builder/SKILL.md",
    "skills/miaoda-app-builder/scripts/miaoda_api.py",
)


def fail(message: str) -> None:
    raise SystemExit(message)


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
                if name.endswith(("requirements.txt", "miaoda_runtime.py")):
                    fail(f"plugin archive still ships {name}")
            plugin = json.loads(archive.read(".qoder-plugin/plugin.json"))
            market = json.loads(archive.read(".qoder/marketplace.json"))
            script = archive.read("skills/miaoda-app-builder/scripts/miaoda_api.py").decode("utf-8")
            skill = archive.read("skills/miaoda-app-builder/SKILL.md").decode("utf-8")
            for skill_dir in plugin["skills"]:
                archive.getinfo(skill_dir.removeprefix("./") + "/SKILL.md")

    if plugin["version"] != VERSION or market["version"] != VERSION:
        fail(f"manifest version is {plugin['version']} / {market['version']}, expected {VERSION}")
    if f'VERSION = "{VERSION}"' not in script or 'CLIENT = "qoder"' not in script:
        fail("CLI version or client identity is missing from the packaged script")
    for forbidden in ("import requests", "requirements.txt", "miaoda_runtime", "urllib3", "NotOpenSSLWarning"):
        if forbidden in script or forbidden in skill:
            fail(f"packaged skill still mentions {forbidden}")
    print(f"PASS: {len(EXPECTED)} plugin paths at version {VERSION}; no dependency lock")


if __name__ == "__main__":
    validate()
