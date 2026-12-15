"""Build the Qoder market layout from the flat channel source directory."""
import argparse
import os
from tempfile import NamedTemporaryFile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
META = (".qoder-plugin/plugin.json", ".qoder/marketplace.json")
SKILL = ("SKILL.md", "requirements.txt", "scripts/miaoda_api.py", "scripts/miaoda_runtime.py")


def build(output):
    output = Path(output)
    # Build beside the destination so the final name never points to a partial ZIP.
    with NamedTemporaryFile(dir=output.parent, prefix=".qoder-", suffix=".tmp",
                            delete=False) as tmp:
        staging = Path(tmp.name)
    try:
        with ZipFile(staging, "w", compression=ZIP_DEFLATED) as archive:
            for name in META:
                archive.write(ROOT / name, name)
            for name in SKILL:
                archive.write(ROOT / name, "skills/miaoda-app-builder/" + name)
        # Atomic, no-clobber publication (unlike replace); supported on NTFS.
        os.link(staging, output)
    finally:
        staging.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new ZIP path; never overwrite an existing file")
    build(parser.parse_args().output)
