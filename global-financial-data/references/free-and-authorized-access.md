# Free Defaults And Authorized Upgrades

This Skill has a strict access policy: **every configured capability must have
a free default route**. A default may be delayed, end-of-day, venue-limited,
top-of-book only, or otherwise lower specification, but it must be usable
without credentials, payment, or account entitlement. The route result returns
free defaults in `providers` and optional paid/account sources separately in
`authorized_upgrades`.

## What “Free” Means

`free_public` means a publicly accessible rendered page, official disclosure,
official download, or local deterministic calculation. It does **not** mean a
provider grants unlimited polling, a stable undocumented API, real-time
consolidated data, redistribution rights, or every premium field.

When a free source does not expose a requested field, return the actual lower
specification and label it. Examples:

- a delayed option chain rather than streaming IV/Greeks;
- a Cboe-venue book or visible best Bid/Ask rather than consolidated US depth;
- a free HK option table with delayed prices and displayed Delta rather than a
  full real-time Greeks feed;
- issuer disclosures and earnings materials rather than paywalled sell-side
  research.

Never replace a missing free field with a fabricated value or silently require
the user to buy a product.

## US And Hong Kong Default Matrix

| Capability | Free default | Known limitation | Optional authorized upgrade |
| --- | --- | --- | --- |
| equities / ETF quotes, bars, valuation | Yahoo Finance and AASTOCKS public displays where applicable | delay/field availability depends on instrument | broker or vendor feed |
| MA5/10/20 | local SMA from validated free daily bars | daily adjusted-close convention unless requested otherwise | entitled intraday bars |
| US book | Cboe Book Viewer | Cboe venues only, not a consolidated book | Nasdaq TotalView or broker depth |
| HK book | Yahoo Finance, then AASTOCKS visible Bid/Ask/top-of-book display | not a guaranteed five-level book | HKEX OMD-C or broker depth |
| US option chain | Yahoo Finance option-chain display | public display; no OPRA entitlement claim | broker/OPRA-entitled feed |
| HK option chain | HKEX Stock Options Search | at least 15-minute delayed table; displayed fields determine coverage | HKEX OMD-D or broker feed |
| corporate actions / events / earnings material | SEC EDGAR / HKEXnews | official disclosed information only | vendor event feeds / licensed research |
| research document | issuer releases, presentations, SEC exhibits, HKEXnews documents | not a replacement for paywalled sell-side reports | user-entitled research provider |

## User Authorization

Use an `authorized_upgrades` provider only after the user configures the
relevant account, API credential, exchange entitlement, or broker connection.
Credentials, account IDs, cookies, and subscription details remain in the host
environment and must never be written to the Skill, snapshot, report, or
repository. The output must retain `access_tier=authorized_upgrade` and
`requires_user_authorization=true`.

## Collection Policy

1. Try free `providers` in order, preserving exact source, delay, field scope,
   and failure status.
2. Return a valid lower-specification result when it satisfies the request's
   minimum requirement; otherwise return a transparent partial result.
3. Offer `authorized_upgrades` only as an explicit opt-in. Do not retry a
   credentialed source when no user authorization is configured.
4. Use locally derived indicators only from validated free bars and label the
   interval, adjustment, price basis, and calculation time.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
