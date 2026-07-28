# Waveline -- OTT Frontend (Vanilla HTML/CSS/JS)

Wired to your real FastAPI backend. Prime-Video-inspired dark UI. This
revision adds a full admin console and requires one backend fix -- see below.

## 1. Run it

```bash
cd frontend
npx serve . -l 5500
# or: python -m http.server 5500
```
Open `http://localhost:5500/index.html`

## 2. REQUIRED backend changes (apply these first)

### a) `plan_level` was missing from your plan create/update schemas -- bug fix

Your `SubscriptionPlan` DB column `plan_level` is `NOT NULL`, but
`SubscriptionPlanCreateRequest` / `SubscriptionPlanUpdateRequest` never
included it. **Creating a plan through `POST /admin/plans` would currently
crash.** Fix in `app/schemas/subscription.py`:

```python
class SubscriptionPlanResponse(BaseSchema):
    id: int
    name: str
    plan_level: int              # <-- add this
    description: str
    price: Decimal
    duration_days: int
    max_devices: int
    video_quality: str
    download_allowed: bool


class SubscriptionPlanCreateRequest(BaseSchema):
    name: str
    plan_level: int = Field(..., ge=1)   # <-- add this
    description: str
    price: Decimal
    duration_days: int
    max_devices: int
    video_quality: str
    download_allowed: bool = False
    is_active: bool = True


class SubscriptionPlanUpdateRequest(BaseSchema):
    name: str
    plan_level: int = Field(..., ge=1)   # <-- add this
    description: str
    price: Decimal
    duration_days: int
    max_devices: int
    video_quality: str
    download_allowed: bool
    is_active: bool
```

The frontend's new Plans tab (Admin -> Plans) sends `plan_level` on every
create/update, and shows it in the table -- won't work until this lands.

### b) Thumbnail URLs need the same public-path fix as avatars

You already added a `/thumbnails` static mount in `main.py` (good call --
that also fixes the "thumbnails need a subscription to render" gap). But
`ContentResponse.thumbnail_url`, `AdminContentResponse.thumbnail_url`,
`FavoriteResponse.thumbnail_url`, and `WatchHistoryResponse.thumbnail_url`
all still return the *raw filesystem path* (e.g.
`"app/uploads/thumbnails/xxx.jpg"`), not something an `<img src>` can load
directly. Add this validator to each of the four schemas:

**`app/schemas/content.py`** -- add to `ContentResponse`:
```python
from pathlib import Path
from pydantic import field_validator
# ... keep existing imports

class ContentResponse(BaseSchema):
    # ... existing fields unchanged ...

    @field_validator("thumbnail_url")
    @classmethod
    def build_thumbnail_url(cls, value: str | None) -> str | None:
        if not value:
            return value
        return f"/thumbnails/{Path(value).name}"
```

**`app/schemas/admin.py`** -- add `thumbnail_url` to `AdminContentResponse`
(so the admin table shows real artwork) plus the same validator:
```python
from pathlib import Path
from pydantic import ConfigDict, field_validator

class AdminContentResponse(BaseSchema):
    # ... existing fields unchanged ...
    thumbnail_url: str | None = None

    @field_validator("thumbnail_url")
    @classmethod
    def build_thumbnail_url(cls, value: str | None) -> str | None:
        if not value:
            return value
        return f"/thumbnails/{Path(value).name}"
```

**`app/schemas/favorite.py`** and **`app/schemas/watch_history.py`** -- same
validator, added to `FavoriteResponse` and `WatchHistoryResponse`
respectively (both already have a `thumbnail_url: str | None = None` field --
just add the validator under it, same as above).

Without this, thumbnails on the dashboard, admin table, favorites, and
watch history will all silently fail to load (broken image icon) even
though the static mount itself is working correctly.

## 3. What's new in this revision

**Full admin console** (Admin tab in the nav -> tabbed layout):
- **Dashboard** -- your existing stats strip
- **Content** -- upload (unchanged) + edit existing content in place (uses
  `PUT /admin/content/{id}`) + enable/disable/delete, with real thumbnails
  and a proper category dropdown (`GET /admin/categories`) instead of a raw
  number field
- **Plans** -- full CRUD: create, edit, delete, list. Needs the `plan_level`
  backend fix above to work
- **Categories** -- read-only list (your backend has no create/update/delete
  route for these yet -- noted directly in the UI)
- **Users** -- edit name/active/verified inline, delete. No create-user
  endpoint exists on your backend, so that's not offered (matches your API)

**Subscription tier gating is now real, not just "any active plan":**
- Your backend compares `plan_level` between the user's subscription and
  the content's required plan, and returns two different 403s. The player
  now shows different messaging for each: "Subscription required" (no plan
  at all) vs "Upgrade required" (on a plan, but too low a tier)
- The Plans page sorts by `plan_level` and shows "Tier N" on each card

**Thumbnails switched from authenticated blob-fetch to your public
`/thumbnails` mount** -- simpler, faster, and now visible even to users who
haven't subscribed yet (previously required a subscription just to see
artwork, since `/stream/thumbnail/{id}` was gated).

**Profile page** -- added "Revoke API key" and "Clear watch history"
buttons, using endpoints that existed but weren't wired up yet.

## 4. Full endpoint coverage

Every route in your Swagger docs is now called somewhere in the frontend,
**except**:
- `POST /admin/users` -- doesn't exist on your backend (no admin user
  creation route), so there's no "add user" button
- `POST/PUT/DELETE /admin/categories` -- don't exist either, categories tab
  is read-only as noted above

If you add either of those routes later, tell me and I'll wire up the forms.

## 5. Auth model (unchanged from before)

- Login is form-urlencoded (`OAuth2PasswordRequestForm`), field `username`
  carries the email
- Every request attaches `Authorization: Bearer <access_token>`; streaming
  also attaches `X-API-Key`
- Silent refresh-token retry once on any 401, then redirect to login
- Admin nav link and admin-upload.html both gate on `Store.user.role ===
  "ADMIN"` client-side -- your backend's `get_current_admin` dependency is
  still the real enforcement, this is just UX
