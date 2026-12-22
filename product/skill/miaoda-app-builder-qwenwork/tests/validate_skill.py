"""Check the reviewed build and, separately, the original QwenWork 1.1.5 submission."""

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
DIGEST = "9d4b8f4ee0c6cf7e6c772f9b47d9d4a267124e3cff0ebb2213cb7d1a0d69ea12"
ORIGINAL_FILES = {
    "SKILL.md": "1be6df8938fba82781677ac21b668e87f4f3e4971bb695b69527de8c372eab57",
    "requirements.txt": "b55137209d5b227951eb82512222c3c45920ae29f8828ba8cdd942b1a640656a",
    "scripts/miaoda_api.py": "386411f356be83013b53f61a95b33dd122f9056215d7a7446684f15770cb0bee",
    "references/lgui.md": "15f34420639341de5ece77881cb311bde7fdad56995af04342677b5374b16e32",
    "LICENSE": "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4",
}


# Only the CLI differs between the original archive and the public source build.
FILES = {**ORIGINAL_FILES, "scripts/miaoda_api.py": "0babe8404dbfcfa1d997e7582d891da34a68f94e3187ccd219c4c4f53e747359"}


def check_archive(path, expected):
    """Check the ordered file list, CRC and pinned digests for one specific build."""
    with ZipFile(path) as z:
        if z.namelist() != [PREFIX + name for name in expected] or z.testzip():
            raise ValueError("Unexpected ZIP structure or CRC")
        for name, digest in expected.items():
            if sha256(z.read(PREFIX + name)).hexdigest() != digest:
                raise ValueError(f"Unexpected 1.1.5 payload: {name}")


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
        print("PASS: five pinned files, reproducible ZIP, exclusions, overwrite and input guards")
        print("ZIP SHA-256:", sha256(first).hexdigest())
        if original:
            print("PASS: original ZIP verified separately; reviewed CLI has its own pinned digest")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original", type=Path, nargs="?")
    validate(parser.parse_args().original)
