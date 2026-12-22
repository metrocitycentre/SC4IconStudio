# Central desktop reporting

SC4 Icon Studio uses the METROCITYCENTRE API origin
`https://api.metrocitycentre.com` and application ID `sc4-icon-studio`.
Live desktop reporting is **disabled**. The proposed protocol below is a
client integration contract, not a claim that these endpoints are deployed.
The wizard remains usable for reviewing details and diagnostics. It cannot
open a verification session or submit a report in this release.

## Proposed protocol: turnstile-session-v1

1. `GET /api/v1/config/{application_id}` advertises
   `{"desktop_reporting":{"enabled":true,"protocol":"turnstile-session-v1"}}`.
   Missing or different capabilities must be treated as disabled.
2. `POST /api/v1/reporting/desktop/sessions` with
   `{"application_id":"sc4-icon-studio"}` returns
   `{"session_id":"...","session_token":"...","verification_url":"https://api.metrocitycentre.com/verify/..."}`.
   IDs and tokens must be opaque URL-safe strings of 16–128 characters.
   The verification URL must be HTTPS on the same origin with no query,
   fragment or credentials. The browser page hosts Turnstile. The server
   validates the Turnstile response and binds verification to the session.
3. `GET /api/v1/reporting/desktop/sessions/{session_id}` with
   `Authorization: Bearer {session_token}` returns `{"verified":true}` or
   `{"verified":false}`. The token stays in memory and is never included in
   browser URLs, logs, or report fields.
4. `POST /api/v1/reporting/desktop/reports` with the same authorization
   header sends `application_id`, `session_id` and `report`. The report has
   `category`, `subject`, `description`, `email`, `diagnostics`, `details`,
   `logs` and `attachments`. Attachments carry name, MIME type, base64 data
   and size. The response is
   `{"tracking_id":"MCC-123","state":"confirmation_pending"}`.
   Email confirmation is required before creating an issue. Tracking IDs
   must be opaque and safe to display.

The server must enforce application allowlists, TLS, size and rate limits,
short-lived sessions, single-use atomic submission, Turnstile validation,
email confirmation, idempotency and private attachment storage. Do not
return secrets or private issue data. Exclude reporter email from public
issues. A 429 response may include a numeric Retry-After header. Use 403 or
410 for expired sessions, and 503 for temporary unavailability.

## Reuse and activation

`src/sc4studio/reporting_client.py` is standard-library-only and has no Qt
dependency. SC4 Submenu Manager can reuse it with its own application ID and
its own UI/diagnostics adapter. The client accepts an explicitly configured
HTTPS origin. Loopback HTTP is available only through the explicit test
option. Redirects are not followed.

After the backend is implemented, deploy and test it in staging, including
Turnstile, confirmation email, duplicate handling, and issue privacy. Only
then enable `DESKTOP_REPORTING_ENABLED` in `reporting.py` and release a
tested build. The client checks the advertised capability before starting a
session. The old `reporting-worker` directory is a separate, undeployed
prototype and does not implement this central protocol.

The wizard includes application, OS and Qt version information automatically.
Logs, screenshots and attachments remain opt-in and are shown for review.
No GitHub, Cloudflare or email-provider secrets belong in the desktop app.
The legacy report_endpoint setting is retained for settings-file compatibility
and is not used to route central reports.
