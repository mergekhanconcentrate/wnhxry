#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Resolve a capability and region into an ordered provider plan."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references" / "provider-manifest.json"


def load_manifest() -> dict[str, Any]:
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def is_authorized_upgrade(provider: dict[str, Any]) -> bool:
    return provider.get("access_tier") == "authorized_upgrade" or provider.get("rights_status") == "credentialed"


def resolve(payload: dict[str, Any], capability: str, region: str) -> dict[str, Any]:
    capabilities = payload.get("capabilities", {})
    if capability not in capabilities:
        raise ValueError(f"unsupported capability: {capability}")
    known_regions = {"GLOBAL"}
    for adapter in payload.get("regional_adapters", {}).values():
        known_regions.update(adapter.get("regions", []))
    if region not in known_regions:
        raise ValueError(f"unsupported region: {region}")
    matching = []
    for adapter_id, provider in payload.get("providers", {}).items():
        if region not in provider.get("regions", []) and "GLOBAL" not in provider.get("regions", []):
            continue
        if capability not in provider.get("supports", []):
            continue
        if region in provider.get("unsupported_regions_by_capability", {}).get(capability, []):
            continue
        if is_authorized_upgrade(provider):
            continue
        matching.append((adapter_id, provider))
    spec = next(
        (adapter for adapter in payload.get("regional_adapters", {}).values() if region in adapter.get("regions", [])),
        None,
    )
    configured = (spec or {}).get("capabilities", {}).get(capability)
    ordered: list[tuple[str, str]] = []
    if configured:
        ordered.extend((adapter_id, "primary") for adapter_id in configured.get("primary", []))
        ordered.extend((adapter_id, "fallback") for adapter_id in configured.get("fallback", []))
    ordered_ids = [adapter_id for adapter_id, _role in ordered]
    allowed_classes = set(capabilities[capability].get("primary_classes", [])) | set(
        capabilities[capability].get("fallback_classes", [])
    )
    for adapter_id, provider in matching:
        if adapter_id not in ordered_ids and provider.get("source_class") in allowed_classes:
            ordered.append((adapter_id, "compatible_additional"))
            ordered_ids.append(adapter_id)
    providers = payload.get("providers", {})
    selected = []
    for adapter_id, route_role in ordered:
        provider = providers.get(adapter_id)
        if not provider:
            continue
        if region not in provider.get("regions", []) and "GLOBAL" not in provider.get("regions", []):
            continue
        if capability not in provider.get("supports", []):
            continue
        if region in provider.get("unsupported_regions_by_capability", {}).get(capability, []):
            continue
        if is_authorized_upgrade(provider):
            continue
        selected.append({
            "adapter_id": adapter_id,
            "rank": len(selected),
            "route_role": route_role,
            "name": provider.get("name"),
            "regions": provider.get("regions", []),
            "source_class": provider.get("source_class"),
            "rights_status": provider.get("rights_status"),
            "access_tier": "free_public",
            "requires_user_authorization": False,
            "capture_method": provider.get("capture_method"),
            "health": provider.get("health", {}),
        })
    upgrades = []
    for adapter_id in (configured or {}).get("authorized_upgrade", []):
        provider = providers.get(adapter_id)
        if not provider:
            continue
        upgrades.append({
            "adapter_id": adapter_id,
            "name": provider.get("name"),
            "regions": provider.get("regions", []),
            "source_class": provider.get("source_class"),
            "rights_status": provider.get("rights_status"),
            "access_tier": "authorized_upgrade",
            "requires_user_authorization": True,
            "capture_method": provider.get("capture_method"),
            "health": provider.get("health", {}),
        })
    if not selected and not capabilities[capability].get("free_local_derivation", False):
        raise ValueError(f"no provider route for capability={capability}, region={region}")
    return {
        "capability": capability,
        "region": region,
        "providers": selected,
        "authorized_upgrades": upgrades,
        "free_local_derivation": bool(capabilities[capability].get("free_local_derivation", False)),
    }


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capability")
    parser.add_argument("region")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        result = resolve(load_manifest(), args.capability, args.region.upper())
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"route resolution failed: {exc}", file=sys.stderr)
        return 1
    if args.json:
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        print(f"{result['capability']} / {result['region']}")
        for provider in result["providers"]:
            print(f"{provider['rank']}: {provider['adapter_id']} [{provider['source_class']}] {provider['name']}")
        for provider in result["authorized_upgrades"]:
            print(f"upgrade: {provider['adapter_id']} [{provider['source_class']}] {provider['name']} (user authorization required)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
