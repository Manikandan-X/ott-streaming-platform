/**
 * Shared navbar + auth guard. Include on every page except index.html/signup.html.
 */
function requireAuth() {
  if (!Store.accessToken) {
    window.location.href = "index.html";
    // Stop all execution and prevent any further script processing
    throw new Error("Redirecting to login");
  }
  return true;
}

function isAdmin() {
  return Store.user?.role === "ADMIN";
}

function renderNav(activePage = "") {
  const mount = document.getElementById("app-nav");
  if (!mount) return;

  const user = Store.user;
  const links = [
    { href: "dashboard.html", label: "Browse", key: "dashboard" },
    { href: "subscription.html", label: "Plans", key: "subscription" },
    { href: "profile.html", label: "Profile", key: "profile" },
  ];
  if (isAdmin()) {
    links.push({ href: "admin-upload.html", label: "Admin", key: "admin" });
  }

  mount.innerHTML = `
    <nav class="navbar">
      <a class="brand" href="dashboard.html">
        <span class="brand-mark" aria-hidden="true"></span>
        <span>WAVELINE</span>
      </a>
      <div class="nav-links">
        ${links.map(l => `<a href="${l.href}" class="${l.key === activePage ? "active" : ""}">${l.label}</a>`).join("")}
      </div>
      <div class="nav-user">
        <span class="nav-username">${user?.full_name ?? ""}</span>
        <button id="logout-btn" class="btn btn-ghost btn-sm">Sign out</button>
      </div>
    </nav>
  `;

  document.getElementById("logout-btn")?.addEventListener("click", async () => {
    try { await Api.logout(); } catch (_) { /* token may already be invalid -- ignore */ }
    Store.clear();
    window.location.href = "index.html";
  });
}

function toast(message, type = "info") {
  let region = document.getElementById("toast-region");
  if (!region) {
    region = document.createElement("div");
    region.id = "toast-region";
    region.className = "toast-region";
    document.body.appendChild(region);
  }
  const el = document.createElement("div");
  el.className = `toast toast-${type}`;
  el.textContent = message;
  region.appendChild(el);
  requestAnimationFrame(() => el.classList.add("show"));
  setTimeout(() => {
    el.classList.remove("show");
    setTimeout(() => el.remove(), 250);
  }, 3500);
}
