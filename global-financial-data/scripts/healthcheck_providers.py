#!/usr/bin/env python3
"""Run bounded, read-only health checks against manifest providers."""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "references" / "provider-manifest.json"
STATUSES = {"healthy", "degraded", "blocked", "stale", "unavailable"}


def classify_provider(provider: dict[str, Any], timeout: float = 8.0) -> dict[str, Any]:
    health = provider.get("health", {})
    url = health.get("url")
    started = datetime.now(timezone.utc)
    base = {
        "started_at": started.isoformat(),
        "finished_at": None,
        "status": "unavailable",
        "http_status": None,
        "rows_seen": None,
        "content_marker_found": None,
        "error_code": None,
        "source_url": url,
    }
    if not isinstance(url, str) or not url.startswith(("http://", "https://")):
        base["error_code"] = "INVALID_HEALTH_URL"
        base["finished_at"] = datetime.now(timezone.utc).isoformat()
        return base
    request = Request(url, headers={"User-Agent": "global-financial-data-healthcheck/1.0", "Accept": "text/html,application/json;q=0.8,*/*;q=0.1"})
    try:
        with urlopen(request, timeout=timeout) as response:
            data = response.read(256 * 1024)
            base["http_status"] = response.status
            text = data.decode("utf-8", errors="replace")
            markers = health.get("content_markers", [])
            base["content_marker_found"] = not markers or any(marker.lower() in text.lower() for marker in markers)
            if response.status not in health.get("expected_status", [200]):
                base["status"] = "degraded"
                base["error_code"] = f"HTTP_{response.status}"
            elif not base["content_marker_found"]:
                base["status"] = "degraded"
                base["error_code"] = "CONTENT_MARKER_MISSING"
            else:
                base["status"] = "healthy"
    except HTTPError as exc:
        base["http_status"] = exc.code
        base["error_code"] = "CAPTCHA" if exc.code in (401, 403) else ("RATE_LIMITED" if exc.code == 429 else f"HTTP_{exc.code}")
        base["status"] = "blocked" if exc.code in (401, 403) else ("degraded" if exc.code == 429 else "unavailable")
    except TimeoutError:
        base["status"] = "unavailable"
        base["error_code"] = "TIMEOUT"
    except URLError as exc:
        base["status"] = "unavailable"
        base["error_code"] = "NETWORK_ERROR"
        base["error_detail"] = str(exc.reason)[:160]
    except Exception as exc:  # defensive boundary for a health check
        base["status"] = "unavailable"
        base["error_code"] = "CHECK_ERROR"
        base["error_detail"] = str(exc)[:160]
    base["finished_at"] = datetime.now(timezone.utc).isoformat()
    return base


def run(manifest: dict[str, Any], provider_ids: list[str], timeout: float, workers: int = 4) -> dict[str, Any]:
    """Check selected providers with bounded concurrency and stable output order."""
    providers = manifest.get("providers", {})
    selected = provider_ids or sorted(providers)
    if workers <= 0:
        raise ValueError("workers must be greater than zero")

    checks_by_id: dict[str, dict[str, Any]] = {}
    valid: dict[str, dict[str, Any]] = {}
    for provider_id in selected:
        provider = providers.get(provider_id)
        if not provider:
            checks_by_id[provider_id] = {"adapter_id": provider_id, "status": "unavailable", "error_code": "UNKNOWN_PROVIDER"}
            continue
        valid[provider_id] = provider

    if valid:
        with ThreadPoolExecutor(max_workers=min(workers, len(valid))) as executor:
            futures = {executor.submit(classify_provider, provider, timeout): provider_id for provider_id, provider in valid.items()}
            for future in as_completed(futures):
                provider_id = futures[future]
                provider = valid[provider_id]
                try:
                    result = dict(future.result())
                except Exception as exc:  # defensive boundary for an individual worker
                    result = {"status": "unavailable", "error_code": "CHECK_ERROR", "error_detail": str(exc)[:160]}
                result["adapter_id"] = provider_id
                result["name"] = provider.get("name")
                result["regions"] = provider.get("regions", [])
                result["source_class"] = provider.get("source_class")
                checks_by_id[provider_id] = result

    checks = [checks_by_id[provider_id] for provider_id in selected]
    counts = {status: sum(item.get("status") == status for item in checks) for status in STATUSES}
    return {"checked_at": datetime.now(timezone.utc).isoformat(), "counts": counts, "checks": checks}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("provider", nargs="*", help="manifest provider IDs; default checks all")
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--workers", type=int, default=4, help="maximum concurrent network checks (default: 4)")
    parser.add_argument("--json", action="store_true")
    parser.add_argument(
        "--fail-on-unhealthy",
        action="store_true",
        help="return exit code 1 unless every checked provider is healthy",
    )
    args = parser.parse_args()
    if args.timeout <= 0:
        parser.error("--timeout must be greater than zero")
    if args.workers <= 0:
        parser.error("--workers must be greater than zero")
    try:
        result = run(json.loads(MANIFEST.read_text(encoding="utf-8")), args.provider, args.timeout, args.workers)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"health check failed: {exc}", file=sys.stderr)
        return 2
    if args.json:
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        print()
    else:
        print(f"checked {len(result['checks'])} provider(s) at {result['checked_at']}")
        for item in result["checks"]:
            print(f"{item.get('status'):>11} {item.get('adapter_id')} {item.get('error_code') or ''}".rstrip())
    if args.fail_on_unhealthy:
        return 0 if result["counts"]["healthy"] == len(result["checks"]) else 1
    return 0 if result["counts"]["unavailable"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
