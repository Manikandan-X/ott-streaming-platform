let categoriesCache = [];
let plansCache = [];
let contentCache = [];

async function initAdminPage() {
  try {
    if (!requireAuth()) return;
  } catch {
    return;
  }
  renderNav("admin");

  if (!isAdmin()) {
    document.querySelector("main").innerHTML = `<div class="empty-state"><h3>Admins only</h3><p>Your account doesn't have access to this page.</p></div>`;
    return;
  }

  wireTabs();
  await loadDashboardStats();
  await loadCategories();     // needed before the content form/table can render properly
  await loadPlans();          // needed before the content form's plan dropdown can render
  wireContentForm();
  wirePlanForm();
  await loadContentTable();
  await loadUsersTable();
}

// ============================================================
// Tabs
// ============================================================

function wireTabs() {
  const loaded = new Set(["dashboard", "content", "plans", "categories", "users"]);
  const tabs = document.querySelectorAll(".admin-tab");
  tabs.forEach(tab => {
    tab.addEventListener("click", async () => {
      tabs.forEach(t => t.classList.remove("active"));
      tab.classList.add("active");
      document.querySelectorAll(".admin-panel").forEach(p => p.hidden = true);
      document.getElementById(`panel-${tab.dataset.tab}`).hidden = false;

      if (loaded.has(tab.dataset.tab)) return;
      loaded.add(tab.dataset.tab);
      if (tab.dataset.tab === "payments") await loadAdminPayments();
      if (tab.dataset.tab === "reports") { wireReportButtons(); await loadReports(); }
      if (tab.dataset.tab === "audit") await loadAuditLog();
    });
  });
}

// ============================================================
// Dashboard
// ============================================================

async function loadDashboardStats() {
  const mount = document.getElementById("stats-mount");
  try {
    const stats = await Api.getDashboard();
    mount.innerHTML = `
      <div class="card stat-card"><div class="stat-value">${stats.total_users}</div><div class="stat-label">Users</div></div>
      <div class="card stat-card"><div class="stat-value">${stats.total_subscribers}</div><div class="stat-label">Subscribers</div></div>
      <div class="card stat-card"><div class="stat-value">₹${stats.total_revenue}</div><div class="stat-label">Revenue</div></div>
      <div class="card stat-card"><div class="stat-value">${stats.total_movies}</div><div class="stat-label">Movies</div></div>
      <div class="card stat-card"><div class="stat-value">${stats.total_music}</div><div class="stat-label">Music</div></div>
      <div class="card stat-card"><div class="stat-value">${stats.streams_today}</div><div class="stat-label">Streams today</div></div>
    `;
  } catch (err) {
    mount.innerHTML = emptyStateHtml("Couldn't load dashboard stats", err.message);
  }
}

// ============================================================
// Categories (read-only -- GET /admin/categories is the only route)
// ============================================================

async function loadCategories() {
  const body = document.getElementById("categories-table-body");
  try {
    categoriesCache = await Api.getAdminCategories();
    body.innerHTML = categoriesCache.length
      ? categoriesCache.map(c => `<tr><td>${c.id}</td><td>${escapeHtml(c.name)}</td></tr>`).join("")
      : `<tr><td colspan="2"><div class="empty-state"><h3>No categories yet</h3><p>Add rows to the \`categories\` table to get started.</p></div></td></tr>`;

    const select = document.getElementById("c-category");
    select.innerHTML = categoriesCache.length
      ? categoriesCache.map(c => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join("")
      : `<option value="">No categories -- add one in the DB first</option>`;
  } catch (err) {
    body.innerHTML = `<tr><td colspan="2"><div class="empty-state"><h3>Couldn't load categories</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

// ============================================================
// Plans
// ============================================================

function wirePlanForm() {
  const form = document.getElementById("plan-form");
  const cancelBtn = document.getElementById("plan-cancel-edit-btn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(form);

    const name = form.name.value.trim();
    const planLevel = Number(form.plan_level.value);
    let valid = true;
    if (!name) { setFieldError(form.name, "Plan name is required."); valid = false; }
    if (!planLevel || planLevel < 1) { setFieldError(form.plan_level, "Enter a tier level of 1 or higher."); valid = false; }
    if (!valid) return;

    const payload = {
      name,
      plan_level: planLevel,
      description: form.description.value.trim(),
      price: Number(form.price.value || 0),
      duration_days: Number(form.duration_days.value || 30),
      max_devices: Number(form.max_devices.value || 1),
      video_quality: form.video_quality.value,
      download_allowed: form.download_allowed.checked,
      is_active: form.is_active.checked,
    };

    const editId = document.getElementById("p-edit-id").value;
    const btn = document.getElementById("plan-submit-btn");
    btn.disabled = true;
    btn.textContent = editId ? "Saving..." : "Creating...";
    try {
      if (editId) await Api.updateAdminPlan(editId, payload);
      else await Api.createAdminPlan(payload);
      toast(editId ? "Plan updated." : "Plan created.", "success");
      resetPlanForm();
      await loadPlans();
    } catch (err) {
      toast(err.message, "error");
    } finally {
      btn.disabled = false;
      btn.textContent = editId ? "Save changes" : "Create plan";
    }
  });

  cancelBtn.addEventListener("click", resetPlanForm);
}

function resetPlanForm() {
  const form = document.getElementById("plan-form");
  form.reset();
  document.getElementById("p-edit-id").value = "";
  document.getElementById("plan-form-title").textContent = "Create plan";
  document.getElementById("plan-submit-btn").textContent = "Create plan";
  document.getElementById("plan-cancel-edit-btn").style.display = "none";
}

async function loadPlans() {
  const body = document.getElementById("plans-table-body");
  try {
    plansCache = await Api.getAdminPlans();
    body.innerHTML = plansCache.length
      ? plansCache.map(planRowHtml).join("")
      : `<tr><td colspan="8"><div class="empty-state"><h3>No plans yet</h3><p>Create one above.</p></div></td></tr>`;

    body.querySelectorAll("[data-edit-plan]").forEach(btn => {
      btn.addEventListener("click", () => editPlan(Number(btn.dataset.editPlan)));
    });
    body.querySelectorAll("[data-delete-plan]").forEach(btn => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this plan? Subscribers on it will be affected.")) return;
        btn.disabled = true;
        try {
          await Api.deleteAdminPlan(btn.dataset.deletePlan);
          toast("Plan deleted.", "success");
          await loadPlans();
        } catch (err) {
          toast(err.message, "error");
          btn.disabled = false;
        }
      });
    });

    // Keep the content-upload plan dropdown in sync
    const select = document.getElementById("c-plan");
    if (select) {
      select.innerHTML = plansCache.length
        ? plansCache.map(p => `<option value="${p.id}">${escapeHtml(p.name)} (tier ${p.plan_level})</option>`).join("")
        : `<option value="">No plans -- create one first</option>`;
    }
  } catch (err) {
    body.innerHTML = `<tr><td colspan="8"><div class="empty-state"><h3>Couldn't load plans</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

function planRowHtml(p) {
  return `
    <tr>
      <td>${escapeHtml(p.name)}</td>
      <td>${p.plan_level}</td>
      <td>₹${p.price}</td>
      <td>${p.duration_days}d</td>
      <td>${p.max_devices}</td>
      <td>${escapeHtml(p.video_quality)}</td>
      <td>${p.download_allowed ? "Yes" : "No"}</td>
      <td style="white-space:nowrap;">
        <button class="btn btn-ghost btn-sm" data-edit-plan="${p.id}">Edit</button>
        <button class="btn btn-danger btn-sm" data-delete-plan="${p.id}">Delete</button>
      </td>
    </tr>
  `;
}

function editPlan(id) {
  const plan = plansCache.find(p => p.id === id);
  if (!plan) return;
  const form = document.getElementById("plan-form");
  document.getElementById("p-edit-id").value = plan.id;
  form.name.value = plan.name;
  form.plan_level.value = plan.plan_level;
  form.description.value = plan.description ?? "";
  form.price.value = plan.price;
  form.duration_days.value = plan.duration_days;
  form.max_devices.value = plan.max_devices;
  form.video_quality.value = plan.video_quality;
  form.download_allowed.checked = !!plan.download_allowed;
  form.is_active.checked = plan.is_active !== false;

  document.getElementById("plan-form-title").textContent = `Edit plan -- ${plan.name}`;
  document.getElementById("plan-submit-btn").textContent = "Save changes";
  document.getElementById("plan-cancel-edit-btn").style.display = "inline-flex";
  document.querySelector('[data-tab="plans"]').click();
  form.scrollIntoView({ behavior: "smooth" });
}

// ============================================================
// Content
// ============================================================

function wireContentForm() {
  const form = document.getElementById("content-form");
  const cancelBtn = document.getElementById("content-cancel-edit-btn");

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    clearFieldErrors(form);

    const editId = document.getElementById("c-edit-id").value;
    const title = form.title.value.trim();
    let valid = true;
    if (!title) { setFieldError(form.title, "Title is required."); valid = false; }

    if (!editId) {
      if (!form.media.files[0]) { setFieldError(form.media, "Choose a video/audio file."); valid = false; }
      if (!form.thumbnail.files[0]) { setFieldError(form.thumbnail, "Choose a thumbnail image."); valid = false; }
    }
    if (!valid) return;

    const btn = document.getElementById("content-submit-btn");
    btn.disabled = true;

    try {
      if (editId) {
        btn.textContent = "Saving...";
        await Api.updateContent(editId, {
          title,
          description: form.description.value.trim() || null,
          content_type: form.content_type.value,
          category_id: Number(form.category_id.value),
          subscription_plan_id: Number(form.subscription_plan_id.value),
          duration: Number(form.duration.value),
          release_year: Number(form.release_year.value),
          is_featured: form.is_featured.checked,
          is_trending: form.is_trending.checked,
          is_active: form.is_active.checked,
        });
        toast("Content updated.", "success");
      } else {
        btn.textContent = "Uploading...";
        const fd = new FormData();
        fd.append("title", title);
        fd.append("description", form.description.value.trim());
        fd.append("content_type", form.content_type.value);
        fd.append("category_id", form.category_id.value);
        fd.append("subscription_plan_id", form.subscription_plan_id.value);
        fd.append("duration", form.duration.value);
        fd.append("release_year", form.release_year.value);
        fd.append("is_featured", form.is_featured.checked);
        fd.append("is_trending", form.is_trending.checked);
        fd.append("media", form.media.files[0]);
        fd.append("thumbnail", form.thumbnail.files[0]);
        await Api.uploadContent(fd);
        toast("Content uploaded.", "success");
      }
      resetContentForm();
      await loadContentTable();
      await loadDashboardStats();
    } catch (err) {
      toast(err.message, "error");
    } finally {
      btn.disabled = false;
      btn.textContent = editId ? "Save changes" : "Upload";
    }
  });

  cancelBtn.addEventListener("click", resetContentForm);
}

function resetContentForm() {
  const form = document.getElementById("content-form");
  form.reset();
  document.getElementById("c-edit-id").value = "";
  document.getElementById("content-form-title").textContent = "Upload content";
  document.getElementById("content-submit-btn").textContent = "Upload";
  document.getElementById("content-cancel-edit-btn").style.display = "none";
  document.getElementById("c-active-field").style.display = "none";
  document.getElementById("c-media-field").style.display = "block";
  document.getElementById("c-thumb-field").style.display = "block";
  document.getElementById("c-edit-hint").style.display = "none";
}

async function loadContentTable() {
  const body = document.getElementById("content-table-body");
  try {
    contentCache = await Api.getAdminContent();
    body.innerHTML = contentCache.length
      ? contentCache.map(rowHtml).join("")
      : `<tr><td colspan="8"><div class="empty-state"><h3>No content yet</h3><p>Upload your first title or track above.</p></div></td></tr>`;

    body.querySelectorAll("[data-edit-id]").forEach(btn => {
      btn.addEventListener("click", () => editContent(Number(btn.dataset.editId)));
    });

    body.querySelectorAll("[data-toggle-id]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const id = btn.dataset.toggleId;
        const enable = btn.dataset.toggleAction === "enable";
        btn.disabled = true;
        try {
          if (enable) await Api.enableContent(id);
          else await Api.disableContent(id);
          await loadContentTable();
        } catch (err) {
          toast(err.message, "error");
          btn.disabled = false;
        }
      });
    });

    body.querySelectorAll("[data-delete-id]").forEach(btn => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this content permanently? This also deletes its media files.")) return;
        btn.disabled = true;
        try {
          await Api.deleteContent(btn.dataset.deleteId);
          await loadContentTable();
          await loadDashboardStats();
        } catch (err) {
          toast(err.message, "error");
          btn.disabled = false;
        }
      });
    });
  } catch (err) {
    body.innerHTML = `<tr><td colspan="8"><div class="empty-state"><h3>Couldn't load content</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

function rowHtml(item) {
  const enabled = item.is_active !== false;
  const thumbSrc = Api.staticUrl(item.thumbnail_url);
  const planName = plansCache.find(p => p.id === item.subscription_plan_id)?.name ?? item.subscription_plan_id;
  return `
    <tr>
      <td class="thumb-cell">${thumbSrc ? `<img src="${thumbSrc}" alt="" />` : `<div class="thumb-placeholder">--</div>`}</td>
      <td>${escapeHtml(item.title ?? "")}</td>
      <td>${escapeHtml(item.content_type ?? "")}</td>
      <td>${item.release_year ?? ""}</td>
      <td>${escapeHtml(String(planName))}</td>
      <td><span class="badge ${enabled ? "badge-music" : "badge-locked"}">${enabled ? "Enabled" : "Disabled"}</span></td>
      <td>${item.is_featured ? '<span class="badge badge-featured">Featured</span>' : ""} ${item.is_trending ? '<span class="badge badge-video">Trending</span>' : ""}</td>
      <td style="white-space:nowrap;">
        <button class="btn btn-ghost btn-sm" data-edit-id="${item.id}">Edit</button>
        <button class="btn btn-ghost btn-sm" data-toggle-id="${item.id}" data-toggle-action="${enabled ? "disable" : "enable"}">${enabled ? "Disable" : "Enable"}</button>
        <button class="btn btn-danger btn-sm" data-delete-id="${item.id}">Delete</button>
      </td>
    </tr>
  `;
}

function editContent(id) {
  const item = contentCache.find(c => c.id === id);
  if (!item) return;
  const form = document.getElementById("content-form");

  document.getElementById("c-edit-id").value = item.id;
  form.title.value = item.title;
  form.content_type.value = item.content_type;
  form.category_id.value = item.category_id;
  form.subscription_plan_id.value = item.subscription_plan_id;
  form.duration.value = item.duration;
  form.release_year.value = item.release_year;
  form.description.value = item.description ?? "";
  form.is_featured.checked = !!item.is_featured;
  form.is_trending.checked = !!item.is_trending;
  form.is_active.checked = item.is_active !== false;

  document.getElementById("content-form-title").textContent = `Edit -- ${item.title}`;
  document.getElementById("content-submit-btn").textContent = "Save changes";
  document.getElementById("content-cancel-edit-btn").style.display = "inline-flex";
  document.getElementById("c-active-field").style.display = "flex";
  document.getElementById("c-media-field").style.display = "none";
  document.getElementById("c-thumb-field").style.display = "none";
  document.getElementById("c-edit-hint").style.display = "block";

  document.querySelector('[data-tab="content"]').click();
  form.scrollIntoView({ behavior: "smooth" });
}

// ============================================================
// Payments (admin-wide view)
// ============================================================

async function loadAdminPayments() {
  const revMount = document.getElementById("revenue-mount");
  const body = document.getElementById("admin-payments-table-body");

  try {
    const rev = await Api.getAdminRevenue();
    revMount.innerHTML = `
      <div class="card stat-card"><div class="stat-value">₹${rev.total_revenue}</div><div class="stat-label">Total revenue</div></div>
    `;
  } catch (err) {
    revMount.innerHTML = "";
  }

  try {
    const payments = await Api.getAdminPayments();
    body.innerHTML = payments.length
      ? payments.map(adminPaymentRowHtml).join("")
      : `<tr><td colspan="6"><div class="empty-state"><h3>No payments yet</h3></div></td></tr>`;
  } catch (err) {
    body.innerHTML = `<tr><td colspan="6"><div class="empty-state"><h3>Couldn't load payments</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

function adminPaymentRowHtml(p) {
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
      <td>${escapeHtml(p.user_name)}</td>
      <td>${escapeHtml(p.plan_name)}</td>
      <td>₹${p.final_amount}</td>
      <td>${escapeHtml(p.payment_method)}</td>
      <td>${statusBadge}</td>
    </tr>
  `;
}

// ============================================================
// Reports
// ============================================================

function wireReportButtons() {
  document.getElementById("download-csv-btn").addEventListener("click", async (e) => {
    e.target.disabled = true;
    e.target.textContent = "Downloading...";
    try {
      await downloadAuthedFile(Api.reportCsvUrl(), "monthly_report.csv");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      e.target.disabled = false;
      e.target.textContent = "Download CSV";
    }
  });

  document.getElementById("download-pdf-btn").addEventListener("click", async (e) => {
    e.target.disabled = true;
    e.target.textContent = "Downloading...";
    try {
      await downloadAuthedFile(Api.reportPdfUrl(), "monthly_report.pdf");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      e.target.disabled = false;
      e.target.textContent = "Download PDF";
    }
  });

  document.getElementById("send-report-email-btn").addEventListener("click", async (e) => {
    e.target.disabled = true;
    e.target.textContent = "Sending...";
    try {
      const res = await Api.sendReportsEmail();
      toast(res.message ?? "Report emailed to admins.", "success");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      e.target.disabled = false;
      e.target.textContent = "Email to admins";
    }
  });
}

async function loadReports() {
  // Subscription summary
  try {
    const s = await Api.getSubscriptionSummary();
    document.getElementById("sub-summary-mount").innerHTML = `
      <div class="card stat-card"><div class="stat-value">${s.active}</div><div class="stat-label">Active</div></div>
      <div class="card stat-card"><div class="stat-value">${s.paused}</div><div class="stat-label">Paused</div></div>
      <div class="card stat-card"><div class="stat-value">${s.cancelled}</div><div class="stat-label">Cancelled</div></div>
      <div class="card stat-card"><div class="stat-value">${s.expired}</div><div class="stat-label">Expired</div></div>
    `;
  } catch (err) {
    document.getElementById("sub-summary-mount").innerHTML = emptyStateHtml("Couldn't load summary", err.message);
  }

  // Plan distribution
  try {
    const dist = await Api.getPlanDistribution();
    const body = document.getElementById("plan-distribution-table-body");
    body.innerHTML = dist.length
      ? dist.map(d => `<tr><td>${escapeHtml(d.plan_name)}</td><td>${d.total_users}</td></tr>`).join("")
      : `<tr><td colspan="2"><div class="empty-state"><h3>No data yet</h3></div></td></tr>`;
  } catch (err) {
    document.getElementById("plan-distribution-table-body").innerHTML =
      `<tr><td colspan="2"><div class="empty-state"><h3>Couldn't load</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }

  // Monthly revenue
  try {
    const revenue = await Api.getMonthlyRevenue();
    const body = document.getElementById("monthly-revenue-table-body");
    const monthNames = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    body.innerHTML = revenue.length
      ? revenue.map(r => `<tr><td>${monthNames[r.month] ?? r.month}</td><td>₹${r.revenue}</td></tr>`).join("")
      : `<tr><td colspan="2"><div class="empty-state"><h3>No data yet</h3></div></td></tr>`;
  } catch (err) {
    document.getElementById("monthly-revenue-table-body").innerHTML =
      `<tr><td colspan="2"><div class="empty-state"><h3>Couldn't load</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

// ============================================================
// Audit log
// ============================================================

async function loadAuditLog() {
  const body = document.getElementById("audit-table-body");
  try {
    const logs = await Api.getAuditLogs();
    body.innerHTML = logs.length
      ? logs.map(l => `
          <tr>
            <td>${new Date(l.created_at).toLocaleString()}</td>
            <td>Admin #${l.admin_user_id}</td>
            <td>User #${l.affected_user_id}</td>
            <td><span class="badge badge-video">${escapeHtml(l.action)}</span></td>
            <td>${escapeHtml(l.description)}</td>
          </tr>
        `).join("")
      : `<tr><td colspan="5"><div class="empty-state"><h3>No audit entries yet</h3><p>Actions like plan changes, pauses, credits, and discounts will show up here.</p></div></td></tr>`;
  } catch (err) {
    body.innerHTML = `<tr><td colspan="5"><div class="empty-state"><h3>Couldn't load audit log</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

// ============================================================
// Users
// ============================================================

async function loadUsersTable() {
  const body = document.getElementById("users-table-body");
  try {
    const users = await Api.getAdminUsers();
    body.innerHTML = users.length
      ? users.map(userRowHtml).join("")
      : `<tr><td colspan="7"><div class="empty-state"><h3>No users yet</h3></div></td></tr>`;

    body.querySelectorAll("[data-save-user]").forEach(btn => {
      btn.addEventListener("click", async () => {
        const id = btn.dataset.saveUser;
        const row = btn.closest("tr");
        const fullName = row.querySelector("[data-field=full_name]").value.trim();
        const isActive = row.querySelector("[data-field=is_active]").checked;
        const isVerified = row.querySelector("[data-field=is_verified]").checked;
        if (!fullName) { toast("Name can't be empty.", "error"); return; }

        btn.disabled = true;
        try {
          await Api.updateAdminUser(id, { full_name: fullName, is_active: isActive, is_verified: isVerified });
          toast("User updated.", "success");
        } catch (err) {
          toast(err.message, "error");
        } finally {
          btn.disabled = false;
        }
      });
    });

    body.querySelectorAll("[data-delete-user]").forEach(btn => {
      btn.addEventListener("click", async () => {
        if (!confirm("Delete this user permanently?")) return;
        btn.disabled = true;
        try {
          await Api.deleteAdminUser(btn.dataset.deleteUser);
          toast("User deleted.", "success");
          await loadUsersTable();
          await loadDashboardStats();
        } catch (err) {
          toast(err.message, "error");
          btn.disabled = false;
        }
      });
    });

    body.querySelectorAll("[data-manage-user]").forEach(btn => {
      btn.addEventListener("click", () => {
        openUserManageModal(Number(btn.dataset.manageUser), btn.dataset.manageName);
      });
    });
  } catch (err) {
    body.innerHTML = `<tr><td colspan="7"><div class="empty-state"><h3>Couldn't load users</h3><p>${escapeHtml(err.message)}</p></div></td></tr>`;
  }
}

/**
 * A user's plan/subscription status isn't visible from GET /admin/users
 * (that response has no subscription fields), so this modal offers all
 * five actions directly rather than trying to pre-select a current state.
 * Backend errors (e.g. "no active subscription") surface via toast.
 */
function openUserManageModal(userId, userName) {
  let root = document.getElementById("modal-root");
  if (!root) {
    root = document.createElement("div");
    root.id = "modal-root";
    document.body.appendChild(root);
  }

  const planOptions = plansCache.map(p => `<option value="${p.id}">${escapeHtml(p.name)} (tier ${p.plan_level})</option>`).join("");

  root.innerHTML = `
    <div class="modal-backdrop">
      <div class="modal-card card" style="max-width:480px;">
        <h3>Manage ${escapeHtml(userName)}</h3>
        <div class="modal-body">
          <div class="field">
            <label>Change plan</label>
            <div style="display:flex; gap:8px;">
              <select id="manage-plan-select" style="flex:1;">${planOptions}</select>
              <button class="btn btn-secondary btn-sm" id="manage-change-plan-btn">Apply</button>
            </div>
          </div>

          <div class="field">
            <label>Subscription status</label>
            <div style="display:flex; gap:8px;">
              <button class="btn btn-ghost btn-sm" id="manage-pause-btn">Pause</button>
              <button class="btn btn-ghost btn-sm" id="manage-resume-btn">Resume</button>
            </div>
          </div>

          <div class="field">
            <label for="manage-credit-input">Add credit (₹)</label>
            <div style="display:flex; gap:8px;">
              <input id="manage-credit-input" type="number" min="0" step="0.01" style="flex:1;" />
              <button class="btn btn-secondary btn-sm" id="manage-credit-btn">Add</button>
            </div>
          </div>

          <div class="field">
            <label>Apply discount</label>
            <div style="display:flex; gap:8px;">
              <input id="manage-discount-pct" type="number" min="0" max="100" placeholder="%" style="flex:1;" />
              <input id="manage-discount-amt" type="number" min="0" step="0.01" placeholder="₹ flat" style="flex:1;" />
              <button class="btn btn-secondary btn-sm" id="manage-discount-btn">Apply</button>
            </div>
            <span class="field-hint">Applies once, to this user's next subscribe/renew.</span>
          </div>
        </div>
        <div class="modal-actions">
          <button class="btn btn-ghost" id="modal-close-btn">Close</button>
        </div>
      </div>
    </div>
  `;

  const close = () => { root.innerHTML = ""; };
  root.querySelector("#modal-close-btn").addEventListener("click", close);
  root.querySelector(".modal-backdrop").addEventListener("click", (e) => {
    if (e.target.classList.contains("modal-backdrop")) close();
  });

  const runAction = async (btn, fn, successMsg) => {
    btn.disabled = true;
    const original = btn.textContent;
    btn.textContent = "Working...";
    try {
      const res = await fn();
      toast(res?.message ?? successMsg, "success");
    } catch (err) {
      toast(err.message, "error");
    } finally {
      btn.disabled = false;
      btn.textContent = original;
    }
  };

  root.querySelector("#manage-change-plan-btn").addEventListener("click", (e) => {
    const planId = Number(document.getElementById("manage-plan-select").value);
    runAction(e.target, () => Api.changeUserSubscription(userId, planId), "Plan changed.");
  });
  root.querySelector("#manage-pause-btn").addEventListener("click", (e) => {
    runAction(e.target, () => Api.pauseUserSubscription(userId), "Subscription paused.");
  });
  root.querySelector("#manage-resume-btn").addEventListener("click", (e) => {
    runAction(e.target, () => Api.resumeUserSubscription(userId), "Subscription resumed.");
  });
  root.querySelector("#manage-credit-btn").addEventListener("click", (e) => {
    const amount = Number(document.getElementById("manage-credit-input").value || 0);
    if (amount <= 0) { toast("Enter an amount greater than 0.", "error"); return; }
    runAction(e.target, () => Api.addUserCredit(userId, amount), "Credit added.");
  });
  root.querySelector("#manage-discount-btn").addEventListener("click", (e) => {
    const pct = Number(document.getElementById("manage-discount-pct").value || 0);
    const amt = Number(document.getElementById("manage-discount-amt").value || 0);
    if (pct <= 0 && amt <= 0) { toast("Enter a percentage or flat amount.", "error"); return; }
    runAction(e.target, () => Api.applyUserDiscount(userId, pct, amt), "Discount applied.");
  });
}

function userRowHtml(u) {
  return `
    <tr>
      <td>${u.id}</td>
      <td><input data-field="full_name" type="text" value="${escapeHtml(u.full_name)}" style="width:140px; background:var(--bg); border:1px solid var(--border); color:var(--text); border-radius:4px; padding:4px 6px;" /></td>
      <td>${escapeHtml(u.email)}</td>
      <td><span class="badge ${u.role === "ADMIN" ? "badge-featured" : "badge-video"}">${u.role}</span></td>
      <td><input data-field="is_active" type="checkbox" ${u.is_active ? "checked" : ""} /></td>
      <td><input data-field="is_verified" type="checkbox" ${u.is_verified ? "checked" : ""} /></td>
      <td style="white-space:nowrap;">
        <button class="btn btn-ghost btn-sm" data-save-user="${u.id}">Save</button>
        <button class="btn btn-ghost btn-sm" data-manage-user="${u.id}" data-manage-name="${escapeHtml(u.full_name)}">Manage plan</button>
        <button class="btn btn-danger btn-sm" data-delete-user="${u.id}">Delete</button>
      </td>
    </tr>
  `;
}

// ============================================================
// Shared helpers
// ============================================================

function setFieldError(input, message) {
  input.classList.add("invalid");
  const small = input.closest(".field")?.querySelector(".field-error");
  if (small) small.textContent = message;
}
function clearFieldErrors(form) {
  form.querySelectorAll(".invalid").forEach(el => el.classList.remove("invalid"));
  form.querySelectorAll(".field-error").forEach(el => el.textContent = "");
}
function emptyStateHtml(title, sub) { return `<div class="empty-state"><h3>${title}</h3><p>${sub}</p></div>`; }
function escapeHtml(str) { const div = document.createElement("div"); div.textContent = str ?? ""; return div.innerHTML; }

document.addEventListener("DOMContentLoaded", initAdminPage);
