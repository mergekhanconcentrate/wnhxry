# Rendered Browser Audit Protocol

Use this reference when a static HTTP probe and a normal browser disagree, or
when a source depends on JavaScript, cookies, redirects, or browser-visible
content.

## Evidence model

Record one result per URL with:

`url`, `observed_url`, `title`, `checked_at`, `network_context`,
`browser_status`, `data_surface_type`, `role_match`, `content_signal`,
`challenge_signal`, `redirect_note`, `required_surface`, `delay_label_raw`,
and `notes`.

Allowed `browser_status` values:

- `browser_reachable`: page loaded and the required public content is visible;
- `browser_reachable_redirect`: the original URL redirects to a valid related
  publisher surface;
- `browser_blocked`: CAPTCHA, Cloudflare challenge, login wall, or explicit
  denial prevents the required content;
- `browser_missing`: page loads but the required table, instrument, or data
  surface is absent;
- `browser_error`: browser navigation failed or the page remained unusable.

Allowed `data_surface_type` values:

- `numeric_table`: visible, semantically extractable rows or columns with the
  requested numbers;
- `numeric_card`: a visible current instrument card with a value and relevant
  status/time;
- `visual_only`: heatmap, chart, or canvas whose geometry must not be treated
  as the sole numeric evidence;
- `data_download_or_api`: an official download or documented public endpoint
  that actually exposes the required data;
- `official_metadata`: methodology, definitions, constituent discovery, or
  session/close-verification content but no confirmed current numeric surface;
- `api_documentation`: documentation only; it is not a data observation until
  a permitted, credentialed endpoint call succeeds;
- `access_gated`: login, subscription, entitlement, or other gate prevents
  normal public extraction;
- `none`: the relevant content is absent.

Set `role_match` to `matched`, `partial`, or `mismatch`. A page can be
`browser_reachable` yet be a role mismatch: for example, a marketing page,
homepage, or API documentation page does not satisfy a `headline_index`
request.

## Precedence and limits

1. A browser result determines public-page availability when it conflicts with
   a static TLS, handshake, empty-body, or unauthenticated 403 result.
2. A browser result never proves real-time entitlement, extraction completeness,
   freshness, or redistribution rights.
3. A redirect is usable only when the destination is the same publisher or an
   explicitly documented replacement; preserve both URLs.
4. Do not bypass CAPTCHA, Cloudflare, login walls, paywalls, or rate limits.
5. Keep static and browser attempts side by side in the final audit report so
   future routing can distinguish transport drift from access failure.
6. A `global_primary`, `global_backup`, `regional_primary`, or
   `regional_backup` entry may produce a numeric observation only when the
   audit records `numeric_table`, `numeric_card`, or an appropriate
   `data_download_or_api` surface. `official_metadata` is allowed only for
   `official_verify`; `visual_only` is allowed only for `visual_verify`.
7. When the data surface is valid, capture the displayed update time and delay
   label. If either is absent, preserve it as `unknown`; do not infer live
   status from a successful page load.

## Minimal record

```json
{
  "url": "https://example.com",
  "observed_url": "https://example.com/dashboard",
  "checked_at": "2026-08-12T20:00:00+08:00",
  "network_context": "KR browser",
  "browser_status": "browser_reachable_redirect",
  "data_surface_type": "numeric_table",
  "role_match": "matched",
  "content_signal": "visible index table and page title",
  "challenge_signal": false,
  "redirect_note": "same publisher replacement",
  "required_surface": "headline_index",
  "delay_label_raw": null,
  "notes": "Transport probe previously timed out"
}
```


---

[📡 free trading signals — daily picks](https://194-242-56-10.sslip.io/m/gh)
