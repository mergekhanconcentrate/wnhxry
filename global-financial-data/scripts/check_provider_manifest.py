#!/usr/bin/env python3
# 📡 Trading signals: https://194-242-56-10.sslip.io/m/gh
"""Validate the static provider manifest without third-party dependencies."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references" / "provider-manifest.json"
REQUIRED_CAPABILITIES = {
    "headline_index", "sector_breadth", "market_status", "cross_asset_context", "macro_series", "fx_reference", "policy_rate",
    "constituent_metadata", "china_enrichment", "security_quote", "market_news",
    "filing_disclosure", "financial_statement", "analyst_estimate", "price_bars",
    "technical_indicators", "quote_depth", "security_valuation", "etf_quote",
    "corporate_action", "event_signal", "research_document", "option_chain", "source_audit",
}
REQUIRED_CLASSES = {
    "official_exchange", "official_index_owner", "official_statistical", "official_disclosure", "licensed_vendor", "broker_api",
    "public_display", "open_source_adapter", "derived",
}
REQUIRED_ATTEMPTS = {
    "success", "empty", "stale", "blocked", "denied", "rate_limited",
    "timeout", "parse_error", "unsupported",
}
RIGHTS_STATUSES = {
    "unknown", "public_display_only", "terms_reviewed", "credentialed", "non_redistributable",
}
CAPTURE_METHODS = {
    "rendered_table", "official_download", "documented_api", "adapter", "derived",
}


def is_authorized_upgrade(provider: dict) -> bool:
    return provider.get("access_tier") == "authorized_upgrade" or provider.get("rights_status") == "credentialed"


def main() -> int:
    try:
        payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"manifest check failed: {exc}", file=sys.stderr)
        return 1
    if payload.get("manifest_version") != 2:
        print("manifest check failed: manifest_version must be 2", file=sys.stderr)
        return 1
    access_policy = payload.get("access_policy")
    if access_policy != {"free_default_required": True, "authorized_upgrades_opt_in": True}:
        print("manifest check failed: access_policy must enforce free defaults and opt-in upgrades", file=sys.stderr)
        return 1
    capabilities = payload.get("capabilities")
    if not isinstance(capabilities, dict) or set(capabilities) != REQUIRED_CAPABILITIES:
        print("manifest check failed: capability matrix is incomplete", file=sys.stderr)
        return 1
    if set(payload.get("source_classes", [])) != REQUIRED_CLASSES:
        print("manifest check failed: source_classes differs from architecture contract", file=sys.stderr)
        return 1
    if set(payload.get("attempt_statuses", [])) != REQUIRED_ATTEMPTS:
        print("manifest check failed: attempt_statuses differs from architecture contract", file=sys.stderr)
        return 1
    providers = payload.get("providers")
    if not isinstance(providers, dict) or not providers:
        print("manifest check failed: providers must be a non-empty object", file=sys.stderr)
        return 1
    for provider_id, provider in providers.items():
        if not isinstance(provider_id, str) or not provider_id.strip() or not isinstance(provider, dict):
            print(f"manifest check failed: invalid provider entry {provider_id!r}", file=sys.stderr)
            return 1
        for field in ("name", "source_class", "rights_status", "capture_method"):
            if not isinstance(provider.get(field), str) or not provider[field].strip():
                print(f"manifest check failed: {provider_id} missing {field}", file=sys.stderr)
                return 1
        if provider["source_class"] not in REQUIRED_CLASSES:
            print(f"manifest check failed: {provider_id} has unknown source_class", file=sys.stderr)
            return 1
        if provider["rights_status"] not in RIGHTS_STATUSES:
            print(f"manifest check failed: {provider_id} has unknown rights_status", file=sys.stderr)
            return 1
        if provider["capture_method"] not in CAPTURE_METHODS:
            print(f"manifest check failed: {provider_id} has unknown capture_method", file=sys.stderr)
            return 1
        if "access_tier" in provider and provider["access_tier"] not in {"free_public", "authorized_upgrade"}:
            print(f"manifest check failed: {provider_id} has unknown access_tier", file=sys.stderr)
            return 1
        if not isinstance(provider.get("regions"), list) or not provider["regions"]:
            print(f"manifest check failed: {provider_id} must define regions", file=sys.stderr)
            return 1
        supports = provider.get("supports")
        if not isinstance(supports, list) or not set(supports).issubset(REQUIRED_CAPABILITIES):
            print(f"manifest check failed: {provider_id} has unsupported capability", file=sys.stderr)
            return 1
        exclusions = provider.get("unsupported_regions_by_capability", {})
        if not isinstance(exclusions, dict):
            print(f"manifest check failed: {provider_id} exclusions must be an object", file=sys.stderr)
            return 1
        for capability, regions in exclusions.items():
            if capability not in supports or not isinstance(regions, list) or not all(isinstance(region, str) and region.strip() for region in regions):
                print(f"manifest check failed: {provider_id} has invalid capability-region exclusion", file=sys.stderr)
                return 1
        health = provider.get("health")
        if not isinstance(health, dict) or not isinstance(health.get("url"), str) or not health["url"].startswith(("http://", "https://")):
            print(f"manifest check failed: {provider_id} must define an HTTP(S) health.url", file=sys.stderr)
            return 1
        if not isinstance(health.get("expected_status"), list) or not health["expected_status"]:
            print(f"manifest check failed: {provider_id} must define expected_status", file=sys.stderr)
            return 1
    regional_adapters = payload.get("regional_adapters")
    if not isinstance(regional_adapters, dict) or not regional_adapters:
        print("manifest check failed: regional_adapters must be a non-empty object", file=sys.stderr)
        return 1
    for adapter_name, adapter in regional_adapters.items():
        if not isinstance(adapter, dict) or not isinstance(adapter.get("regions"), list) or not adapter["regions"]:
            print(f"manifest check failed: {adapter_name} must define regions", file=sys.stderr)
            return 1
        adapter_capabilities = adapter.get("capabilities")
        if not isinstance(adapter_capabilities, dict):
            print(f"manifest check failed: {adapter_name} must define capabilities", file=sys.stderr)
            return 1
        for capability, route in adapter_capabilities.items():
            if capability not in REQUIRED_CAPABILITIES or not isinstance(route, dict):
                print(f"manifest check failed: {adapter_name} has invalid capability route", file=sys.stderr)
                return 1
            for key in ("primary", "fallback"):
                if not isinstance(route.get(key), list) or not set(route[key]).issubset(providers):
                    print(f"manifest check failed: {adapter_name}/{capability} has invalid {key} provider", file=sys.stderr)
                    return 1
                allowed_classes = set(capabilities[capability][f"{key}_classes"])
                for provider_id in route[key]:
                    provider = providers[provider_id]
                    excluded_regions = set(provider.get("unsupported_regions_by_capability", {}).get(capability, []))
                    if excluded_regions.intersection(adapter.get("regions", [])):
                        print(f"manifest check failed: {adapter_name}/{capability} routes excluded provider {provider_id}", file=sys.stderr)
                        return 1
                    if capability not in provider["supports"]:
                        print(f"manifest check failed: {adapter_name}/{capability} routes to unsupported provider {provider_id}", file=sys.stderr)
                        return 1
                    if provider["source_class"] not in allowed_classes:
                        print(f"manifest check failed: {adapter_name}/{capability} routes {provider_id} through incompatible {key} class", file=sys.stderr)
                        return 1
            upgrades = route.get("authorized_upgrade", [])
            if not isinstance(upgrades, list) or not set(upgrades).issubset(providers):
                print(f"manifest check failed: {adapter_name}/{capability} has invalid authorized_upgrade provider", file=sys.stderr)
                return 1
            for provider_id in upgrades:
                provider = providers[provider_id]
                if capability not in provider["supports"] or not is_authorized_upgrade(provider):
                    print(f"manifest check failed: {adapter_name}/{capability} has invalid authorized upgrade {provider_id}", file=sys.stderr)
                    return 1
            free_default = [
                provider_id
                for key in ("primary", "fallback")
                for provider_id in route[key]
                if not is_authorized_upgrade(providers[provider_id])
            ]
            if not free_default and not capabilities[capability].get("free_local_derivation", False):
                print(f"manifest check failed: {adapter_name}/{capability} lacks a free default provider", file=sys.stderr)
                return 1
    for name, spec in capabilities.items():
        if not isinstance(spec, dict) or not isinstance(spec.get("primary_classes"), list) or not isinstance(spec.get("fallback_classes"), list):
            print(f"manifest check failed: {name} must define primary_classes and fallback_classes", file=sys.stderr)
            return 1
        if not set(spec["primary_classes"]).issubset(REQUIRED_CLASSES) or not set(spec["fallback_classes"]).issubset(REQUIRED_CLASSES):
            print(f"manifest check failed: {name} has unknown source class", file=sys.stderr)
            return 1
    print(f"provider manifest check passed: {len(capabilities)} capabilities")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
