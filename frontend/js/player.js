/**
 * Shared player for both video and music.
 * Media is fetched via authenticated fetch() (JWT + X-API-Key) and turned
 * into a blob: URL rather than ever being a plain hotlinkable <video src>.
 * Streaming also enforces "must have an active subscription" server-side
 * (any active plan, not tiered) -- a 403 here means "subscribe to watch".
 */
let currentBlobUrl = null;
let historyTimer = null;

async function initPlayer(kind) {
  try {
     if (!requireAuth()) return;
  } catch {
     return;
  }
  renderNav("dashboard");

  const mount = document.getElementById("player-mount");
  const id = new URLSearchParams(location.search).get("id");

  if (!id) {
    mount.innerHTML = emptyStateHtml("No content selected", "Go back to Browse and pick something to play.");
    return;
  }

  let meta;
  try {
    meta = await Api.getContentById(id);
  } catch (err) {
    mount.innerHTML = emptyStateHtml("Couldn't load this title", err.message);
    return;
  }

  mount.innerHTML = kind === "music" ? musicShellHtml(meta) : videoShellHtml(meta);
  wireFavoriteButton(meta);

  const streamUrl = kind === "music" ? Api.streamMusicUrl(id) : Api.streamVideoUrl(id);
  const mediaEl = document.getElementById("media-el");

  try {
    if (currentBlobUrl) URL.revokeObjectURL(currentBlobUrl);
    currentBlobUrl = await fetchAuthedBlobUrl(streamUrl);
    mediaEl.src = currentBlobUrl;
    wireHistoryTracking(mediaEl, id);
  } catch (err) {
    document.getElementById("player-frame-inner").innerHTML = err.status === 403
      ? lockedPlaybackHtml(err.message)
      : `<div class="empty-state"><h3>Playback failed</h3><p>${escapeHtml(err.message)}</p></div>`;
  }

  window.addEventListener("beforeunload", () => {
    if (currentBlobUrl) URL.revokeObjectURL(currentBlobUrl);
    if (historyTimer) clearInterval(historyTimer);
  });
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
  return `
    <div class="player-frame" id="player-frame-inner">
      <div class="music-visual">
        <div class="signal-loader" style="height:60px;"><span></span><span></span><span></span><span></span><span></span></div>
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
  // Backend sends two distinct 403s, both handled here:
  //   "Active subscription required." -- no plan at all
  //   "Upgrade your subscription to access this content." -- has a plan, but it's too low-tier
  const isUpgrade = /upgrade/i.test(message ?? "");
  return `
    <div class="player-locked">
      <span class="badge badge-locked">${isUpgrade ? "Upgrade required" : "Subscription required"}</span>
      <h2 style="margin-top:14px;">${isUpgrade ? "This title needs a higher plan" : "You need an active plan to stream this"}</h2>
      <p>${escapeHtml(message ?? "Choose a plan to unlock streaming.")}</p>
      <a href="subscription.html" class="btn btn-primary">View plans</a>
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
