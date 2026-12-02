# Global-Financial-Data v2.1.0 US/HK Events And Options Audit

Checked: 2026-08-13

Purpose: implement the next priority capabilities for the user's primary
markets: US and Hong Kong corporate actions, event signals, research/earnings
documents, and option chains.

## Browser-Validated Surfaces

| Capability | Market | Page | Observed data surface | Route outcome |
| --- | --- | --- | --- | --- |
| `option_chain` | US | Yahoo Finance `AAPL` options | expiry selector plus Calls/Puts tables: contract, last trade date, strike, last, Bid, Ask, volume, open interest, and IV | public-display primary; preserve its delay label and do not claim OPRA entitlement |
| `corporate_action`, `event_signal`, `research_document` | HK | HKEXnews latest publications | linked interim-results, dividend/distribution, share-issue, inside-information, board-meeting, and report notices | official-disclosure primary; filter by issuer/date/category during a task |
| `corporate_action`, `event_signal`, `research_document` | US | SEC EDGAR issuer filings | official filing identity and dated issuer-document links, including the relevant 8-K/periodic-report/exhibit route | official-disclosure primary |

## Entitlement Boundary

The official HKEX OMD-D derivatives-market product page returned HTTP 200 with
its `OMD-D` marker. It is the configured Hong Kong `option_chain` route and
remains `credentialed`: product documentation is not a current option-chain
quote. HKEX OMD-C remains the separate Hong Kong securities-book route.
When an entitled HKEX OMD-D or broker option feed is not configured, a Hong
Kong chain, real-time IV, and Greeks return `unsupported` or partial metadata.

US Yahoo option-chain data is useful for a human-facing, bounded public
observation but is not silently treated as an OPRA or broker-entitled real-time
feed. Any Greek values require an explicit source/model, assumptions, and
calculation time.

## Implemented Contracts

- `corporate_action`: 14 action types with separate announcement, effective,
  ex-, record-, and payment-date fields.
- `event_signal`: earnings, guidance, board meeting, rating/estimate change,
  filing-based holdings, unusual-volume/gap and event-status taxonomy. Signals
  are attributed evidence, not causal price explanations.
- `research_document`: document title, publisher/issuer, date, type, URL, and
  access status. The workflow does not bypass paywalls.
- `option_chain`: underlying, expiry, call/put, strike, Bid/Ask, volume, OI,
  IV, contract convention, source time, and delay metadata. Greeks require
  extra provenance.

## Focused Health Check

| Provider | Result | Interpretation |
| --- | --- | --- |
| Yahoo Finance | healthy | static health page marker found; browser options table was also confirmed |
| HKEX OMD-C | healthy | official securities-market product page and marker found; rights remain credentialed for equity-book data |
| HKEX OMD-D | healthy | official derivatives-market product page and marker found; rights remain credentialed for option chains |
| SEC EDGAR | degraded | HTTP 200 but static marker absent; browser-visible issuer filing surface remains the operational validation route |
| HKEXnews | degraded | HTTP 200 but static marker absent; browser-visible publication table remains the operational validation route |

Static marker degradation is retained as transport evidence rather than being
misclassified as a source outage. Current-data workflows must validate the
rendered result, timestamp, and entitlement again at collection time.

## Verification

```text
python global-financial-data/scripts/check_provider_manifest.py
# provider manifest check passed: 24 capabilities

python -m unittest discover -s tests -p "test_*.py" -v
# Ran 52 tests ... OK

python tools/build_release.py
python tools/check_release.py
# release check passed: 20 runtime files, ZIP verified

git diff --check
# exit 0
```

The release ZIP is `dist/global-financial-data-v2.1.0.zip`, SHA-256
`FA3A80776393AFF90B640BF230A884E98CE0B912FB687D62A91C57276DE27259`.
The pre-v2.1 exact snapshot is
`archive/documentation/history/20260813-v2-1-us-hk-event-options/pre-v2.1-core-files.zip`,
SHA-256 `55CE1DB5AFBC396FBF4C82BA00296734900A6A302FE2063ABA74A9C2C0193739`.


---

📡 Signals: [free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
