---
name: global-financial-data
description: Orchestrate, normalize, cross-check, and analyze global equity, macroeconomic, policy-rate, and reference-FX data alongside individual-security quotes, attributed market news, official disclosures, financial statements, and analyst estimates. Use for country or regional snapshots, cross-market comparisons, macro/FX context, source and freshness audits, and mainland-China market analysis that needs a normalized final report. When mainland China is one component, coordinate a separately installed a-stock-data skill. Do not use for China-only specialist bars, order books, tick data, adjustments, screening, or provider-specific signals unless they are part of a broader market analysis.
---

# Global Financial Data

Collect public-web market observations without presenting delayed data as real time. Prefer rendered tables, preserve source timestamps, and separate numeric evidence from heatmap interpretation.

## Load References

Read only the references needed for the task:

- Read `references/source-catalog.md` to select exact URLs and regional fallbacks.
- Read `references/provider-manifest.json` for the capability-to-source-class matrix before routing a new adapter or fallback.
- Read `references/architecture.md` when routing a multi-capability request, designing an adapter, handling a source failure, deciding cache/attempt behavior, or consuming/emitting a provider envelope.
- Read `references/source-governance.md` when a source is selected for automation, when terms/delay/redistribution matter, or when distinguishing an official source from a display source.
- Read `references/free-and-authorized-access.md` when selecting any capability source. Free public routes are mandatory defaults; paid/account-entitled sources are explicit opt-in upgrades.
- Read `references/browser-audit.md` when a static probe disagrees with a rendered browser, or when validating dynamic/redirected/challenge-protected pages.
- Read `references/methodology.md` to normalize records, evaluate freshness, calculate confidence, or derive sector breadth.
- Read `references/a-stock-data-integration.md` only when mainland China is in scope or explicit dual-Skill coordination is requested.
- Read `references/open-source-adapters.md` when selecting or evaluating reusable Japan, Korea, or United States data projects.
- Read `references/information-sources.md` for individual security quotes, market news, official filings, financial statements, or analyst estimates.

## Route Before Collecting

Use this Skill as the top-level orchestrator for market-level, multi-market, comparison, linkage, breadth, sector, heatmap, freshness, or source-audit tasks. For a China market-level request, delegate one aggregated collection request to `a-stock-data`, then normalize and analyze the result here.

Route a narrow China specialist request directly to `a-stock-data` when the main subject is bars, order book, tick data, adjustment, research report, specialist fundamentals, screening, Dragon-Tiger List, margin data, limit-up pool, money flow, or another provider-specific field. For a normal China quote, news, disclosure, or financial-statement request, use the capability route below; invoke `a-stock-data` only when the request also needs specialist A-share fields. A conceptual question that needs no current data normally needs neither Skill.

Every capability must start with the free public/default route. A free result
may be delayed, venue-limited, top-of-book only, or lack premium fields, but
must preserve those limitations. Use credentialed exchange, broker, or vendor
sources only from the separately returned `authorized_upgrades` list after the
user explicitly configures access; never make payment/credentials a hidden
prerequisite for the basic Skill workflow.

If this Skill was explicitly invoked for a narrow China specialist request, fast-route it to `a-stock-data` without opening global discovery pages. The host Agent performs Skill invocation; this Skill does not import another Skill as code.

Classify every requested output as one of: `headline_index`, `sector_breadth`,
`market_status`, `cross_asset_context`, `macro_series`, `fx_reference`,
`policy_rate`, `constituent_metadata`,
`china_enrichment`, `security_quote`, `market_news`, `filing_disclosure`,
`analyst_estimate`, `financial_statement`, `price_bars`,
`technical_indicators`, `quote_depth`, `security_valuation`, `etf_quote`, or
`corporate_action`, `event_signal`, `research_document`, `option_chain`, or
`source_audit`. Plan primary and fallback sources per
capability rather than per web page. Do not use one provider's successful
result for a different capability unless its coverage, freshness, and rights
are explicitly compatible.

## Follow The Collection Workflow

1. Define the requested markets, instruments, sectors, observation time, and acceptable delay.
2. Determine each market's local time, trading session, holiday status, and whether it is open, closed, pre-market, or after-hours.
3. For global, multi-market, market-overview, or cross-market tasks, open at least one global discovery source and use a second when coverage, timestamps, or values need cross-checking. Skip this step for a fast-routed China specialist task or a single-market task that does not need global context:
   - `https://www.investing.com/indices/world-indices`
   - `https://www.tradingview.com/markets/indices/quotes-all/`
4. Extract rendered values, not search-result snippets. Before accepting a
   page, assign the `data_surface_type` and `role_match` defined in
   `references/browser-audit.md`. A successful page load alone is not a
   successful market-data attempt. Capture the page-displayed time when
   available.
5. Record every source attempt as `success`, `empty`, `stale`, `blocked`, `denied`, `rate_limited`, `timeout`, `parse_error`, or `unsupported`. Mark missing, stale, closed-market, and conflicting records before opening regional sources.
6. Use the regional primary source from `references/source-catalog.md`; use official exchange pages for timestamp, definition, constituent, and closing-value verification.
7. Collect sector data from semantic tables. Use heatmaps only to identify concentration, leadership, and visual anomalies.
8. Resolve conflicts using the rules below and retain every contributing source.
9. Report values with market time, capture time, delay status, market status, source URL, source class, and confidence.

For `market_news`, `filing_disclosure`, `financial_statement`, and `analyst_estimate`, use the
information-item shapes in `references/information-sources.md`, not the
numeric snapshot schema. Preserve publisher/issuer, publication time, URL, and
document/estimate metadata. Never turn a headline, analyst rating, or target
price into a factual causal claim or investment recommendation.

For K-line/OHLCV, MA5/MA10/MA20, quote depth, PE/PB/market cap, or ETF quote
requests, read `references/security-market-data.md`. Derive MA values from
validated bars with a stated interval, adjustment, price basis, and timezone.
Route a five- or ten-level book only to an exchange-entitled or broker feed;
visible public Bid/Ask is depth=1 and is a partial result, never five levels.

For US/Hong Kong company actions, event signals, earnings materials, research
documents, or option chains, read `references/corporate-events-and-options.md`.
Use SEC EDGAR and HKEXnews for authoritative issuer events. A US public option
display may provide a delayed/incomplete chain; a full Hong Kong chain and all
Greeks require an entitled HKEX or broker feed. Never infer causal price moves
or bypass paywalls for research material.

For `macro_series`, `fx_reference`, and `policy_rate`, use the official-statistical routes in
`provider-manifest.json`. Label each observation with its series ID, observation date,
frequency, unit, vintage/revision status, and whether it is actual or forecast. `fx_reference`
means an official reference/fixing series, not a tradable spot quote; do not imply executable
or real-time FX pricing without an entitled quote feed.

Use a bounded primary-to-fallback state machine. Retry only transient timeouts,
transport failures, and documented 429/5xx responses once with backoff. Do not
retry CAPTCHA, login walls, 403 denial, malformed identity, or repeated empty
tables; put that source in task-local cooldown and switch to a compatible
fallback. A fallback must retain its own source, time, measure type, and
degraded status.

For a current or latest request, browse the live pages during the task. Never answer from memorized quotes. Before a scheduled or repeated workflow, optionally run `scripts/healthcheck_providers.py <provider-id> --json` and retain its output as source-audit evidence; a healthy transport check is not a real-time guarantee. When a static probe and a rendered browser disagree, use the browser result for public-page availability, preserve both attempt records, and diagnose the static result as TLS, session, bot-control, redirect, or transport-specific rather than calling the page unavailable.

## Prefer Stable Extraction Surfaces

Use this extraction order:

1. Semantic HTML table with visible values and time.
2. Rendered JavaScript table after rows and timestamp stabilize.
3. Accessible text or list after dynamic loading.
4. Official download or documented public endpoint.
5. Undocumented internal endpoint only as a replaceable adapter with a visible-page fallback; never treat it as a stable production API.
6. SVG or canvas heatmap only for visual interpretation, never as the sole numeric source.

Do not promote a publisher homepage, an index-methodology page, or API
documentation to a numeric source merely because it is reachable. Such pages
are useful only for their catalogued `official_verify` or `optional_api` role.
For an `optional_api`, a real endpoint call with permitted credentials and a
validated response is a separate source attempt; documentation is not a quote.

Wait until the row count is unchanged across two rendered observations. If a page timestamp exists, wait for it to stabilize too. If no timestamp appears after two checks 5-10 seconds apart, either switch to a timestamped fallback or accept the record with `market_time=null` and `delay_status=unknown`; do not keep waiting indefinitely. Do not rely only on `networkidle`. Stop and switch sources on CAPTCHA, access challenge, repeated empty tables, or explicit denial; do not bypass access controls.

## Resolve Freshness And Conflicts

- Compare only the same instrument, currency, session, calculation variant, and reference close.
- Treat `market_time` and `captured_at` as different fields.
- Preserve a site's published delay. When delay is not disclosed, set it to `unknown`; do not infer zero delay.
- Prefer the freshest local-market source when timestamps are comparable.
- Prefer an official exchange for definitions, constituents, trading status, and final close, but not automatically for the fastest intraday value.
- Prefer the relevant index owner for an index family's identity, methodology, constituents, and official close; an exchange is not automatically the index owner.
- Consider a third source when two timestamp-aligned liquid headline-index observations differ by more than the task threshold; `0.05` percentage point is a review heuristic, not a universal rule. Also review observations separated by more than two observed or published refresh intervals.
- Do not average observations with materially different timestamps.
- Label unresolved conflicts and show both values.

## Distinguish Sector Measures

Identify the measure before comparing it:

- `official_sector_index`: exchange or index-provider industry index.
- `provider_sector_basket`: website-defined basket or classification.
- `etf_proxy`: liquid sector ETF used as a proxy, not the sector index itself.
- `constituent_aggregate`: equal-weighted or market-cap-weighted calculation from constituents.
- `heatmap_visual`: visual summary used for concentration and leadership only.

Do not rank these measures together without an explicit mapping. Use ETF proxies or constituent aggregation only when a direct sector index is unavailable or too stale.

## Coordinate With a-stock-data

`references/a-stock-data-integration.md` is the canonical boundary and
delegation protocol. This Skill remains the dispatcher and owns global
discovery, market-session logic, local-source routing, normalization,
cross-source validation, and final reporting. When mainland-China enrichment
is needed, send one aggregated request to `a-stock-data`, preserve its source
metadata, and merge only compatible records. It is optional: do not invoke it
for non-China coverage or mistake undocumented upstream endpoints for
official global sources.

## Emit Auditable Records

Use the schema defined in `references/methodology.md`. At minimum include:

The following object is a schema illustration only. Replace every value, timestamp, status, and URL with observations from the current task; never reuse the example as market data.

```json
{
  "records": [
    {
      "instrument_id": "JPX:TOPIX",
      "name": "TOPIX",
      "market": "JP",
      "asset_type": "cash_index",
      "value": 0.0,
      "change_pct": 0.0,
      "currency": "JPY",
      "market_time": "2000-01-03T15:00:00+09:00",
      "captured_at": "2000-01-03T15:01:00+09:00",
      "market_status": "closed",
      "delay_minutes": 1,
      "delay_status": "end_of_day",
      "source_url": "https://example.com",
      "source_role": "regional_primary",
      "source_class": "public_display",
      "confidence": 0.0
    }
  ]
}
```

For JSON snapshots, run `scripts/validate_snapshot.py <snapshot.json>` before presenting the final result when a Python runtime is available. Fix structural failures; disclose freshness or source-count warnings. If validation cannot run, state that explicitly and perform the same contract checks manually.

For provider or delegated results, use the optional envelope extension in
`references/architecture.md`. Preserve `source_attempts` and
`capabilities` when present. A provider returning an empty result, an access
failure, or a parse failure is not a successful zero-value observation.

## Runtime Compatibility

- Installing this Skill folder or its release ZIP is sufficient for the core
  Markdown workflow. It has no bundled third-party Python, Node.js, database,
  browser-driver, or native-binary dependency.
- Live public-web collection requires the host Agent to provide a usable
  rendered browser or equivalent permitted web-access capability. Without one,
  use official downloads/documented public endpoints when available and report
  reduced coverage rather than fabricating current values.
- Python is optional. Python 3.10+ and the standard library are required only
  to run the bundled validation, route, health-check, and audit scripts; the
  live collection instructions themselves do not import Python packages.
- `a-stock-data` is an optional separate Skill, not an installation dependency.
  Install it only when China-specialist A-share fields are required.
- The core workflow is host-neutral Markdown and uses paths relative to this Skill directory. Do not assume a Windows drive letter, shell, current working directory, or globally installed package.
- `agents/openai.yaml` is optional Codex interface metadata. Hosts that do not use it may ignore it and load `SKILL.md` directly.
- Cross-Skill coordination is an Agent-level operation. If the host cannot invoke another Skill from an active Skill, it may call `a-stock-data` as a separate host step and return its normalized response to this workflow; never import the other Skill as a Python module.
- If the host has no usable network or no reachable current source, do not fabricate a current snapshot: return `status=current_data_unavailable`, list the affected markets and attempted source classes, and analyze user-supplied data only when its timestamp and provenance are preserved.
- Use UTF-8 when reading or writing snapshots. Keep credentials in the host environment and never in Skill files, delegation requests, logs, or reports.

## Apply Operational Limits

- Use modest, market-aware collection intervals; a suggested interval is not permission from a site.
- Cache stable reference metadata such as exchange codes, currencies, time zones, calendars, and sector mappings separately from session observations. A cached quote is historical evidence, not current data.
- Keep session attempt logs compact and redacted: provider, capability, source URL, status, rows/time seen, delay label, and error code. Never retain credentials, cookies, or account identifiers.
- Avoid high-frequency polling of dynamic pages and undocumented endpoints.
- Preserve source terms, delay notices, and attribution.
- Treat code licenses and upstream data rights separately. A repository license does not grant permission to redistribute third-party market data.
