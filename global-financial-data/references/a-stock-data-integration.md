# A-stock-data Integration

Use this reference when both `global-financial-data` and `a-stock-data` are installed. The designated upstream is <https://github.com/simonlin1212/a-stock-data/>. Do not pin an upstream revision as a runtime requirement; confirm the installed Skill's required capabilities at use time.

## Recommendation

Install the two skills separately. Do not copy the full a-stock-data implementation into this skill.

This skill is the global orchestrator: it selects global and regional sources, aligns sessions and timestamps, normalizes instruments, cross-checks values, computes confidence, and produces the final combined report. This document is the canonical source for the two Skills' routing boundary and delegation protocol.

a-stock-data is the China-market specialist for quotes, research, funds-flow, chips, announcements, limit-pool workflows, ETFs/options, sentiment, investor interaction, and other China-specific collection. Use only capabilities that the installed revision confirms, and preserve its provider metadata.

Keeping them separate has three benefits:

- upstream a-stock-data can be updated without rewriting the global workflow;
- China-specific endpoints and parsing changes remain isolated;
- the global skill remains usable when a-stock-data is absent.

## Capabilities Worth Reusing

Reuse these a-stock-data patterns through delegation or normalized output, rather than by pasting its code:

- China symbol and market-prefix normalization;
- fallback routing among official pages and major China quote providers;
- request throttling, retries, session reuse, and access-failure handling;
- A-share board, constituent, announcement, research, funds-flow, chip, ETF/options, limit-pool, and provider-specific signal coverage;
- official SSE, SZSE, and CNInfo fallback for identity and disclosure validation;
- source-specific field mapping knowledge.

Treat those mappings as maintainable adapters, not permanent APIs. Provider HTML, JavaScript endpoints, field positions, IPs, and anti-abuse behavior can change.

## Do Not Merge These Patterns

Do not import the following into the global skill:

- a single monolithic SKILL.md containing all executable logic;
- hard-coded service IPs or undocumented endpoints without fallbacks;
- fixed positional fields without schema and version checks;
- broad exception handling that silently returns an empty result;
- China-only identifiers used as global canonical identifiers;
- assumptions that an open-source license grants market-data redistribution rights.

The code license and the data provider's terms are separate concerns.

## Routing And Delegation Boundary

Top-level routing decides which Skill the host Agent activates first. Delegation routing applies only after this Skill is active. Use this Skill first for China market-level snapshots, sector breadth, cross-market comparisons, linkage analysis, source audits, and normalized combined reports. Route China-only individual-security, bars, filings, research, fundamentals, screening, and provider-specific data requests directly to `a-stock-data` unless they are inputs to a broader market analysis.

When this Skill is active, delegate to a-stock-data when the request includes one or more of:

- Shanghai, Shenzhen, Beijing Stock Exchange, A-shares, STAR Market, or ChiNext;
- China industry, concept, or regional boards;
- mainland individual securities and constituents;
- China announcements, research, northbound flows, or provider-specific money-flow fields.

Keep in this skill:

- global headline and regional indices;
- Hong Kong, Taiwan, Japan, Korea, India, Europe, Americas, Australia, and Southeast Asia routing;
- futures and ETF proxy context;
- global cross-source validation;
- final global ranking and quality report.

For Hong Kong instruments, this skill remains the orchestrator. a-stock-data may enrich Hong Kong quotes if its installed version supports them, but preserve the original market, source, timestamp, and instrument identity.

## Delegation Request

When invoking a-stock-data, provide a compact request containing:

`contract_version`, `request_id`, `parent_skill`, `delegation_depth`, `delegation_chain`, `capability`, `scope`, `as_of`, `markets`, `instruments`, `required_fields`, `freshness_requirement`, `adjustment`, `allow_fallback`, `allow_file_writes`, and `schema_version`.

Set `parent_skill=global-financial-data`, `delegation_depth=1`, and `delegation_chain=[global-financial-data,a-stock-data]`. Reject or stop any request whose depth exceeds one or whose chain already contains the receiving Skill. Use capability names such as `quote`, `bars`, `fundamentals`, `research`, `announcement`, `money_flow`, `chip`, `market_signal`, `limit_pool`, `etf`, `option_chain`, `ir_qa`, or `news`. Default `allow_file_writes` to false. Keep authentication values, including any iWencai key, inside the specialist skill environment and never include them in requests or reports.

Pseudocode example; replace every value for the current request:

`contract_version=global-a-share/1.0; request_id=<unique-id>; parent_skill=global-financial-data; delegation_depth=1; delegation_chain=[global-financial-data,a-stock-data]; capability=market_signal; scope=china_sector_snapshot; as_of=<current-ISO-8601-time-with-offset>; markets=[SSE,SZSE,BSE]; required_fields=[value,change_pct,market_time,source_url]; freshness_requirement=intraday_best_public; adjustment=none; allow_fallback=true; allow_file_writes=false; schema_version=1`

Ask it to return records compatible with the contract in methodology.md. Ask it to include `source_class`, `source_name`, `delay_label_raw`, and any known provider lineage when available. Add:

`origin_skill: a-stock-data`

Ask the response to include `status`, `provider.skill`, `provider.version`, `fallback_used`, `warnings`, `errors`, and `side_effects`. When available, also preserve `capabilities` and redacted `source_attempts` from `architecture.md`; their absence is allowed for compatibility. Percent values use `1.23` to mean `1.23%`; currencies use ISO 4217; timestamps include a UTC offset; every amount or share count declares its unit; unknown delay remains null/unknown. For bars, state `adjustment=none|qfq|hfq` explicitly.

Do not require a-stock-data to discard its raw source labels. Store unusual or provider-specific fields in `notes` or a separate `raw` object. Missing values remain null and are never converted to zero.

## Merge Rules

1. Canonicalize each returned instrument without changing the source's timestamp.
2. Preserve `source_url`, `source_name`, `market_time`, `captured_at`, and `origin_skill`.
3. Match duplicates by canonical instrument, asset type, session date, and timestamp window.
4. Keep conflicting records side by side until the validation rules explain the difference.
5. Never replace a global record merely because an a-stock-data record is newer unless both describe the same instrument and session.
6. Keep provider money-flow fields labeled as provider-specific.
7. Run `scripts/validate_snapshot.py` after merging.


## Skill Discovery And Failure Contract

This is an Agent-level protocol, not a Python import. When the host supports explicit Skill invocation, invoke `$a-stock-data` once for the aggregated China request. Ask it to identify its installed version in the response.

- If the Skill is absent or unsupported, use degraded operation.
- If it times out or returns an access failure, do not repeatedly invoke the same capability; preserve the error and continue the global report.
- Accept `contract_version=global-a-share/1.0` with `schema_version=1` as native. Treat another `global-a-share/1.x` contract as partial and accept only explicitly defined core fields. Reject another contract family, another major version, or an unsupported schema version and use degraded operation.
- Treat `provider.version` as informational. An unknown installed Skill revision requires a capability check but is not, by itself, a contract incompatibility.
- Do not parse line numbers, private helper names, global sessions, or DataFrame column positions from its SKILL.md.
- Do not run the global browser collector against the same China provider in parallel with the delegated request.
- Set delegation depth to one. `a-stock-data` must not delegate back to this Skill or re-plan the top-level task.
- Invoke each `request_id + capability + scope` at most once unless the first response explicitly requests user action.
- Treat the delegated Skill as a data provider; this Skill remains responsible for normalization, validation, synthesis, and the final report.

There is no stable automatic Skill dependency mechanism in `agents/openai.yaml`. Installation and invocation remain the responsibility of the host Agent.

## Degraded Operation

If a-stock-data is not installed or fails:

- continue the global workflow;
- use public SSE/SZSE pages for official index identity, market status, and available close/statistical data;
- use the public regional sources in source-catalog.md for a limited China index overview;
- state explicitly that detailed A-share industry/concept/constituent coverage was not produced.

Do not make a-stock-data an MCP dependency in agents/openai.yaml. Skills do not have a stable automatic dependency mechanism; the orchestrating agent must deliberately invoke the installed specialist skill when needed.

## Version And Maintenance Notes

Do not pin an upstream `a-stock-data` release in this Skill. Ask the installed Skill to report its revision when possible, and treat an unknown revision as unverified rather than incompatible. Re-check the delegation contract and capability behavior after each upstream update.

Before relying on a-stock-data in production, test the specific capabilities and endpoints needed by the request. The repository is a useful operational knowledge base, but its source adapters and coverage can change independently of this Skill. Review the current upstream release and the data-provider terms each time a new automation or redistribution workflow is introduced.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
