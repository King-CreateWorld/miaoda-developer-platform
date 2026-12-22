"""Check the reviewed build and, separately, the original QwenWork 1.1.6 package."""

import argparse
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PREFIX = "miaoda-app-builder/"
DIGEST = "f059a82b2be27561fd9860e2bfddcaf20117ef77d8fc5eefb3166ec920027d91"
ORIGINAL_FILES = {
    "SKILL.md": "c1259a280022b61f257c29548a4e03eb304b3c715d48acdfbd06948c15895f4e",
    "scripts/miaoda_api.py": "7ce4d3db391df8b37da092e1e681590362b76b9a0f5b9d219b888c60fffdc9e6",
    "references/commands.md": "8881cd0e4cecf1da2f495ab40ba475b40880195dda5d0951e51bedf92abe5b66",
    "references/lifecycle.md": "1f558fbd04ab04b6bca9ed62556299080566c028748a1ef08e48a33e58d3d53d",
    "references/troubleshooting.md": "4e065028928536ff2ab58ee07ab5882a979011437e45f2a8341edff826964ec9",
    "references/lgui.md": "aa975929d102fbda1dc7aa8d7ae45e9350e12a47c9918469a0f2bc849c55991f",
    "LICENSE": "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4",
}


FILES = {
    **ORIGINAL_FILES,
    "scripts/miaoda_api.py": "ccd01a13602e994c8c59fefa1a727f686a84303201219e7ff695d550c399c4d7",
    "references/commands.md": "3f21a1cbdb68d93fcbd0800d0094ed322dc3c5892daf859ea86a428714964975",
}


def check_archive(path, expected):
    """Check the ordered file list, CRC and pinned digests for one specific build."""
    with ZipFile(path) as z:
        if z.namelist() != [PREFIX + name for name in expected] or z.testzip():
            raise ValueError("Unexpected ZIP structure or CRC")
        for name, digest in expected.items():
            if sha256(z.read(PREFIX + name)).hexdigest() != digest:
                raise ValueError(f"Unexpected 1.1.6 payload: {name}")


def validate(original):
    """Validate the optional reference package and test a clean, reproducible build."""
    if original:
        if sha256(original.read_bytes()).hexdigest() != DIGEST:
            raise ValueError("Wrong reference ZIP")
        check_archive(original, ORIGINAL_FILES)
    with TemporaryDirectory() as tmp:
        directory = Path(tmp)
        source = directory / ROOT.name
        for name in [*FILES, "build.sh", "scripts/package_plugin.py"]:
            (source / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, source / name, follow_symlinks=False)
        (source / ".env").write_text("excluded fixture\n")
        cmd = ["sh", str(source / "build.sh")]
        subprocess.run(cmd, cwd=directory, check=True, stdout=subprocess.PIPE)
        archive = directory / "miaoda-qwenwork.zip"
        check_archive(archive, FILES)
        first = archive.read_bytes()
        other = directory / "output file.zip"
        subprocess.run(cmd + [other.name], cwd=directory, check=True, stdout=subprocess.PIPE)
        if other.read_bytes() != first:
            raise ValueError("Non-reproducible build")
        if subprocess.run(cmd, cwd=directory, capture_output=True).returncode == 0 or archive.read_bytes() != first:
            raise ValueError("Existing ZIP not protected")
        missing = source / "references/lgui.md"
        missing.unlink()
        rejected = directory / "rejected.zip"
        for case in ("missing", "symlink"):
            if case == "symlink":
                missing.symlink_to(source / ".env")
            result = subprocess.run([sys.executable, str(source / "scripts/package_plugin.py"),
                                     str(rejected)], capture_output=True)
            if result.returncode == 0 or rejected.exists():
                raise ValueError(f"Invalid input accepted: {case}")
        print("PASS: seven pinned files, reproducible ZIP, exclusions, overwrite and input guards")
        print("ZIP SHA-256:", sha256(first).hexdigest())
        if original:
            print("PASS: original ZIP verified separately; reviewed CLI and command guide have separate digests")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, nargs="?")
    validate(parser.parse_args().original)
