#!/usr/bin/env python3
"""Regression tests for validate_snapshot.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "global-financial-data" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from validate_snapshot import audit


def record(**overrides):
    value = {
        "instrument_id": "JPX:TOPIX17:IT",
        "name": "TOPIX-17 Information & Communication",
        "market": "JP",
        "asset_type": "official_sector_index",
        "value": 1000.0,
        "change_pct": 1.2,
        "market_time": "2026-07-17T14:29:00+09:00",
        "captured_at": "2026-07-17T14:30:00+09:00",
        "market_status": "open",
        "delay_status": "delayed",
        "delay_minutes": 1,
        "source_url": "https://example.com/a",
        "source_role": "regional_primary",
        "confidence": 0.8,
        "session_date": "2026-07-17",
        "previous_close_date": "2026-07-16",
        "currency": "JPY",
        "unit": "index_points",
    }
    value.update(overrides)
    return value


def envelope(**overrides):
    value = {
        "contract_version": "global-a-share/1.0",
        "schema_version": 1,
        "request_id": "r1",
        "provider": {"skill": "a-stock-data", "version": "test"},
        "status": "success",
        "fallback_used": False,
        "warnings": [],
        "errors": [],
        "side_effects": [],
        "records": [record()],
    }
    value.update(overrides)
    return value


class ValidatorTests(unittest.TestCase):
    def test_official_sector_type_is_valid(self):
        report = audit([record()], 30, 1, 0.05)
        self.assertEqual(report["errors"], [])

    def test_cross_asset_types_are_valid(self):
        for asset_type in ("security_quote", "macro_series", "yield", "fx_reference", "commodity", "volatility_index"):
            with self.subTest(asset_type=asset_type):
                report = audit([record(asset_type=asset_type)], 30, 1, 0.05)
                self.assertEqual(report["errors"], [])

    def test_security_market_capabilities_are_valid_extensions(self):
        payload = envelope(
            capabilities=["price_bars", "technical_indicators", "quote_depth", "security_valuation", "etf_quote"],
        )
        report = audit(payload, 30, 1, 0.05)
        self.assertEqual(report["errors"], [])

    def test_event_and_option_capabilities_are_valid_extensions(self):
        payload = envelope(
            capabilities=["corporate_action", "event_signal", "research_document", "option_chain"],
        )
        report = audit(payload, 30, 1, 0.05)
        self.assertEqual(report["errors"], [])

    def test_provenance_fields_are_validated(self):
        report = audit([record(
            source_class="official_index_owner",
            rights_status="terms_reviewed",
            capture_method="official_download",
            source_chain=["S&P DJI", "official close file"],
        )], 30, 1, 0.05)
        self.assertEqual(report["errors"], [])

    def test_invalid_provenance_fields_are_rejected(self):
        report = audit([record(
            source_class="bad",
            rights_status="bad",
            capture_method="bad",
            source_chain=["ok", 2],
        )], 30, 1, 0.05)
        self.assertTrue(any("source_class" in item for item in report["errors"]))
        self.assertTrue(any("rights_status" in item for item in report["errors"]))
        self.assertTrue(any("capture_method" in item for item in report["errors"]))
        self.assertTrue(any("source_chain" in item for item in report["errors"]))

    def test_unhashable_enum_value_becomes_error(self):
        report = audit([record(asset_type=[], market_status={})], 30, 1, 0.05)
        self.assertTrue(any("unsupported asset_type" in item for item in report["errors"]))
        self.assertTrue(any("unsupported market_status" in item for item in report["errors"]))

    def test_partial_delegation_envelope_is_rejected(self):
        payload = {"request_id": "r1", "records": [record()]}
        report = audit(payload, 30, 1, 0.05)
        self.assertTrue(any("envelope: missing fields" in item for item in report["errors"]))

    def test_boolean_schema_version_is_rejected(self):
        payload = {
            "contract_version": "global-a-share/1.0",
            "schema_version": True,
            "request_id": "r1",
            "provider": {"skill": "a-stock-data", "version": "test"},
            "status": "success",
            "fallback_used": False,
            "warnings": [],
            "errors": [],
            "side_effects": [],
            "records": [record()],
        }
        report = audit(payload, 30, 1, 0.05)
        self.assertTrue(any("schema_version" in item for item in report["errors"]))

    def test_misaligned_observations_are_not_conflicts(self):
        payload = [
            record(),
            record(
                change_pct=1.5,
                market_time="2026-07-17T13:00:00+09:00",
                source_url="https://example.org/b",
            ),
        ]
        report = audit(payload, 30, 2, 0.05)
        self.assertEqual(report["conflicts"], [])
        self.assertTrue(any("timestamps are not aligned" in item for item in report["warnings"]))

    def test_aligned_observations_can_conflict(self):
        payload = [
            record(),
            record(
                change_pct=1.5,
                market_time="2026-07-17T14:28:00+09:00",
                source_url="https://example.org/b",
            ),
        ]
        report = audit(payload, 30, 2, 0.05)
        self.assertEqual(len(report["conflicts"]), 1)

    def test_large_integer_is_rejected_without_crash(self):
        report = audit([record(value=10 ** 400)], 30, 1, 0.05)
        self.assertTrue(any("value must be a finite number" in item for item in report["errors"]))

    def test_malformed_url_is_rejected_without_crash(self):
        report = audit([record(source_url="http://[")], 30, 1, 0.05)
        self.assertTrue(any("source_url" in item for item in report["errors"]))

    def test_failed_provider_status_is_an_error(self):
        report = audit(envelope(status="failed", errors=["authentication failed"]), 30, 1, 0.05)
        self.assertTrue(any("provider status is failed" in item for item in report["errors"]))

    def test_success_with_provider_errors_is_an_error(self):
        report = audit(envelope(errors=["provider error"]), 30, 1, 0.05)
        self.assertTrue(any("contains provider errors" in item for item in report["errors"]))

    def test_same_major_contract_variant_is_partial(self):
        report = audit(envelope(contract_version="global-a-share/1.1"), 30, 1, 0.05)
        self.assertEqual(report["errors"], [])
        self.assertTrue(any("same-major variant" in item for item in report["warnings"]))

    def test_provider_extensions_are_validated(self):
        payload = envelope(
            capabilities=["headline_index", "market_status"],
            source_attempts=[
                {
                    "adapter_id": "tradingview.indices",
                    "source_class": "public_display",
                    "status": "success",
                    "rows_seen": 12,
                },
                {"adapter_id": "exchange.backup", "source_class": "official_exchange", "status": "blocked"},
            ],
        )
        report = audit(payload, 30, 1, 0.05)
        self.assertEqual(report["errors"], [])

    def test_provider_extension_bad_attempt_is_rejected(self):
        payload = envelope(
            capabilities=["not_a_capability"],
            source_attempts=[{"status": "unknown"}],
        )
        report = audit(payload, 30, 1, 0.05)
        self.assertTrue(any("capabilities" in item for item in report["errors"]))
        self.assertTrue(any("source_attempts[0].status" in item for item in report["errors"]))

    def test_incompatible_contract_and_schema_are_rejected(self):
        report = audit(
            envelope(contract_version="global-a-share/2.0", schema_version=2),
            30, 1, 0.05,
        )
        self.assertTrue(any("incompatible contract_version" in item for item in report["errors"]))
        self.assertTrue(any("unsupported schema_version" in item for item in report["errors"]))

    def test_same_source_disagreement_is_not_cross_source_conflict(self):
        payload = [record(), record(change_pct=1.5)]
        report = audit(payload, 30, 1, 0.05)
        self.assertEqual(report["conflicts"], [])
        self.assertTrue(any("same-source records disagree" in item for item in report["warnings"]))

    def test_invalid_conflict_identity_is_rejected(self):
        report = audit([record(session_date=20260717, currency="jpy", unit=[])], 30, 1, 0.05)
        self.assertTrue(any("session_date" in item for item in report["errors"]))
        self.assertTrue(any("currency" in item for item in report["errors"]))
        self.assertTrue(any("unit" in item for item in report["errors"]))

    def test_empty_snapshot_is_rejected(self):
        report = audit([], 30, 1, 0.05)
        self.assertTrue(any("must not be empty" in item for item in report["errors"]))


class ValidatorCliTests(unittest.TestCase):
    script = SCRIPTS / "validate_snapshot.py"

    def run_cli(self, payload, *args, encoding="utf-8"):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding=encoding)
            return subprocess.run(
                [sys.executable, str(self.script), str(path), *args],
                capture_output=True, text=True, encoding="utf-8", check=False,
            )

    def test_invalid_records_type_does_not_crash_text_mode(self):
        result = self.run_cli({"records": None})
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stderr)
        self.assertIn("records: 0", result.stdout)

    def test_non_finite_cli_threshold_is_rejected(self):
        result = self.run_cli([record()], "--max-age-minutes", "nan")
        self.assertEqual(result.returncode, 2)
        self.assertIn("must be finite", result.stderr)

    def test_utf8_bom_snapshot_is_supported(self):
        result = self.run_cli([record(name="日経平均株価")], "--min-sources", "1", encoding="utf-8-sig")
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)

    def test_fail_on_conflict_returns_one(self):
        payload = [
            record(),
            record(change_pct=1.5, market_time="2026-07-17T14:28:00+09:00", source_url="https://example.org/b"),
        ]
        result = self.run_cli(payload, "--min-sources", "2", "--fail-on-conflict")
        self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
