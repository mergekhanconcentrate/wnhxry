# Open-source Adapter Catalog

Re-check repository maintenance, license, provider terms, account requirements, and exchange entitlements before adopting an adapter. An open-source client does not grant permission to redistribute its underlying market data.

Use this file to select reusable providers. Keep the public-web workflow in `source-catalog.md` as the credential-free baseline. Do not make every project a mandatory dependency.

## Selection Rules

1. Prefer an exchange, regulator, or broker-supported client when current data is required.
2. Treat scraper libraries as replaceable adapters with a visible-page or official fallback.
3. Keep provider credentials outside prompts and reports.
4. Record provider, entitlement, timestamp, delay, currency, adjustment, and license notes in normalized output.
5. Do not label a project real time globally; check the exact exchange, feed, plan, and symbol.

## Japan

| Project | Exact URL | Best use | Integration decision |
|---|---|---|---|
| J-Quants official Python client | https://github.com/J-Quants/jquants-api-client-python | JPX listings, prices, financials, indices, and sector reference data under the user's J-Quants plan | Preferred official historical/reference adapter. Free-plan data can be materially delayed; inspect the current plan before any latest-data task. |
| J-Quants service and plan information | https://jpx-jquants.com/en/ | Confirm current plan coverage, lookback, rate limits, and delay | Verification page, not a scraper target. |
| kabu Station API samples | https://github.com/kabucom/kabusapi | Authenticated Japan quote/trading integration for users with a supported au Kabucom environment | Optional current-data adapter. Requires account, local application/API setup, and entitlement review. |

Japan does not have a single credential-free open-source package that should be treated as an official real-time replacement for browser collection. Use J-Quants for authoritative structured history/reference data and a broker API or timestamped public page for current observations.

## Korea

| Project | Exact URL | Best use | Integration decision |
|---|---|---|---|
| FinanceDataReader | https://github.com/FinanceData/FinanceDataReader | Korea listings, historical prices, indices, and multi-market research | Preferred lightweight historical adapter; no real-time SLA. |
| pykrx | https://github.com/sharebook-kr/pykrx | KRX-oriented prices, indices, fundamentals, short selling, and market statistics | Useful Korea specialist and cross-check. Treat web-dependent endpoints as brittle and review the repository license before redistribution. |
| Korea Investment Open Trading API | https://github.com/koreainvestment/open-trading-api | Authenticated REST/WebSocket Korea and overseas market access | Preferred optional current-data adapter for users with a KIS account and keys. Check feed and redistribution terms. |
| OpenDartReader | https://github.com/FinanceData/OpenDartReader | Korean disclosures and fundamentals through Open DART | Preferred disclosure adapter; not a price feed. |

For Korea market dashboards, combine a current authenticated feed or regional web source with FinanceDataReader/pykrx for history and OpenDartReader for disclosures. Do not make pykrx the only production source.

## United States

| Project | Exact URL | Best use | Integration decision |
|---|---|---|---|
| alpaca-py | https://github.com/alpacahq/alpaca-py | Official Alpaca SDK for stocks, options, news, streaming, and trading | Preferred optional current-data adapter. The free plan and feed selection have symbol and consolidated-feed limitations; inspect current plan details. |
| Alpaca market-data documentation | https://docs.alpaca.markets/docs/about-market-data-api | Confirm IEX/SIP/OPRA coverage, recency restrictions, and streaming limits | Verification page for every deployment. |
| OpenBB | https://github.com/OpenBB-finance/OpenBB | Multi-provider research and a reusable provider-extension architecture | Strong architectural reference or optional platform. Avoid making it a hidden mandatory dependency; review AGPL and each provider's terms. |
| yfinance | https://github.com/ranaroussi/yfinance | Convenient Yahoo Finance research, history, and fallback collection | Fallback only. It is unofficial, intended for research/personal use, and has no exchange-grade real-time SLA. |
| EdgarTools | https://github.com/dgunning/edgartools | SEC filings, XBRL, ownership, funds, and filing-derived analysis | Preferred US disclosure/fundamental adapter; not a price feed. |

For a lightweight US stack, use Alpaca when credentials and entitlements are available, public-web regional sources otherwise, and EdgarTools for filings. Use OpenBB as a provider architecture reference before adopting it wholesale.

## Global And Cross-Asset

| Project | Exact URL | Best use | Integration decision |
|---|---|---|---|
| pandas-datareader | https://github.com/pydata/pandas-datareader | Research access to FRED, OECD, World Bank, Stooq, and other supported readers | Useful historical/macro adapter; provider coverage and endpoint behavior vary, so preserve the reader and series ID and keep an official fallback. |
| fredapi | https://github.com/mortada/fredapi | FRED series retrieval with a FRED API key | Preferred small macro adapter when a key is available; key and series entitlement remain outside Skill files. |
| dbnomics-python-client | https://github.com/dbnomics/dbnomics-python-client | Structured access to public statistical providers through DBnomics | Good research and low-frequency fallback; not an exchange-grade intraday feed and provider licensing remains separate. |
| investpy | https://github.com/alvarobartt/investpy | Historical and discovery access to Investing.com instruments | Optional research adapter only; use rendered-page fallback, expect breakage, and do not depend on undocumented endpoints. |

For production current-data workflows, prefer official exchange/index-owner
downloads or an entitled broker/vendor feed over these general-purpose
libraries. Use them to reduce repeated scraping and to provide history or
macro context, not to claim a global real-time SLA.

## Dispatcher Policy

The global Skill owns routing, session alignment, normalization, source-quality checks, conflict handling, and final analysis. Specialist projects own their provider-specific collection only.

- Do not call every installed adapter for every task.
- Select one primary adapter and one meaningfully independent confirmation when practical.
- Use at most one delegated request per provider, capability, and scope.
- Preserve the adapter's source URL/name, timestamp, delay, plan/entitlement note, and raw warnings.
- Fall back to browser sources when the adapter is absent, blocked, stale, or outside its licensed scope.
- Never let a provider adapter call the global orchestrator back.
