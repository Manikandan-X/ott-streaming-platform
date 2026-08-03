/**
 * Shared player for both video and music.
 * Media is fetched via authenticated fetch() (JWT + X-API-Key) and turned
 * into a blob: URL rather than ever being a plain hotlinkable <video src>.
 * Streaming enforces subscription state server-side on the initial fetch
 * -- but once a blob is downloaded, playback continues from local memory
 * regardless of what happens to the subscription afterwards. To actually
 * stop playback when a subscription expires/gets cancelled *mid-session*
 * (not just prevent stale cache on load), we poll subscription state
 * periodically while playing and forcibly stop if it's no longer valid.
 */
let currentBlobUrl = null;
let historyTimer = null;
let subscriptionCheckTimer = null;
let currentContentId = null;
let currentKind = null;

async function initPlayer(kind) {
  try {
    if (!requireAuth()) return;
  } catch {
    return;
  }
  renderNav("dashboard");
  currentKind = kind;

  const mount = document.getElementById("player-mount");
  const id = new URLSearchParams(location.search).get("id");
  currentContentId = id;

  if (!id) {
    mount.innerHTML = emptyStateHtml("No content selected", "Go back to Browse and pick something to play.");
    return;
  }

  let meta;
  try {
    meta = await Api.getContentById(id);
  } catch (err) {
    mount.innerHTML = err.status === 0
      ? networkErrorHtml(err, () => initPlayer(kind))
      : emptyStateHtml("Couldn't load this title", err.message);
    return;
  }

  mount.innerHTML = kind === "music" ? musicShellHtml(meta) : videoShellHtml(meta);
  wireFavoriteButton(meta);

  await loadStream(kind, id);

  window.addEventListener("beforeunload", teardownPlayer);
}

async function loadStream(kind, id) {
  const streamUrl = kind === "music" ? Api.streamMusicUrl(id) : Api.streamVideoUrl(id);
  const mediaEl = document.getElementById("media-el");

  try {
    if (currentBlobUrl) URL.revokeObjectURL(currentBlobUrl);
    currentBlobUrl = await fetchAuthedBlobUrl(streamUrl);
    mediaEl.src = currentBlobUrl;
    wireHistoryTracking(mediaEl, id);
    wireSubscriptionWatchdog(mediaEl);
  } catch (err) {
    if (err.status === 403) {
      document.getElementById("player-frame-inner").innerHTML = lockedPlaybackHtml(err.message);
    } else if (err.status === 0) {
      document.getElementById("player-frame-inner").innerHTML = networkErrorHtml(err, () => loadStream(kind, id));
    } else {
      document.getElementById("player-frame-inner").innerHTML = `<div class="empty-state"><h3>Playback failed</h3><p>${escapeHtml(err.message)}</p></div>`;
    }
  }
}

/**
 * Every 20s during playback, re-check the subscription. This is what
 * actually stops a song/video that's already buffered in memory from
 * continuing to play after the subscription is cancelled or expires
 * mid-session -- revoking the blob alone doesn't stop already-loaded
 * audio/video, so we also pause and swap in a locked-state message.
 */
function wireSubscriptionWatchdog(mediaEl) {
  if (subscriptionCheckTimer) clearInterval(subscriptionCheckTimer);
  subscriptionCheckTimer = setInterval(async () => {
    if (mediaEl.paused) return;
    try {
      const sub = await Api.mySubscription();
      const stillValid = sub.status === "ACTIVE" && new Date(sub.end_date).getTime() > Date.now();
      if (!stillValid) stopForExpiredSubscription(mediaEl, sub.status);
    } catch (err) {
      if (err.status === 404 || err.status === 403) stopForExpiredSubscription(mediaEl, "NONE");
      // Network errors during the watchdog are ignored -- don't interrupt
      // playback just because one background check failed to reach the server.
    }
  }, 20000);
}

function stopForExpiredSubscription(mediaEl, status) {
  mediaEl.pause();
  if (currentBlobUrl) { URL.revokeObjectURL(currentBlobUrl); currentBlobUrl = null; }
  mediaEl.removeAttribute("src");
  mediaEl.load?.();
  if (subscriptionCheckTimer) clearInterval(subscriptionCheckTimer);
  if (historyTimer) clearInterval(historyTimer);

  const label = status === "CANCELLED" ? "Your subscription was cancelled" : "Your subscription ended";
  document.getElementById("player-frame-inner").innerHTML = `
    <div class="player-locked">
      <span class="badge badge-locked">Playback stopped</span>
      <h2 style="margin-top:14px;">${label}</h2>
      <p>Streaming has been stopped for this session. Resubscribe to keep watching.</p>
      <a href="subscription.html" class="btn btn-primary">View plans</a>
    </div>
  `;
  toast("Playback stopped -- your subscription is no longer active.", "error");
}

function teardownPlayer() {
  if (currentBlobUrl) URL.revokeObjectURL(currentBlobUrl);
  if (historyTimer) clearInterval(historyTimer);
  if (subscriptionCheckTimer) clearInterval(subscriptionCheckTimer);
}

function wireHistoryTracking(mediaEl, contentId) {
  const record = (completed) => {
    Api.recordHistory({
      content_id: Number(contentId),
      watched_duration: Math.floor(mediaEl.currentTime || 0),
      completed,
    }).catch(() => {}); // best-effort, don't interrupt playback on failure
  };

  mediaEl.addEventListener("play", () => {
    if (historyTimer) clearInterval(historyTimer);
    historyTimer = setInterval(() => record(false), 15000);
  });
  mediaEl.addEventListener("pause", () => record(false));
  mediaEl.addEventListener("ended", () => {
    if (historyTimer) clearInterval(historyTimer);
    record(true);
  });
}

function wireFavoriteButton(meta) {
  const btn = document.getElementById("fav-toggle-btn");
  if (!btn) return;
  let active = false;

  Api.getFavorites().then(favs => {
    active = (favs ?? []).some(f => f.content_id === meta.id);
    btn.classList.toggle("active", active);
    btn.textContent = active ? "★ Favorited" : "☆ Add to favorites";
  }).catch(() => {});

  btn.addEventListener("click", async () => {
    btn.disabled = true;
    try {
      if (active) { await Api.removeFavorite(meta.id); active = false; }
      else { await Api.addFavorite(meta.id); active = true; }
      btn.classList.toggle("active", active);
      btn.textContent = active ? "★ Favorited" : "☆ Add to favorites";
    } catch (err) {
      toast(err.message, "error");
    } finally {
      btn.disabled = false;
    }
  });
}

function videoShellHtml(meta) {
  const poster = Api.staticUrl(meta.thumbnail_url);
  return `
    <div class="player-frame" id="player-frame-inner">
      <video id="media-el" controls autoplay ${poster ? `poster="${poster}"` : ""}></video>
    </div>
    <div class="player-meta flex-between">
      <div>
        <span class="badge badge-video">${meta.content_type}</span>
        <h1 style="font-size:22px; margin-top:10px;">${escapeHtml(meta.title ?? "")}</h1>
        <p>${escapeHtml(meta.description ?? "")}</p>
        <p style="font-size:12px; color:var(--text-faint);">${meta.release_year ?? ""} · ${meta.subscription_plan_name ?? ""} plan · ${meta.category_name ?? ""}</p>
      </div>
      <button id="fav-toggle-btn" class="btn btn-ghost btn-sm">☆ Add to favorites</button>
    </div>
  `;
}

function musicShellHtml(meta) {
  const art = Api.staticUrl(meta.thumbnail_url);
  return `
    <div class="player-frame" id="player-frame-inner">
      <div class="music-visual">
        ${art
          ? `<img src="${art}" alt="" class="music-art" />`
          : `<div class="signal-loader" style="height:60px;"><span></span><span></span><span></span><span></span><span></span></div>`}
      </div>
      <audio id="media-el" controls autoplay style="width:100%; padding:16px;"></audio>
    </div>
    <div class="player-meta flex-between">
      <div>
        <span class="badge badge-music">Music</span>
        <h1 style="font-size:22px; margin-top:10px;">${escapeHtml(meta.title ?? "")}</h1>
        <p>${escapeHtml(meta.description ?? "")}</p>
        <p style="font-size:12px; color:var(--text-faint);">${meta.release_year ?? ""} · ${meta.subscription_plan_name ?? ""} plan</p>
      </div>
      <button id="fav-toggle-btn" class="btn btn-ghost btn-sm">☆ Add to favorites</button>
    </div>
  `;
}

function lockedPlaybackHtml(message) {
  // Backend sends four distinct 403s here, each handled with its own copy:
  //   "Active subscription required."                              -- no plan at all
  //   "Upgrade your subscription to access this content."          -- has a plan, but too low-tier
  //   "Subscription is currently paused."                          -- paused (no resume endpoint yet)
  //   "Your subscription has expired. Please renew to continue..." -- expired
  const msg = message ?? "";
  let heading = "You need an active plan to stream this";
  let label = "Subscription required";
  if (/upgrade/i.test(msg)) { heading = "This title needs a higher plan"; label = "Upgrade required"; }
  else if (/paused/i.test(msg)) { heading = "Your subscription is paused"; label = "Paused"; }
  else if (/expired/i.test(msg)) { heading = "Your subscription has expired"; label = "Expired"; }

  return `
    <div class="player-locked">
      <span class="badge badge-locked">${label}</span>
      <h2 style="margin-top:14px;">${heading}</h2>
      <p>${escapeHtml(msg || "Choose a plan to unlock streaming.")}</p>
      <a href="subscription.html" class="btn btn-primary">View plans</a>
    </div>
  `;
}

function networkErrorHtml(err, retryFn) {
  const id = `retry-${Math.random().toString(36).slice(2)}`;
  setTimeout(() => document.getElementById(id)?.addEventListener("click", retryFn), 0);
  return `
    <div class="empty-state">
      <h3>Can't reach the server</h3>
      <p>${escapeHtml(err.message)}</p>
      <button id="${id}" class="btn btn-primary btn-sm mt-24">Retry</button>
    </div>
  `;
}

function emptyStateHtml(title, sub) {
  return `<div class="empty-state"><h3>${escapeHtml(title)}</h3><p>${escapeHtml(sub ?? "")}</p></div>`;
}
function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}
