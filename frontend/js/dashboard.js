let favoriteIds = new Set();

async function loadDashboard() {
  try {
     if (!requireAuth()) return;
  } catch {
     // requireAuth throws when redirecting - this is expected
     return;
  }

  console.log("dashboard");
  renderNav("dashboard");
  console.log("dashboard");
  const mount = document.getElementById("rails-mount");
  mount.innerHTML = loadingHtml();

  try {
    const [featured, trending, movies, series, music, favorites] = await Promise.all([
      Api.getFeatured().catch(() => []),
      Api.getTrending().catch(() => []),
      Api.getMovies().catch(() => []),
      Api.getSeries().catch(() => []),
      Api.getMusic().catch(() => []),
      Api.getFavorites().catch(() => []),
    ]);

    favoriteIds = new Set((favorites ?? []).map(f => f.content_id));

    renderHero(featured[0] ?? trending[0] ?? movies[0]);

    mount.innerHTML = "";
    mount.appendChild(railSection("Trending now", trending));
    mount.appendChild(railSection("Movies", movies));
    mount.appendChild(railSection("Series", series));
    mount.appendChild(railSection("Music", music));
  } catch (err) {
    mount.innerHTML = emptyStateHtml("Couldn't load content", err.message);
  }
}

function renderHero(item) {
  const hero = document.getElementById("hero-mount");
  if (!item) { hero.innerHTML = ""; return; }
  const backdrop = Api.staticUrl(item.thumbnail_url);
  hero.innerHTML = `
    <div class="hero">
      ${backdrop ? `<div class="hero-backdrop" style="background-image:url('${backdrop}')"></div>` : ""}
      <span class="tag">${item.is_featured ? "Featured" : "Trending now"}</span>
      <h1>${escapeHtml(item.title)}</h1>
      <p>${escapeHtml(item.description ?? "")}</p>
      <div class="hero-actions">
        <button class="btn btn-primary" data-play="${item.id}" data-type="${item.content_type}">▶ Play</button>
        <a class="btn btn-ghost" href="subscription.html">View plans</a>
      </div>
    </div>
  `;
  hero.querySelector("[data-play]")?.addEventListener("click", (e) => {
    const id = e.currentTarget.dataset.play;
    const type = e.currentTarget.dataset.type;
    window.location.href = type === "MUSIC" ? `music-player.html?id=${id}` : `video-player.html?id=${id}`;
  });
}

function railSection(title, items) {
  const section = document.createElement("section");
  const count = (items ?? []).length;
  section.innerHTML = `
    <div class="rail-title">
      <h2>${title}</h2>
      <span class="tag">${count} title${count === 1 ? "" : "s"}</span>
    </div>
    <div class="rail">
      ${count ? items.map(tileHtml).join("") : emptyStateHtml(`No ${title.toLowerCase()} yet`, "Check back once an admin uploads content.")}
    </div>
  `;
  section.querySelectorAll("[data-content-id]").forEach(el => {
    el.addEventListener("click", (e) => {
      if (e.target.closest(".fav-btn")) return;
      const id = el.dataset.contentId;
      const type = el.dataset.contentType;
      window.location.href = type === "MUSIC" ? `music-player.html?id=${id}` : `video-player.html?id=${id}`;
    });
  });
  section.querySelectorAll("[data-fav-id]").forEach(btn => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      const id = Number(btn.dataset.favId);
      const active = favoriteIds.has(id);
      try {
        if (active) { await Api.removeFavorite(id); favoriteIds.delete(id); }
        else { await Api.addFavorite(id); favoriteIds.add(id); }
        btn.classList.toggle("active", !active);
        btn.textContent = !active ? "★" : "☆";
      } catch (err) {
        toast(err.message, "error");
      }
    });
  });
  return section;
}

function tileHtml(item) {
  const isMusic = item.content_type === "MUSIC";
  const isFav = favoriteIds.has(item.id);
  const thumbSrc = Api.staticUrl(item.thumbnail_url);
  return `
    <div class="tile" data-content-id="${item.id}" data-content-type="${item.content_type}">
      <div class="tile-thumb ${isMusic ? "music" : ""}">
        ${thumbSrc ? `<img src="${thumbSrc}" alt="" loading="lazy" />` : (isMusic ? "♪" : "▶")}
        ${item.is_featured ? '<span class="tile-ribbon">Featured</span>' : ""}
        <button class="fav-btn ${isFav ? "active" : ""}" data-fav-id="${item.id}">${isFav ? "★" : "☆"}</button>
      </div>
      <div class="tile-body">
        <h4>${escapeHtml(item.title ?? "Untitled")}</h4>
        <div class="meta">
          <span class="badge ${isMusic ? "badge-music" : "badge-video"}">${item.content_type}</span>
          <span>${item.release_year ?? ""}</span>
        </div>
      </div>
    </div>
  `;
}

function loadingHtml() {
  return `<div class="empty-state"><div class="signal-loader"><span></span><span></span><span></span><span></span><span></span></div></div>`;
}
function emptyStateHtml(title, sub) {
  return `<div class="empty-state"><h3>${title}</h3><p>${sub}</p></div>`;
}
function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

document.addEventListener("DOMContentLoaded", () => {
  loadDashboard();

  document.getElementById("search-input")?.addEventListener("input", debounce(async (e) => {
    const q = e.target.value.trim();
    const mount = document.getElementById("rails-mount");
    if (!q) { loadDashboard(); return; }
    mount.innerHTML = loadingHtml();
    try {
      const results = await Api.searchContent(q);
      mount.innerHTML = "";
      mount.appendChild(railSection(`Results for "${q}"`, results));
    } catch (err) {
      mount.innerHTML = emptyStateHtml("Search failed", err.message);
    }
  }, 350));
});

function debounce(fn, ms) {
  let t;
  return (...args) => { clearTimeout(t); t = setTimeout(() => fn(...args), ms); };
}
