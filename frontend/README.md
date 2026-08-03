# Waveline — OTT Frontend

Vanilla HTML/CSS/JS frontend for the Waveline OTT streaming platform.
No build step, no framework, no npm dependencies — matches the mandatory
stack (HTML5, CSS3, Vanilla JS, Fetch API). Wired directly to a FastAPI
backend with JWT + API-key protected streaming, real subscription tiers,
payments, and an admin console.

Visual direction: Prime-Video-inspired dark UI — deep navy canvas, a
single blue accent, horizontal scroll rails, Archivo/Inter type pairing.

---

## 1. Project structure

```
frontend/
├── index.html              Login
├── signup.html              Signup
├── dashboard.html           Browse (hero banner + horizontal rails)
├── subscription.html        Plans, usage metrics, billing
├── video-player.html        Video streaming
├── music-player.html        Music streaming
├── profile.html             Profile, API key, favorites, history, billing
├── admin-upload.html        Admin console (Dashboard/Content/Plans/
│                             Categories/Users/Payments/Reports/Audit log)
├── css/
│   └── style.css            Design system: tokens, rails, modal,
│                             progress bars, alert banners
├── js/
│   ├── config.js             API_BASE_URL + every endpoint path
│   ├── api.js                 fetch wrapper (JWT + API key headers,
│   │                           refresh-token retry, blob/file downloads)
│   ├── nav.js                 Navbar, auth guard, toast(), confirmModal()
│   ├── auth.js                 Login / signup
│   ├── dashboard.js
│   ├── subscription.js
│   ├── player.js               Shared video/music player
│   ├── profile.js
│   └── admin.js
├── serve.json                Disables clean-URL rewriting (see §2)
└── package.json               Just the `npx serve` dev script
```

## 2. Run it

No npm packages needed — just a static server, since `fetch()` calls are
blocked from a `file://` origin.

```bash
cd frontend
npx serve . -l 5500
# or: python -m http.server 5500
```
Open `http://localhost:5500/index.html`

**If using `npx serve`:** it rewrites clean URLs by default
(`video-player.html` → `video-player`), which drops query strings —
breaking `?id=` on player pages. The included `serve.json`
(`"cleanUrls": false`) prevents this automatically as long as you run
`serve` from inside this folder. `python -m http.server` doesn't need
this at all, since it never rewrites URLs.

## 3. Point it at your backend

`js/config.js`:
```js
API_BASE_URL: "http://127.0.0.1:8000/api/v1",
STATIC_BASE_URL: "http://127.0.0.1:8000",   // no /api/v1 -- for /avatars, /thumbnails
```
All route paths live in `CONFIG.ENDPOINTS` in the same file — this is the
one place to edit if your backend's routes ever change.

**Backend CORS must allow this origin.** In `main.py`:
```python
allow_origins=[
    "http://localhost:5500", "http://127.0.0.1:5500",
    # ...your other origins
],
```

## 4. Auth model

- Login is **form-urlencoded** (`OAuth2PasswordRequestForm`), field
  `username` carries the email — `Api.login()` builds this for you, don't
  send JSON
- Every request attaches `Authorization: Bearer <access_token>`; streaming
  and thumbnail requests also attach `X-API-Key`
- On any `401`, a silent refresh-token retry is attempted once
  (`POST /auth/refresh-token`); if that also fails, storage is cleared and
  the user is redirected to login
- Admin nav link and the whole admin console gate on
  `Store.user.role === "ADMIN"` client-side — this is UX only, your
  backend's `get_current_admin` dependency is the real enforcement

## 5. Streaming security model

- Media is never a plain `<video src>` — pages `fetch()` the stream with
  auth headers, then hand the browser a `blob:` URL, so the raw endpoint
  is never a hotlinkable URL in the DOM
- `fetch(..., { cache: "no-store" })` on every authenticated media
  request, matching the backend's own `Cache-Control: no-store` headers
- **Mid-session watchdog:** since the player downloads the entire file
  before playing (not a range-request stream), a background check every
  20 seconds (`Api.mySubscription()`) re-validates the subscription while
  something is actively playing. If it's no longer valid, playback is
  force-stopped and a locked-state screen replaces the player — this is
  what actually stops an already-buffered file from continuing to play
  after a subscription is cancelled or expires mid-session
- **Four distinct locked-playback states**, matched against the backend's
  exact error message text (`js/player.js` → `lockedPlaybackHtml()`):
  - *Subscription required* — no active subscription at all
  - *Upgrade required* — has a plan, but it's a lower tier than the content needs
  - *Paused* — subscription is administratively paused
  - *Expired* — subscription's `end_date` has passed
- Thumbnails and avatars load from public static mounts (`/thumbnails`,
  `/avatars`) with no auth needed — intentionally browsable pre-subscription,
  since artwork isn't the sensitive asset (the video/audio file is, and
  that stays behind the authenticated `/stream/*` routes)

## 6. Subscription & billing features

**Plans page (`subscription.html`):**
- Client-side expiry check (`end_date` vs now) rather than trusting the
  `status` field alone, since the backend only flips `ACTIVE` → `EXPIRED`
  when a stream is actually attempted — a subscription can be
  expired-but-unflagged if the user just opens the page
- Confirmation modal before cancelling (`confirmModal()` in `nav.js`)
- Proration preview modal before switching plans while already
  subscribed — shows current plan, new plan, days remaining, unused
  credit, new price, amount due, before committing
- Usage metrics as progress bars (devices used / max devices), turning
  gold at ≥80% and red when exceeded, plus watched/completed/minutes
  stat cards
- Payment-method modal on subscribe, including a "simulate failure"
  checkbox for testing your backend's `simulate_failure` field
- Payment-failure banner with a working **Retry payment** button

**Profile page (`profile.html`):**
- API key: show/hide, regenerate, revoke
- Clear watch history
- **Billing** section — persistent payment history with retry, so a
  failed payment stays visible and actionable even after leaving the
  Plans page, not just in the moment right after subscribing
- Avatar upload with live preview via the public `/avatars` mount

## 7. Admin console (`admin-upload.html`)

Tabbed layout, lazy-loaded (new tabs only fetch on first click):

| Tab | Covers |
|---|---|
| Dashboard | Users, subscribers, revenue, movies, music, streams-today stats |
| Content | Upload, edit in place, enable/disable, delete — with real thumbnails and a category dropdown |
| Plans | Full CRUD — create, edit, delete, list, sorted by tier |
| Categories | Read-only list (no create/update/delete endpoint exists yet) |
| Users | Edit name/active/verified, delete, plus a **Manage plan** modal per user: change plan, pause/resume, add credit, apply discount |
| Payments | Total revenue + every payment across all users |
| Reports | Subscription status summary, plan distribution, monthly revenue, and working **Download CSV** / **Download PDF** / **Email to admins** buttons |
| Audit log | Every admin action taken against a user, with timestamp |

Note: `GET /admin/users` doesn't return subscription info, so the "Manage
plan" modal can't show a user's *current* plan or pause state — it just
offers all five actions and surfaces whatever the backend says via toast.

## 8. Error & edge-case handling

- Critical loads (plans list, player's initial content fetch) show a
  "Can't reach the server" state with a working **Retry** button instead
  of a blank page on network failure
- Non-critical pieces (usage metrics, thumbnails, admin stats) fail
  silently rather than blocking the page
- All error messages shown to the user come from the backend's actual
  `{message: "..."}` response body, not synthesized generic strings —
  `fetchAuthedBlobUrl()` and `downloadAuthedFile()` in `api.js` both parse
  the real JSON error body on failure

## 9. Known backend-side gaps (not frontend bugs — flagging for awareness)

- **No category management endpoints** — only `GET /admin/categories`
  exists, no create/update/delete. The admin Categories tab is read-only
  as a result.
- **No admin user-creation endpoint** — accounts are created via normal
  signup only, so there's no "add user" button in the admin console.
- **Device usage is hardcoded** — `devices_used` in the usage-metrics
  response is currently always `1` server-side (no real concurrent-session
  tracking), so the 80%/exceeded progress-bar styling is only reachable
  in practice on a `max_devices: 1` plan until real device tracking is
  added.
- **`resume_subscription()` doesn't reset `end_date`** — if a subscription
  naturally expired while paused, resuming it brings back an
  already-past `end_date`, which the frontend's client-side expiry check
  will immediately treat as expired again. Whether paused time should
  extend expiry is a product decision, left as-is pending a call on that.
