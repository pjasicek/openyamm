/* OpenYAMM Guide shell (tools/oy_guide): one site for every world's book. The top bar picks the book; the book's own
   app (world.js for MM6-MM9 and Xeen, maw.js for MAW) renders its left rail and pages into the shared shell.
   Routes are "#<book>/<route>". A book's data (<book>/data/guide.js) loads the first time the book is opened. */
(function () {
  "use strict";
  window.OY_SHELL = true;
  window.GUIDES = window.GUIDES || {};
  const BOOKS = window.OY_BOOKS || [];
  const bookById = Object.fromEntries(BOOKS.map((b) => [b.id, b]));
  const main = document.getElementById("main");
  const navEl = document.getElementById("nav");
  const tabs = document.getElementById("book-tabs");
  const sideBrand = document.getElementById("side-brand");
  const search = document.getElementById("search");
  const searchResults = document.getElementById("search-results");
  const dialog = document.getElementById("map-dialog");
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[c]));
  const fmt = (n) => Number(n).toLocaleString("en-US");

  // "#mm9/map-x" -> ["mm9", "map-x"]; "#mm9" -> ["mm9", ""]; anything else -> [null, route].
  function split(hash) {
    const h = String(hash || "").replace(/^#/, "");
    const slash = h.indexOf("/");
    const head = slash < 0 ? h : h.slice(0, slash);
    if (bookById[head]) return [head, slash < 0 ? "" : h.slice(slash + 1)];
    return [null, h];
  }
  // A book's links are book-relative ("#map-x"); in the shell they belong to the book on show.
  function resolve(hash, bookId) {
    if (!bookId || !hash || hash === "#" || hash[0] !== "#" || split(hash)[0]) return hash;
    return `#${bookId}/${hash.slice(1)}`;
  }

  // ---------------------------------------------------------------------------------------------------------------
  // Theme (every book)

  const root = document.documentElement;
  const THEME_KEY = "oyguide.theme";
  try { const t = localStorage.getItem(THEME_KEY); if (t) root.dataset.theme = t; } catch (e) { /* ignore */ }
  document.getElementById("theme-btn").addEventListener("click", () => {
    const dark = root.dataset.theme ? root.dataset.theme === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
    root.dataset.theme = dark ? "light" : "dark";
    try { localStorage.setItem(THEME_KEY, root.dataset.theme); } catch (e) { /* ignore */ }
  });

  // ---------------------------------------------------------------------------------------------------------------
  // Book-relative links: every "#route" anchor the book on show renders, in the rail, the page, the search results or
  // the map dialog, points into that book.

  let current = null;
  function fixLinks(node) {
    if (!current || node.nodeType !== 1) return;
    const anchors = node.matches("a[href^='#']") ? [node] : [];
    anchors.push(...node.querySelectorAll("a[href^='#']"));
    anchors.forEach((a) => {
      const href = a.getAttribute("href");
      const fixed = resolve(href, current.id);
      if (fixed !== href) a.setAttribute("href", fixed);
    });
  }
  new MutationObserver((records) => records.forEach((r) => {
    if (r.type === "attributes") fixLinks(r.target);
    else r.addedNodes.forEach(fixLinks);
  })).observe(document.body, { subtree: true, childList: true, attributes: true, attributeFilter: ["href"] });

  // ---------------------------------------------------------------------------------------------------------------
  // Books

  function renderTabs() {
    tabs.innerHTML = BOOKS.map((b) => `<a class="book-tab ${current && current.id === b.id ? "active" : ""}" href="#${b.id}/" title="${esc(b.title)}">${esc(b.tab)}</a>`).join("");
  }

  const loading = {};
  function loadBook(id) {
    if (window.GUIDES[id]) return Promise.resolve(window.GUIDES[id]);
    if (!loading[id]) {
      loading[id] = new Promise((resolveData, reject) => {
        const s = document.createElement("script");
        s.src = `${id}/data/guide.js?v=${bookById[id].version}`;
        s.onload = () => (window.GUIDES[id] ? resolveData(window.GUIDES[id]) : reject(new Error("no data")));
        s.onerror = () => { delete loading[id]; reject(new Error("load failed")); };
        document.head.appendChild(s);
      });
    }
    return loading[id];
  }

  function unmount() {
    if (!current) return;
    current.controller.abort();
    current = null;
    if (dialog.open) dialog.close();
    document.getElementById("dlg-body").innerHTML = "";
    navEl.innerHTML = "";
    search.value = "";
    searchResults.hidden = true;
    delete document.body.dataset.book;
  }

  function mount(book, data) {
    const controller = new AbortController();
    current = { id: book.id, controller, app: null };
    document.body.dataset.book = book.id;
    sideBrand.innerHTML = `${esc(book.brand[0])} <span>${esc(book.brand[1])}</span>`;
    sideBrand.setAttribute("href", `#${book.id}/`);
    search.placeholder = book.searchHint || "Search…";
    current.app = window.OYGuideApps[book.app](data, {
      signal: controller.signal,
      here: () => split(location.hash)[1],
      go: (hash) => { location.hash = resolve(hash, book.id); },
      replace: (hash) => history.replaceState(null, "", resolve(hash, book.id)),
    });
  }

  // ---------------------------------------------------------------------------------------------------------------
  // The front page: every book with what it holds.

  function pageFront() {
    unmount();
    renderTabs();
    sideBrand.innerHTML = `OpenYAMM <span>Guide</span>`;
    sideBrand.setAttribute("href", "#");
    search.placeholder = "Pick a game to search it";
    navEl.innerHTML = `<div class="nav-group">${BOOKS.map((b) => `<a class="nav-link" href="#${b.id}/">${esc(b.title)}</a>`).join("")}</div>`;
    main.innerHTML = `<div class="page-head"><h1>OpenYAMM Guide</h1><p class="muted">Every world OpenYAMM plays, in one guide: quests and walkthroughs, maps with every teacher, shop, quest giver, chest and mechanism, travel, teachers, shops, monsters and items. Pick a game above.</p></div>
      <div class="book-cards">${BOOKS.map((b) => `<a class="book-card" href="#${b.id}/" style="--bc:${esc(b.color)}">
        <span class="book-tag">${esc(b.tab)}</span><strong>${esc(b.title)}</strong><span class="muted">${esc(b.lead)}</span>
        ${b.stats ? `<span class="book-stats">${b.stats.map(([n, label]) => `<span><b>${fmt(n)}</b> ${esc(label)}</span>`).join("")}</span>` : ""}</a>`).join("")}</div>`;
    document.title = "OpenYAMM Guide";
    window.scrollTo(0, 0);
  }

  let showToken = 0;
  async function show() {
    const token = ++showToken;
    const [bookId] = split(location.hash);
    if (!bookId) {
      const rest = location.hash.replace(/^#/, "");
      // A bare route ("#map-x") belongs to the book on show, as an old link or a typed hash would mean it.
      if (rest && current) { history.replaceState(null, "", resolve(location.hash, current.id)); current.app.route(); return; }
      pageFront();
      return;
    }
    const book = bookById[bookId];
    if (!current || current.id !== bookId) {
      unmount();
      renderTabs();
      main.innerHTML = `<div class="page-head"><h1>${esc(book.title)}</h1><p class="muted">Loading…</p></div>`;
      let data;
      try { data = await loadBook(bookId); }
      catch (e) { main.innerHTML = `<div class="page-head"><h1>${esc(book.title)}</h1><p class="muted">This book could not be loaded.</p></div>`; return; }
      if (token !== showToken) return;
      mount(book, data);
      renderTabs();
    }
    current.app.route();
    fixLinks(document.body);
  }

  // The menu button of narrow screens; a mounted book wires its own.
  const side = document.getElementById("side"), menuBtn = document.getElementById("menu-btn");
  menuBtn.addEventListener("click", () => {
    if (current) return;
    const open = !side.classList.contains("open");
    side.classList.toggle("open", open);
    menuBtn.setAttribute("aria-expanded", open);
  });
  side.addEventListener("click", (e) => {
    if (!current && e.target.closest("a.nav-link")) { side.classList.remove("open"); menuBtn.setAttribute("aria-expanded", "false"); }
  });

  window.addEventListener("hashchange", show);
  document.addEventListener("DOMContentLoaded", show);
})();
