#!/usr/bin/env python3
# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
"""Audit every unique HTTP(S) URL in source-catalog.md with bounded probes."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import threading
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "references" / "source-catalog.md"
URL_PATTERN = re.compile(r"https?://[^\s`|)<>]+")
HOST_LOCKS: dict[str, threading.Lock] = defaultdict(threading.Lock)


def extract_urls(text: str) -> list[str]:
    seen: set[str] = set()
    urls: list[str] = []
    for raw in URL_PATTERN.findall(text):
        url = raw.rstrip(".,;:")
        if url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def classify(http_status: int | None, error_code: str | None, size: int, markers: list[str]) -> str:
    if error_code == "TIMEOUT" or error_code == "NETWORK_ERROR":
        return "unavailable"
    if http_status in (401, 403):
        return "blocked"
    if http_status == 429:
        return "rate_limited"
    if http_status is not None and 200 <= http_status < 400 and size > 0:
        return "reachable"
    if markers:
        return "degraded"
    return "unavailable"


def probe(url: str, timeout: float) -> dict[str, Any]:
    host = urlparse(url).netloc.lower()
    started = time.monotonic()
    result: dict[str, Any] = {
        "url": url,
        "host": host,
        "status": "unavailable",
        "http_status": None,
        "response_bytes": 0,
        "elapsed_ms": None,
        "error_code": None,
    }
    request = Request(
        url,
        headers={
            "User-Agent": "global-financial-data-source-audit/1.0",
            "Accept": "text/html,application/json;q=0.8,*/*;q=0.1",
        },
    )
    with HOST_LOCKS[host]:
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = response.read(64 * 1024)
                result["http_status"] = response.status
                result["response_bytes"] = len(payload)
        except HTTPError as exc:
            result["http_status"] = exc.code
            result["error_code"] = "HTTP_403" if exc.code == 403 else ("HTTP_401" if exc.code == 401 else ("HTTP_429" if exc.code == 429 else f"HTTP_{exc.code}"))
        except TimeoutError:
            result["error_code"] = "TIMEOUT"
        except URLError as exc:
            result["error_code"] = "NETWORK_ERROR"
            result["error_detail"] = str(exc.reason)[:160]
        except Exception as exc:  # keep an audit running after one malformed endpoint
            result["error_code"] = "CHECK_ERROR"
            result["error_detail"] = str(exc)[:160]
    result["elapsed_ms"] = round((time.monotonic() - started) * 1000, 1)
    result["status"] = classify(result["http_status"], result["error_code"], result["response_bytes"], [])
    return result


def audit(urls: list[str], timeout: float, workers: int, catalog: str | None = None) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as executor:
        future_map = {executor.submit(probe, url, timeout): url for url in urls}
        for future in concurrent.futures.as_completed(future_map):
            checks.append(future.result())
    checks.sort(key=lambda item: item["url"])
    counts = Counter(item["status"] for item in checks)
    return {
        "catalog": catalog or str(CATALOG.relative_to(ROOT)).replace("\\", "/"),
        "audited_at": datetime.now(timezone.utc).isoformat(),
        "probe_scope": "unauthenticated HTTP reachability only; no JavaScript rendering, quote extraction, or entitlement verification",
        "counts": dict(sorted(counts.items())),
        "checks": checks,
    }


def markdown(report: dict[str, Any]) -> str:
    counts = report["counts"]
    lines = [
        "# Source Catalog Reachability Audit",
        "",
        f"- Audited at: `{report['audited_at']}`",
        f"- Catalog: `{report['catalog']}`",
        f"- Scope: {report['probe_scope']}",
        f"- Unique URLs: {len(report['checks'])}",
        "",
        "## Summary",
        "",
        "| Reachable | Blocked | Rate limited | Degraded | Unavailable |",
        "| ---: | ---: | ---: | ---: | ---: |",
        f"| {counts.get('reachable', 0)} | {counts.get('blocked', 0)} | {counts.get('rate_limited', 0)} | {counts.get('degraded', 0)} | {counts.get('unavailable', 0)} |",
        "",
        "## Per URL",
        "",
        "| Status | HTTP | ms | URL | Error |",
        "| --- | ---: | ---: | --- | --- |",
    ]
    for item in report["checks"]:
        url = item["url"].replace("|", "%7C")
        lines.append(f"| {item['status']} | {item['http_status'] or ''} | {item['elapsed_ms'] or ''} | {url} | {item.get('error_code') or ''} |")
    lines += [
        "",
        "## Interpretation",
        "",
        "`reachable` only means the unauthenticated HTTP probe received a non-empty 2xx/3xx response. `blocked` commonly reflects a 401/403, bot control, or login requirement; it is not evidence that the source is unusable in a rendered, entitled browser. `unavailable` reflects this probe's network/timeout outcome only. Re-rank a source only after combining this report with rendered-page extraction, freshness and rights checks.",
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timeout", type=float, default=8.0)
    parser.add_argument("--workers", type=int, default=4)
    parser.add_argument("--url-file", type=Path, help="audit one UTF-8 URL per line instead of the source catalog")
    parser.add_argument("--json", type=Path, help="write JSON report")
    parser.add_argument("--markdown", type=Path, help="write Markdown report")
    args = parser.parse_args()
    if args.timeout <= 0 or args.workers < 1 or args.workers > 8:
        parser.error("--timeout must be positive and --workers must be between 1 and 8")
    try:
        if args.url_file:
            urls = extract_urls(args.url_file.read_text(encoding="utf-8"))
            catalog = str(args.url_file)
        else:
            urls = extract_urls(CATALOG.read_text(encoding="utf-8"))
            catalog = None
        report = audit(urls, args.timeout, args.workers, catalog)
    except OSError as exc:
        print(f"source audit failed: {exc}", file=sys.stderr)
        return 2
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text(markdown(report), encoding="utf-8")
    print(json.dumps({"counts": report["counts"], "urls": len(report["checks"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
