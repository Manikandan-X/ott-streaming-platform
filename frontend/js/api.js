/**
 * Fetch wrapper. Attaches:
 *   Authorization: Bearer <access_token>   (unless auth:false)
 *   X-API-Key: <api_key>                    (unless apiKey:false)
 * Handles a single silent refresh-token retry on 401 before giving up.
 */
const Store = {
  get accessToken() { return localStorage.getItem(CONFIG.STORAGE_KEYS.ACCESS_TOKEN); },
  set accessToken(v) { v ? localStorage.setItem(CONFIG.STORAGE_KEYS.ACCESS_TOKEN, v) : localStorage.removeItem(CONFIG.STORAGE_KEYS.ACCESS_TOKEN); },

  get refreshToken() { return localStorage.getItem(CONFIG.STORAGE_KEYS.REFRESH_TOKEN); },
  set refreshToken(v) { v ? localStorage.setItem(CONFIG.STORAGE_KEYS.REFRESH_TOKEN, v) : localStorage.removeItem(CONFIG.STORAGE_KEYS.REFRESH_TOKEN); },

  get apiKey() { return localStorage.getItem(CONFIG.STORAGE_KEYS.API_KEY); },
  set apiKey(v) { v ? localStorage.setItem(CONFIG.STORAGE_KEYS.API_KEY, v) : localStorage.removeItem(CONFIG.STORAGE_KEYS.API_KEY); },

  get user() {
    const raw = localStorage.getItem(CONFIG.STORAGE_KEYS.USER);
    return raw ? JSON.parse(raw) : null;
  },
  set user(v) { v ? localStorage.setItem(CONFIG.STORAGE_KEYS.USER, JSON.stringify(v)) : localStorage.removeItem(CONFIG.STORAGE_KEYS.USER); },

  clear() {
    localStorage.removeItem(CONFIG.STORAGE_KEYS.ACCESS_TOKEN);
    localStorage.removeItem(CONFIG.STORAGE_KEYS.REFRESH_TOKEN);
    localStorage.removeItem(CONFIG.STORAGE_KEYS.API_KEY);
    localStorage.removeItem(CONFIG.STORAGE_KEYS.USER);
  },
};

class ApiError extends Error {
  constructor(message, status, data) {
    super(message);
    this.status = status;
    this.data = data;
  }
}

let refreshInFlight = null;

async function tryRefreshToken() {
  if (!Store.refreshToken) return false;
  if (refreshInFlight) return refreshInFlight;

  refreshInFlight = (async () => {
    try {
      const res = await fetch(`${CONFIG.API_BASE_URL}${CONFIG.ENDPOINTS.REFRESH_TOKEN}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: Store.refreshToken }),
      });
      if (!res.ok) return false;
      const data = await res.json();
      Store.accessToken = data.access_token;
      Store.refreshToken = data.refresh_token;
      return true;
    } catch (_) {
      return false;
    } finally {
      refreshInFlight = null;
    }
  })();

  return refreshInFlight;
}

async function apiRequest(path, options = {}) {
  const {
    method = "GET",
    body = null,
    auth = true,
    apiKey = false,
    headers = {},
    isFormData = false,
    isUrlEncoded = false,
    _retried = false,
  } = options;

  const finalHeaders = { ...headers };
  if (!isFormData && !isUrlEncoded) finalHeaders["Content-Type"] = "application/json";
  if (isUrlEncoded) finalHeaders["Content-Type"] = "application/x-www-form-urlencoded";
  if (auth && Store.accessToken) finalHeaders["Authorization"] = `Bearer ${Store.accessToken}`;
  if (apiKey && Store.apiKey) finalHeaders["X-API-Key"] = Store.apiKey;

  let response;
  try {
    response = await fetch(`${CONFIG.API_BASE_URL}${path}`, {
      method,
      headers: finalHeaders,
      body: body ? (isFormData || isUrlEncoded ? body : JSON.stringify(body)) : undefined,
    });
  } catch (networkErr) {
    throw new ApiError("Network error -- is the backend running on " + CONFIG.API_BASE_URL + "?", 0, null);
  }

  if (response.status === 401 && auth && !_retried) {
    const refreshed = await tryRefreshToken();
    if (refreshed) {
      return apiRequest(path, { ...options, _retried: true });
    }
    Store.clear();
    if (!location.pathname.endsWith("index.html") && location.pathname !== "/") {
      window.location.href = "index.html?expired=1";
    }
  }

  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await response.json().catch(() => null);
  }

  if (!response.ok) {
    const detail = Array.isArray(data?.detail)
      ? data.detail.map(d => d.msg).join(", ")
      : (data?.detail || data?.message || `Request failed (${response.status})`);
    throw new ApiError(detail, response.status, data);
  }

  return data;
}

const Api = {
  // Auth
  register: (payload) => apiRequest(CONFIG.ENDPOINTS.REGISTER, { method: "POST", body: payload, auth: false }),
  login: (email, password) => {
    const form = new URLSearchParams();
    form.set("username", email); // backend's OAuth2PasswordRequestForm maps username -> email
    form.set("password", password);
    return apiRequest(CONFIG.ENDPOINTS.LOGIN, { method: "POST", body: form, isUrlEncoded: true, auth: false });
  },
  me: () => apiRequest(CONFIG.ENDPOINTS.ME),
  changePassword: (current_password, new_password) =>
    apiRequest(CONFIG.ENDPOINTS.CHANGE_PASSWORD, { method: "PUT", body: { current_password, new_password } }),
  logout: () => apiRequest(CONFIG.ENDPOINTS.LOGOUT, { method: "POST" }),

  // API Key
  generateApiKey: () => apiRequest(CONFIG.ENDPOINTS.API_KEY_GENERATE, { method: "POST" }),
  getMyApiKey: () => apiRequest(CONFIG.ENDPOINTS.API_KEY_MY),
  regenerateApiKey: () => apiRequest(CONFIG.ENDPOINTS.API_KEY_REGENERATE, { method: "PUT" }),
  revokeApiKey: () => apiRequest(CONFIG.ENDPOINTS.API_KEY_REVOKE, { method: "DELETE" }),

  // Subscriptions
  getPlans: () => apiRequest(CONFIG.ENDPOINTS.PLANS, { auth: false }),
  subscribe: (planId) => apiRequest(`${CONFIG.ENDPOINTS.SUBSCRIBE}/${planId}`, { method: "POST" }),
  mySubscription: () => apiRequest(CONFIG.ENDPOINTS.MY_SUBSCRIPTION),
  renewSubscription: (autoRenew) => apiRequest(CONFIG.ENDPOINTS.RENEW_SUBSCRIPTION, { method: "PUT", body: { auto_renew: autoRenew } }),
  cancelSubscription: () => apiRequest(CONFIG.ENDPOINTS.CANCEL_SUBSCRIPTION, { method: "DELETE" }),

  // Content (public)
  getAllContent: () => apiRequest(CONFIG.ENDPOINTS.CONTENT_ALL, { auth: false }),
  getMovies: () => apiRequest(CONFIG.ENDPOINTS.CONTENT_MOVIES, { auth: false }),
  getSeries: () => apiRequest(CONFIG.ENDPOINTS.CONTENT_SERIES, { auth: false }),
  getMusic: () => apiRequest(CONFIG.ENDPOINTS.CONTENT_MUSIC, { auth: false }),
  getFeatured: () => apiRequest(CONFIG.ENDPOINTS.CONTENT_FEATURED, { auth: false }),
  getTrending: () => apiRequest(CONFIG.ENDPOINTS.CONTENT_TRENDING, { auth: false }),
  searchContent: (keyword) => apiRequest(`${CONFIG.ENDPOINTS.CONTENT_SEARCH}?keyword=${encodeURIComponent(keyword)}`, { auth: false }),
  getByCategory: (categoryId) => apiRequest(`${CONFIG.ENDPOINTS.CONTENT_BY_CATEGORY}/${categoryId}`, { auth: false }),
  getContentById: (id) => apiRequest(`${CONFIG.ENDPOINTS.CONTENT_BY_ID}/${id}`, { auth: false }),

  // Admin
  getAdminUsers: () => apiRequest(CONFIG.ENDPOINTS.ADMIN_USERS),
  updateAdminUser: (id, payload) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_USERS}/${id}`, { method: "PUT", body: payload }),
  deleteAdminUser: (id) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_USERS}/${id}`, { method: "DELETE" }),

  getAdminContent: () => apiRequest(CONFIG.ENDPOINTS.ADMIN_CONTENT),
  getAdminContentById: (id) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_CONTENT}/${id}`),
  uploadContent: (formData) => apiRequest(CONFIG.ENDPOINTS.ADMIN_CONTENT, { method: "POST", body: formData, isFormData: true }),
  updateContent: (id, payload) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_CONTENT}/${id}`, { method: "PUT", body: payload }),
  deleteContent: (id) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_CONTENT}/${id}`, { method: "DELETE" }),
  enableContent: (id) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_CONTENT_ENABLE}/${id}/enable`, { method: "PATCH" }),
  disableContent: (id) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_CONTENT_DISABLE}/${id}/disable`, { method: "PATCH" }),

  getAdminPlans: () => apiRequest(CONFIG.ENDPOINTS.ADMIN_PLANS),
  createAdminPlan: (payload) => apiRequest(CONFIG.ENDPOINTS.ADMIN_PLANS, { method: "POST", body: payload }),
  updateAdminPlan: (id, payload) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_PLANS}/${id}`, { method: "PUT", body: payload }),
  deleteAdminPlan: (id) => apiRequest(`${CONFIG.ENDPOINTS.ADMIN_PLANS}/${id}`, { method: "DELETE" }),

  getAdminCategories: () => apiRequest(CONFIG.ENDPOINTS.ADMIN_CATEGORIES),

  getDashboard: () => apiRequest(CONFIG.ENDPOINTS.ADMIN_DASHBOARD),

  // Streaming -- URLs are fetched manually (see player.js) so headers can be attached
  streamVideoUrl: (id) => `${CONFIG.API_BASE_URL}${CONFIG.ENDPOINTS.STREAM_VIDEO}/${id}`,
  streamMusicUrl: (id) => `${CONFIG.API_BASE_URL}${CONFIG.ENDPOINTS.STREAM_MUSIC}/${id}`,
  streamThumbnailUrl: (id) => `${CONFIG.API_BASE_URL}${CONFIG.ENDPOINTS.STREAM_THUMBNAIL}/${id}`,

  // Public, unauthenticated static assets (main.py mounts /avatars and /thumbnails).
  // content.thumbnail_url and profile.avatar_url already come back as "/thumbnails/x.jpg"
  // or "/avatars/x.webp" -- just prefix with the host.
  staticUrl: (path) => path ? `${CONFIG.STATIC_BASE_URL}${path}` : null,

  // Favorites
  getFavorites: () => apiRequest(CONFIG.ENDPOINTS.FAVORITES),
  addFavorite: (contentId) => apiRequest(`${CONFIG.ENDPOINTS.FAVORITES}${contentId}`, { method: "POST" }),
  removeFavorite: (contentId) => apiRequest(`${CONFIG.ENDPOINTS.FAVORITES}${contentId}`, { method: "DELETE" }),

  // Watch history
  getHistory: () => apiRequest(CONFIG.ENDPOINTS.HISTORY),
  recordHistory: (payload) => apiRequest(CONFIG.ENDPOINTS.HISTORY_RECORD, { method: "POST", body: payload }),
  clearHistory: () => apiRequest(CONFIG.ENDPOINTS.HISTORY_CLEAR, { method: "DELETE" }),

  // Profile
  getProfile: () => apiRequest(CONFIG.ENDPOINTS.PROFILE),
  updateProfile: (fullName) => apiRequest(CONFIG.ENDPOINTS.PROFILE, { method: "PUT", body: { full_name: fullName } }),
  updateAvatar: (formData) => apiRequest(CONFIG.ENDPOINTS.PROFILE_AVATAR, { method: "PUT", body: formData, isFormData: true }),
};

/** Fetch an authenticated media/thumbnail blob and return an object URL, or null on failure. */
async function fetchAuthedBlobUrl(url) {
  const headers = {};
  if (Store.accessToken) headers["Authorization"] = `Bearer ${Store.accessToken}`;
  if (Store.apiKey) headers["X-API-Key"] = Store.apiKey;
  const res = await fetch(url, { headers });
  if (!res.ok) throw new ApiError(`Request failed (${res.status})`, res.status, null);
  const blob = await res.blob();
  return URL.createObjectURL(blob);
}
