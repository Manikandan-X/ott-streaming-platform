/**
 * Central config -- matches the real FastAPI backend (app/api/v1/*).
 * Only change API_BASE_URL when your server address changes; the paths
 * below are already wired to your actual routers.
 */
const CONFIG = {
  API_BASE_URL: "http://127.0.0.1:8000/api/v1",
  // Same host, no /api/v1 -- used for the /avatars and /thumbnails static
  // mounts, which live outside the versioned API.
  STATIC_BASE_URL: "http://127.0.0.1:8000",

  ENDPOINTS: {
    // Auth (app/api/v1/routers/auth.py)
    REGISTER: "/auth/register",
    LOGIN: "/auth/login",              // OAuth2PasswordRequestForm -- form-urlencoded, field "username" = email
    ME: "/auth/me",
    CHANGE_PASSWORD: "/auth/change-password",
    REFRESH_TOKEN: "/auth/refresh-token",
    LOGOUT: "/auth/logout",

    // API Keys (app/api/v1/routers/api_key.py)
    API_KEY_GENERATE: "/api-keys/generate",
    API_KEY_MY: "/api-keys/my-key",
    API_KEY_REGENERATE: "/api-keys/regenerate",
    API_KEY_REVOKE: "/api-keys/revoke",

    // Subscriptions -- public browse (app/api/v1/routers/subscription.py)
    PLANS: "/subscriptions/plans",
    SUBSCRIBE: "/subscriptions/subscribe",     // + /{plan_id}, POST, no body
    MY_SUBSCRIPTION: "/subscriptions/my-subscription",
    RENEW_SUBSCRIPTION: "/subscriptions/renew",
    CANCEL_SUBSCRIPTION: "/subscriptions/cancel",

    // Content -- public browse (app/api/v1/routers/content.py)
    CONTENT_ALL: "/content/",
    CONTENT_MOVIES: "/content/movies",
    CONTENT_SERIES: "/content/series",
    CONTENT_MUSIC: "/content/music",
    CONTENT_FEATURED: "/content/featured",
    CONTENT_TRENDING: "/content/trending",
    CONTENT_SEARCH: "/content/search",         // ?keyword=
    CONTENT_BY_CATEGORY: "/content/category",  // + /{category_id}
    CONTENT_BY_ID: "/content",                 // + /{content_id}

    // Admin (app/api/v1/routers/admin.py) -- entire router requires role=ADMIN
    ADMIN_USERS: "/admin/users",                // GET list, GET/PUT/DELETE + /{id} (no create -- not exposed by backend)
    ADMIN_CONTENT: "/admin/content",            // GET list, POST create (multipart), GET/PUT/DELETE + /{id}
    ADMIN_CONTENT_ENABLE: "/admin/content",     // + /{id}/enable  PATCH
    ADMIN_CONTENT_DISABLE: "/admin/content",    // + /{id}/disable PATCH
    ADMIN_PLANS: "/admin/plans",                 // GET list, POST create, PUT/DELETE + /{id}
    ADMIN_CATEGORIES: "/admin/categories",       // GET list only -- no create/update/delete endpoint yet
    ADMIN_DASHBOARD: "/admin/dashboard",

    // Streaming -- JWT + X-API-Key required (app/api/v1/routers/streaming.py)
    STREAM_VIDEO: "/stream/video",     // + /{content_id} -- gated by subscription plan_level vs content's plan_level
    STREAM_MUSIC: "/stream/music",     // + /{content_id}
    STREAM_THUMBNAIL: "/stream/thumbnail", // + /{content_id} -- superseded by the public /thumbnails static mount below

    // Favorites (app/api/v1/routers/favorite.py)
    FAVORITES: "/favorites/",          // GET list; POST/DELETE + /{content_id}

    // Watch history (app/api/v1/routers/watch_history.py)
    HISTORY: "/history/",              // GET list
    HISTORY_RECORD: "/history/record", // POST
    HISTORY_CLEAR: "/history/clear",   // DELETE

    // Profile (app/api/v1/routers/profile.py)
    PROFILE: "/profile/",              // GET / PUT
    PROFILE_AVATAR: "/profile/avatar", // PUT multipart
  },

  STORAGE_KEYS: {
    ACCESS_TOKEN: "wl_access_token",
    REFRESH_TOKEN: "wl_refresh_token",
    API_KEY: "wl_api_key",
    USER: "wl_user",
  },
};
