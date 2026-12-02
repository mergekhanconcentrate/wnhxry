# Changelog

All notable repository releases are documented here.

## v2.2.0 — 2026-08-13

- Establish a strict free-default policy: every routed capability now has a no-account, no-payment public, official, or local-computation route; delayed and lower-specification coverage is explicitly labelled rather than hidden.
- Separate paid/account-connected sources into `authorized_upgrades` in route output, with an opt-in authorization flag. Credentialed sources are no longer selected as the default route.
- Add browser-validated Cboe Book Viewer as the free US venue-limited order-book default and HKEX Stock Options Search as the free at-least-15-minute-delayed Hong Kong option-chain default.
- Retain Nasdaq TotalView, HKEX OMD-C, and HKEX OMD-D only as optional authorized upgrades for deeper books, real-time derivatives data, and higher specification fields.
- Add manifest enforcement so each configured market capability must retain a free default provider or an explicitly free local derivation.

## v2.1.0 — 2026-08-13

- Add routable `corporate_action`, `event_signal`, `research_document`, and `option_chain` capabilities for the US and Hong Kong workflows.
- Route US official issuer events to SEC EDGAR and Hong Kong official issuer events to HKEXnews, with distinct announcement, effective, ex-, record, and payment-date fields.
- Add typed corporate-action and event-signal taxonomies, research/earnings-document provenance, and a safe actual-versus-estimate comparison contract.
- Add browser-validated Yahoo Finance US option-chain coverage for Calls/Puts, strikes, Bid/Ask, volume, open interest, and implied volatility.
- Make Hong Kong option-chain, real-time IV, and Greeks explicitly entitlement-gated to HKEX or broker data; no public product catalog is treated as a live chain.

## v2.0.0 — 2026-08-13

- Add routable `price_bars`, `technical_indicators`, `quote_depth`, `security_valuation`, and `etf_quote` capabilities, with explicit public-display and entitlement boundaries.
- Add US and Hong Kong daily-workflow coverage for K-line/OHLCV bars, deterministic MA5/MA10/MA20 calculation, PE/PB/market cap, and ETF quotes.
- Add browser-validated Yahoo Finance `AAPL` and `0700.HK` quote/statistics surfaces plus the AASTOCKS `00700` valuation surface as bounded public-display routes.
- Add credentialed Nasdaq TotalView and HKEX OMD depth routes. A visible public Bid/Ask is now explicitly limited to top-of-book depth=1; five- and ten-level requests degrade transparently if entitlement is unavailable.
- Add `security-market-data.md` with field contracts, MA convention, depth schema, ETF separation, and source/rights rules.

## v1.0.0 — 2026-08-13

- Establish the `global-financial-data` runtime Skill for global equities, market news, filings, financial statements, analyst estimates, macro series, policy rates, and reference FX.
- Provide 15 capability routes and 53 public/official Provider definitions, including A-share market-map and Shenwan-industry fallbacks, plus World Bank, IMF, FRED, ECB, and BIS statistical routes.
- Separate the installable runtime from repository tests, release tooling, audit reports, local backups, and generated ZIP files.
- Add browser-over-static availability rules, bounded concurrent health checks, explicit primary/fallback route roles, and GPL-3.0 text in the distributable runtime.
- Enforce LF text checkouts with `.gitattributes` so Windows and Linux release validation use identical runtime bytes.

## Versioning policy

`global-financial-data/VERSION` is the canonical version for the installable Skill and release ZIP. Use semantic versioning with a `v` prefix. Update this changelog, the README, and the release audit in the same change.
