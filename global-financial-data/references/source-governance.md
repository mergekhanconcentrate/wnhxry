# Source Governance And Provider Boundaries

Use this reference when selecting a source, assigning confidence, or deciding
whether data can be used for a current snapshot, automation, or redistribution.
It separates *where a value is displayed* from *who is entitled to distribute
it*. A public web page is not automatically an API, a real-time feed, or a
redistribution licence.

## Source Classes

Assign one `source_class` to every normalized observation:

| `source_class` | Typical examples | Suitable default use | Key limitation |
| --- | --- | --- | --- |
| `official_exchange` | SSE, JPX, NSE, SGX, B3, exchange closing files | market status, official close, trading calendar, exchange statistics | may be delayed, incomplete for an index family, or not the index methodology owner |
| `official_index_owner` | S&P DJI, FTSE Russell, MSCI, Hang Seng Indexes, Nikkei | index identity, methodology, constituents, official close | current intraday display can be absent or licensed |
| `official_statistical` | FRED, World Bank, IMF DataMapper, ECB Data Portal, BIS, national statistical releases | macro, policy rates, reference FX, and revised historical series | publication time, frequency, vintage, forecast/actual status, and revision semantics differ from market quotes |
| `official_disclosure` | SEC EDGAR, CNINFO, exchange announcement systems | company filings, material announcements, official document dates | issuer identity and filing type must still be matched; the document is not a price feed |
| `licensed_vendor` | LSEG, Bloomberg, ICE, FactSet, exchange data products | entitled current data and automation | credentials, exchange entitlement, and redistribution terms are plan-specific |
| `broker_api` | Interactive Brokers, Alpaca, Korea Investment | account-entitled streaming or delayed quotes | feed coverage and rights depend on account and exchange subscriptions |
| `public_display` | rendered exchange pages, TradingView, Investing.com, Yahoo Finance | human-readable discovery, low-frequency snapshot, cross-check | do not promote an undocumented backing endpoint to a production API |
| `open_source_adapter` | official client libraries and maintained research packages | structured history, metadata, optional provider integration | package licence does not grant rights to underlying data; adapter can break |
| `derived` | ETF proxy, constituent aggregation, heatmap interpretation | explicitly labelled analytical signal | not a replacement for the underlying cash index or official sector series |

`source_class` is not a quality score. For example, an official exchange may
be the best authority for a close but a poor intraday source for an index owned
by another organization. An official statistical publisher is authoritative
for its series definition and vintage, not for an executable market quote.

## Selection Policy

1. Identify the instrument owner and the requested use: current observation,
   official close, history, constituent metadata, sector breadth, or context.
2. For automated or materially time-sensitive output, prefer an entitled
   `licensed_vendor` or `broker_api`, with the exact exchange/feed entitlement
   recorded. A public page is the fallback, not a silent equivalent.
3. For public-web snapshots, use one timestamped `public_display` or local
   primary source and one meaningfully different confirmation when practical.
4. Use `official_exchange` or `official_index_owner` to verify identity,
   session state, methodology, and final close. Do not assume it supplies the
   freshest intraday observation.
5. Use `derived` records only in a separate, labelled section. Never blend
   them into cash-index rankings.
6. If source lineage is unknown, call the result a cross-check rather than an
   independent confirmation.

## Provenance Fields

In addition to the canonical fields in `methodology.md`, collect these fields
whenever the source exposes them:

| Field | Meaning |
| --- | --- |
| `source_class` | One class from the table above |
| `source_name` | Publisher or provider actually shown on the page/feed |
| `source_chain` | Ordered known lineage, for example `["TradingView", "exchange delay unknown"]` |
| `rights_status` | `unknown`, `public_display_only`, `terms_reviewed`, `credentialed`, or `non_redistributable` |
| `entitlement_note` | Plan/feed/exchange restriction, redacted and concise |
| `delay_label_raw` | Exact display text for a delay or real-time claim |
| `capture_method` | `rendered_table`, `official_download`, `documented_api`, `adapter`, or `derived` |

Keep an unknown value unknown. Do not infer a feed's licensing status from a
site's branding, a repository licence, or the fact that the page is publicly
visible.

## Operational Guardrails

- Maintain separate manifests for public display sources and credentialed
  providers. Credentials, account names, subscription IDs, and cookies never
  belong in the Skill, a snapshot, or a handoff.
- A provider can be a primary source only for the exact instruments and delay
  profile it is entitled to serve. The same provider may be a fallback for
  another market.
- Re-check terms, delay labels, robot/access restrictions, and page reachability
  before a new production workflow or redistribution use. Stop on a CAPTCHA,
  login requirement, or explicit access denial; switch source rather than
  bypassing controls.
- Prefer documented APIs and official downloads for repeatable automation.
  Treat browser extraction as an observation layer with graceful fallbacks.
- Treat Level 2, five-level, and ten-level books as exchange- or
  broker-entitled data. A public best Bid/Ask is top-of-book only and cannot
  be relabelled as depth; retain the actual returned level count and book
  scope.
- Preserve the exact source URL and capture time even after a record is merged
  or normalized.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
