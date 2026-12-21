"""Offline round-trip tests. Run with python3 tests/test_bundle.py."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "scripts/export.py"


class BundleTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.bundle = self.home / "plugin with spaces"
        self.run_command(sys.executable, EXPORT, self.bundle)
        self.script = self.bundle / "scripts/miaoda_api.py"

    def run_command(self, *args, stdin="", ok=True):
        env = {"PATH": os.environ["PATH"], "HOME": str(self.home),
               "USERPROFILE": str(self.home), "PYTHONDONTWRITEBYTECODE": "1"}
        result = subprocess.run(args, cwd=self.home, env=env, input=stdin,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode == 0, ok, result.stderr)
        return result

    def test_registration(self):
        self.run_command("node", ROOT / "tests/register.mjs", self.bundle)

    def test_shared_client_and_isolation(self):
        self.assertEqual(self.script.read_bytes(),
                         (ROOT.parent / "miaoda-app-builder-workbuddy/scripts/miaoda_api.py").read_bytes())
        self.assertIn("DeepSeek Harness", self.run_command(sys.executable, self.script, "--help").stdout)
        result = self.run_command(sys.executable, self.script, "list-apps", ok=False)
        self.assertIn("API key required", result.stderr)
        self.assertNotIn("WorkBuddy", result.stderr)
        key = "offline-test-value"
        result = self.run_command(sys.executable, self.script, "login", "--stdin", stdin=key+"\n")
        self.assertNotIn(key, result.stdout+result.stderr)
        cred = self.home / ".miaoda/deepseek-harness/credentials.json"
        self.assertEqual(json.loads(cred.read_bytes())["apiKey"], key)
        if os.name != "nt":
            self.assertEqual(cred.stat().st_mode & 0o777, 0o600)
        self.assertFalse((self.home / ".workbuddy").exists())
        spec = importlib.util.spec_from_file_location("miaoda_dsh", self.script)
        cli = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cli)
        version = json.loads((self.bundle / "package.json").read_bytes())["version"]
        with patch.object(cli, "_post") as request, patch.object(
            cli, "raise_for_api_error", return_value={"data": {"items": []}}
        ):
            self.assertEqual(cli.list_apps(cli.DEFAULT_BASE_URL, key, brief=True)["data"]["items"], [])
            headers = request.call_args.kwargs["headers"]
            self.assertEqual(headers["User-Agent"], f"miaoda-app-builder/deepseek-harness-skill-{version}")
        self.run_command(sys.executable, self.script, "logout")
        self.assertFalse(cred.exists())

    def test_reject_endpoint_override(self):
        result = self.run_command(sys.executable, self.script, "--base-url",
                                  "https://example.invalid", "list-apps", ok=False)
        self.assertIn("only supports https://api.miaoda.cn", result.stderr)

    def test_mirror_updates_are_scoped(self):
        self.run_command(sys.executable, EXPORT, self.bundle, ok=False)
        self.run_command(sys.executable, EXPORT, "--sync", self.bundle, ok=False)
        self.run_command("git", "init", "-q", self.bundle)
        self.run_command("git", "-C", self.bundle, "remote", "add", "origin",
                         "https://github.com/seiriosPlus/miaoda_for_deepseek_harness.git")
        other = self.bundle / "keep.txt"
        other.write_text("untouched")
        self.script.write_text("outdated")
        self.run_command(sys.executable, EXPORT, "--check", self.bundle, ok=False)
        self.run_command(sys.executable, EXPORT, "--sync", self.bundle, ok=False)
        self.run_command("git", "-C", self.bundle, "add", ".")
        self.run_command("git", "-C", self.bundle, "-c", "user.name=fixture", "-c",
                         "user.email=test@example.org", "commit", "-qm", "fixture")
        self.run_command(sys.executable, EXPORT, "--sync", self.bundle)
        self.run_command(sys.executable, EXPORT, "--check", self.bundle)
        self.assertEqual(other.read_text(), "untouched")

    def test_archive_matches_distribution(self):
        output = self.home / "bundle.tgz"
        self.run_command("sh", ROOT / "build.sh", output)
        self.run_command("sh", ROOT / "build.sh", output, ok=False)
        expected = {"package/" + p.relative_to(self.bundle).as_posix(): p.read_bytes()
                    for p in self.bundle.rglob("*") if p.is_file()}
        with tarfile.open(output) as tar:
            self.assertEqual({m.name: tar.extractfile(m).read() for m in tar if m.isfile()}, expected)


if __name__ == "__main__":
    unittest.main()
