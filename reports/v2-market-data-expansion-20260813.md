# Global-Financial-Data v2.0.0 Market-Data Expansion Audit

Checked: 2026-08-13

Purpose: add the US and Hong Kong daily security-data workflow requested for
K-line/OHLCV, MA5/MA10/MA20, five-level depth, PE/PB/market cap, ETFs, and
index context without overstating public-display entitlements.

## Confirmed Public Display Surfaces

| Scope | Page | Observed surface | v2 route |
| --- | --- | --- | --- |
| US equity | Yahoo Finance `AAPL` quote | Chart, Bid, Ask, Market Cap (intraday), PE Ratio (TTM), Price/Book (mrq) | `price_bars`, `security_valuation`, `security_quote` |
| HK equity | Yahoo Finance `0700.HK` quote | Chart, Bid, Ask, Market Cap (intraday), PE Ratio (TTM), Price/Book (mrq) | `price_bars`, `security_valuation`, `security_quote` fallback |
| HK equity | AASTOCKS `00700` quick quote | Market Cap, P/E Ratio, and a page-specific statement that HK real-time basic prices are supplied by HKEX | `security_quote`, `security_valuation`, `etf_quote` |
| US/HK ETF | Instrument-specific Yahoo or AASTOCKS quote page | Exchange-qualified traded-fund quote fields when exposed | `etf_quote` |

The two Yahoo observations were browser-rendered successfully in this audit.
The static health probe later timed out during TLS setup for Yahoo, so it is
recorded as a transport-specific `NETWORK_ERROR`, not a finding that the
browser display is unusable.

## Entitled Depth Routes

| Scope | Product route | Validation | v2 behavior |
| --- | --- | --- | --- |
| US | Nasdaq TotalView | Official product health page returned HTTP 200 with `TotalView` marker | Primary for `quote_depth`; rights status `credentialed` |
| Hong Kong | HKEX OMD-C | Official product health page returned HTTP 200 with `OMD-C` marker | Primary for `quote_depth`; rights status `credentialed` |

Neither product is treated as a free public depth API. Without entitlement,
the workflow may return a visible best Bid/Ask as `levels_returned=1`, but a
five- or ten-level request is partial or unsupported. It never manufactures
levels 2 through 10.

## Capability Outcome

- `price_bars`: routable for US and HK through timestamped public displays;
  preserve interval, adjustment, timezone, and source timestamp.
- `technical_indicators`: local deterministic derivation from validated bars;
  default MA5/10/20 is SMA over daily adjusted close and is intentionally not
  a remote provider route.
- `quote_depth`: routable to entitled Nasdaq TotalView or HKEX OMD-C, with an
  explicit top-of-book degradation contract.
- `security_valuation`: routable through AASTOCKS/Yahoo/instrument pages with
  PE basis, PB basis, market-cap basis, currency, and as-of information.
- `etf_quote`: routable through instrument-specific AASTOCKS/Yahoo displays;
  ETF price, NAV, and underlying-index values remain separate.

## Verification

```text
python global-financial-data/scripts/check_provider_manifest.py
# provider manifest check passed: 20 capabilities

python -m unittest discover -s tests -p "test_*.py" -v
# Ran 50 tests ... OK

python tools/build_release.py
python tools/check_release.py
# release check passed: 19 runtime files, ZIP verified

git diff --check
# exit 0
```

The v2 release ZIP is reproducible from the runtime source tree at
`dist/global-financial-data-v2.0.0.zip`. The exact v1 pre-change state is
recoverable from
`archive/documentation/history/20260813-v2-market-data-expansion/pre-v2-core-files.zip`
(SHA-256 `0C246F02B8C222C606A1ACB2FC1C7895AEDCCF6A4B2B01F7ADCF1F7ABB201588`).
