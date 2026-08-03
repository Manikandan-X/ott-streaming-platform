async function loadProfile() {
  try {
     if (!requireAuth()) return;
  } catch {
     return;
  }
  renderNav("profile");

  try {
    const profile = await Api.getProfile();
    Store.user = { ...Store.user, ...profile };
    renderProfileCard(profile);
    wireEditName(profile);
    wireAvatarUpload();
  } catch (err) {
    document.getElementById("profile-card").innerHTML = emptyStateHtml("Couldn't load profile", err.message);
  }

  document.getElementById("apikey-value").textContent = maskKey(Store.apiKey);

  document.getElementById("apikey-toggle").addEventListener("click", (e) => {
    const el = document.getElementById("apikey-value");
    const showing = e.target.textContent === "Hide";
    el.textContent = showing ? maskKey(Store.apiKey) : (Store.apiKey ?? "No key on file");
    e.target.textContent = showing ? "Show" : "Hide";
  });

  document.getElementById("apikey-regenerate").addEventListener("click", async (e) => {
    e.target.disabled = true;
    e.target.textContent = "Regenerating...";
    try {
      const res = await Api.regenerateApiKey();
      Store.apiKey = res.api_key;
      document.getElementById("apikey-value").textContent = maskKey(Store.apiKey);
      toast("New API key generated.", "success");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      e.target.disabled = false;
      e.target.textContent = "Regenerate key";
    }
  });

  document.getElementById("apikey-revoke").addEventListener("click", async (e) => {
    if (!confirm("Revoke your API key? Streaming will stop working until you generate a new one.")) return;
    e.target.disabled = true;
    try {
      await Api.revokeApiKey();
      Store.apiKey = null;
      document.getElementById("apikey-value").textContent = maskKey(null);
      toast("API key revoked.", "success");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      e.target.disabled = false;
    }
  });

  document.getElementById("clear-history-btn").addEventListener("click", async (e) => {
    if (!confirm("Clear your entire watch history? This can't be undone.")) return;
    e.target.disabled = true;
    try {
      await Api.clearHistory();
      renderList("history-list", [], "No watch history yet", "Titles you watch or play will show up here.");
      toast("Watch history cleared.", "success");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      e.target.disabled = false;
    }
  });

  try {
    const history = await Api.getHistory();
    renderList("history-list", history, "No watch history yet", "Titles you watch or play will show up here.");
  } catch (_) {
    renderList("history-list", [], "No watch history yet", "Titles you watch or play will show up here.");
  }

  try {
    const favorites = await Api.getFavorites();
    renderList("favorites-list", favorites, "No favorites yet", "Star content you love and it'll be pinned here.");
  } catch (_) {
    renderList("favorites-list", [], "No favorites yet", "Star content you love and it'll be pinned here.");
  }

  await loadBillingTable();
}

async function loadBillingTable() {
  const body = document.getElementById("billing-table-body");
  try {
    const payments = await Api.getPayments();
    body.innerHTML = payments.length
      ? payments.map(billingRowHtml).join("")
      : `<tr><td colspan="6"><div class="empty-state"><h3>No payments yet</h3><p>Your billing history will show up here once you subscribe.</p></div></td></tr>`;

    body.querySelectorAll("[data-retry-payment]").forEach(btn => {
      btn.addEventListener("click", async () => {
        btn.disabled = true;
        btn.textContent = "Retrying...";
        try {
          await Api.retryPayment(btn.dataset.retryPayment);
          toast("Payment succeeded -- your subscription is active.", "success");
          await loadBillingTable();
        } catch (err) {
          toast(err.message, "error");
          btn.disabled = false;
          btn.textContent = "Retry";
        }
      });
    });
  } catch (err) {
    body.innerHTML = `<tr><td colspan="6"><div class="empty-state"><h3>Couldn't load billing history</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

function billingRowHtml(p) {
  const date = p.paid_at ? new Date(p.paid_at).toLocaleDateString() : "--";
  const statusBadge = {
    SUCCESS: '<span class="badge badge-music">Success</span>',
    FAILED: '<span class="badge badge-locked">Failed</span>',
    PENDING: '<span class="badge badge-featured">Pending</span>',
    REFUNDED: '<span class="badge badge-video">Refunded</span>',
  }[p.status] ?? escapeHtml(p.status);
  return `
    <tr>
      <td>${date}</td>
      <td>${escapeHtml(p.plan_name)}</td>
      <td>₹${p.final_amount}</td>
      <td>${escapeHtml(p.payment_method)}</td>
      <td>${statusBadge}</td>
      <td>${p.status === "FAILED" ? `<button class="btn btn-ghost btn-sm" data-retry-payment="${p.id}">Retry</button>` : ""}</td>
    </tr>
  `;
}

function renderProfileCard(profile) {
  const initials = (profile.full_name ?? "?").split(" ").map(s => s[0]).slice(0, 2).join("").toUpperCase();
  document.getElementById("profile-card").innerHTML = `
    <div class="avatar-ring" id="avatar-mount"><span>${initials}</span></div>
    <input type="file" id="avatar-input" accept="image/*" style="display:none;" />
    <button id="avatar-btn" class="btn btn-ghost btn-sm" style="margin-bottom:14px;">Change photo</button>

    <div id="name-display">
      <h3 style="margin-bottom:2px;">${escapeHtml(profile.full_name ?? "")}</h3>
      <p style="margin-bottom:16px;">${escapeHtml(profile.email ?? "")}</p>
      <button id="edit-name-btn" class="btn btn-ghost btn-sm" style="margin-bottom:16px;">Edit name</button>
    </div>
    <form id="name-form" style="display:none;">
      <div class="field">
        <label for="full-name-input">Full name</label>
        <input id="full-name-input" type="text" value="${escapeHtml(profile.full_name ?? "")}" minlength="3" maxlength="100" />
      </div>
      <div style="display:flex; gap:8px;">
        <button type="submit" class="btn btn-primary btn-sm">Save</button>
        <button type="button" id="cancel-name-btn" class="btn btn-ghost btn-sm">Cancel</button>
      </div>
    </form>

    <div class="flex-between" style="border-top:1px solid var(--border); padding-top:14px;">
      <span class="tag">Role</span>
      <span>${escapeHtml(profile.role ?? "USER")}</span>
    </div>
    <div class="flex-between" style="padding-top:8px;">
      <span class="tag">Status</span>
      <span>${profile.is_verified ? "Verified" : "Unverified"}</span>
    </div>
  `;

  if (profile.avatar_url) {

      const avatarMount = document.getElementById("avatar-mount");

      const img = document.createElement("img");

      img.src =
          CONFIG.API_BASE_URL.replace("/api/v1", "") +
          profile.avatar_url;

      img.alt = "Avatar";

      img.style.width = "100%";
      img.style.height = "100%";
      img.style.objectFit = "cover";
      img.style.borderRadius = "50%";

      avatarMount.innerHTML = "";

      avatarMount.appendChild(img);
  }
}

function wireEditName(profile) {
  document.getElementById("edit-name-btn")?.addEventListener("click", () => {
    document.getElementById("name-display").style.display = "none";
    document.getElementById("name-form").style.display = "block";
  });
  document.getElementById("cancel-name-btn")?.addEventListener("click", () => {
    document.getElementById("name-display").style.display = "block";
    document.getElementById("name-form").style.display = "none";
  });
  document.getElementById("name-form")?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const newName = document.getElementById("full-name-input").value.trim();
    if (newName.length < 3) { toast("Name needs at least 3 characters.", "error"); return; }
    try {
      const updated = await Api.updateProfile(newName);
      Store.user = { ...Store.user, full_name: updated.full_name };
      toast("Profile updated.", "success");
      loadProfile();
    } catch (err) {
      toast(err.message, "error");
    }
  });
}

function wireAvatarUpload() {
  const btn = document.getElementById("avatar-btn");
  const input = document.getElementById("avatar-input");
  btn?.addEventListener("click", () => input.click());
  input?.addEventListener("change", async () => {
    const file = input.files[0];
    if (!file) return;
    const fd = new FormData();
    fd.append("avatar", file);
    btn.disabled = true;
    btn.textContent = "Uploading...";
    try {
      await Api.updateAvatar(fd);
      toast("Photo updated.", "success");
      loadProfile();
    } catch (err) {
      toast(err.message, "error");
    } finally {
      btn.disabled = false;
      btn.textContent = "Change photo";
    }
  });
}

async function renderList(mountId, items, emptyTitle, emptySub) {
  const mount = document.getElementById(mountId);

  if (!items || !items.length) {
    mount.innerHTML = emptyStateHtml(emptyTitle, emptySub);
    return;
  }

  mount.innerHTML = `
    <div class="rail">
      ${items.map(i => `
        <div class="tile"
             data-content-id="${i.content_id}"
             data-content-type="${i.content_type}">

          <div class="tile-thumb ${i.content_type === "MUSIC" ? "music" : ""}">
            ${Api.staticUrl(i.thumbnail_url)
              ? `<img src="${Api.staticUrl(i.thumbnail_url)}" alt="" loading="lazy" />`
              : (i.content_type === "MUSIC" ? "♪" : "▶")}
          </div>

          <div class="tile-body">
            <h4>${escapeHtml(i.title ?? "")}</h4>
            <span class="meta">
              ${escapeHtml(i.content_type ?? "")}
              ${i.completed ? " · Completed" : ""}
            </span>
          </div>

        </div>
      `).join("")}
    </div>
  `;

  // Click event
  mount.querySelectorAll("[data-content-id]").forEach(el => {

    el.addEventListener("click", () => {

      const id = el.dataset.contentId;
      const type = el.dataset.contentType;

      window.location.href =
        type === "MUSIC"
          ? `music-player.html?id=${id}`
          : `video-player.html?id=${id}`;
    });

  });
}


function maskKey(key) {
  if (!key) return "No key on file";
  return key.length > 8 ? `${key.slice(0, 4)}${"•".repeat(8)}${key.slice(-4)}` : "•".repeat(key.length);
}
function emptyStateHtml(title, sub) { return `<div class="empty-state"><h3>${title}</h3><p>${sub}</p></div>`; }
function escapeHtml(str) { const div = document.createElement("div"); div.textContent = str ?? ""; return div.innerHTML; }

document.addEventListener("DOMContentLoaded", loadProfile);
