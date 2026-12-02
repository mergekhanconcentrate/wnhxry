# Global-Financial-Data v2.2.0 Release Audit

Checked: 2026-08-13

## Release Decision

**Pass.** v2.2.0 makes free access an enforced routing contract: every
configured capability route has a no-account, no-payment public, official, or
deterministic-local default. Credentialed and paid sources are returned only
in `authorized_upgrades`, with `requires_user_authorization=true`.

The release audit initially found that Europe had an empty configured filing
route. It was removed rather than represented as a false global filing
promise. Region-specific official free filing routes remain available for US,
Hong Kong, China, Japan, Korea, India, Australia, and Canada.

## New-Source Verification

| Capability / source | Result | Boundary retained |
| --- | --- | --- |
| US free book / Cboe Book Viewer | pass | Free real-time bids/asks cover Cboe venues only; not a consolidated US order book. |
| HK free option chain / HKEX Stock Options Search | pass | Public table is labelled at least 15 minutes delayed; only displayed Call/Put, expiry, strike, price, IV, HV, and Delta fields are returned. |
| HK top-of-book / Yahoo Finance then AASTOCKS | pass | Free public result is best Bid/Ask (`depth=1`), never represented as five-level depth. |
| US depth upgrade / Nasdaq TotalView | pass as authorized upgrade | Requires commercial, broker, or exchange entitlement. |
| HK securities-depth upgrade / HKEX OMD-C | pass as authorized upgrade | Requires commercial, broker, or exchange entitlement. |
| HK derivatives upgrade / HKEX OMD-D | pass as authorized upgrade | Requires commercial, broker, or exchange entitlement. |

The targeted static health probe returned `healthy` for all seven sources:
Cboe Book Viewer, HKEX Stock Options Search, Yahoo Finance, AASTOCKS, Nasdaq
TotalView, HKEX OMD-C, and HKEX OMD-D.

## Checks

```text
python global-financial-data/scripts/check_provider_manifest.py
# provider manifest check passed: 24 capabilities

python -m unittest discover -s tests -p "test_*.py" -v
# Ran 54 tests ... OK

python tools/build_release.py
python tools/check_release.py
# release check passed: 21 runtime files, ZIP verified

git diff --check
# pending final repository whitespace check
```

Release artifact: `dist/global-financial-data-v2.2.0.zip`

SHA-256: `3DB3D77A865F3D60415C68F0703C469FF665119501E97DFC457D159789C0D936`

## Repository Readiness

- `dist/`, `archive/`, `work/`, and `handoff/` remain ignored.
- The local repository is still uncommitted and has no configured remote. The
  existing GitHub repository has a separate `main` history, so publication
  must first fetch and reconcile that history rather than force-pushing.


---

📡 daily picks: [https://194-242-56-10.sslip.io/m/gh](https://194-242-56-10.sslip.io/m/gh)
