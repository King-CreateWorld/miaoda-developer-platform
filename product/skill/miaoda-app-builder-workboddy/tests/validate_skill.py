"""Static validation for the WorkBuddy skill package.

This check is intentionally offline and uses only the Python standard library.
It validates package metadata, documentation links, CLI command coverage, and
constraints that keep the package independent from OpenClaw and requests.
"""

import argparse
import ast
import importlib.util
import json
import re
import sys
from pathlib import Path


EXPECTED_NAME = "miaoda-app-builder"
EXPECTED_CLIENT = "workbuddy"
EXPECTED_PACKAGE_TYPES = {"skill", "connector", "expert"}
EXPECTED_COMMANDS = {
    "login",
    "logout",
    "list-apps",
    "app-detail",
    "chat",
    "generate-app",
    "cancel-chat",
    "trajectory",
    "get-context-id",
    "conversation-history",
    "fetch-trajectory",
    "publish",
    "publish-status",
    "download-source",
    "list-task-files",
    "download-task-file",
}
REQUIRED_FRONTMATTER = {
    "name",
    "display_name",
    "display_name_en",
    "description",
    "description_zh",
    "description_en",
    "version",
    "author",
    "examples_zh",
    "examples_en",
}
REQUIRED_FILES = (
    "SKILL.md",
    "README.md",
    "FAQ.md",
    "_meta.json",
    "scripts/miaoda_api.py",
    "scripts/version.py",
    "references/examples_zh.md",
    "references/examples_en.md",
    "references/icon.svg",
    "references/lifecycle.md",
    "references/contracts.md",
    "references/troubleshooting.md",
    "tests/test_stdlib_http.py",
    "tests/test_delivery_rules.py",
)


def fail(message):
    raise AssertionError(message)


def parse_frontmatter(skill_text):
    if not skill_text.startswith("---\n"):
        fail("SKILL.md must start with YAML frontmatter")
    parts = skill_text.split("\n---\n", 1)
    if len(parts) != 2:
        fail("SKILL.md must contain a closing frontmatter delimiter")
    lines = parts[0].splitlines()[1:]
    keys = set()
    for line in lines:
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_-]*):", line)
        if match:
            keys.add(match.group(1))
    missing = REQUIRED_FRONTMATTER - keys
    if missing:
        fail("SKILL.md missing frontmatter fields: " + ", ".join(sorted(missing)))
    return parts[0], parts[1]


def frontmatter_value(frontmatter, key):
    match = re.search(rf"(?m)^{re.escape(key)}:\s*([^\n]+)", frontmatter)
    if not match:
        fail(f"frontmatter field is missing: {key}")
    return match.group(1).strip().strip('"\'')


def load_cli_module(script_path):
    spec = importlib.util.spec_from_file_location("miaoda_api_validation", script_path)
    if spec is None or spec.loader is None:
        fail("cannot load CLI module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_markdown_links(root, paths):
    link_pattern = re.compile(r"\[[^\]]+\]\(([^)#]+)")
    for path in paths:
        text = path.read_text(encoding="utf-8")
        for target in link_pattern.findall(text):
            if "://" in target or target.startswith("#"):
                continue
            target_path = (path.parent / target).resolve()
            if not target_path.is_file():
                fail(f"broken documentation link in {path.name}: {target}")


def check_cli_commands(skill_text, cli_module):
    parser = cli_module.build_parser()
    actions = getattr(parser, "_subparsers", None)
    if actions is None:
        fail("CLI parser has no subcommands")
    subparser_action = next(
        (
            action
            for action in actions._group_actions
            if isinstance(action, argparse._SubParsersAction)
        ),
        None,
    )
    if subparser_action is None:
        fail("CLI parser subcommands are unavailable")
    actual = set(subparser_action.choices)
    if actual != EXPECTED_COMMANDS:
        fail(
            "CLI command mismatch: expected "
            + repr(sorted(EXPECTED_COMMANDS))
            + ", got "
            + repr(sorted(actual))
        )

    documented = set(
        re.findall(r"(?m)^## (" + "|".join(map(re.escape, EXPECTED_COMMANDS)) + r")$", skill_text)
    )
    if documented != EXPECTED_COMMANDS:
        fail(
            "SKILL.md command sections do not match CLI: "
            + repr(sorted(EXPECTED_COMMANDS - documented))
        )


def validate(root):
    root = root.resolve()
    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            fail(f"required package file is missing: {relative}")

    skill_path = root / "SKILL.md"
    skill_text = skill_path.read_text(encoding="utf-8")
    frontmatter, body = parse_frontmatter(skill_text)
    if frontmatter_value(frontmatter, "name") != EXPECTED_NAME:
        fail("SKILL.md name does not match the WorkBuddy skill identity")
    metadata = json.loads((root / "_meta.json").read_text(encoding="utf-8"))
    version = metadata.get("version")
    if not isinstance(version, str) or not version.strip():
        fail("_meta.json has no version")
    if metadata.get("ownerId") != EXPECTED_NAME:
        fail("_meta.json ownerId does not match the skill identity")
    if metadata.get("slug") != EXPECTED_NAME:
        fail("_meta.json slug does not match the skill identity")
    if frontmatter_value(frontmatter, "version") != version:
        fail("SKILL.md version does not match _meta.json")

    readme_text = (root / "README.md").read_text(encoding="utf-8")
    if not re.search(rf"(?m)^version：{re.escape(version)}$", readme_text):
        fail("README.md version does not match _meta.json")

    script_path = root / "scripts/miaoda_api.py"
    script_text = script_path.read_text(encoding="utf-8")
    ast.parse(script_text, filename=str(script_path))
    if re.search(r"""(?m)^(?:VERSION|CLIENT|TYPE)\s*=\s*['"]""", script_text):
        fail("CLI must read VERSION, CLIENT, and TYPE from scripts/version.py, not define them")
    if "version.py" not in script_text or "PACKAGE_TYPE = _version.TYPE" not in script_text:
        fail("CLI does not load VERSION, CLIENT, and TYPE from scripts/version.py")
    version_module = load_cli_module(root / "scripts/version.py")
    if version_module.VERSION != version:
        fail("scripts/version.py VERSION does not match _meta.json")
    if version_module.CLIENT != EXPECTED_CLIENT:
        fail(f"scripts/version.py CLIENT is not {EXPECTED_CLIENT}")
    if version_module.TYPE not in EXPECTED_PACKAGE_TYPES:
        fail(
            "scripts/version.py TYPE must be one of "
            + ", ".join(sorted(EXPECTED_PACKAGE_TYPES))
        )
    for marker in (
        "# 快速上手",
        "# 能力范围和边界",
        "## 常见需求和推荐流程",
        "# 不可违反的运行规则",
        "# 输出、状态和完成判定摘要",
        "references/lifecycle.md",
        "references/contracts.md",
        "references/troubleshooting.md",
    ):
        if marker not in skill_text:
            fail(f"SKILL.md is missing required entry section or link: {marker}")
    if not body.lstrip().startswith("# 快速上手"):
        fail("SKILL.md runtime guidance must begin immediately after frontmatter")

    reference_names = {
        path.name for path in (root / "references").glob("*.md")
    }
    referenced_names = set(
        re.findall(r"@references/([A-Za-z0-9_.-]+\.md)\b", skill_text)
    )
    missing_references = reference_names - referenced_names
    if missing_references:
        fail(
            "SKILL.md must reference these files with @references/: "
            + ", ".join(sorted(missing_references))
        )
    if re.search(r"\]\(references/[^)]+\.md", skill_text):
        fail("SKILL.md must use @references/ links for reference documents")

    if re.search(r"(?m)^\s*import requests\b", script_text) or "requests." in script_text:
        fail("CLI must not depend on requests")

    package_docs = [
        root / "SKILL.md",
        root / "README.md",
        root / "FAQ.md",
        *(root / "references").glob("*.md"),
    ]
    combined_docs = "\n".join(path.read_text(encoding="utf-8") for path in package_docs)
    for forbidden in ("~/.openclaw", "openclaw:", "import requests", "requests."):
        if forbidden in combined_docs:
            fail(f"forbidden legacy content found in package docs: {forbidden}")
    if "python scripts/miaoda_api.py" in combined_docs:
        fail("documentation contains a CWD-dependent CLI invocation")
    check_markdown_links(root, package_docs)

    # Check navigation structure only; delivery semantics are exercised by the
    # offline regression tests, not inferred from documentation wording.
    contracts_text = (root / "references/contracts.md").read_text(encoding="utf-8")
    contract_headings = set(re.findall(r"(?m)^## .+$", contracts_text))
    for heading in ("## 地址类型和访问权限", "## 网页和 HTML 交付"):
        if heading not in contract_headings:
            fail(f"contracts.md is missing required delivery section: {heading}")

    for path in (root / "SKILL.md", root / "README.md", root / "FAQ.md"):
        if "login --stdin" not in path.read_text(encoding="utf-8"):
            fail(f"{path.name} must document the in-conversation `login --stdin` setup")

    cli_module = load_cli_module(script_path)
    check_cli_commands(skill_text, cli_module)
    print(f"skill validation passed: {root}")


def main():
    parser = argparse.ArgumentParser(description="Validate a WorkBuddy skill package")
    parser.add_argument(
        "--root",
        default=None,
        help="skill root directory, defaulting to the parent of this test file",
    )
    args = parser.parse_args()
    root = Path(args.root) if args.root else Path(__file__).resolve().parents[1]
    try:
        validate(root)
    except (AssertionError, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"skill validation failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
