from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError

SCRIPTS = Path(__file__).resolve().parents[1] / "global-financial-data" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from healthcheck_providers import classify_provider, run


class FakeResponse:
    status = 200

    def read(self, _size):
        return b"S&P 500 Indices"

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False


class HealthCheckTests(unittest.TestCase):
    provider = {
        "name": "test",
        "regions": ["US"],
        "source_class": "official_index_owner",
        "health": {"url": "https://example.test", "expected_status": [200], "content_markers": ["S&P 500"]},
    }

    @patch("healthcheck_providers.urlopen", return_value=FakeResponse())
    def test_healthy_marker(self, _urlopen):
        result = classify_provider(self.provider)
        self.assertEqual(result["status"], "healthy")
        self.assertTrue(result["content_marker_found"])

    @patch("healthcheck_providers.urlopen", side_effect=TimeoutError())
    def test_timeout_is_unavailable(self, _urlopen):
        result = classify_provider(self.provider)
        self.assertEqual(result["status"], "unavailable")
        self.assertEqual(result["error_code"], "TIMEOUT")

    @patch("healthcheck_providers.urlopen", side_effect=HTTPError("https://example.test", 403, "Forbidden", None, None))
    def test_forbidden_is_blocked(self, _urlopen):
        result = classify_provider(self.provider)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["error_code"], "CAPTCHA")

    @patch("healthcheck_providers.classify_provider", return_value={"status": "healthy"})
    def test_run_counts(self, _check):
        result = run({"providers": {"p": self.provider}}, ["p"], 1)
        self.assertEqual(result["counts"]["healthy"], 1)

    @patch("healthcheck_providers.classify_provider", return_value={"status": "healthy"})
    def test_run_preserves_requested_order(self, _check):
        result = run({"providers": {"a": self.provider, "b": self.provider}}, ["b", "a"], 1, workers=2)
        self.assertEqual([item["adapter_id"] for item in result["checks"]], ["b", "a"])

    def test_run_rejects_zero_workers(self):
        with self.assertRaises(ValueError):
            run({"providers": {}}, [], 1, workers=0)


if __name__ == "__main__":
    unittest.main()
