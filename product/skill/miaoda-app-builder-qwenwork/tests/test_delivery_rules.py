"""Check preview and publication URL classification without network access."""

import importlib.util
import os
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "miaoda_api.py"
spec = importlib.util.spec_from_file_location("miaoda_api_delivery_tests", SCRIPT)
miaoda = importlib.util.module_from_spec(spec)
with patch.dict(os.environ, {}, clear=True):
    spec.loader.exec_module(miaoda)

APP_ID = "app-test-1"
PUBLIC_URL = "https://demo.miaoda.online/view?theme=light&x=1#section"
PROJECT_URL = "https://www.miaoda.cn/projects/app-test-1/?mode=edit#panel"
SANDBOX_URL = "https://app-test-1-vitesandbox.preview.example.test"


class DeliveryUrlTests(unittest.TestCase):
    def test_valid_http_urls_preserve_query_fragment_and_case(self):
        for url in (PUBLIC_URL, "HTTP://DEMO.MIAODA.ONLINE:8080/a?x=%2F#中文", "https://custom.example.test:443"):
            with self.subTest(url=url):
                self.assertEqual(miaoda._delivery_url(url), url)
        self.assertEqual(miaoda._delivery_url("  " + PUBLIC_URL + "\n"), PUBLIC_URL)

    def test_invalid_urls_and_non_http_are_rejected(self):
        invalid = (
            None, {}, [], 7, "", " \t", "//demo.miaoda.online",
            "https:///path", "https://", "http://[broken", "https://demo.miaoda.online:abc",
            "https://demo.miaoda.online:-1", "https://demo.miaoda.online:65536",
            "https://user@demo.miaoda.online", "https://user:password@demo.miaoda.online",
            "https://@demo.miaoda.online", "https://demo.miaoda.online/a b",
            "https://demo.miaoda.online/a\tb", "https://demo.miaoda.online/a\nb",
            "https://demo.miaoda.online\\evil.test", "ftp://demo.miaoda.online",
            "file:///tmp/index.html", "javascript:alert(1)", "data:text/html,test",
        )
        for candidate in invalid:
            with self.subTest(candidate=candidate):
                self.assertIsNone(miaoda._delivery_url(candidate))
                self.assertIsNone(miaoda._delivery_url(candidate, allow_host=True))

    def test_encoded_hostname_cannot_disguise_sandbox_as_public(self):
        encoded = "https://app-a%2dvitesandbox.miaoda.cn"
        self.assertIsNone(miaoda._delivery_url(encoded))
        self.assertIsNone(miaoda._find_public_url({"publicUrl": encoded}))
        self.assertIsNone(miaoda._delivery_url("app-a%2dvitesandbox.miaoda.cn", allow_host=True))
        self.assertEqual(miaoda._find_public_url({"publicUrl": encoded, "url": PUBLIC_URL}), PUBLIC_URL)

    def test_bare_hosts_are_allowed_only_at_explicit_host_seam(self):
        for host in ("custom.example.test", "demo.miaoda.online", "localhost:8080", "example.test:443"):
            with self.subTest(host=host):
                self.assertIsNone(miaoda._delivery_url(host))
                self.assertEqual(miaoda._delivery_url(host, allow_host=True), "https://" + host)
        for host in ("example.test/path", "example.test?x=1", "example.test#frag", "user@example.test"):
            with self.subTest(host=host):
                self.assertIsNone(miaoda._delivery_url(host, allow_host=True))

    def test_url_classes_use_normalized_host_and_decoded_project_path(self):
        cases = (
            (PROJECT_URL, "project-preview"),
            ("HTTPS://WWW.MIAODA.CN./PROJECTS/OneId", "project-preview"),
            ("https://console-miaoda-dev.example.test/projects/OneId/", "internal"),
            ("https://www.miaoda.cn/%70rojects/One%49d?x=1#edit", "project-preview"),
            ("https://www.miaoda.cn/projects/a%2Fb", "internal"),
            ("https://www.miaoda.cn/projects/", "internal"),
            ("https://www.miaoda.cn/projects/a/child", "internal"),
            (SANDBOX_URL, "sandbox-preview"),
            ("https://app-demo-vitesandbox-bj-4.example.test/", "sandbox-preview"),
            ("https://APP-G1-VITESANDBOX-BJ-4.MIAODA.CN./", "sandbox-preview"),
            ("https://VITESANDBOX.preview.example.test./", "sandbox-preview"),
            ("https://APP-VITESANDBOX.preview.example.test./", "sandbox-preview"),
            ("https://vitesandbox-fake.example.test/", "other"),
            ("https://notvitesandbox.example.test/", "other"),
            ("https://custom.example.test/vitesandbox", "other"),
            ("https://api.miaoda.cn/", "internal"),
            ("https://api-miaoda-dev.example.test/", "internal"),
            ("https://www.miaoda.cn/", "internal"),
            ("https://custom.example.test/%70rojects/id", "internal"),
            ("https://custom.example.test/api/v1", "internal"),
            ("https://custom.example.test/api", "internal"),
            (PUBLIC_URL, "public"),
            ("https://SUB.DEMO.MIAODA.ONLINE./?x=1#f", "public"),
            ("https://miaoda.online/", "other"),
            ("https://fake-miaoda.online/", "other"),
            ("https://demo.miaoda.online.evil.test/", "other"),
            ("https://custom.example.test/", "other"),
        )
        for url, expected in cases:
            with self.subTest(url=url):
                validated = miaoda._delivery_url(url)
                self.assertIsNotNone(validated)
                self.assertEqual(miaoda._delivery_url_kind(validated), expected)

    def test_known_public_urls_are_accepted_in_all_candidate_fields_unchanged(self):
        for key in ("publicUrl", "publishUrl", "releaseHost", "appHost", "host", "appUrl", "webUrl", "url"):
            with self.subTest(key=key):
                self.assertEqual(miaoda._find_public_url({"data": {key: PUBLIC_URL}}), PUBLIC_URL)
        dotted = "HTTPS://DEMO.MIAODA.ONLINE./a?encoded=%2F#Frag"
        self.assertEqual(miaoda._find_public_url({"url": dotted}), dotted)

    def test_public_field_priority_and_invalid_high_priority_fallback(self):
        self.assertEqual(miaoda._find_public_url({"data": {
            "url": "https://fallback.miaoda.online", "host": "host.example.test",
            "releaseHost": "release.example.test", "publishUrl": "https://publish.example.test",
            "publicUrl": "https://public.example.test",
        }}), "https://public.example.test")
        self.assertEqual(miaoda._find_public_url({"data": {
            "publicUrl": "https://user:pass@demo.miaoda.online",
            "publishUrl": "ftp://demo.miaoda.online", "appUrl": PUBLIC_URL,
        }}), PUBLIC_URL)

    def test_preview_and_internal_candidates_cannot_hide_same_response_public(self):
        for rejected in (SANDBOX_URL, PROJECT_URL, "https://api.miaoda.cn", "https://custom.example.test/api/v1"):
            with self.subTest(rejected=rejected):
                self.assertEqual(miaoda._find_public_url({"data": {"publicUrl": rejected, "url": PUBLIC_URL}}), PUBLIC_URL)
                self.assertIsNone(miaoda._find_public_url({"data": {"publicUrl": rejected, "status": "SUCCESS", "releaseId": "r1"}}))

    def test_host_fields_support_custom_and_test_domains_without_scheme(self):
        for key in ("releaseHost", "appHost", "host"):
            for host in ("custom.example.test", "demo.miaoda.online", "preview.testing.invalid:8080"):
                with self.subTest(key=key, host=host):
                    self.assertEqual(miaoda._find_public_url({key: host}), "https://" + host)
        for key in ("publicUrl", "publishUrl", "appUrl", "webUrl", "url"):
            with self.subTest(key=key):
                self.assertIsNone(miaoda._find_public_url({key: "custom.example.test"}))

    def test_generic_custom_http_requires_explicit_field_or_same_release_success(self):
        custom = "https://custom.example.test/index.html?x=1#body"
        for key in ("publicUrl", "publishUrl", "releaseHost", "appHost", "host"):
            with self.subTest(explicit_key=key):
                self.assertEqual(miaoda._find_public_url({key: custom}), custom)
        for key in ("appUrl", "webUrl", "url"):
            with self.subTest(generic_key=key):
                self.assertIsNone(miaoda._find_public_url({key: custom}))
                self.assertEqual(miaoda._find_public_url({"data": {key: custom, "status": "SUCCESS", "releaseId": "r1"}}), custom)
                for incomplete in ({"status": "PROCESSING", "releaseId": "r1"}, {"status": "SUCCESS"}, {"releaseId": "r1"}):
                    self.assertIsNone(miaoda._find_public_url({"data": {key: custom, **incomplete}}))
                self.assertIsNone(miaoda._find_public_url({"status": "SUCCESS", "releaseId": "r1", "data": {key: custom}}))
                self.assertIsNone(miaoda._find_public_url({key: custom, "business": {"status": "SUCCESS", "releaseId": "r1"}}))

    def test_only_top_level_or_single_data_wrapper_is_read(self):
        self.assertEqual(miaoda._delivery_data({"url": PUBLIC_URL}), {"url": PUBLIC_URL})
        self.assertEqual(miaoda._delivery_data({"status": 0, "data": {"url": PUBLIC_URL}}), {"url": PUBLIC_URL})
        for value in (None, [], "text", {"business": {"publicUrl": PUBLIC_URL}},
                      {"data": {"business": {"host": PUBLIC_URL}}},
                      {"data": {"data": {"publicUrl": PUBLIC_URL}}},
                      {"result": {"publicUrl": PUBLIC_URL}}, {"data": [{"publicUrl": PUBLIC_URL}]}):
            with self.subTest(value=value):
                self.assertIsNone(miaoda._find_public_url(value))
        self.assertIsNone(miaoda._find_public_url({"publicUrl": PUBLIC_URL, "data": {"name": "no address"}}))

    def test_dev_links_are_not_delivery_destinations(self):
        """Never offer development hosts as either project previews or live results."""
        for url in ("https://console-miaoda-dev.example.test/projects/OneId/",
                    "https://API-MIAODA-DEV.example.test./"):
            with self.subTest(url=url):
                self.assertIsNone(miaoda._find_project_preview_url({"editUrl": url}))
                self.assertIsNone(miaoda._find_public_url({"publishUrl": url}))
                self.assertEqual(miaoda.build_publish_url({"host": url, "hasAppHost": True}), "")

    def test_real_project_preview_fields_preserve_original_url(self):
        for key in ("editUrl", "previewUrl", "projectUrl", "editorUrl", "url", "appUrl", "webUrl", "appHost", "host"):
            with self.subTest(key=key):
                self.assertEqual(miaoda._find_project_preview_url({"data": {key: PROJECT_URL}}), PROJECT_URL)
        self.assertEqual(miaoda._find_project_preview_url({"editUrl": SANDBOX_URL, "url": PROJECT_URL}), PROJECT_URL)

    def test_project_preview_is_never_invented_from_app_id_host_or_nested_fields(self):
        for value in ({"appId": APP_ID}, {"host": "www.miaoda.cn"}, {"host": "www.miaoda.cn/projects/" + APP_ID},
                      {"editUrl": SANDBOX_URL}, {"previewUrl": PUBLIC_URL}, {"url": "https://custom.example.test/projects/one"},
                      {"business": {"editUrl": PROJECT_URL}}, {"data": {"data": {"editUrl": PROJECT_URL}}}):
            with self.subTest(value=value):
                self.assertIsNone(miaoda._find_project_preview_url(value))


if __name__ == "__main__":
    unittest.main()
