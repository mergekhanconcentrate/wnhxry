# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
from __future__ import annotations

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "global-financial-data" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from audit_source_catalog import audit, classify, extract_urls


class SourceCatalogAuditTests(unittest.TestCase):
    def test_extracts_unique_urls(self):
        self.assertEqual(
            extract_urls("a https://example.com/x, b https://example.com/x c https://example.org/y"),
            ["https://example.com/x", "https://example.org/y"],
        )

    def test_classification(self):
        self.assertEqual(classify(200, None, 1, []), "reachable")
        self.assertEqual(classify(403, "HTTP_403", 0, []), "blocked")
        self.assertEqual(classify(429, "HTTP_429", 0, []), "rate_limited")
        self.assertEqual(classify(None, "TIMEOUT", 0, []), "unavailable")

    @patch("audit_source_catalog.probe")
    def test_audit_counts(self, mock_probe):
        mock_probe.side_effect = [
            {"url": "https://a.example", "status": "reachable"},
            {"url": "https://b.example", "status": "blocked"},
        ]
        report = audit(["https://a.example", "https://b.example"], 1, 1)
        self.assertEqual(report["counts"], {"blocked": 1, "reachable": 1})

    @patch("audit_source_catalog.probe")
    def test_audit_uses_supplied_catalog_label(self, mock_probe):
        mock_probe.return_value = {"url": "https://a.example", "status": "reachable"}
        report = audit(["https://a.example"], 1, 1, "work/retest-urls.txt")
        self.assertEqual(report["catalog"], "work/retest-urls.txt")


if __name__ == "__main__":
    unittest.main()
