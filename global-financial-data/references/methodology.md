# Collection And Validation Methodology

Use this reference when normalizing quotes, deciding freshness, comparing sources, or deriving sector signals.

## 1. Preflight The Market Session

For every requested market, determine before collecting values:

- exchange or index owner;
- market timezone and current local date;
- regular, pre-open, post-close, auction, halted, holiday, or unknown status;
- latest valid trading date and previous-close date;
- whether the requested instrument is a cash index, future, ETF, official sector index, provider basket, or derived signal.

Never describe the latest available close as today's live move when the market is closed. Use an absolute date and local market time when the user could confuse calendar dates across timezones.

## 2. Canonical Snapshot Contract

A snapshot is either a JSON array of records or an object with a `records` array. Preserve the source's raw labels in `notes` when normalization is uncertain.

Required fields:

| Field | Meaning |
| --- | --- |
| `instrument_id` | Stable internal identifier, such as `JP:NIKKEI_225` or `US:SECTOR:TECH_ETF_PROXY` |
| `name` | Human-readable instrument name |
| `market` | Market or region code |
| `asset_type` | `cash_index`, `security_quote`, `future`, `official_sector_index`, `provider_sector_basket`, `etf_proxy`, `constituent_aggregate`, `heatmap_visual`, `macro_series`, `yield`, `fx_reference`, `commodity`, or `volatility_index` |
| `value` | Current or last reported numeric value |
| `change_pct` | Percentage move relative to the stated reference close |
| `market_time` | Source data timestamp with timezone, or null when unavailable |
| `captured_at` | Capture timestamp with timezone |
| `market_status` | `open`, `preopen`, `auction`, `postclose`, `closed`, `halted`, `holiday`, or `unknown` |
| `delay_status` | `realtime_claimed`, `delayed`, `derived`, `end_of_day`, `stale`, or `unknown` |
| `delay_minutes` | Published or reliably calculated delay, otherwise null |
| `source_url` | Exact page URL used for this observation |
| `source_role` | Role from source-catalog.md |
| `confidence` | Numeric 0 to 1 after validation |

Recommended fields:

`symbol`, `exchange`, `country`, `currency`, `unit`, `change`, `previous_close`, `previous_close_date`, `session_date`, `source_exchange`, `source_class`, `source_chain`, `capture_method`, `rights_status`, `entitlement_note`, `delay_label_raw`, `source_name`, `source_instrument_id`, `proxy_for`, `derivation_method`, `weight_method`, `constituent_count`, `origin_skill`, and `notes`.

For security-specific capability payloads, retain `interval`, `adjustment`,
`price_basis`, `indicator`, `window`, `levels_requested`, `levels_returned`,
`book_scope`, `market_cap_basis`, `pe_basis`, `pb_basis`, `nav`, and
`entitlement_required` where applicable. These payloads are specified in
`security-market-data.md`; do not coerce bars or depth arrays into one scalar
snapshot record.

For delegated or machine-to-machine results, prefer an envelope with `contract_version`, `schema_version`, `request_id`, `provider`, `status`, `fallback_used`, `warnings`, `errors`, `side_effects`, and `records`. `capabilities` and `source_attempts` are optional extensions defined in `architecture.md`. The validator checks envelope fields when they are present. A plain array remains valid for manually collected snapshots.

This release natively supports `contract_version=global-a-share/1.0` and `schema_version=1`. A different `global-a-share/1.x` contract is a same-major partial merge: accept only the core fields whose meanings remain explicit and preserve a compatibility warning. Reject another contract family, another major version, or an unsupported schema version. The provider Skill's own release version is informational and is never required to match this Skill's release version.

Do not overwrite `market_time` with `captured_at`. Do not discard the original timestamp or source when merging results from another skill.

### Cross-Asset Extension

Use `macro_series`, `yield`, `fx_reference`, `commodity`, and
`volatility_index` only for observations outside the core equity snapshot.
They still require the canonical timestamp, source, delay, and confidence
fields. Add the following fields where relevant:

`series_id`, `frequency`, `observation_date`, `release_time`, `vintage_date`,
`revision_status`, `tenor`, `quote_convention`, `contract_code`, `expiry`, and
`settlement_reference`.

Never compare a macro release, reference FX fixing, commodity future, and cash
equity index in a single performance ranking. Report their type, reference
period, and whether the value is an actual, estimate, fixing, last trade, or
settlement.

For a `policy_rate` capability, emit a `yield` asset type with `series_id` or
the official rate name, `effective_date`, `rate_type=policy_rate`, and the
policy authority. A policy rate is not a bond yield; preserve the rate's
effective date and any announced forward guidance separately in `notes`.

## 3. Freshness Assessment

Assess freshness per page, instrument, exchange, and session. Do not label an entire website real-time or delayed.

1. Save the displayed delay label exactly in `delay_label_raw`.
2. Parse the source data time into `market_time` when available.
3. Compute `observed_age_minutes = captured_at - market_time` only after timezone normalization.
4. Compare observed age with the published delay and expected refresh interval.
5. Mark `stale` when the record is older than the market-specific tolerance, not merely because another site is newer.
6. Mark `unknown` when no timestamp or reliable delay semantics are visible.

A practical default stale tolerance is:

`published_delay + 2 * expected_refresh_interval`

Treat this only as a default. Auction periods, thinly traded ETFs, derived indices, market halts, and closed markets require instrument-specific interpretation.

## 4. Cross-source Validation

Only compare observations after matching all of the following:

- canonical instrument and index variant;
- currency and price unit;
- cash, future, ETF, or derived type;
- session date and previous-close date;
- market status;
- timestamps close enough for the requested use case.

Use one discovery or regional source plus one meaningfully independent confirmation where practical. Two websites using the same underlying feed do not necessarily provide independent confirmation. When feed lineage is unknown, label the second site as a cross-check rather than independent confirmation. For automated or time-sensitive workflows, prefer a documented and entitled provider; a public display page is not silently equivalent to an API feed.

When values conflict:

1. Check the timestamps and delay labels.
2. Check cash versus futures, total-return versus price index, local versus converted currency, and contract month.
3. Check the reference close and corporate-action methodology.
4. Prefer the freshest observation that matches the requested instrument and session.
5. Use official sources to verify identity, methodology, trading status, and official close; an official page is not automatically the freshest intraday quote.
6. Add a third source when the unexplained spread is material.
7. Preserve unresolved observations side by side. Never average quotes from different timestamps to hide a conflict.

Treat `empty`, `blocked`, `denied`, `rate_limited`, `timeout`, and
`parse_error` as collection outcomes, not as market values. Preserve the
attempt metadata and use a bounded compatible fallback; do not repeatedly call
the same blocked source within one task.

A difference of 0.05 percentage point in `change_pct` can trigger review for liquid headline indices, but it is a suggestion, not a universal rule. Tune it for volatility, source refresh rate, and instrument type.

## 5. Confidence Bands

Use numeric confidence for machine output and a band for the narrative:

| Band | Typical conditions |
| --- | --- |
| High, 0.85-1.00 | Timestamp-aligned primary observation plus independent confirmation; identity and session are clear |
| Medium, 0.60-0.84 | One reliable current source, or small explained differences between sources |
| Low, 0.30-0.59 | Missing timestamp, proxy measure, partial coverage, or unresolved but bounded conflict |
| Unverified, 0-0.29 | Visual inference only, stale/unknown session, or contradictory observations |

Do not mechanically award high confidence merely because a URL belongs to an exchange. Explain the reason for low or unverified output.

## 6. Sector Measurement Hierarchy

Keep each measure type explicit. Do not combine unlike measures in one ranking without labels.

1. `official_sector_index`: official exchange or index-owner sector series.
2. `provider_sector_basket`: a published provider grouping with visible constituents or methodology.
3. `etf_proxy`: a traded fund used as a proxy for a sector.
4. `constituent_aggregate`: a computed measure from a defined constituent universe.
5. `heatmap_visual`: a qualitative or semi-quantitative visual signal. Create a structured record only when the page exposes a numeric metric or tooltip value; otherwise keep the observation in narrative notes with low or unverified confidence.

For US sector proxies, common examples include XLK, XLF, XLE, XLV, XLI, XLC, XLY, XLP, XLU, XLRE, and XLB. SOXX or SMH can proxy semiconductors. Record `proxy_for`, fund currency, session, tracking caveats, and whether pre-market prices are included.

ETF proxies can diverge from sector indices because of fees, concentration, constituent selection, tracking error, liquidity, and extended-hours trading. They are fallback indicators, not replacements for official sector indices.

## 7. Constituent Aggregation

Freeze the constituent and weight snapshot used for each calculation. State missing-value and suspended-security treatment.

Equal-weight sector return:

`R_equal = sum(r_i) / N_valid`

Capitalization-weighted sector return:

`R_cap = sum(w_i * r_i) / sum(w_i)`

Breadth metrics:

- advancers, decliners, unchanged, and unavailable;
- advance ratio = advancers / valid constituents;
- net breadth = advancers - decliners;
- median return and return dispersion;
- top-5 contribution share when weights are known;
- relative return = sector return - chosen market benchmark return.

Do not call price-and-volume-derived calculations "net capital inflow" unless the source provides a documented buy/sell classification methodology. Provider money-flow fields are provider-specific observations.

## 8. Futures Context

Use equity index futures for pre-open, overnight, and cross-session risk context. Store contract code, expiry, trading session, settlement reference, and `proxy_for`.

- CME equity index futures can provide S&P 500, Nasdaq-100, Dow, and Russell context.
- VIX futures trade on Cboe Futures Exchange, not CME.
- Futures changes must not replace cash-index changes in the same column or ranking.

## 9. Browser Failure Handling

Expect cookie dialogs, region redirects, 403/429/503 responses, virtualized tables, lazy loading, URL fragments, login walls, and canvas heatmaps.

- Wait until row count and visible timestamp are stable across two checks.
- Prefer semantic tables or rendered text over pixel interpretation.
- Distinguish a static transport failure from a browser access failure. When a
  rendered browser page is usable, retain the static failure as diagnostic
  evidence and continue with the page; change to a compatible fallback only
  after a browser-visible denial, challenge, missing required content, or
  extraction failure.
- Do not bypass authentication, CAPTCHA, paywalls, or rate limits.
- Do not promote an undocumented internal endpoint to a stable production API without explicit maintenance ownership and a fallback.

## 10. Reporting Order

Return:

1. a short market summary;
2. a normalized index table;
3. a sector table with measurement type;
4. freshness, conflicts, proxies, and missing coverage;
5. exact source URLs and capture times.

Report gaps rather than inventing values.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
