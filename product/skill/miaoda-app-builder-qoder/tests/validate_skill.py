"""Compare a locally built channel package with the public 1.1.5 release, offline."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
DIGEST = "dfa4f0ce9da6a6d7670d49b98f15886b4ff118931bfb260ced49121515f229fb"

# Only these three reviewed files differ from the pinned public release.
REVIEWED = {
    "skills/miaoda-app-builder/SKILL.md":
        "fa0adf13519d06875358b4d266a1a3969edb1a2b96be501e17c8cca70529f5f4",
    "skills/miaoda-app-builder/scripts/miaoda_api.py":
        "0c6b58645de7e1e7f0818b0b2c91620fbf4aa2849bafe30fd9d81c2da980cf14",
    "skills/miaoda-app-builder/scripts/miaoda_runtime.py":
        "13d3e7e92259abbefb01dd6a2543c6564a640e5895ae922fa1ca5b205a2e761c",
}


def validate(original):
    """Verify all paths and contents against the market release plus the review fixes."""
    if hashlib.sha256(original.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Not the verified Qoder 1.1.5 market ZIP")
    with tempfile.TemporaryDirectory() as temp:
        result = Path(temp) / "built.zip"
        subprocess.run([sys.executable, str(ROOT / "scripts/package_plugin.py"), str(result)], check=True)
        with ZipFile(original) as ref, ZipFile(result) as built:
            if sorted(ref.namelist()) != sorted(built.namelist()):
                raise ValueError("Archive layout differs from Qoder 1.1.5")
            for name in ref.namelist():
                expected = REVIEWED.get(name) or hashlib.sha256(ref.read(name)).hexdigest()
                if hashlib.sha256(built.read(name)).hexdigest() != expected:
                    raise ValueError(f"File differs: {name}")
            manifest = json.loads(built.read(".qoder-plugin/plugin.json"))
            for skill in manifest["skills"]:
                built.getinfo(skill.removeprefix("./") + "/SKILL.md")
            print("PASS: 6 official paths; 3 unchanged files, 3 pinned review fixes; manifest resolves")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path)
    validate(parser.parse_args().original)
