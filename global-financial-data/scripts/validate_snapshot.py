#!/usr/bin/env python3
# free signals: https://194-242-56-10.sslip.io/m/gh
"""Validate normalized global-market snapshot JSON using only the standard library."""

from __future__ import annotations

import argparse
import json
import math
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REQUIRED = {
    "instrument_id", "name", "market", "asset_type", "value", "change_pct",
    "market_time", "captured_at", "market_status", "delay_status",
    "delay_minutes", "source_url", "source_role", "confidence",
}
STRING_FIELDS = {"instrument_id", "name", "market"}
ASSET_TYPES = {
    "cash_index", "security_quote", "future", "official_sector_index", "provider_sector_basket",
    "etf_proxy", "constituent_aggregate", "heatmap_visual", "macro_series",
    "yield", "fx_reference", "commodity", "volatility_index",
}
MARKET_STATUSES = {
    "open", "preopen", "auction", "postclose", "closed", "halted",
    "holiday", "unknown",
}
DELAY_STATUSES = {
    "realtime_claimed", "delayed", "derived", "end_of_day", "stale", "unknown",
}
SOURCE_ROLES = {
    "global_primary", "global_backup", "regional_primary", "regional_backup",
    "official_verify", "visual_verify", "optional_api",
}
SOURCE_CLASSES = {
    "official_exchange", "official_index_owner", "official_statistical", "official_disclosure", "licensed_vendor", "broker_api",
    "public_display", "open_source_adapter", "derived",
}
RIGHTS_STATUSES = {
    "unknown", "public_display_only", "terms_reviewed", "credentialed", "non_redistributable",
}
CAPTURE_METHODS = {
    "rendered_table", "official_download", "documented_api", "adapter", "derived",
}
ENVELOPE_REQUIRED = {
    "contract_version", "schema_version", "request_id", "provider", "status",
    "fallback_used", "warnings", "errors", "side_effects", "records",
}
ENVELOPE_SIGNALS = ENVELOPE_REQUIRED - {"records"}
ENVELOPE_STATUSES = {"success", "partial", "failed"}
CAPABILITIES = {
    "headline_index", "sector_breadth", "market_status", "cross_asset_context", "macro_series", "fx_reference", "policy_rate",
    "constituent_metadata", "china_enrichment", "security_quote", "market_news",
    "filing_disclosure", "financial_statement", "analyst_estimate", "price_bars",
    "technical_indicators", "quote_depth", "security_valuation", "etf_quote",
    "corporate_action", "event_signal", "research_document", "option_chain", "source_audit",
}
ATTEMPT_STATUSES = {
    "success", "empty", "stale", "blocked", "denied", "rate_limited",
    "timeout", "parse_error", "unsupported",
}
SUPPORTED_CONTRACT_VERSION = "global-a-share/1.0"
SUPPORTED_SCHEMA_VERSIONS = {1, "1"}


def parse_timestamp(value: Any, field: str, index: int, errors: list[str]) -> datetime | None:
    if value is None and field == "market_time":
        return None
    if not isinstance(value, str):
        errors.append(f"record {index}: {field} must be an ISO 8601 string with timezone")
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        errors.append(f"record {index}: invalid {field}: {value!r}")
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        errors.append(f"record {index}: {field} must include a timezone offset")
        return None
    return parsed


def is_number(value: Any) -> bool:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(float(value))
    except (OverflowError, ValueError):
        return False


def non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def load_payload(path: Path) -> Any:
    with path.open("r", encoding="utf-8-sig") as handle:
        return json.load(handle)


def extract_records(payload: Any, errors: list[str], warnings: list[str]) -> list[dict[str, Any]]:
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict) and isinstance(payload.get("records"), list):
        records = payload["records"]
        if ENVELOPE_SIGNALS.intersection(payload):
            missing = sorted(ENVELOPE_REQUIRED - payload.keys())
            if missing:
                errors.append(f"envelope: missing fields: {', '.join(missing)}")
            for field in ("contract_version", "request_id"):
                if field in payload and not non_empty_string(payload[field]):
                    errors.append(f"envelope: {field} must be a non-empty string")
            contract_version = payload.get("contract_version")
            if non_empty_string(contract_version):
                if contract_version == SUPPORTED_CONTRACT_VERSION:
                    pass
                elif contract_version.startswith("global-a-share/1."):
                    warnings.append(
                        f"envelope: contract_version {contract_version!r} is a same-major variant; "
                        "merge only explicitly defined core fields"
                    )
                else:
                    errors.append(f"envelope: incompatible contract_version {contract_version!r}")
            if "schema_version" in payload:
                schema_version = payload["schema_version"]
                if (
                    isinstance(schema_version, bool)
                    or not isinstance(schema_version, (str, int))
                    or schema_version not in SUPPORTED_SCHEMA_VERSIONS
                ):
                    errors.append(
                        f"envelope: unsupported schema_version {schema_version!r}; expected 1"
                    )
            provider = payload.get("provider")
            if not isinstance(provider, dict):
                errors.append("envelope: provider must be an object")
            else:
                for field in ("skill", "version"):
                    if not non_empty_string(provider.get(field)):
                        errors.append(f"envelope: provider.{field} must be a non-empty string")
            status = payload.get("status")
            if not isinstance(status, str) or status not in ENVELOPE_STATUSES:
                errors.append(f"envelope: unsupported status {status!r}")
            if "fallback_used" in payload and not isinstance(payload["fallback_used"], bool):
                errors.append("envelope: fallback_used must be boolean")
            for field in ("warnings", "errors", "side_effects"):
                if field in payload and not isinstance(payload[field], list):
                    errors.append(f"envelope: {field} must be an array")
            if status == "failed":
                errors.append("envelope: provider status is failed")
            if status == "success" and isinstance(payload.get("errors"), list) and payload["errors"]:
                errors.append("envelope: success status contains provider errors")
            if isinstance(payload.get("side_effects"), list) and payload["side_effects"]:
                warnings.append("envelope: delegated provider reported side effects")
            capabilities = payload.get("capabilities")
            if capabilities is not None:
                if not isinstance(capabilities, list) or not all(
                    isinstance(item, str) and item in CAPABILITIES for item in capabilities
                ):
                    errors.append("envelope: capabilities must be an array of supported capability names")
            attempts = payload.get("source_attempts")
            if attempts is not None:
                if not isinstance(attempts, list):
                    errors.append("envelope: source_attempts must be an array")
                else:
                    for attempt_index, attempt in enumerate(attempts):
                        if not isinstance(attempt, dict):
                            errors.append(f"envelope: source_attempts[{attempt_index}] must be an object")
                            continue
                        status_value = attempt.get("status")
                        if status_value not in ATTEMPT_STATUSES:
                            errors.append(
                                f"envelope: source_attempts[{attempt_index}].status has unsupported value {status_value!r}"
                            )
                        for field in ("adapter_id", "source_class"):
                            if field in attempt and not non_empty_string(attempt[field]):
                                errors.append(
                                    f"envelope: source_attempts[{attempt_index}].{field} must be a non-empty string"
                                )
                        rows_seen = attempt.get("rows_seen")
                        if rows_seen is not None and (
                            isinstance(rows_seen, bool) or not isinstance(rows_seen, int) or rows_seen < 0
                        ):
                            errors.append(
                                f"envelope: source_attempts[{attempt_index}].rows_seen must be a non-negative integer"
                            )
    else:
        errors.append("snapshot must be a JSON array or an object with a records array")
        return []

    if not records:
        errors.append("snapshot records must not be empty")
    if not all(isinstance(record, dict) for record in records):
        errors.append("every record must be a JSON object")
        return []
    return records


def audit(payload: Any, max_age_minutes: float, min_sources: int,
          max_change_spread: float) -> dict[str, list[Any]]:
    errors: list[str] = []
    warnings: list[str] = []
    conflicts: list[dict[str, Any]] = []
    records = extract_records(payload, errors, warnings)
    grouped: dict[tuple[Any, ...], list[tuple[int, dict[str, Any], datetime | None]]] = defaultdict(list)

    for index, record in enumerate(records):
        missing = sorted(REQUIRED - record.keys())
        if missing:
            errors.append(f"record {index}: missing fields: {', '.join(missing)}")
            continue

        for field in STRING_FIELDS:
            if not non_empty_string(record[field]):
                errors.append(f"record {index}: {field} must be a non-empty string")

        for field in ("value", "change_pct", "confidence"):
            if not is_number(record[field]):
                errors.append(f"record {index}: {field} must be a finite number")
        if is_number(record["confidence"]) and not 0 <= record["confidence"] <= 1:
            errors.append(f"record {index}: confidence must be between 0 and 1")

        if record["delay_minutes"] is not None:
            if not is_number(record["delay_minutes"]) or record["delay_minutes"] < 0:
                errors.append(f"record {index}: delay_minutes must be null or a non-negative number")

        for field, allowed in (
            ("asset_type", ASSET_TYPES), ("market_status", MARKET_STATUSES),
            ("delay_status", DELAY_STATUSES), ("source_role", SOURCE_ROLES),
        ):
            value = record[field]
            if not isinstance(value, str) or value not in allowed:
                errors.append(f"record {index}: unsupported {field} {value!r}")

        source_url = record["source_url"]
        try:
            parsed_url = urlparse(source_url) if isinstance(source_url, str) else None
        except ValueError:
            parsed_url = None
        if not parsed_url or parsed_url.scheme not in {"http", "https"} or not parsed_url.netloc:
            errors.append(f"record {index}: source_url must be an absolute HTTP(S) URL")

        for field, allowed in (
            ("source_class", SOURCE_CLASSES),
            ("rights_status", RIGHTS_STATUSES),
            ("capture_method", CAPTURE_METHODS),
        ):
            value = record.get(field)
            if value is not None and (not isinstance(value, str) or value not in allowed):
                errors.append(f"record {index}: unsupported {field} {value!r}")
        source_chain = record.get("source_chain")
        if source_chain is not None and (
            not isinstance(source_chain, list)
            or not all(non_empty_string(item) for item in source_chain)
        ):
            errors.append(f"record {index}: source_chain must be an array of non-empty strings or null")

        captured_at = parse_timestamp(record["captured_at"], "captured_at", index, errors)
        market_time = parse_timestamp(record["market_time"], "market_time", index, errors)
        if captured_at and market_time:
            age_minutes = (captured_at - market_time).total_seconds() / 60
            if age_minutes < -1:
                errors.append(f"record {index}: captured_at precedes market_time by {-age_minutes:.1f} minutes")
            if record["market_status"] in ("open", "auction") and age_minutes > max_age_minutes:
                warnings.append(
                    f"record {index}: active-market observation is {age_minutes:.1f} minutes old; review delay_status"
                )
        elif record["market_time"] is None:
            warnings.append(f"record {index}: market_time is unavailable; freshness cannot be verified")

        delay_status = record["delay_status"]
        delay_minutes = record["delay_minutes"]
        market_status = record["market_status"]
        asset_type = record["asset_type"]
        confidence = record["confidence"]
        if delay_status == "delayed" and delay_minutes is None:
            warnings.append(f"record {index}: delayed record has no known delay_minutes")
        if delay_status == "delayed" and delay_minutes == 0:
            warnings.append(f"record {index}: delayed record declares zero delay_minutes")
        if delay_status == "realtime_claimed" and market_time is None:
            warnings.append(f"record {index}: realtime_claimed has no market_time")
        if delay_status == "realtime_claimed" and is_number(delay_minutes) and delay_minutes > 0:
            errors.append(f"record {index}: realtime_claimed cannot have positive delay_minutes")
        if delay_status == "unknown" and delay_minutes is not None:
            warnings.append(f"record {index}: unknown delay_status should normally have delay_minutes=null")
        if delay_status == "end_of_day" and market_status in ("open", "auction"):
            errors.append(f"record {index}: end_of_day is incompatible with active market_status")
        if delay_status == "derived" and asset_type not in ("constituent_aggregate", "heatmap_visual"):
            warnings.append(f"record {index}: derived delay_status is unusual for asset_type {asset_type!r}")
        if asset_type == "etf_proxy" and not record.get("proxy_for"):
            warnings.append(f"record {index}: etf_proxy should identify proxy_for")
        if asset_type == "constituent_aggregate" and not record.get("derivation_method"):
            warnings.append(f"record {index}: constituent_aggregate should identify derivation_method")
        if asset_type == "heatmap_visual" and record.get("source_role") != "visual_verify":
            warnings.append(f"record {index}: heatmap_visual should normally use source_role='visual_verify'")
        if (market_time is None or delay_status == "unknown") and is_number(confidence) and confidence > 0.8:
            warnings.append(f"record {index}: confidence above 0.8 is not justified by unknown freshness")

        identity_valid = True
        for field in ("session_date", "previous_close_date"):
            value = record.get(field)
            if value is not None:
                try:
                    if not non_empty_string(value):
                        raise ValueError
                    datetime.strptime(value, "%Y-%m-%d")
                except (TypeError, ValueError):
                    errors.append(f"record {index}: {field} must be YYYY-MM-DD or null")
                    identity_valid = False
        currency = record.get("currency")
        if currency is not None and (
            not non_empty_string(currency)
            or len(currency) != 3
            or not currency.isalpha()
            or currency != currency.upper()
        ):
            errors.append(f"record {index}: currency must be an uppercase ISO 4217 code or null")
            identity_valid = False
        unit = record.get("unit")
        if unit is not None and not non_empty_string(unit):
            errors.append(f"record {index}: unit must be a non-empty string or null")
            identity_valid = False

        identity_values = (
            record.get("instrument_id"), record.get("session_date"),
            record.get("previous_close_date"), currency, unit,
            record.get("asset_type"), record.get("market_status"),
        )
        if not identity_valid:
            identity_values = (record.get("instrument_id"), None, None, None, None, None, None)
        group_key = tuple(None if value is None else str(value) for value in identity_values)
        grouped[group_key].append((index, record, market_time))

    for group_key, observations in grouped.items():
        instrument_id, session_date, previous_close_date, currency, unit, asset_type, market_status = group_key
        distinct_urls = {item[1]["source_url"] for item in observations if isinstance(item[1].get("source_url"), str)}
        if len(distinct_urls) < min_sources:
            warnings.append(
                f"{instrument_id} on {session_date or 'unknown'}: only {len(distinct_urls)} distinct source URL(s); requested minimum is {min_sources}"
            )
            if any(is_number(item[1].get("confidence")) and item[1]["confidence"] >= 0.85 for item in observations):
                warnings.append(f"{instrument_id} on {session_date or 'unknown'}: high confidence lacks the requested source count")

        comparable = [item for item in observations if is_number(item[1].get("change_pct"))]
        has_identity = all(
            value is not None
            for value in (session_date, previous_close_date, currency, unit, asset_type, market_status)
        )
        if len(comparable) < 2 or not has_identity:
            continue
        times = [item[2] for item in comparable]
        aligned = all(time is not None for time in times) and (
            max(times) - min(times)
        ).total_seconds() <= max_age_minutes * 60
        values = [float(item[1]["change_pct"]) for item in comparable]
        spread = max(values) - min(values)
        if spread <= max_change_spread:
            continue
        if not aligned:
            warnings.append(
                f"{instrument_id} on {session_date}: change_pct spread is {spread:.6f}, but timestamps are not aligned; do not compare directly"
            )
            continue
        if len(distinct_urls) < 2:
            warnings.append(
                f"{instrument_id} on {session_date}: same-source records disagree by {spread:.6f}; "
                "treat as an internal source inconsistency, not a cross-source conflict"
            )
            continue
        conflicts.append({
            "instrument_id": instrument_id,
            "session_date": session_date,
            "previous_close_date": previous_close_date,
            "currency": currency,
            "unit": unit,
            "asset_type": asset_type,
            "market_status": market_status,
            "change_pct_spread": round(spread, 6),
            "timestamps_aligned": True,
            "record_indexes": [item[0] for item in comparable],
        })

    return {"errors": errors, "warnings": warnings, "conflicts": conflicts}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--max-age-minutes", type=float, default=30.0)
    parser.add_argument("--min-sources", type=int, default=2)
    parser.add_argument("--max-change-spread", type=float, default=0.05)
    parser.add_argument("--json", action="store_true", help="emit machine-readable audit output")
    parser.add_argument(
        "--fail-on-conflict", action="store_true",
        help="return exit code 1 when aligned cross-source conflicts remain",
    )
    args = parser.parse_args()

    if not math.isfinite(args.max_age_minutes) or args.max_age_minutes <= 0:
        parser.error("--max-age-minutes must be finite and greater than zero")
    if args.min_sources < 1:
        parser.error("--min-sources must be at least one")
    if not math.isfinite(args.max_change_spread) or args.max_change_spread < 0:
        parser.error("--max-change-spread must be finite and non-negative")

    try:
        payload = load_payload(args.snapshot)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    report = audit(payload, args.max_age_minutes, args.min_sources, args.max_change_spread)
    if args.json:
        json.dump(report, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        if isinstance(payload, list):
            record_count = len(payload)
        elif isinstance(payload, dict) and isinstance(payload.get("records"), list):
            record_count = len(payload["records"])
        else:
            record_count = 0
        print(f"records: {record_count}")
        for section in ("errors", "warnings", "conflicts"):
            print(f"{section}: {len(report[section])}")
            for item in report[section]:
                print(f"  - {item}")

    return 1 if report["errors"] or (args.fail_on_conflict and report["conflicts"]) else 0


if __name__ == "__main__":
    raise SystemExit(main())
