"""Offline checks for the Qoder skill's standard-library HTTP client."""

import argparse
import ast
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import threading
from contextlib import contextmanager
from email.message import Message
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "miaoda_api.py"
spec = importlib.util.spec_from_file_location("miaoda_api_qoder", SCRIPT)
miaoda = importlib.util.module_from_spec(spec)
spec.loader.exec_module(miaoda)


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


class FakeOpener:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def open(self, request, timeout=None):
        self.requests.append((request, timeout))
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def json_response(body):
    headers = Message()
    headers["Content-Type"] = "application/json; charset=utf-8"
    return RawResponse(json.dumps(body).encode("utf-8"), headers=headers)


def redirect_response(location):
    headers = Message()
    headers["Location"] = location
    return RawResponse(b"", status=302, headers=headers)


@contextmanager
def use_opener(name, opener):
    original = getattr(miaoda, name)
    setattr(miaoda, name, opener)
    try:
        yield opener
    finally:
        setattr(miaoda, name, original)


@contextmanager
def workspace():
    previous = os.getcwd()
    with tempfile.TemporaryDirectory() as directory:
        os.chdir(directory)
        try:
            yield Path(directory)
        finally:
            os.chdir(previous)


@contextmanager
def local_server(handler):
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def test_source_has_no_third_party_http_client():
    text = SCRIPT.read_text(encoding="utf-8")
    tree = ast.parse(text)
    imported = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imported.extend(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.append(node.module.split(".")[0])
    assert "requests" not in imported
    assert "miaoda_runtime" not in text
    assert "requirements.txt" not in text
    assert not (ROOT / "requirements.txt").exists()
    assert not (ROOT / "scripts" / "miaoda_runtime.py").exists()
    assert "requests" not in sys.modules


def test_versions_match():
    plugin = json.loads((ROOT / ".qoder-plugin" / "plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".qoder" / "marketplace.json").read_text(encoding="utf-8"))
    assert miaoda.VERSION == "1.1.7"
    assert miaoda.CLIENT == "qoder"
    assert plugin["version"] == miaoda.VERSION
    assert market["version"] == miaoda.VERSION


def test_commands_stay_qoder_specific():
    parser = miaoda.build_parser()
    choices = {}
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            choices = set(action.choices)
    assert "list-apps" in choices
    assert "download-source" in choices
    assert "login" not in choices
    assert "cancel-chat" not in choices


def test_import_does_not_modify_environment():
    snapshot = dict(os.environ)
    fresh_spec = importlib.util.spec_from_file_location("miaoda_api_qoder_fresh", SCRIPT)
    module = importlib.util.module_from_spec(fresh_spec)
    fresh_spec.loader.exec_module(module)
    assert dict(os.environ) == snapshot
    assert module.VERSION == miaoda.VERSION


def _proxy_urls(opener):
    urls = []
    for handler in opener.handlers:
        proxies = getattr(handler, "proxies", None) or {}
        urls.extend(proxies.values())
    return urls


def test_download_opener_ignores_proxies_and_redirects():
    assert any(isinstance(handler, miaoda._NoRedirect) for handler in miaoda._DOWNLOAD_OPENER.handlers)
    assert any(isinstance(handler, miaoda._NoRedirect) for handler in miaoda._API_OPENER.handlers)

    # An empty ProxyHandler is not installed by urllib, because it adds no
    # protocol methods. Building one while a proxy is configured proves the
    # download opener does not copy that proxy, while the API opener does.
    keys = ("http_proxy", "HTTP_PROXY", "https_proxy", "HTTPS_PROXY", "all_proxy", "ALL_PROXY", "no_proxy", "NO_PROXY")
    previous = {key: os.environ.get(key) for key in keys}
    try:
        for key in keys:
            os.environ.pop(key, None)
        os.environ["http_proxy"] = "http://127.0.0.1:9"
        direct = miaoda._build_opener(trust_env=False)
        proxied = miaoda._build_opener(trust_env=True)
    finally:
        for key, value in previous.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    assert _proxy_urls(direct) == []
    assert "http://127.0.0.1:9" in _proxy_urls(proxied)


def test_json_request_query_and_timeout():
    opener = FakeOpener([json_response({"status": 0, "data": {"ok": True}})])
    with use_opener("_API_OPENER", opener):
        response = miaoda._API.post(
            "https://api.miaoda.cn/api/v1/app/list",
            json={"name": "秒哒"},
            headers=miaoda.auth_headers("test-api-key"),
            timeout=30,
        )
        assert response.json()["status"] == 0
        request, timeout = opener.requests[0]
        assert timeout == 30
        assert request.full_url == "https://api.miaoda.cn/api/v1/app/list"
        assert json.loads(request.data.decode("utf-8")) == {"name": "秒哒"}
        assert request.get_header("Authorization") == "Bearer test-api-key"
        assert request.get_method() == "POST"

        opener.responses.append(json_response({"status": 0}))
        miaoda._API.get(
            "https://api.miaoda.cn/api/v1/conversation/trajectory",
            params={"appId": "app 1", "event": ["1", "2"]},
            headers=miaoda.auth_headers("test-api-key"),
            timeout=(30, 300),
            stream=True,
        ).close()
        streamed, stream_timeout = opener.requests[1]
        assert stream_timeout == 300
        assert streamed.full_url == (
            "https://api.miaoda.cn/api/v1/conversation/trajectory?appId=app+1&event=1&event=2"
        )
        assert streamed.get_method() == "GET"


def test_api_host_pin_blocks_before_connect():
    opener = FakeOpener([])
    with use_opener("_API_OPENER", opener):
        for url in (
            "http://api.miaoda.cn/api",
            "https://api.miaoda.cn.evil.com/api",
            "https://api.miaoda.cn:8443/api",
            "https://example.test/api",
        ):
            try:
                miaoda._API.get(url, headers=miaoda.auth_headers("secret"))
            except RuntimeError as exc:
                assert "Blocked request" in str(exc)
            else:
                raise AssertionError(f"allowed {url}")
    assert opener.requests == []


def test_api_redirect_is_not_followed():
    opener = FakeOpener([
        redirect_response("https://evil.example/collect"),
    ])
    with use_opener("_API_OPENER", opener):
        try:
            miaoda._API.get(
                "https://api.miaoda.cn/api/v1/app/list",
                headers=miaoda.auth_headers("secret"),
                timeout=5,
            )
        except RuntimeError as exc:
            assert "Blocked redirect" in str(exc)
            assert "302" in str(exc)
        else:
            raise AssertionError("redirect was accepted")
    assert [request.full_url for request, _timeout in opener.requests] == [
        "https://api.miaoda.cn/api/v1/app/list"
    ]


def test_real_opener_does_not_follow_post_redirect():
    seen = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            seen.append((self.command, self.path, self.headers.get("Authorization")))
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{self.server.server_address[1]}/landed")
            self.end_headers()

        def do_GET(self):
            seen.append((self.command, self.path, self.headers.get("Authorization")))
            body = b"followed"
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, fmt, *args):
            return

    with local_server(Handler) as server:
        port = server.server_address[1]
        opener = miaoda._build_opener(trust_env=False)
        request = Request(
            f"http://127.0.0.1:{port}/start",
            data=b"{}",
            headers={"Authorization": "Bearer secret", "Content-Type": "application/json"},
            method="POST",
        )
        response = miaoda._open_with(opener, request, 5)
        try:
            assert response.status_code == 302
            assert response.headers.get("Location", "").endswith("/landed")
            assert response.read() == b""
        finally:
            response.close()
    assert seen == [("POST", "/start", "Bearer secret")]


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

    failed = miaoda.HttpResponse(RawResponse(b"nope", status=503))
    try:
        failed.raise_for_status()
    except miaoda.HTTPError as exc:
        assert exc.response.status_code == 503
        assert "HTTP 503" in str(exc)
    else:
        raise AssertionError("HTTPError was not raised")


def test_download_policy_and_output_directory():
    blocked = FakeOpener([])
    with use_opener("_DOWNLOAD_OPENER", blocked):
        for url, expected in (
            ("http://files.bcebos.com/a.zip", "HTTPS"),
            ("https://evil.example/a.zip", "allowlist"),
            ("https://user:pass@files.bcebos.com/a.zip", "credentials"),
            ("https://files.bcebos.com:8443/a.zip", "port"),
        ):
            try:
                miaoda._download_url_to_file(url)
            except RuntimeError as exc:
                assert expected in str(exc)
            else:
                raise AssertionError(f"downloaded {url}")
        try:
            miaoda._download_url_to_file("https://files.bcebos.com/a.zip", output="../escape.zip")
        except RuntimeError as exc:
            assert "--output" in str(exc)
        else:
            raise AssertionError("path escape was accepted")
    assert blocked.requests == []

    evil_redirect = FakeOpener([
        redirect_response("https://evil.example/a.zip"),
    ])
    with use_opener("_DOWNLOAD_OPENER", evil_redirect):
        try:
            miaoda._download_url_to_file("https://files.bcebos.com/a.zip")
        except RuntimeError as exc:
            assert "allowlist" in str(exc)
        else:
            raise AssertionError("redirect left the allowlist")
    assert len(evil_redirect.requests) == 1
    assert evil_redirect.requests[0][0].get_header("Authorization") is None

    saved = FakeOpener([
        redirect_response("https://cdn.miaoda.cn/source.zip"),
        RawResponse(
            b"zip-bytes",
            headers=Message(),
        ),
    ])
    saved.responses[1].headers["Content-Disposition"] = "attachment; filename*=UTF-8''demo.zip"
    with use_opener("_DOWNLOAD_OPENER", saved), workspace() as directory:
        first = miaoda._download_url_to_file("https://files.bcebos.com/ignored.zip")
        assert Path(first).read_bytes() == b"zip-bytes"
        assert Path(first).parent == directory / "miaoda-downloads"
        assert Path(first).name == "demo.zip"
        assert list((directory / "miaoda-downloads").iterdir()) == [Path(first)]
        saved.responses.append(RawResponse(b"again"))
        try:
            miaoda._download_url_to_file("https://files.bcebos.com/ignored.zip", output="demo.zip")
        except RuntimeError as exc:
            assert "already exists" in str(exc)
        else:
            raise AssertionError("existing file was overwritten")
    assert saved.requests[0][0].get_header("Authorization") is None
    assert saved.requests[0][0].get_header("User-agent") == f"miaoda-app-builder/qoder-{miaoda.VERSION}"


def test_cli_starts_without_third_party_packages():
    env = {key: value for key, value in os.environ.items() if key != "MIAODA_API_KEY"}
    help_result = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "--help"],
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert help_result.returncode == 0, help_result.stderr
    assert "no login subcommand" in help_result.stdout
    assert "cancel-chat" not in help_result.stdout
    assert "No module named" not in help_result.stdout + help_result.stderr

    missing_key = subprocess.run(
        [sys.executable, "-I", str(SCRIPT), "list-apps"],
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert missing_key.returncode == 1
    assert "API key required" in missing_key.stderr
    assert missing_key.stdout == ""
    assert "No module named" not in missing_key.stderr


if __name__ == "__main__":
    for name, function in sorted(globals().items()):
        if name.startswith("test_"):
            function()
    print("stdlib HTTP tests passed")
