"""Offline checks for the WorkBuddy skill's standard-library HTTP layer."""

import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from email.message import Message
from pathlib import Path
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "miaoda_api.py"
spec = importlib.util.spec_from_file_location("miaoda_api_workboddy", SCRIPT)
miaoda = importlib.util.module_from_spec(spec)
spec.loader.exec_module(miaoda)


def isolated_environment(directory):
    """Return an environment whose home directory is isolated from the real user."""
    return {"HOME": directory, "USERPROFILE": directory}


def run_cli(directory, arguments, stdin=None):
    """Run the real CLI with an isolated home and no inherited credentials."""
    kwargs = {}
    if stdin is None:
        kwargs["stdin"] = subprocess.DEVNULL
    else:
        kwargs["input"] = stdin
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *arguments],
        env=isolated_environment(directory),
        capture_output=True,
        text=True,
        timeout=10,
        **kwargs,
    )


class RawResponse:
    def __init__(self, body=b"", status=200, headers=None):
        self.body = io.BytesIO(body)
        self.status = status
        self.headers = headers or Message()

    def getcode(self):
        return self.status

    def read(self, size=-1):
        return self.body.read(size)

    def close(self):
        pass


def test_json_request_and_query_encoding():
    calls = []

    def urlopen(request, timeout=None):
        calls.append((request, timeout))
        headers = Message()
        headers["Content-Type"] = "application/json; charset=utf-8"
        return RawResponse(b'{"status": 0}', headers=headers)

    miaoda.urlopen = urlopen
    response = miaoda._post(
        "https://example.test/api?existing=1",
        json_body={"name": "秒哒"},
        headers={"X-Test": "yes"},
        timeout=7,
    )
    assert response.json() == {"status": 0}
    request, request_timeout = calls[0]
    assert request_timeout == 7
    assert request.full_url == "https://example.test/api?existing=1"
    assert json.loads(request.data.decode("utf-8")) == {"name": "秒哒"}

    calls.clear()
    miaoda._get(
        "https://example.test/trajectory?existing=1",
        params={"appId": "app 1", "event": ["1", "2"]},
    )
    assert calls[0][0].full_url == (
        "https://example.test/trajectory?existing=1&appId=app+1&event=1&event=2"
    )


def test_sse_lines_and_http_errors():
    headers = Message()
    headers["Content-Type"] = "text/event-stream; charset=utf-8"
    response = miaoda.HttpResponse(
        RawResponse(b'data: {"event": 1}\r\n\r\ndata: [DONE]\n', headers=headers)
    )
    assert list(response.iter_lines(decode_unicode=True)) == [
        'data: {"event": 1}',
        "",
        "data: [DONE]",
    ]

    response = miaoda.HttpResponse(RawResponse(b"error", status=503))
    try:
        response.raise_for_status()
    except miaoda.HTTPError as exc:
        assert exc.response.status_code == 503
    else:
        raise AssertionError("HTTPError was not raised")


def test_stream_download_is_atomic():
    headers = Message()
    headers["Content-Disposition"] = "attachment; filename*=UTF-8''demo.zip"
    miaoda.urlopen = lambda request, timeout=None: RawResponse(b"zip-content", headers=headers)

    with tempfile.TemporaryDirectory() as directory:
        target = Path(directory) / "source.zip"
        result = miaoda._download_url_to_file(
            "https://example.test/download", output=str(target)
        )
        assert Path(result).read_bytes() == b"zip-content"
        assert not Path(str(target) + ".tmp").exists()


def test_direct_request_preserves_url_and_headers():
    calls = []

    def urlopen(request, timeout=None):
        calls.append(request)
        return RawResponse(b'{}')

    url = "https://example.test/api/v1/app/list"
    headers = miaoda.auth_headers("test-api-key")
    with patch.object(miaoda, "urlopen", urlopen):
        response = miaoda._get(url, headers=headers)
        assert response.json() == {}

    request = calls[0]
    assert request.full_url == url
    assert dict(request.header_items()) == {
        name.capitalize(): value for name, value in headers.items()
    }
    assert request.get_header("Authorization") == "Bearer test-api-key"


def test_api_key_and_base_url_configuration():
    with patch.dict(os.environ, {}, clear=True):
        args = miaoda.build_parser().parse_args(["list-apps"])
        assert args.api_key is None
        assert args.base_url == miaoda.DEFAULT_BASE_URL

    with patch.dict(os.environ, {
        "MIAODA_API_KEY": "test-env-key",
        "MIAODA_BASE_URL": "https://env.example.test",
    }, clear=True):
        parser = miaoda.build_parser()
        args = parser.parse_args(["list-apps"])
        assert args.api_key == "test-env-key"
        assert args.base_url == "https://env.example.test"

        args = parser.parse_args([
            "--api-key", "test-cli-key",
            "--base-url", "https://cli.example.test",
            "list-apps",
        ])
        assert args.api_key == "test-cli-key"
        assert args.base_url == "https://cli.example.test"


def test_import_does_not_modify_environment():
    with patch.dict(os.environ, {}, clear=True):
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        assert dict(os.environ) == {}


def test_cli_requires_api_key():
    with tempfile.TemporaryDirectory() as home:
        result = run_cli(home, ["list-apps"])
    assert result.returncode == 1
    assert "API key required" in result.stderr
    assert "login --stdin" in result.stderr
    assert result.stdout == ""


def test_login_persists_key_for_later_runs():
    with tempfile.TemporaryDirectory() as home:
        result = run_cli(home, ["login", "--stdin"], stdin="stored-test-key\n")
        assert result.returncode == 0, result.stderr
        assert "stored-test-key" not in result.stdout + result.stderr
        credentials = Path(home) / ".workbuddy" / "miaoda-app-builder" / "credentials.json"
        assert json.loads(credentials.read_text(encoding="utf-8")) == {
            "apiKey": "stored-test-key"
        }
        if os.name != "nt":
            assert credentials.stat().st_mode & 0o777 == 0o600
            assert credentials.parent.stat().st_mode & 0o777 == 0o700
        with patch.dict(os.environ, isolated_environment(home), clear=True):
            assert miaoda.load_stored_api_key() == "stored-test-key"


def test_stored_key_is_used_with_existing_precedence():
    calls = []

    def fake_list_apps(base_url, api_key, name, page, size, brief=False):
        calls.append(api_key)
        return {"status": 0}

    with tempfile.TemporaryDirectory() as home:
        with patch.dict(os.environ, isolated_environment(home), clear=True):
            miaoda.store_api_key("stored-test-key")
            with patch.object(miaoda, "list_apps", fake_list_apps), patch.object(
                sys, "argv", [str(SCRIPT), "list-apps"]
            ):
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    miaoda.main()
                assert calls[-1] == "stored-test-key"

            with patch.dict(
                os.environ, {"MIAODA_API_KEY": "env-test-key"}, clear=False
            ), patch.object(miaoda, "list_apps", fake_list_apps), patch.object(
                sys, "argv", [str(SCRIPT), "list-apps"]
            ):
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    miaoda.main()
                assert calls[-1] == "env-test-key"

            with patch.object(miaoda, "list_apps", fake_list_apps), patch.object(
                sys, "argv",
                [str(SCRIPT), "--api-key", "cli-test-key", "list-apps"],
            ):
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                    miaoda.main()
                assert calls[-1] == "cli-test-key"


def test_login_rejects_invalid_input_without_echo():
    with tempfile.TemporaryDirectory() as home:
        credentials = Path(home) / ".workbuddy" / "miaoda-app-builder" / "credentials.json"
        for supplied, expected in (("\n", "empty"), ("secret value\n", "whitespace")):
            result = run_cli(home, ["login", "--stdin"], stdin=supplied)
            assert result.returncode == 1
            assert expected in result.stderr
            assert "secret value" not in result.stdout + result.stderr
            assert not credentials.exists()


def test_login_without_terminal_requires_stdin():
    with tempfile.TemporaryDirectory() as home:
        credentials = Path(home) / ".workbuddy" / "miaoda-app-builder" / "credentials.json"
        result = run_cli(home, ["login"])
        assert result.returncode == 1
        assert "no interactive terminal" in result.stderr
        assert not credentials.exists()


def test_logout_removes_only_the_stored_key():
    with tempfile.TemporaryDirectory() as home:
        credentials = Path(home) / ".workbuddy" / "miaoda-app-builder" / "credentials.json"
        login = run_cli(home, ["login", "--stdin"], stdin="stored-test-key\n")
        assert login.returncode == 0, login.stderr
        assert credentials.exists()

        logout = run_cli(home, ["logout"])
        assert logout.returncode == 0, logout.stderr
        assert "removed" in logout.stdout.lower()
        assert not credentials.exists()

        again = run_cli(home, ["logout"])
        assert again.returncode == 0, again.stderr
        assert "No stored API key found" in again.stdout


def test_corrupt_or_symlinked_stored_key_is_ignored():
    with tempfile.TemporaryDirectory() as home:
        credentials = Path(home) / ".workbuddy" / "miaoda-app-builder" / "credentials.json"
        credentials.parent.mkdir(parents=True)
        with patch.dict(os.environ, isolated_environment(home), clear=True):
            credentials.write_text('{"apiKey": "broken', encoding="utf-8")
            stderr = io.StringIO()
            with redirect_stderr(stderr):
                assert miaoda.load_stored_api_key() is None
            assert "not valid JSON" in stderr.getvalue()

            if os.name != "nt":
                target = Path(home) / "elsewhere.json"
                target.write_text('{"apiKey": "outside-test-key"}', encoding="utf-8")
                credentials.unlink()
                credentials.symlink_to(target)
                stderr = io.StringIO()
                with redirect_stderr(stderr):
                    assert miaoda.load_stored_api_key() is None
                assert "symlinked" in stderr.getvalue()


if __name__ == "__main__":
    for name, function in sorted(globals().items()):
        if name.startswith("test_"):
            function()
    print("stdlib HTTP tests passed")
