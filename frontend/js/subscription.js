async function loadSubscriptionPage() {
  try {
     if (!requireAuth()) return;
  } catch {
     return;
  }
  renderNav("subscription");

  const grid = document.getElementById("plan-grid");
  grid.innerHTML = loadingHtml();

  let plans = [];
  try {
    plans = await Api.getPlans();
  } catch (err) {
    grid.innerHTML = emptyStateHtml("Couldn't load plans", err.message);
    return;
  }

  let currentPlanName = null;
  try {
    const sub = await Api.mySubscription();
    currentPlanName = sub?.plan_name ?? null;
    renderCurrentPlanBanner(sub);
  } catch (_) {
    document.getElementById("current-plan-banner").style.display = "none";
  }

  // Sort and feature by the real tier ranking (plan_level), not price.
  const sorted = [...plans].sort((a, b) => a.plan_level - b.plan_level);
  const featuredId = sorted.length >= 3 ? sorted[1].id : null;

  grid.innerHTML = plans.length
    ? sorted.map(p => planCardHtml(p, p.name === currentPlanName, p.id === featuredId)).join("")
    : emptyStateHtml("No plans available", "Ask an admin to create subscription plans.");

  grid.querySelectorAll("[data-plan-id]").forEach(btn => {
    btn.addEventListener("click", async () => {
      const planId = btn.dataset.planId;
      btn.disabled = true;
      btn.textContent = "Subscribing...";
      try {
        await Api.subscribe(planId);
        toast("Subscription updated.", "success");
        loadSubscriptionPage();
      } catch (err) {
        toast(err.message, "error");
        btn.disabled = false;
        btn.textContent = "Choose plan";
      }
    });
  });
}

function renderCurrentPlanBanner(sub) {
  const el = document.getElementById("current-plan-banner");
  if (!sub) { el.style.display = "none"; return; }
  const expiry = sub.end_date ? new Date(sub.end_date).toLocaleDateString() : null;
  el.style.display = "block";
  el.className = "card card-pad mt-24";
  el.innerHTML = `
    <div class="flex-between">
      <div>
        <span class="tag">Current plan</span>
        <h3 style="margin:4px 0 0;">${escapeHtml(sub.plan_name)}</h3>
        <p style="margin:4px 0 0;">Status: ${escapeHtml(sub.status)} ${sub.auto_renew ? "· Auto-renew on" : "· Auto-renew off"}</p>
      </div>
      <div style="text-align:right;">
        ${expiry ? `<span class="meta" style="color:var(--text-faint); display:block; margin-bottom:8px;">Renews / expires ${expiry}</span>` : ""}
        <div style="display:flex; gap:8px;">
          <button id="toggle-renew-btn" class="btn btn-ghost btn-sm">${sub.auto_renew ? "Turn off auto-renew" : "Turn on auto-renew"}</button>
          <button id="cancel-sub-btn" class="btn btn-danger btn-sm">Cancel</button>
        </div>
      </div>
    </div>
  `;

  document.getElementById("toggle-renew-btn")?.addEventListener("click", async (e) => {
    e.target.disabled = true;
    try {
      await Api.renewSubscription(!sub.auto_renew);
      toast("Auto-renew updated.", "success");
      loadSubscriptionPage();
    } catch (err) {
      toast(err.message, "error");
      e.target.disabled = false;
    }
  });

  document.getElementById("cancel-sub-btn")?.addEventListener("click", async (e) => {
    if (!confirm("Cancel your subscription? You'll lose access to plan-restricted content.")) return;
    e.target.disabled = true;
    try {
      await Api.cancelSubscription();
      toast("Subscription cancelled.", "success");
      loadSubscriptionPage();
    } catch (err) {
      toast(err.message, "error");
      e.target.disabled = false;
    }
  });
}

function planCardHtml(plan, isCurrent, isFeatured) {
  const price = Number(plan.price);
  return `
    <div class="card plan-card ${isFeatured ? "featured" : ""}">
      ${isFeatured ? '<span class="badge badge-featured" style="position:absolute; top:16px; right:16px;">Popular</span>' : ""}
      <span class="tag">${escapeHtml(plan.name)} · Tier ${plan.plan_level}</span>
      <div class="plan-price">${price === 0 ? "Free" : `₹${price}`} ${price > 0 ? `<span>/ ${plan.duration_days} days</span>` : ""}</div>
      <p style="margin-bottom:16px;">${escapeHtml(plan.description ?? "")}</p>
      <ul class="plan-features">
        <li>${plan.video_quality} streaming</li>
        <li>${plan.max_devices} device${plan.max_devices === 1 ? "" : "s"} at once</li>
        <li>${plan.download_allowed ? "Downloads allowed" : "Streaming only"}</li>
      </ul>
      <button class="btn ${isCurrent ? "btn-ghost" : "btn-primary"} btn-block" data-plan-id="${plan.id}" ${isCurrent ? "disabled" : ""}>
        ${isCurrent ? "Current plan" : "Choose plan"}
      </button>
    </div>
  `;
}

function loadingHtml() {
  return `<div class="empty-state"><div class="signal-loader"><span></span><span></span><span></span><span></span><span></span></div></div>`;
}
function emptyStateHtml(title, sub) { return `<div class="empty-state"><h3>${title}</h3><p>${sub}</p></div>`; }
function escapeHtml(str) { const div = document.createElement("div"); div.textContent = str ?? ""; return div.innerHTML; }

document.addEventListener("DOMContentLoaded", loadSubscriptionPage);
