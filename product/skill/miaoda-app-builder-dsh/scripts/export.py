"""Export the installable DSH repository from the developer platform."""

import argparse
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT.parent / "miaoda-app-builder-workbuddy"
PLATFORM = ROOT.parents[2]


def contents():
    files = {}
    for name in (
        "package.json", "index.js", "cordis.patch.yml", "locale/en.json",
        "locale/zh.json", "scripts/version.py", "SKILL.md", "README.md", "README.zh-CN.md",
    ):
        files[name] = (ROOT / name).read_bytes()
    files["LICENSE"] = (PLATFORM / "LICENSE").read_bytes()
    files["icon.svg"] = (PLATFORM / "product/connector/miaoda-connector-workbuddy/icon.svg").read_bytes()
    files["scripts/miaoda_api.py"] = (SHARED / "scripts/miaoda_api.py").read_bytes()

    # Only the authentication section is channel-specific.
    contracts = (SHARED / "references/contracts.md").read_text(encoding="utf-8")
    before, auth = contracts.split("## 认证和退出码\n")
    _, after = auth.split("## stdout 和 stderr\n")
    files["references/contracts.md"] = (
        before + "## 认证和退出码\n\n"
        "在本机终端用 `login` 隐藏输入密钥，用 `logout` 清除本地凭据。"
        "助手不得在会话中索取或通过参数传递密钥。"
        "认证、参数、HTTP 或业务错误返回非零退出码。\n\n"
        "## stdout 和 stderr\n" + after
    ).encode()
    lifecycle = (SHARED / "references/lifecycle.md").read_text(encoding="utf-8")
    files["references/lifecycle.md"] = lifecycle.replace(" 和 `FAQ.md`", "").encode()
    metadata = {"ownerId": "miaoda-app-builder", "slug": "miaoda-app-builder",
                "version": json.loads(files["package.json"])["version"]}
    files["_meta.json"] = (json.dumps(metadata, indent=2) + "\n").encode()
    return files


def export(target, *, check=False, sync=False):
    if target.is_symlink():
        raise ValueError("refusing symlink target")
    files = contents()
    if sync:
        if not (target / ".git").exists():
            raise ValueError("--sync requires the dedicated Miaoda repository checkout")
        def git(*args):
            return subprocess.check_output(["git", "-C", str(target), *args], text=True).strip()
        origin = git("remote", "get-url", "origin").lower().removesuffix(".git")
        repo = "seiriosplus/miaoda_for_deepseek_harness"
        if origin not in {"https://github.com/" + repo, "git@github.com:" + repo, "ssh://git@github.com/" + repo}:
            raise ValueError("unexpected mirror origin")
        if git("status", "--porcelain", "--", *files):
            raise ValueError("uncommitted changes in managed mirror files")
    elif not check:
        target.mkdir(parents=True, exist_ok=False)
    changed = []
    for name, data in files.items():
        file = target / name
        if file.is_symlink() or file.parent.is_symlink():
            raise ValueError(f"refusing symlink: {file}")
        if not file.exists() or file.read_bytes() != data:
            changed.append(name)
    if check and changed:
        raise ValueError("out of sync: " + ", ".join(changed))
    for name in changed:
        file = target / name
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(files[name])
    return changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare managed files without writing")
    mode.add_argument("--sync", action="store_true", help="update managed files in a mirror checkout")
    args = parser.parse_args()
    try:
        changed = export(args.target, check=args.check, sync=args.sync)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")
    print("\n".join(changed) or "DSH mirror is up to date.")
