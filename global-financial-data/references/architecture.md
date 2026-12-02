# Architecture, Routing, And Provider Contract

This Skill is an orchestrator, not a single global scraper. Its design should
borrow the useful parts of `a-stock-data`—capability layers, explicit routing,
source fallbacks, throttling, and observable failures—without copying its
China-specific adapters or turning every provider into a mandatory dependency.

## Four Planes

```text
Intent plane     request -> capability -> scope -> freshness / rights policy
Data plane       route -> adapter -> primary / fallback attempts -> raw result
Quality plane    identity -> normalize -> freshness -> cross-source -> confidence
Evidence plane   lineage -> warnings / conflicts -> auditable report / snapshot
```

The host Agent owns the intent plane and final synthesis. Provider adapters own
only the data-plane call they are assigned. The quality and evidence planes
remain centralized so records from China, the Americas, Europe, and cross-asset
sources remain comparable.

`official_statistical` is a distinct source class for official macro, rate,
reference-FX, and revised historical releases. It is not interchangeable with
an `official_exchange` quote or an `official_index_owner` index value.

## Capability Routing Matrix

Select one capability family before selecting a URL or adapter. A request may
contain several families, but each family gets its own primary and fallback
plan.

| Capability | Core output | Typical primary | Fallback policy | Never silently substitute |
| --- | --- | --- | --- | --- |
| `headline_index` | cash index value and move | local exchange/index-owner display or entitled feed | global discovery page, then official close | futures, ETF, or converted-currency proxy |
| `sector_breadth` | sector return, advancers/decliners, dispersion | official sector index or documented provider basket | second provider basket with taxonomy label | heatmap color as numeric return |
| `market_status` | session, holiday, halt, close state | exchange calendar/status | regional public display | page freshness inferred from capture time alone |
| `cross_asset_context` | rates, FX, commodity, volatility | official statistical/API source | documented public display | mixing fixing, last trade, and settlement |
| `macro_series` | period-labelled economic observation or forecast | official statistical publisher/API | second official statistical publisher with a compatible definition | a forecast, nowcast, or proxy as an actual release |
| `fx_reference` | official currency reference rate/fixing | central bank or BIS statistical series | second official reference series with the same convention | a tradable spot quote, future, or ETF proxy |
| `policy_rate` | named central-bank policy rate and effective date | central bank/BIS/FRED statistical series | second official statistical series | government-bond yield or a generic money-market rate |
| `constituent_metadata` | identity, members, weights, methodology | index owner or exchange | maintained adapter | inferred membership from a heatmap |
| `china_enrichment` | A-share specialist fields | one aggregated `a-stock-data` request | official SSE/SZSE/BSE/CNInfo or catalog fallback | duplicate parallel Eastmoney collection |
| `security_quote` | an identified listed security's price, move, market state, and delay | local exchange or timestamped security page | compatible public display with exchange/symbol retained | a bare ticker, an index, or an inferred real-time label |
| `market_news` | attributed market or issuer headlines | named publisher page | second named publisher/aggregation page | a headline as proof of causality or an unverified event |
| `filing_disclosure` | official filing or exchange announcement | regulator, official disclosure system, or exchange | an explicit issuer-relations link to the same document | an article or aggregation page as the authoritative filing |
| `financial_statement` | period-labelled income statement, balance sheet, cash flow, or selected filing figure | official filing/disclosure document | named aggregation display, labelled as convenience data | mixing periods, currencies, or adjusted/non-GAAP figures without disclosure |
| `analyst_estimate` | attributed consensus/rating/target/forecast | named estimates display | a second named display with period/coverage retained | investment advice or a fact about future performance |
| `price_bars` | identified OHLCV/K-line bars with interval and adjustment | timestamped chart/history or entitled feed | compatible public chart/history | chart pixels, a line, or a different interval/adjustment |
| `technical_indicators` | explicitly parameterized MA/technical series | deterministic derivation from validated bars | entitled indicator feed with convention retained | a visually inferred or unlabeled chart overlay |
| `quote_depth` | requested bid/ask levels, sizes, and book scope | free venue/top-of-book display | optional entitled exchange/broker depth upgrade | top-of-book presented as five/ten levels or synthetic depth |
| `security_valuation` | PE/PB basis and market-cap value/currency/as-of | entitled fundamentals or a named security-statistics page | compatible public display | unlabelled or mixed trailing/forward valuation fields |
| `etf_quote` | identified ETF last price/NAV type and session | exchange or timestamped ETF page | compatible public display | ETF as cash index or proxy as official sector index |
| `corporate_action` | dated dividend, split, repurchase, issuance, merger, halt, or related issuer action | official filing/disclosure | named issuer/exchange display | an announcement as an effective/completed action |
| `event_signal` | typed and dated earnings, guidance, rating, holding, or unusual-volume event | official disclosure, entitled provider, or explicit derivation | named public display with evidence | causal price attribution or unlabelled provider signal |
| `research_document` | attributable research, earnings, presentation, release, or transcript metadata/document | issuer, official filing, or entitled publisher | named public source with access state | a paywalled/unavailable document as collected |
| `option_chain` | underlying-specific calls/puts, expiry, strike, quote, OI, IV and source time | named free public chain display | optional entitled exchange/broker upgrade | catalog page as a current chain or unlabelled Greeks |
| `source_audit` | availability, delay, lineage, terms | source governance checks | alternate source class | treating two pages with the same feed as independent |

## Adapter Contract And Provider Envelope

Every adapter—browser, documented API, official download, or open-source
client—must be treated as a replaceable implementation behind this contract:

1. **Input:** `request_id`, capability, normalized scope, `as_of`, freshness
   requirement, rights policy, and `allow_fallback`.
2. **Output:** records compatible with `methodology.md`, plus adapter identity,
   source class, raw delay label, capture method, and warnings.
3. **Failure:** return a typed status (`empty`, `stale`, `blocked`, `denied`,
   `rate_limited`, `timeout`, `parse_error`, or `unsupported`) rather than an
   empty successful result.
4. **Lineage:** retain the exact URL or series ID, attempt order, timestamps,
   and whether a fallback was used.
5. **Side effects:** default to no file writes; if a provider maintains a
   local history cache, report that explicitly in the envelope.

An adapter must not call the orchestrator back, silently alter the requested
instrument, or hide a provider error by returning an empty list.

## Access Policy

Every capability has a free default route. It may be a delayed public display,
official disclosure/download, venue-limited top-of-book, or deterministic
local derivation; it must never require a credential or paid entitlement.
Return the free routes in `providers`. Put paid/account-connected sources in
`authorized_upgrades`, with `requires_user_authorization=true`, and use them
only after the user explicitly configures the relevant entitlement. See
`free-and-authorized-access.md` for the precise US/HK matrix.

The canonical record contract remains in `methodology.md`. For delegated or
machine-to-machine results, use this optional envelope extension. The
China-specialist contract and compatibility rules live only in
`a-stock-data-integration.md`:

```json
{
  "contract_version": "provider-envelope/1.0",
  "schema_version": 1,
  "request_id": "opaque-request-id",
  "provider": {"skill": "provider-skill", "version": "installed-revision"},
  "status": "success",
  "fallback_used": false,
  "warnings": [],
  "errors": [],
  "side_effects": [],
  "capabilities": ["headline_index"],
  "source_attempts": [],
  "records": []
}
```

`capabilities` uses the routing labels in this file. `source_attempts` is an
ordered list of redacted attempts. Existing providers may omit these optional
fields; absence means “not reported”, not “none occurred”.

Envelope status means: `success` returned usable records without provider
errors; `partial` has explicit gaps; `failed` has no usable records. Set
`fallback_used=true` whenever a compatible alternate supplied the observation
after a primary failure, stale result, block, or rights mismatch. Preserve the
failed attempt and the successful fallback.

Allowed attempt statuses are `success`, `empty`, `stale`, `blocked`, `denied`,
`rate_limited`, `timeout`, `parse_error`, and `unsupported`. Suggested stable
error codes include `HTTP_403`, `CAPTCHA`, `LOGIN_REQUIRED`, `TIMEOUT`,
`EMPTY_TABLE`, `IDENTITY_MISMATCH`, and `UNKNOWN`. Never put credentials,
cookies, full authorization headers, or private URLs in an attempt record.

## Fallback State Machine

Use one bounded attempt per provider/capability/scope unless the source's
documented retry policy says otherwise:

```text
healthy -> transient_failure -> retry_once -> healthy
healthy -> stale_or_empty -> fallback_candidate
healthy -> 403 / CAPTCHA / login / denial -> blocked -> cooldown
healthy -> repeated timeout / 429 -> rate_limited -> cooldown
fallback_candidate -> verified fallback -> degraded_success
fallback_candidate -> no compatible fallback -> unavailable
```

- Retry only transient transport failures, timeouts, and documented 429/5xx
  responses, with bounded exponential backoff and a request budget.
- Do not retry CAPTCHA, login walls, 403 denial, or malformed identity; switch
  source and preserve the reason.
- A fallback is compatible only when instrument identity, session, unit,
  reference close, and measure type match. Otherwise return a partial result
  with the mismatch visible.
- After repeated failures, place the source in cooldown for the current task;
  do not create a retry storm across markets.

## Cache And Metadata Tiers

Borrow the upstream's practical caching idea, but separate cache classes:

| Tier | Cache | Safe contents | Freshness rule |
| --- | --- | --- | --- |
| `reference` | long-lived metadata | exchange codes, time zones, calendars, index taxonomy, series IDs | invalidate on methodology or calendar change |
| `session` | current-task observations | rendered rows, source timestamps, delay labels, attempt log | never reuse as current without rechecking age |
| `history` | append-only derived history | normalized records plus lineage and vintage | preserve revisions; do not overwrite an old observation |
| `credentialed` | host-managed provider state | tokens, cookies, entitlements | never serialize into snapshots, logs, or Skill files |

Cache keys must include provider, instrument variant, session date, measure
type, currency/unit, and adjustment. A cache hit is evidence of an older
observation, not proof that the source is currently reachable.

## Quality Gates

Before a record reaches the final report, apply these gates in order:

1. **Identity:** instrument, market, owner, variant, unit, and session match.
2. **Transport:** source returned a non-empty, parseable observation.
3. **Freshness:** timestamp and delay semantics are known or explicitly
   unknown; stale data is labelled, never upgraded.
4. **Agreement:** compare only aligned observations; preserve conflicts.
5. **Rights:** mark public-display-only, credentialed, terms-reviewed, or
   unknown use status.
6. **Confidence:** confidence reflects the weakest material gate; a source's
   official branding cannot override missing timestamps or unresolved identity.

## Observability Minimum

For each request, preserve a compact attempt record with:

`request_id`, `capability`, `scope`, `adapter_id`, `source_url`, `source_class`,
`started_at`, `finished_at`, `status`, `http_status` (if available),
`fallback_rank`, `rows_seen`, `market_time_seen`, `delay_label_raw`, and
`error_code`.

Redact credentials and cookies. These attempt records make source outages,
silent empty responses, stale fallbacks, and repeated rate limiting diagnosable
without exposing sensitive requests.

## Region Adapter Definition

An entry under `regional_adapters` in `provider-manifest.json` is a routing
profile, not a scraper implementation. It must declare one or more region
codes, covered capability families, and ordered `primary`/`fallback` provider
IDs that exist in the same manifest. `resolve_provider_route.py` turns the
profile into an ordered plan. Collection remains host- or browser-dependent
and must emit the attempt envelope above, so adding a market does not require a
rewrite of the orchestrator.

## Health Check Contract

`healthcheck_providers.py` performs bounded, read-only transport/content
checks. It does not assert that a market value is current. `healthy` means the
configured URL returned an expected status and a content marker; `degraded`
means status or marker drift; `blocked` covers login, CAPTCHA, or 401/403;
`stale` is reserved for a timestamp-aware probe; and `unavailable` covers
timeout, DNS, and other transport failures.

Transport checks and rendered-browser checks are separate evidence types. A
static TLS handshake failure, 403 response, or empty HTML body can coexist
with a usable JavaScript page in a normal browser session. Record both
attempts. For a public-display source, a browser page with meaningful rendered
content and no access challenge establishes `browser_reachable`; it does not
establish quote freshness, extraction completeness, or redistribution rights.
Reserve `browser_blocked` for a visible CAPTCHA, bot-control interstitial,
login wall that prevents the required content, or explicit access denial.


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
