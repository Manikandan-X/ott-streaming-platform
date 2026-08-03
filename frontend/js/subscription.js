let plansCache = [];
let mySubscriptionCache = null;
let hasActiveSubscription = false;
let lastFailedPaymentId = null;

async function loadSubscriptionPage() {
  try {
    if (!requireAuth()) return;
  } catch {
    return;
  }
  renderNav("subscription");

  document.getElementById("payment-banner").innerHTML = "";
  document.getElementById("expired-banner").innerHTML = "";

  const grid = document.getElementById("plan-grid");
  grid.innerHTML = loadingHtml();

  // Plans -- required for the page to mean anything, so a failure here is fatal for this view.
  try {
    plansCache = await Api.getPlans();
  } catch (err) {
    grid.innerHTML = networkErrorHtml(err, loadSubscriptionPage);
    return;
  }

  // Subscription -- absence (404) is a normal "not subscribed" state, not an error.
  mySubscriptionCache = null;
  try {
    mySubscriptionCache = await Api.mySubscription();
  } catch (err) {
    if (err.status !== 404 && err.status !== 403) {
      toast("Couldn't load your subscription status -- showing plans anyway.", "error");
    }
  }

  const sorted = [...plansCache].sort((a, b) => a.plan_level - b.plan_level);
  const featuredId = sorted.length >= 3 ? sorted[1].id : null;

  const isExpiredClientSide =
    mySubscriptionCache &&
    (mySubscriptionCache.status !== "ACTIVE" ||
      new Date(mySubscriptionCache.end_date).getTime() <= Date.now());

  hasActiveSubscription = !!mySubscriptionCache && !isExpiredClientSide;

  if (mySubscriptionCache && isExpiredClientSide) {
    renderExpiredBanner(mySubscriptionCache);
  }

  renderCurrentPlanBanner(hasActiveSubscription ? mySubscriptionCache : null);

  if (hasActiveSubscription) {
    await loadUsageMetrics();
  } else {
    document.getElementById("usage-metrics-mount").innerHTML = "";
  }

  grid.innerHTML = plansCache.length
    ? sorted.map(p => planCardHtml(p, hasActiveSubscription && p.name === mySubscriptionCache.plan_name, p.id === featuredId)).join("")
    : emptyStateHtml("No plans available", "Ask an admin to create subscription plans.");

  grid.querySelectorAll("[data-plan-id]").forEach(btn => {
    btn.addEventListener("click", () => {
      const plan = plansCache.find(p => p.id === Number(btn.dataset.planId));
      if (!plan) return;
      if (hasActiveSubscription) openProrationModal(plan);
      else openSubscribeModal(plan);
    });
  });
}

// ============================================================
// Expired / current-plan banners
// ============================================================

function renderExpiredBanner(sub) {
  const el = document.getElementById("expired-banner");
  el.innerHTML = `
    <div class="alert-banner alert-warn">
      <span class="alert-icon">⚠</span>
      <div>
        <div class="alert-title">Your ${escapeHtml(sub.plan_name)} plan has ended</div>
        <p class="alert-body">Streaming is paused until you pick a plan below. Your watch history and favorites are still saved.</p>
      </div>
    </div>
  `;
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

  document.getElementById("cancel-sub-btn")?.addEventListener("click", async () => {
    const ok = await confirmModal({
      title: "Cancel your subscription?",
      bodyHtml: `You'll lose access to ${escapeHtml(sub.plan_name)}-tier content immediately. This can't be undone -- you'd need to subscribe again to get access back.`,
      confirmLabel: "Cancel subscription",
      cancelLabel: "Keep my plan",
      danger: true,
    });
    if (!ok) return;
    try {
      await Api.cancelSubscription();
      toast("Subscription cancelled.", "success");
      loadSubscriptionPage();
    } catch (err) {
      toast(err.message, "error");
    }
  });
}

// ============================================================
// Usage metrics -- progress bars with 80% warning / exceeded state
// ============================================================

async function loadUsageMetrics() {
  const mount = document.getElementById("usage-metrics-mount");
  try {
    const m = await Api.getUsageMetrics();
    const pct = Math.min(m.usage_percentage, 100);
    const barClass = m.exceeded ? "exceeded" : (m.warning ? "warning" : "");
    mount.innerHTML = `
      <div class="card card-pad mt-24">
        <span class="tag">Usage on your plan</span>
        <div class="progress-row" style="margin-top:14px;">
          <div class="flex-between">
            <span>Devices</span>
            <span>${m.devices_used} / ${m.max_devices}</span>
          </div>
          <div class="progress-track"><div class="progress-fill ${barClass}" style="width:${pct}%"></div></div>
          ${m.exceeded ? `<p class="field-error" style="margin-top:6px;">Device limit exceeded -- sign out on another device or upgrade your plan.</p>` : ""}
          ${!m.exceeded && m.warning ? `<p class="field-hint" style="margin-top:6px; color:var(--gold);">You're close to your device limit.</p>` : ""}
        </div>
        <div class="stat-strip" style="margin-top:18px;">
          <div class="card stat-card"><div class="stat-value">${m.watched_contents}</div><div class="stat-label">Titles watched</div></div>
          <div class="card stat-card"><div class="stat-value">${m.completed_contents}</div><div class="stat-label">Completed</div></div>
          <div class="card stat-card"><div class="stat-value">${m.total_watch_minutes}</div><div class="stat-label">Minutes watched</div></div>
        </div>
      </div>
    `;
  } catch (err) {
    mount.innerHTML = ""; // non-critical -- fail silently rather than block the page
  }
}

// ============================================================
// Subscribe modal (no existing plan) -- payment method + failure banner/retry
// ============================================================

function openSubscribeModal(plan) {
  let root = document.getElementById("modal-root");
  if (!root) {
    root = document.createElement("div");
    root.id = "modal-root";
    document.body.appendChild(root);
  }
  root.innerHTML = `
    <div class="modal-backdrop">
      <div class="modal-card card">
        <h3>Subscribe to ${escapeHtml(plan.name)}</h3>
        <div class="modal-body">
          <p style="margin-bottom:14px;">₹${plan.price} / ${plan.duration_days} days</p>
          <div class="field">
            <label for="pay-method">Payment method</label>
            <select id="pay-method">
              <option value="CARD">Card</option>
              <option value="UPI">UPI</option>
              <option value="NET_BANKING">Net banking</option>
              <option value="WALLET">Wallet</option>
            </select>
          </div>
          <div class="field field-checkbox">
            <input id="pay-simulate-failure" type="checkbox" />
            <label for="pay-simulate-failure">Simulate a failed payment (test)</label>
          </div>
        </div>
        <div class="modal-actions">
          <button class="btn btn-ghost" id="modal-cancel-btn">Cancel</button>
          <button class="btn btn-primary" id="modal-confirm-btn">Pay &amp; subscribe</button>
        </div>
      </div>
    </div>
  `;

  const close = () => { root.innerHTML = ""; };
  root.querySelector("#modal-cancel-btn").addEventListener("click", close);
  root.querySelector(".modal-backdrop").addEventListener("click", (e) => {
    if (e.target.classList.contains("modal-backdrop")) close();
  });
  root.querySelector("#modal-confirm-btn").addEventListener("click", async (e) => {
    const method = document.getElementById("pay-method").value;
    const simulateFailure = document.getElementById("pay-simulate-failure").checked;
    e.target.disabled = true;
    e.target.textContent = "Processing...";
    try {
      const res = await Api.subscribe(plan.id, method, simulateFailure);
      close();
      if (res.payment_status === "FAILED") {
        lastFailedPaymentId = res.payment_id;
        renderPaymentFailureBanner(plan);
      } else {
        toast("Subscribed successfully.", "success");
        loadSubscriptionPage();
      }
    } catch (err) {
      e.target.disabled = false;
      e.target.textContent = "Pay & subscribe";
      toast(err.message, "error");
    }
  });
}

function renderPaymentFailureBanner(plan) {
  const el = document.getElementById("payment-banner");
  el.innerHTML = `
    <div class="alert-banner alert-warn">
      <span class="alert-icon">✕</span>
      <div style="flex:1;">
        <div class="alert-title">Payment failed</div>
        <p class="alert-body">Your payment for ${escapeHtml(plan.name)} didn't go through. No access has been granted -- retry with the same payment, or try a different plan/method above.</p>
        <div class="alert-actions">
          <button class="btn btn-primary btn-sm" id="retry-payment-btn">Retry payment</button>
        </div>
      </div>
    </div>
  `;
  document.getElementById("retry-payment-btn").addEventListener("click", async (e) => {
    if (!lastFailedPaymentId) return;
    e.target.disabled = true;
    e.target.textContent = "Retrying...";
    try {
      await Api.retryPayment(lastFailedPaymentId);
      toast("Payment succeeded -- you're subscribed.", "success");
      el.innerHTML = "";
      lastFailedPaymentId = null;
      loadSubscriptionPage();
    } catch (err) {
      toast(err.message, "error");
      e.target.disabled = false;
      e.target.textContent = "Retry payment";
    }
  });
}

// ============================================================
// Proration preview modal (upgrade/downgrade an existing plan)
// ============================================================

async function openProrationModal(plan) {
  let preview;
  try {
    preview = await Api.getProrationPreview(plan.id);
  } catch (err) {
    toast(err.message, "error");
    return;
  }

  const actionLabel = { UPGRADE: "Upgrade", DOWNGRADE: "Downgrade", NO_CHANGE: "No change" }[preview.action] ?? preview.action;

  const ok = await confirmModal({
    title: `${actionLabel} to ${escapeHtml(preview.new_plan)}`,
    bodyHtml: `
      <dl>
        <dt>Current plan</dt><dd>${escapeHtml(preview.current_plan)}</dd>
        <dt>New plan</dt><dd>${escapeHtml(preview.new_plan)}</dd>
        <dt>Days remaining</dt><dd>${preview.remaining_days}</dd>
        <dt>Unused credit</dt><dd>₹${preview.unused_amount}</dd>
        <dt>New plan price</dt><dd>₹${preview.new_plan_price}</dd>
        <dt>Amount due now</dt><dd>₹${preview.amount_to_pay}</dd>
      </dl>
    `,
    confirmLabel: preview.amount_to_pay > 0 ? `Pay ₹${preview.amount_to_pay} & switch` : "Switch plan",
  });
  if (!ok) return;

  try {
    const res = await Api.changePlan(plan.id);
    toast(res.message ?? "Plan updated.", "success");
    loadSubscriptionPage();
  } catch (err) {
    toast(err.message, "error");
  }
}

// ============================================================
// Rendering helpers
// ============================================================

function planCardHtml(plan, isCurrent, isFeatured) {
  const price = Number(plan.price);
  return `
    <div class="card plan-card ${isFeatured ? "featured" : ""}">
      ${isFeatured ? '<span class="badge badge-featured" style="position:absolute; top:16px; right:16px;">Popular</span>' : ""}
      <span class="tag">${escapeHtml(plan.name)} · Tier ${plan.plan_level}</span>
      <div class="plan-price">${price === 0 ? "Free" : `₹${price}`} ${price > 0 ? `<span>/ ${plan.duration_days} days</span>` : ""}</div>
      <p style="margin-bottom:16px;">${escapeHtml(plan.description ?? "")}</p>
      <ul class="plan-features">
        <li>${escapeHtml(plan.video_quality)} streaming</li>
        <li>${plan.max_devices} device${plan.max_devices === 1 ? "" : "s"} at once</li>
        <li>${plan.download_allowed ? "Downloads allowed" : "Streaming only"}</li>
      </ul>
      <button class="btn ${isCurrent ? "btn-ghost" : "btn-primary"} btn-block" data-plan-id="${plan.id}" ${isCurrent ? "disabled" : ""}>
        ${isCurrent ? "Current plan" : (hasActiveSubscription ? "Switch to this plan" : "Choose plan")}
      </button>
    </div>
  `;
}

function loadingHtml() {
  return `<div class="empty-state"><div class="signal-loader"><span></span><span></span><span></span><span></span><span></span></div></div>`;
}
function networkErrorHtml(err, retryFn) {
  const id = `retry-${Math.random().toString(36).slice(2)}`;
  setTimeout(() => document.getElementById(id)?.addEventListener("click", retryFn), 0);
  return `<div class="empty-state"><h3>${err.status === 0 ? "Can't reach the server" : "Something went wrong"}</h3><p>${escapeHtml(err.message)}</p><button id="${id}" class="btn btn-primary btn-sm mt-24">Retry</button></div>`;
}
function emptyStateHtml(title, sub) { return `<div class="empty-state"><h3>${title}</h3><p>${sub}</p></div>`; }
function escapeHtml(str) { const div = document.createElement("div"); div.textContent = str ?? ""; return div.innerHTML; }

document.addEventListener("DOMContentLoaded", loadSubscriptionPage);
