# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "global-financial-data" / "scripts"
sys.path.insert(0, str(SCRIPTS))

from resolve_provider_route import load_manifest, resolve


class ProviderRouteTests(unittest.TestCase):
    def test_global_headline_route_has_primary_and_fallback(self):
        result = resolve(load_manifest(), "headline_index", "GLOBAL")
        ids = [item["adapter_id"] for item in result["providers"]]
        self.assertEqual(ids[:2], ["global.tradingview.indices", "global.investing.world-indices"])

    def test_region_route_uses_configured_adapter(self):
        result = resolve(load_manifest(), "headline_index", "JP")
        ids = [item["adapter_id"] for item in result["providers"]]
        self.assertEqual(ids[:2], ["jp.jpx", "jp.nikkei"])

    def test_group_route_filters_other_regions(self):
        result = resolve(load_manifest(), "headline_index", "US")
        ids = [item["adapter_id"] for item in result["providers"]]
        self.assertEqual(ids[:2], ["us.spdji", "us.nasdaq-indexes"])
        self.assertNotIn("ca.tmx", ids)
        self.assertEqual([item["rank"] for item in result["providers"]], list(range(len(result["providers"]))))

    def test_statistical_provider_has_correct_class(self):
        result = resolve(load_manifest(), "cross_asset_context", "EU")
        self.assertEqual(result["providers"][0]["adapter_id"], "eu.ecb-data")
        self.assertEqual(result["providers"][0]["source_class"], "official_statistical")

    def test_macro_fx_and_policy_routes_are_explicit(self):
        expected = {
            ("macro_series", "GLOBAL"): "global.world-bank",
            ("fx_reference", "GLOBAL"): "global.bis-fx",
            ("policy_rate", "GLOBAL"): "global.bis-policy",
            ("macro_series", "US"): "us.fred",
            ("fx_reference", "EU"): "eu.ecb-data",
            ("policy_rate", "EU"): "eu.ecb-data",
        }
        for (capability, region), provider_id in expected.items():
            with self.subTest(capability=capability, region=region):
                result = resolve(load_manifest(), capability, region)
                self.assertEqual(result["providers"][0]["adapter_id"], provider_id)
                self.assertEqual(result["providers"][0]["source_class"], "official_statistical")

    def test_new_market_index_fallbacks_are_explicit(self):
        expected = {
            "DE": "de.deutsche-boerse",
            "MY": "my.investing-klci",
            "ID": "id.investing-jkse",
            "BR": "br.investing-bovespa",
        }
        for region, provider_id in expected.items():
            with self.subTest(region=region):
                result = resolve(load_manifest(), "headline_index", region)
                self.assertEqual(result["providers"][0]["adapter_id"], provider_id)

    def test_information_capabilities_route_to_correct_classes(self):
        expected = {
            ("security_quote", "CN"): ("cn.eastmoney-security", "public_display"),
            ("market_news", "GLOBAL"): ("global.yahoo-finance", "public_display"),
            ("filing_disclosure", "US"): ("us.sec-edgar", "official_disclosure"),
            ("filing_disclosure", "HK"): ("hk.hkexnews", "official_disclosure"),
            ("filing_disclosure", "JP"): ("jp.edinet", "official_disclosure"),
            ("filing_disclosure", "KR"): ("kr.dart", "official_disclosure"),
            ("filing_disclosure", "CA"): ("ca.sedarplus", "official_disclosure"),
            ("filing_disclosure", "IN"): ("in.bse-announcements", "official_disclosure"),
            ("financial_statement", "US"): ("us.sec-edgar", "official_disclosure"),
            ("analyst_estimate", "GLOBAL"): ("global.yahoo-finance", "public_display"),
        }
        for (capability, region), (provider_id, source_class) in expected.items():
            with self.subTest(capability=capability, region=region):
                result = resolve(load_manifest(), capability, region)
                self.assertEqual(result["providers"][0]["adapter_id"], provider_id)
                self.assertEqual(result["providers"][0]["source_class"], source_class)

        hk_option = resolve(load_manifest(), "option_chain", "HK")
        self.assertEqual([item["adapter_id"] for item in hk_option["providers"]], ["hk.hkex-stock-options-search"])

    def test_us_and_hong_kong_security_market_routes_are_explicit(self):
        expected = {
            ("price_bars", "US"): ("global.yahoo-finance", "public_display"),
            ("security_valuation", "US"): ("global.yahoo-finance", "public_display"),
            ("etf_quote", "US"): ("global.yahoo-finance", "public_display"),
            ("quote_depth", "US"): ("us.cboe-book-viewer", "public_display"),
            ("price_bars", "HK"): ("global.yahoo-finance", "public_display"),
            ("security_valuation", "HK"): ("hk.aastocks-security", "public_display"),
            ("etf_quote", "HK"): ("hk.aastocks-security", "public_display"),
            ("quote_depth", "HK"): ("global.yahoo-finance", "public_display"),
        }
        for (capability, region), (provider_id, source_class) in expected.items():
            with self.subTest(capability=capability, region=region):
                result = resolve(load_manifest(), capability, region)
                self.assertEqual(result["providers"][0]["adapter_id"], provider_id)
                self.assertEqual(result["providers"][0]["source_class"], source_class)

    def test_free_defaults_are_separate_from_authorized_upgrades(self):
        expected = {
            ("quote_depth", "US"): ("us.cboe-book-viewer", "us.nasdaq-totalview"),
            ("quote_depth", "HK"): ("global.yahoo-finance", "hk.hkex-omd-c"),
            ("option_chain", "HK"): ("hk.hkex-stock-options-search", "hk.hkex-omd-d"),
        }
        for (capability, region), (free_provider, upgrade_provider) in expected.items():
            with self.subTest(capability=capability, region=region):
                result = resolve(load_manifest(), capability, region)
                self.assertEqual(result["providers"][0]["adapter_id"], free_provider)
                self.assertFalse(result["providers"][0]["requires_user_authorization"])
                self.assertIn(upgrade_provider, [item["adapter_id"] for item in result["authorized_upgrades"]])
                self.assertTrue(result["authorized_upgrades"][0]["requires_user_authorization"])

    def test_technical_indicators_are_free_local_derivations(self):
        for region in ("US", "HK"):
            with self.subTest(region=region):
                result = resolve(load_manifest(), "technical_indicators", region)
                self.assertEqual(result["providers"], [])
                self.assertTrue(result["free_local_derivation"])

    def test_us_and_hong_kong_events_research_and_options_are_explicit(self):
        expected = {
            ("corporate_action", "US"): ("us.sec-edgar", "official_disclosure"),
            ("event_signal", "US"): ("us.sec-edgar", "official_disclosure"),
            ("research_document", "US"): ("us.sec-edgar", "official_disclosure"),
            ("option_chain", "US"): ("global.yahoo-finance", "public_display"),
            ("corporate_action", "HK"): ("hk.hkexnews", "official_disclosure"),
            ("event_signal", "HK"): ("hk.hkexnews", "official_disclosure"),
            ("research_document", "HK"): ("hk.hkexnews", "official_disclosure"),
            ("option_chain", "HK"): ("hk.hkex-stock-options-search", "official_exchange"),
        }
        for (capability, region), (provider_id, source_class) in expected.items():
            with self.subTest(capability=capability, region=region):
                result = resolve(load_manifest(), capability, region)
                self.assertEqual(result["providers"][0]["adapter_id"], provider_id)
                self.assertEqual(result["providers"][0]["source_class"], source_class)

    def test_intermittently_challenged_investing_news_is_a_fallback(self):
        result = resolve(load_manifest(), "market_news", "GLOBAL")
        self.assertEqual(result["providers"][0]["adapter_id"], "global.yahoo-finance")
        self.assertEqual(result["providers"][1]["adapter_id"], "global.investing-security-news")
        self.assertEqual(result["providers"][0]["route_role"], "primary")
        self.assertEqual(result["providers"][1]["route_role"], "fallback")

    def test_china_public_market_backups_preserve_specialist_boundary(self):
        headline = resolve(load_manifest(), "headline_index", "CN")
        headline_ids = [item["adapter_id"] for item in headline["providers"]]
        self.assertIn("cn.dapanyuntu", headline_ids)
        self.assertIn("cn.xueqiu-market", headline_ids)

        breadth = resolve(load_manifest(), "sector_breadth", "CN")
        self.assertEqual(breadth["providers"][0]["adapter_id"], "cn.a-stock-data")
        self.assertEqual(
            [item["adapter_id"] for item in breadth["providers"]][1:3],
            ["cn.xueqiu-market", "cn.dapanyuntu"],
        )

    def test_unknown_route_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve(load_manifest(), "headline_index", "ZZ")

    def test_cli_json(self):
        script = SCRIPTS / "resolve_provider_route.py"
        result = subprocess.run(
            [sys.executable, str(script), "headline_index", "DE", "--json"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertGreater(len(json.loads(result.stdout)["providers"]), 0)


if __name__ == "__main__":
    unittest.main()
