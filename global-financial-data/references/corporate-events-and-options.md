# Corporate Events, Research Documents, And Options

Use this reference for US and Hong Kong corporate actions, issuer events,
research-like documents, earnings materials, and option chains. Read
`information-sources.md` for filings and `security-market-data.md` for quote,
bar, valuation, ETF, and depth rules.

## Capability Contract

| Capability | Required evidence | Primary US route | Primary Hong Kong route | Do not claim |
| --- | --- | --- | --- | --- |
| `corporate_action` | issuer, event type, effective/record/payment date when stated, source document URL | SEC EDGAR filing and issuer document | HKEXnews announcement and issuer document | that an announced event has already taken effect |
| `event_signal` | typed event, publication time, issuer/instrument, evidence URL, actual versus estimate where relevant | SEC 8-K/earnings release plus named estimate display | HKEXnews results/inside-information/board-meeting notice | causal price attribution or an investment recommendation |
| `research_document` | document title, publisher/issuer, date, type, URL, access status | issuer earnings release, SEC exhibit, transcript when a permitted named source exposes it | HKEXnews result/report document and issuer IR material | that an inaccessible/paywalled report was collected |
| `option_chain` | underlying, expiry, calls/puts, strike, bid/ask, volume, open interest, IV where visible, source time/delay | timestamped Yahoo option display or entitled OPRA/broker feed | entitled HKEX/issuer-broker option feed | real-time/complete HK options chain from a product catalog page |

## Corporate-Action Taxonomy

Normalize only the event actually evidenced by the document:

`cash_dividend`, `special_dividend`, `stock_dividend`, `stock_split`,
`reverse_split`, `share_repurchase`, `share_issuance`, `rights_issue`,
`secondary_offering`, `merger_acquisition`, `spinoff`, `delisting`,
`trading_halt`, `resumption`, `capital_reorganization`, or `other`.

Preserve `announcement_date`, `ex_date`, `record_date`, `payment_date`, and
`effective_date` separately. Unknown dates remain `null`; do not infer an
ex-date from a publication date. Record cash amounts with currency and
per-share basis, and share quantities with an explicit unit.

## Event-Signal Taxonomy

Use events as attributed evidence, not as a prediction engine:

- `earnings_scheduled`, `earnings_release`, `earnings_result`,
  `earnings_guidance`, `board_meeting`, `rating_change`, `estimate_revision`,
  `insider_transaction`, `institutional_holding_change`, `unusual_volume`,
  `price_gap`, `trading_halt`, `resumption`, `corporate_action`, or `other`.
- An `earnings_result` may state reported versus consensus values only when
  both periods, currencies, units, and estimate timestamp are comparable.
  Return `surprise=null` when they are not comparable.
- `unusual_volume` or `price_gap` requires a stated baseline, interval,
  session, calculation, and source. It must not be called “capital inflow”
  without a provider-specific documented buy/sell method.

## US And Hong Kong Sources

- **US official corporate events:** SEC EDGAR is the authoritative route for
  8-K, 10-Q, 10-K, exhibits and dated issuer disclosures. Use filing metadata
  and the issuer document; an article does not replace it.
- **Hong Kong official corporate events:** HKEXnews Latest Listed Company
  Information and Title Search are the authoritative routes for results,
  dividends/distributions, shares/capital, inside information, board meetings,
  and issuer documents. The browser-rendered publication feed was checked on
  2026-08-13 and showed interim results and dividend notices with document
  links.
- **Research documents:** prioritize issuer earnings releases, presentation
  documents, SEC exhibits, and HKEXnews reports. A broker research report or
  call transcript is routed only when a named source makes it accessible under
  the user's entitlement; preserve access status and never bypass a paywall.
- **US options:** the Yahoo Finance `AAPL` option-chain display was
  browser-validated on 2026-08-13 and exposed expiry selection plus Calls and
  Puts tables with contract name, last trade date, strike, last price, Bid,
  Ask, volume, open interest, and implied volatility. It is a public display,
  not an OPRA entitlement.
- **Hong Kong options:** HKEX Stock Options Search was browser-validated on
  2026-08-13. It provides a free table labelled at least 15 minutes delayed,
  with Call/Put, expiry, strike, last price, price change, moneyness, IV, HV
  30, and Delta columns. Preserve its exact delay label and only return fields
  actually rendered. HKEX OMD-D is the separate **authorized upgrade** for
  standard/premium/full-tick derivatives feeds; a complete real-time chain or
  wider Greeks set requires OMD-D or a broker feed.

## Option Rules

Every option record must retain: `underlying_id`, `option_symbol`,
`option_type=call|put`, `expiry`, `strike`, `currency`, `contract_multiplier`,
`last`, `bid`, `ask`, `volume`, `open_interest`, `implied_volatility`,
`market_time`, `delay_label_raw`, and `source_url` when exposed. Greeks must
also retain a model, interest-rate/dividend assumptions, calculation time, and
whether they came from the source or were derived. Do not derive Greeks from
one stale public quote unless all inputs and conventions are available.

For option chains, `contract_multiplier`, exercise style, settlement type, and
underlying adjustment must remain explicit. US and HK option conventions are
not assumed interchangeable.

## Suggested Machine Shapes

```json
{
  "capability": "corporate_action",
  "instrument_id": "HKEX:00700",
  "event_type": "cash_dividend",
  "announcement_date": "2026-08-13",
  "record_date": null,
  "payment_date": null,
  "amount": {"value": 0.0, "currency": "HKD", "basis": "per_share"},
  "source_url": "https://example.com/document",
  "source_class": "official_disclosure"
}
```

```json
{
  "capability": "option_chain",
  "underlying_id": "NASDAQ:AAPL",
  "expiry": "2026-09-18",
  "source_url": "https://example.com/options",
  "source_class": "public_display",
  "calls": [{"option_symbol": "example", "strike": 0.0, "bid": 0.0, "ask": 0.0, "volume": 0, "open_interest": 0, "implied_volatility": 0.0}],
  "puts": []
}
```

## Operating Rules

- Resolve issuer and exchange before searching: for example `NASDAQ:AAPL` and
  `HKEX:00700`.
- A results announcement is not automatically comparable to a US GAAP EPS
  consensus series. Preserve the issuer's accounting basis, reporting period,
  currency, and share basis.
- Do not infer insider transactions, institutional holdings, or analyst
  revisions from a price chart. Route them only when a named filing, exchange,
  or entitled provider has a dated record.
- Treat announcements, expected-event calendars, and market reactions as
  different records with different timestamps. Report absence of a usable
  source rather than creating an event signal from speculation.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
