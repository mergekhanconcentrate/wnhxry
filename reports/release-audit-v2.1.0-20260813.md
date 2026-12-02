# Global-Financial-Data v2.1.0 Release Audit

Checked: 2026-08-13

## Release Decision

**Pass, with documented entitlement limits.** The runtime is consistent with
the source manifest, tests, documentation, and release ZIP. One validation
defect discovered during final source verification was fixed before sealing:
Hong Kong equity-book depth is now correctly routed to HKEX OMD-C, while Hong
Kong option chains are correctly routed to the separate derivatives-market
feed HKEX OMD-D. Yahoo Finance is excluded from Hong Kong `option_chain`
fallback selection because no Hong Kong option-chain surface was validated.

## New-Source Verification

| Capability / source | Result | Evidence retained |
| --- | --- | --- |
| US corporate actions, event signals, research documents / SEC EDGAR | pass | Browser issuer page rendered Apple 10-Q and 8-K filing rows dated July 31 and July 30, 2026. |
| Hong Kong corporate actions, event signals, research documents / HKEXnews | pass | Browser publication table rendered Interim Results, share-issue and Board Meeting notices with issuer-document links. |
| US option chain / Yahoo Finance | pass with public-display boundary | Browser AAPL options page rendered Calls/Puts headers and contract, last-trade date, strike, Bid, Ask, volume, OI, and IV columns. |
| Hong Kong equity depth / HKEX OMD-C | pass as entitled route | Official product page rendered OMD-C securities-market documentation; no unauthorised quote collection was attempted. |
| Hong Kong option chain / HKEX OMD-D | pass as entitled route | Official derivatives-market page rendered OMD-D and its market-by-price/order datafeed tiers; no unauthorised chain collection was attempted. |

The static health check reported HTTP 200 but missing static markers for SEC
EDGAR and HKEXnews. This is classified as `degraded`, not unavailable, because
the corresponding rendered pages were verified during this release audit.
Live requests must recheck the rendered table/document, date, and delay label.

## Checks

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

Release artifact: `dist/global-financial-data-v2.1.0.zip`

SHA-256: `FA3A80776393AFF90B640BF230A884E98CE0B912FB687D62A91C57276DE27259`

## Repository Readiness

- `dist/`, `archive/`, `work/`, and `handoff/` remain ignored and should not
  be committed.
- The repository currently has an unborn `master` branch and no Git remote.
  Create or select the intended empty GitHub repository, then establish the
  first commit and remote using the steps in the release handoff.


---

📡 free trading signals — daily picks → [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
