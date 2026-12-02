# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
from __future__ import annotations

import json
import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "global-financial-data" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_provider_manifest


class ProviderManifestTests(unittest.TestCase):
    def test_manifest_check(self):
        script = SCRIPTS / "check_provider_manifest.py"
        result = subprocess.run([sys.executable, str(script)], capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_incompatible_route_is_rejected(self):
        payload = {
            "manifest_version": 2,
            "source_classes": sorted(check_provider_manifest.REQUIRED_CLASSES),
            "attempt_statuses": sorted(check_provider_manifest.REQUIRED_ATTEMPTS),
            "capabilities": {
                name: {"primary_classes": ["official_exchange"], "fallback_classes": []}
                for name in check_provider_manifest.REQUIRED_CAPABILITIES
            },
            "providers": {
                "p": {
                    "name": "provider",
                    "regions": ["US"],
                    "source_class": "public_display",
                    "rights_status": "public_display_only",
                    "capture_method": "rendered_table",
                    "supports": ["headline_index"],
                    "health": {"url": "https://example.test", "expected_status": [200]},
                }
            },
            "regional_adapters": {
                "us": {
                    "regions": ["US"],
                    "capabilities": {"headline_index": {"primary": ["p"], "fallback": []}},
                }
            },
        }
        with TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with patch.object(check_provider_manifest, "MANIFEST", path):
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(check_provider_manifest.main(), 1)

    def test_authorized_only_default_is_rejected(self):
        payload = {
            "manifest_version": 2,
            "access_policy": {"free_default_required": True, "authorized_upgrades_opt_in": True},
            "source_classes": sorted(check_provider_manifest.REQUIRED_CLASSES),
            "attempt_statuses": sorted(check_provider_manifest.REQUIRED_ATTEMPTS),
            "capabilities": {
                name: {"primary_classes": ["official_exchange"], "fallback_classes": []}
                for name in check_provider_manifest.REQUIRED_CAPABILITIES
            },
            "providers": {
                "paid": {
                    "name": "paid provider",
                    "regions": ["US"],
                    "source_class": "official_exchange",
                    "rights_status": "credentialed",
                    "access_tier": "authorized_upgrade",
                    "capture_method": "rendered_table",
                    "supports": ["headline_index"],
                    "health": {"url": "https://example.test", "expected_status": [200]},
                }
            },
            "regional_adapters": {
                "us": {
                    "regions": ["US"],
                    "capabilities": {"headline_index": {"primary": ["paid"], "fallback": [], "authorized_upgrade": []}},
                }
            },
        }
        with TemporaryDirectory() as directory:
            path = Path(directory) / "manifest.json"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with patch.object(check_provider_manifest, "MANIFEST", path):
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(check_provider_manifest.main(), 1)


if __name__ == "__main__":
    unittest.main()
