"use strict";
// The Atlas: land > region > pins, list and description. Study code; all data comes from ../shared/data/quests.js.
const $ = s => document.querySelector(s);
const DATA = window.QUEST_DATA || {maps: {}, quests: []};
const P = new URLSearchParams(location.search);
const SPOILERS = ["rows", "count", "hint"].includes(P.get("spoilers")) ? P.get("spoilers") : "rows";
const TITLES = P.get("titles") !== "0";
const CAPTURE = P.get("capture") === "1";
const ELSEWHERE = "*";
const PRICE_LINES = {of: 1140, first: 1515, last: 1523};
const FOLD_UNMET = 20;            // more unmet quests than this in one place become one line
const CHAINS = [[85, 3, 9, 284, 11, 25, 13]];
const RIVALS = [[14, 15], [16, 17], [31, 33]];
const ORDER = ["ready", "active", "unknown", "done", "closed"];
const WORDS = {ready: "Ready to hand in", active: "Open", done: "Done", closed: "Closed", unknown: "Not met yet"};
const STEM = {};
for (const [stem, name] of Object.entries(DATA.maps || {})) STEM[name] = stem;

const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]);
// Some speeches lack the space after a full stop; added for display only.
const clean = v => String(v ?? "").replace(/([a-z][.!?])([A-Z])/g, "$1 $2");

/* ---- model ---- */
const isPriceLine = q => q.id >= PRICE_LINES.first && q.id <= PRICE_LINES.last;
const quests = mergeSteps((DATA.quests || []).filter(q => !isPriceLine(q)).map(q => ({...q, state: q.state || "unknown"})));
// Chedian's rows are journal steps: rows with one title are one quest. It lies in the city of its giver (else of its
// hand-in); those places have no map image and no position.
function mergeSteps(list) {
  const out = [], byTitle = new Map();
  for (const q of list) {
    if (q.continent !== "Chedian") { out.push(q); continue; }
    for (const n of [q.giver, q.handIn]) if (n && n.place && n.place.mapName) n.place = {...n.place, markerMapName: n.place.mapName};
    const first = byTitle.get(q.title);
    if (first) { first.steps.push(q); continue; }
    const quest = {...q, steps: [q]};
    byTitle.set(q.title, quest);
    out.push(quest);
  }
  for (const quest of byTitle.values()) {
    const city = side => quest.steps.map(s => ((s[side] || {}).place || {}).mapName).find(Boolean);
    quest.region = city("giver") || city("handIn") || null;
    const now = quest.steps.filter(s => s.state !== "unknown").pop();
    showStep(quest, now ? now.state : "unknown", now ? quest.steps.indexOf(now) : 0);
  }
  return out;
}
function showStep(quest, state, at) {          // the text of the current step, the first giver, the next hand-in
  const s = quest.steps;
  quest.state = state;
  quest.text = s[at].text;
  quest.giver = (s.find(x => x.giver) || {}).giver;
  quest.handIn = (s.slice(at).find(x => x.handIn) || s.slice(0, at).reverse().find(x => x.handIn) || {}).handIn;
}
const byId = new Map(quests.map(q => [q.id, q]));
if (P.get("state") === "empty") for (const q of quests) q.state = q.id === 85 ? "active" : "unknown";
if (P.get("progress") === "sample") {
  const s = ["done", "done", "done", "active", "done", "ready", "done", "done", "active", "done", "closed", "active"];
  quests.filter(q => q.continent === "Chedian").forEach((q, i) => {
    if (i < 34) showStep(q, s[i % s.length], s[i % s.length] === "active" ? 0 : q.steps.length - 1);
  });
}
const LANDS = ["Jadame", "Antagarich", "Enroth", "Chedian"];
if (P.get("xeen") === "1" || P.get("land") === "Xeen") LANDS.push("Xeen");

const known = q => q.state !== "unknown";
const place = node => (node && node.place) || null;
const hasSpot = p => Boolean(p) && p.u !== undefined && p.u !== null;
const regionOf = p => !p ? null : p.markerMapName || (STEM[p.mapName] ? p.mapName : null);
const home = q => q.region || ELSEWHERE;
const goal = q => known(q) && q.state !== "closed" ? regionOf(place(q.handIn)) : null;
const target = q => (q.state === "ready" || q.state === "active") ? goal(q) || home(q) : home(q);
const inRegion = (q, r) => home(q) === r || target(q) === r;
const leaves = q => target(q) !== home(q);          // open here, handed in elsewhere
const landQuests = land => quests.filter(q => q.continent === land);
function regionsOf(land) {
  const used = new Set(landQuests(land).flatMap(q => [home(q), goal(q)]).filter(Boolean));
  const mapped = Object.values(DATA.maps || {}).filter(n => used.has(n));
  const rest = [...used].filter(n => !mapped.includes(n) && n !== ELSEWHERE);
  return [...mapped, ...rest, ...(used.has(ELSEWHERE) ? [ELSEWHERE] : [])];
}
const isFlat = land => regionsOf(land).length < 2;
const mapFile = r => STEM[r] ? `../shared/maps/${STEM[r]}.jpg` : null;
const regionLabel = (r, land) => r !== ELSEWHERE ? r : isFlat(land) ? land : "Elsewhere";
const visited = (r, land) => r === partyRegion() || landQuests(land).some(q => known(q) && inRegion(q, r));
const partyRegion = () => P.get("state") === "empty" ? "Dagger Wound Island" : "Ravenshore";
function titleOf(q) {
  if (!known(q)) return "???";
  return (TITLES && q.title) || clean(q.text) || "A quest";
}
const hasTitle = q => known(q) && TITLES && Boolean(q.title);

/* ---- view state ---- */
const S = {land: "Jadame", region: null, sel: null, spot: null, query: "", big: false, says: false, zoom: 1, cx: .5, cy: .5,
  show: {ready: true, active: true, done: true, unknown: true}, col: "list", keys: false};
const filterKey = q => q.state === "closed" ? "done" : q.state;
const words = () => S.query.toLowerCase().split(/\s+/).filter(Boolean);
function hit(q) {
  if (!known(q)) return false;
  const nodes = [q.giver, q.handIn].filter(Boolean);
  const hay = [q.title, q.text, q.region, ...nodes.flatMap(n => [n.name, (n.place || {}).house, (n.place || {}).mapName,
    (n.place || {}).markerMapName])].filter(Boolean).join(" ").toLowerCase();
  return words().every(w => hay.includes(w));
}
const byState = (a, b) => ORDER.indexOf(a.state) - ORDER.indexOf(b.state);
const visible = q => S.show[filterKey(q)] && (!S.query || hit(q));
const awayFrom = (q, r) => home(q) === r && leaves(q);
const regionQuests = (r = S.region) => landQuests(S.land).filter(q => inRegion(q, r) || (q.id === S.sel && goal(q) === r))
  .sort((a, b) => rowRank(a, r) - rowRank(b, r));
const rowRank = (q, r) => awayFrom(q, r) ? 1.5 : ORDER.indexOf(q.state);

function bestRegion(land) {
  const rs = regionsOf(land);
  if (rs.includes(partyRegion())) return partyRegion();
  const score = r => landQuests(land).filter(q => target(q) === r)
    .reduce((n, q) => n + ({ready: 100, active: 10, done: 1}[q.state] || 0), 0);
  return [...rs].sort((a, b) => score(b) - score(a))[0] || ELSEWHERE;
}
function setRegion(r) { S.region = r; S.spot = null; S.zoom = 1; S.cx = S.cy = .5; }
function setLand(land) { S.land = land; S.sel = null; S.says = false; setRegion(bestRegion(land)); }
function select(id, region) {
  const q = byId.get(id);
  if (!q) return;
  if (q.continent !== S.land && LANDS.includes(q.continent)) S.land = q.continent;
  S.sel = id; S.says = false; S.spot = null;
  const r = region || ((inRegion(q, S.region) || goal(q) === S.region) && regionsOf(S.land).includes(S.region) ? S.region : target(q));
  if (r !== S.region) setRegion(r);
}

/* ---- glyphs ---- */
function glyph(state) {
  if (state === "ready" || state === "active") return `<i class="g q ${state}"></i>`;
  const d = {done: "M4 13 10 19 21 5", closed: "M5 5 19 19M19 5 5 19", unknown: "M12 3 21 12 12 21 3 12Z",
    away: "M4 12H19M13 5 20 12 13 19"}[state];
  return `<svg class="g ${state}" viewBox="0 0 24 24"><path d="${d}"/></svg>`;
}
function hl(text) {
  let html = esc(text);
  for (const w of words()) {
    const i = html.toLowerCase().indexOf(esc(w));
    if (i >= 0) html = html.slice(0, i) + "<mark>" + html.slice(i, i + esc(w).length) + "</mark>" + html.slice(i + esc(w).length);
  }
  return html;
}

/* ---- pins ---- */
const spotIn = (node, r) => { const p = place(node); return hasSpot(p) && regionOf(p) === r ? p : null; };
function pinOf(q, r) {
  const from = spotIn(q.giver, r), to = spotIn(q.handIn, r);
  if (!known(q)) return SPOILERS === "hint" && from ? {q, p: from, look: "unknown"} : null;
  if (q.state === "closed") return from && {q, p: from, look: "closed"};
  if (to) return {q, p: to, look: q.state};
  if (!from) return null;
  const elsewhere = goal(q) && goal(q) !== r;
  return {q, p: from, look: elsewhere && q.state !== "done" ? "away" : q.state};
}
const houseName = p => p.house === "House" ? "A house" : p.house;
const spotName = p => p.kind === "entrance" ? p.mapName : houseName(p) || p.mapName;
const RANK = ["ready", "active", "unknown", "away", "done", "closed"];
function badges(size) {
  const out = [];
  for (const pin of regionQuests().filter(visible).map(q => pinOf(q, S.region)).filter(Boolean)) {
    const ax = pin.p.u * size, ay = pin.p.v * size;
    const door = out.find(c => Math.hypot(c.ax - ax, c.ay - ay) < 5);
    if (door) door.pins.push(pin); else out.push({ax, ay, x: ax, y: ay, pins: [pin]});
  }
  for (const c of out) {
    c.look = c.pins.map(p => p.look).sort((a, b) => RANK.indexOf(a) - RANK.indexOf(b))[0];
    c.w = c.pins.length > 1 ? 66 : 40; c.h = 42;
  }
  for (let turn = 0; turn < 80; ++turn) {
    let moved = false;
    for (let i = 0; i < out.length; ++i) {
      for (let j = i + 1; j < out.length; ++j) {
        const a = out[i], b = out[j], dx = b.x - a.x, dy = b.y - a.y;
        const ox = (a.w + b.w) / 2 - Math.abs(dx), oy = (a.h + b.h) / 2 - Math.abs(dy);
        if (ox <= 0 || oy <= 0) continue;
        moved = true;
        if (ox < oy) { const s = (dx < 0 ? -1 : 1) * (ox / 2 + .5); a.x -= s; b.x += s; }
        else { const s = (dy < 0 ? -1 : 1) * (oy / 2 + .5); a.y -= s; b.y += s; }
      }
    }
    if (!moved) break;
  }
  return out;
}

/* ---- render ---- */
function renderLands() {
  $("#lands").innerHTML = LANDS.map(l => {
    const ready = landQuests(l).some(q => q.state === "ready");
    const n = S.query ? landQuests(l).filter(hit).length : 0;
    return `<button class="ob" type="button" role="tab" data-land="${l}" aria-pressed="${l === S.land}">` +
      `${ready && !S.query ? glyph("ready") : ""}<span>${l}${S.query ? ` ${n}` : ""}</span></button>`;
  }).join("");
}
function renderRegions() {
  const box = $("#regions"), flat = isFlat(S.land);
  box.hidden = flat;
  $("#atlas").classList.toggle("flat", flat && !S.big);
  if (flat) { markMore(); return; }
  const qs = landQuests(S.land);
  const top = box.scrollTop;
  box.innerHTML = regionsOf(S.land).map(r => {
    const mine = qs.filter(q => home(q) === r), here = qs.filter(q => target(q) === r);
    const count = s => here.filter(q => q.state === s).length;
    const hits = S.query ? qs.filter(q => hit(q) && target(q) === r).length : 0;
    const img = mapFile(r);
    const nums = S.query ? `<b>${hits} found</b>` :
      `<span class="of">${mine.filter(q => q.state === "done").length}/${mine.length}</span>` +
      ["ready", "active"].filter(count).map(s => `${glyph(s)}<b>${count(s)}</b>`).join("");
    return `<button type="button" class="region${r === S.region ? " on" : ""}${S.query && !hits ? " nohit" : ""}` +
      `${visited(r, S.land) ? "" : " dark"}${S.keys && S.col === "regions" && r === S.region ? " kf" : ""}" data-region="${esc(r)}">` +
      (r === partyRegion() ? `<i class="here" title="The party is here"></i>` : "") +
      `<span class="thumb"${img ? ` style="background-image:url(${img})"` : ""}>${img ? "" : BLANK}</span>` +
      `<span class="txt"><span class="name">${esc(regionLabel(r, S.land))}</span><span class="nums">${nums}</span></span></button>`;
  }).join("");
  box.scrollTop = top;
  const on = box.querySelector(".on"), key = `${S.land}/${S.region}`;
  if (on && box.dataset.shown !== key) {          // follow the region, but leave a strip the player scrolled alone
    box.scrollTop = Math.max(Math.min(box.scrollTop, on.offsetTop - 30), on.offsetTop + on.offsetHeight + 30 - box.clientHeight);
    box.dataset.shown = key;
  }
  markMore();
}
function markMore() {
  const box = $("#regions");
  $("#moreup").hidden = box.hidden || box.scrollTop < 4;
  $("#moredown").hidden = box.hidden || box.scrollTop + box.clientHeight > box.scrollHeight - 4;
}
const BLANK = `<svg viewBox="0 0 24 24" fill="none" stroke="#a68f63" stroke-width="1.5"><path d="M12 2 14 10 22 12 14 14 12 22 10 14 2 12 10 10Z"/></svg>`;

function renderHeader() {
  const name = S.big && S.sel && known(byId.get(S.sel)) ? titleOf(byId.get(S.sel)) : regionLabel(S.region, S.land);
  $("#regionname").textContent = name;
  const list = S.query ? quests.filter(q => LANDS.includes(q.continent) && hit(q)) : regionQuests();
  const states = ["ready", "active", "done", "unknown"];
  $("#filters").innerHTML = states.map(s => {
    const n = list.filter(q => filterKey(q) === s && (S.query || !awayFrom(q, S.region))).length;
    const title = {ready: "Ready to hand in", active: "Open", done: "Done and closed", unknown: "Not met yet"}[s];
    return `<button class="ob" type="button" data-filter="${s}" aria-pressed="${S.show[s]}" title="${title}">${glyph(s)}<span>${n}</span></button>`;
  }).join("");
}
function renderBoard(box) {
  const list = regionQuests();
  const cols = Math.max(4, Math.ceil(Math.sqrt(list.length)));
  const cell = Math.min(84, Math.floor((box.clientWidth - 2) / cols));
  box.innerHTML = `<div class="board" style="grid-template-columns:repeat(${cols},${cell}px);grid-auto-rows:${cell}px">` +
    list.map(q => `<button type="button" class="stud${q.id === S.sel ? " sel" : ""}${visible(q) ? "" : " nohit"}" data-id="${q.id}"` +
      ` aria-label="${esc(titleOf(q))}">${glyph(q.state)}</button>`).join("") + `</div>` +
    (list.length <= 100 ? `<div class="plate foot">No map of this place: one mark for each quest</div>` : "");
}
function renderMap() {
  const box = $("#mapbox"), img = mapFile(S.region);
  if (!img) { renderBoard(box); return; }
  const V = box.clientWidth, size = V * S.zoom / (1 - 2 * CROP);
  const half = CROP + (.5 - CROP) / S.zoom;
  S.cx = Math.min(1 - half, Math.max(half, S.cx)); S.cy = Math.min(1 - half, Math.max(half, S.cy));
  const ox = V / 2 - S.cx * size, oy = V / 2 - S.cy * size;
  const q = byId.get(S.sel), pin = q ? pinOf(q, S.region) : null;
  let html = `<img class="img" src="${img}" alt="Map of ${esc(S.region)}" style="left:${ox}px;top:${oy}px;width:${size}px;height:${size}px">`;
  if (!visited(S.region, S.land) && SPOILERS !== "hint") html += `<div class="veil"></div>`;
  let ties = "", marks = "", sel = null;
  for (const c of badges(size)) {
    const mine = pin && c.pins.some(p => p.q.id === S.sel);
    const lit = mine || S.spot && c.pins.some(p => S.spot.includes(p.q.id));
    const many = c.pins.length > 1, x = c.x + ox, y = c.y + oy;
    const lead = c.pins.filter(p => p.look === c.look).length;
    if (mine) sel = {x, y};
    if (Math.hypot(c.x - c.ax, c.y - c.ay) > 7) {
      ties += `<path d="M${x} ${y}L${c.ax + ox} ${c.ay + oy}" stroke="#15120b" stroke-width="6"/>` +
        `<path d="M${x} ${y}L${c.ax + ox} ${c.ay + oy}" stroke="#efe3c4" stroke-width="2"/>`;
      marks += `<i class="spot" style="left:${c.ax + ox}px;top:${c.ay + oy}px"></i>`;
    }
    marks += `<button type="button" class="pin ${c.look}${many ? " multi" : ""}${c.pins[0].p.kind === "entrance" ? " entrance" : ""}${lit ? " sel" : ""}"` +
      ` data-cluster="${c.pins.map(p => p.q.id).join(",")}" style="left:${x}px;top:${y}px"` +
      ` title="${esc(spotName(c.pins[0].p))}">${glyph(c.look)}${many ? lead + (lead < c.pins.length ? "+" : "") : ""}</button>`;
  }
  if (pin && !sel) sel = {x: pin.p.u * size + ox, y: pin.p.v * size + oy};
  const from = pin && known(q) ? spotIn(q.giver, S.region) : null;
  if (from && Math.hypot(from.u - pin.p.u, from.v - pin.p.v) * size > 24) {
    const fx = from.u * size + ox, fy = from.v * size + oy, d = `M${fx} ${fy}L${sel.x} ${sel.y}`;
    ties += `<path d="${d}" stroke="#15120b" stroke-width="6" stroke-dasharray="10 8"/>` +
      `<path d="${d}" stroke="#d2b370" stroke-width="3" stroke-dasharray="10 8"/>`;
    marks += `<div class="origin" style="left:${fx}px;top:${fy}px"></div>`;
  }
  html += `<svg class="path">${ties}</svg>${marks}`;
  if (pin) {
    html += `<div class="ping" style="left:${sel.x}px;top:${sel.y}px"></div>`;
    const text = (pin.p.kind === "entrance" ? "Entrance: " : "") + spotName(pin.p);
    html += `<div class="plate foot${sel.y > V - 90 && sel.x < V * .7 ? " high" : ""}">${esc(text)}</div>`;
  } else if (q) {
    html += `<div class="plate foot">${esc(noMarker(q))}</div>`;
  }
  const off = regionQuests().filter(visible).filter(known).filter(x => !pinOf(x, S.region));
  if (!q && !S.spot && off.length) html += `<button type="button" class="plate foot" data-off="1">${off.length} not on the map</button>`;
  html += `<div class="tools">` +
    (S.big ? tool("in", "M12 5V19M5 12H19", "Zoom in") + tool("out", "M5 12H19", "Zoom out") : "") +
    tool("big", S.big ? "M5 5 19 19M19 5 5 19" : "M4 9V4H9M15 4H20V9M20 15V20H15M9 20H4V15", S.big ? "Close the large map" : "Large map") + `</div>`;
  box.innerHTML = html;
}
const CROP = 5 / 768;             // some map images have a stray line along an edge
const tool = (id, d, title) => `<button class="ob" type="button" data-tool="${id}" title="${title}" aria-label="${title}">` +
  `<svg viewBox="0 0 24 24"><path d="${d}"/></svg></button>`;
function noMarker(q) {
  if (!known(q)) return "Somewhere in this region";
  const node = q.state === "closed" ? q.giver : q.handIn || q.giver, p = place(node);
  if (p && (p.house || p.mapName)) return `No marker: ${[p.house, p.mapName].filter(Boolean).join(", ")}`;
  if (q.giverMaps) return `No marker: this quest came from an event in ${q.giverMaps.join(", ")}`;
  return node && node.name ? `No marker: nobody recorded where ${node.name} stands` : "No marker: the place is not known";
}
function rowHtml(q, grouped, plain) {
  let sub = "";
  if (!known(q) && !plain && SPOILERS === "hint" && pinOf(q, S.region)) sub = spotName(q.giver.place);
  if (!grouped && known(q)) {
    if (home(q) !== S.region) sub = home(q) === ELSEWHERE ? "" : `from ${home(q)}`;
    else if (leaves(q)) sub = `hand in: ${target(q)}`;
  }
  const cls = [q.state, q.id === S.sel ? "sel" : "", !plain && S.spot && S.spot.includes(q.id) ? "lit" : "",
    S.keys && S.col === "list" && q.id === S.sel ? "kf" : ""].join(" ");
  return `<button type="button" class="row ${cls}" data-id="${q.id}">${glyph(q.state)}<span class="t">${hl(titleOf(q))}</span>` +
    `${sub ? `<span class="s">${esc(sub)}</span>` : ""}</button>`;
}
function searchResults() {
  const lands = [S.land, ...LANDS.filter(l => l !== S.land)];
  return lands.flatMap(l => regionsOf(l).map(r => ({l, r, qs: landQuests(l).filter(q => target(q) === r && visible(q)).sort(byState)})))
    .filter(g => g.qs.length);
}
function listed() {          // the rows in order, for the arrow keys
  if (S.query) return searchResults().flatMap(g => g.qs);
  const qs = regionQuests().filter(visible), unmet = qs.filter(q => !known(q));
  return SPOILERS === "count" || unmet.length > FOLD_UNMET ? qs.filter(known) : qs;
}
function renderList() {
  const box = $("#list");
  let html = "";
  if (S.query) {
    const groups = searchResults();
    html = groups.map(g => `<div class="head">${esc(g.l === S.land ? "" : g.l + ": ")}${esc(regionLabel(g.r, g.l))}</div>` +
      g.qs.map(q => rowHtml(q, true)).join("")).join("");
    if (!groups.length) html = `<div class="note">No quest you have met matches.</div>`;
    html += `<div class="note">Quests not met yet are left out of the search.</div>`;
  } else {
    const rows = listed(), unmet = S.show.unknown ? regionQuests().filter(q => !known(q)).length : 0;
    const folded = unmet && !rows.some(q => !known(q));
    const fold = folded ? `<div class="row unknown fold">${glyph("unknown")}<span class="t">${unmet} not met yet</span></div>` : "";
    const away = rows.filter(q => awayFrom(q, S.region));
    const open = rows.filter(q => (q.state === "ready" || q.state === "active") && !away.includes(q));
    const rest = rows.filter(q => !open.includes(q) && !away.includes(q));
    html = open.map(q => rowHtml(q)).join("") +
      away.map(q => rowHtml(q)).join("") + fold + rest.map(q => rowHtml(q)).join("");
    if (!html) html = `<div class="note">Nothing to show. Switch a mark above back on.</div>`;
  }
  const top = box.scrollTop;
  box.innerHTML = html;
  box.scrollTop = top;
  const sel = box.querySelector(".sel, .lit");
  if (sel) {
    if (sel.offsetTop < box.scrollTop) box.scrollTop = sel.offsetTop - 4;
    const end = sel.offsetTop + sel.offsetHeight - box.clientHeight;
    if (end > box.scrollTop) box.scrollTop = end + 4;
  }
}
function person(label, node) {
  const p = place(node), r = regionOf(p);
  const where = p ? [houseName(p), p.mapName !== p.house ? p.mapName : null, r && r !== p.mapName && r !== S.region ? r : null].filter(Boolean).join(", ") : "Place not known";
  const face = node.portrait ? `<img class="face" src="../shared/portraits/${esc(node.portrait)}" alt="">` :
    `<span class="face none"><img src="../shared/art/journal-quests.png" alt=""></span>`;
  let jump = "";
  if (r && r !== S.region && mapFile(r)) {
    const u = hasSpot(p) ? p.u : .5, v = hasSpot(p) ? p.v : .5, z = 260;
    jump = `<button class="goto" type="button" data-goto="${esc(r)}" aria-label="Show ${esc(r)}" style="background:url(${mapFile(r)}) ` +
      `${40 - u * z}px ${32 - v * z}px/${z}px ${z}px no-repeat #0a0f0b">${hasSpot(p) ? "<i></i>" : ""}<span>Show</span></button>`;
  } else if (r && r !== S.region && regionsOf(S.land).includes(r)) {
    jump = `<button class="goto" type="button" data-goto="${esc(r)}" aria-label="Show ${esc(r)}">${BLANK}<span>Show</span></button>`;
  }
  return `<div class="who">${face}<div class="w">${esc(label)}<b>${esc(node.name || "Unknown")}</b><span class="pl">${esc(where)}</span></div>${jump}</div>`;
}
function eventGiver(q) {
  return `<div class="who"><span class="face none"><img src="../shared/art/journal-quests.png" alt=""></span>` +
    `<div class="w">Given in<b>${esc(q.giverMaps.join(", "))}</b><span class="pl">by an event, not by a person</span></div></div>`;
}
const same = (a, b) => a && b && a.name === b.name && (place(a) || {}).house === (place(b) || {}).house;
const link = q => `<button type="button" class="link" data-id="${q.id}">${esc(titleOf(q))}</button>`;
const statusLine = (state, extra) => `<div class="st ${state}">${glyph(state)}<span>${WORDS[state]}${extra ? ` · ${esc(extra)}` : ""}</span></div>`;

function renderPanel() {
  const box = $("#panel"), q = byId.get(S.sel);
  if (S.spot) { box.innerHTML = spotPanel(); return; }
  if (!q) { box.innerHTML = landPanel(); return; }
  if (!known(q)) { box.innerHTML = unmetPanel(q); return; }
  if (S.says && q.giver && q.giver.says) {
    box.innerHTML = `<div class="scroll wide"><h3>${esc(q.giver.name)} said</h3><p>${esc(clean(q.giver.says))}</p><p style="height:36px"></p></div>` +
      `<button class="ob saybtn" type="button" data-says="0"><span>Back</span></button>`;
    return;
  }
  const chain = CHAINS.find(c => c.includes(q.id)), at = chain ? chain.indexOf(q.id) : -1;
  const before = chain ? chain.slice(0, at).map(i => byId.get(i)).filter(Boolean) : [];
  const after = chain ? byId.get(chain[at + 1]) : null;
  const pair = RIVALS.find(r => r.includes(q.id));
  const rival = pair && byId.get(pair.find(i => i !== q.id));
  const lines = [];
  if (q.state === "closed") {
    lines.push(rival && rival.state === "done" ? `The party chose ${link(rival)} instead.` : "The party chose the other side.");
  } else if (rival && known(rival) && q.state !== "done") lines.push(`Only one of the two can be done: the other is ${link(rival)}.`);
  const h = q.handIn || {};
  if ((h.needsItems || []).length && (q.state === "ready" || q.state === "active")) lines.push(`Bring: <b>${esc(h.needsItems.join(", "))}</b>`);
  if (q.state === "done") {
    const got = [h.gold ? `${h.gold.toLocaleString("en-US")} gold` : "", h.experience ? `${h.experience.toLocaleString("en-US")} experience` : ""].filter(Boolean);
    if (got.length) lines.push(`Reward: <b>${got.join(", ")}</b>`);
  }
  const others = (q.handInOthers || []).filter(n => n !== h.name);
  if (others.length && (q.state === "ready" || q.state === "active")) lines.push(`Also takes it: <b>${esc(others.join(", "))}</b>`);
  if (q.id === PRICE_LINES.of) {
    const left = (DATA.quests || []).filter(x => isPriceLine(x) && x.state === "active").map(x => (x.title || "").replace("Prices: ", ""));
    if (left.length) lines.push(`Still to agree: <b>${esc(left.join(", "))}</b>`);
  }
  let side = "";
  if (q.giver && same(q.giver, q.handIn)) side += person(q.state === "done" ? "Giver, handed in" : "Giver and hand-in", q.giver);
  else {
    if (q.giver) side += person("Given by", q.giver);
    else if (q.giverMaps) side += eventGiver(q);
    if (q.handIn && q.handIn.name && q.state !== "closed") side += person(q.state === "done" ? "Handed in to" : "Hand in to", q.handIn);
  }
  if (!q.handIn && before.length) {
    side = `<div class="st">The story so far</div><ul class="chain">` + before.map(b =>
      `<li><button type="button" data-id="${b.id}">${glyph(b.state)}${esc(titleOf(b))}</button></li>`).join("") + "</ul>";
  } else {
    const steps = [before.length ? `After ${link(before[before.length - 1])}` : "", after && known(after) ? `Led to ${link(after)}` : ""];
    if (steps.some(Boolean)) lines.push(steps.filter(Boolean).join("<br>"));
  }
  if (!side) side = `<p class="small">The game does not record who gave this quest or where.</p>`;
  const says = q.giver && q.giver.says;
  box.innerHTML = `<div class="scroll">${hasTitle(q) ? `<h3>${esc(q.title)}</h3>` : ""}${statusLine(q.state)}` +
    `<p>${esc(clean(q.text))}</p>${lines.map(l => `<p class="small">${l}</p>`).join("")}</div><div class="side">${side}</div>` +
    (says ? `<button class="ob saybtn" type="button" data-says="1"><span>Their words</span></button>` : "");
}
function unmetPanel(q) {
  const r = regionLabel(home(q), q.continent), p = place(q.giver), near = q.region ? ` in ${r}` : "";
  let body = `Somebody${near} has a task the party has not heard of yet. Its name and text appear here once it is given.`;
  if (home(q) === ELSEWHERE) body = "The party has not heard of this quest yet, and nothing tells where it begins.";
  let side = "";
  if (SPOILERS === "hint") {
    if (hasSpot(p)) {
      body = `Somebody has a task for the party. Ask at the mark on the map.`;
      const inside = p.kind === "entrance";
      side = `<div class="who"><span class="face none">${BLANK.replace("<svg", '<svg width="46"')}</span><div class="w">Where to ask<b>${esc(spotName(p))}</b>` +
        `<span class="pl">${esc(regionOf(p))}${inside ? ", inside, through the marked entrance" : ""}</span></div></div>`;
    } else if (q.region) side = `<p class="small">Where to ask: <b>${esc(q.region)}</b>. The exact place is not known.</p>`;
  }
  return `<div class="scroll"><h3>???</h3>${statusLine("unknown", q.region)}<p>${esc(body)}</p></div><div class="side">${side}</div>`;
}
function spotPanel() {
  const qs = S.spot.map(i => byId.get(i)).filter(Boolean).sort(byState);
  const names = [...new Set(qs.map(q => pinOf(q, S.region)).filter(Boolean).map(p => spotName(p.p)))];
  const head = names.length ? names.join(", ") : "Not on the map";
  return `<div class="scroll wide"><h3>${esc(head)}</h3><div class="here2">${qs.map(q => rowHtml(q, false, true)).join("")}</div></div>`;
}
function landPanel() {
  const qs = landQuests(S.land), n = s => qs.filter(q => q.state === s).length;
  const bits = [n("ready") ? `${n("ready")} ready to hand in` : "", n("active") ? `${n("active")} open` : "", `${n("unknown")} not met yet`,
    n("closed") ? `${n("closed")} closed for good` : ""].filter(Boolean).join(", ");
  return `<div class="scroll"><h3>${esc(S.land)}: ${n("done")} of ${qs.length} done</h3><p>${esc(bits)}.</p>` +
    `<p class="small">${isFlat(S.land) ? "Choose a mark or a line to read about the quest." :
      !mapFile(S.region) ? "Choose a place, then a mark or a line to read about the quest." :
      "Choose a region, then a mark on its map or a line of its list. A number counts the quests at one door, a plus means others besides."}</p></div>` +
    `<div class="side"><div class="legend"><div>${glyph("ready")}${isFlat(S.land) ? "Ready to hand in" : "Ready: hand it in here"}</div>` +
    `<div>${glyph("active")}${isFlat(S.land) ? "Open" : "Open: return here when it is done"}</div>` +
    (isFlat(S.land) ? "" : `<div>${glyph("away")}Given here, handed in elsewhere</div>`) + `<div>${glyph("done")}Done ${glyph("closed")}Closed ${glyph("unknown")}Not met yet</div>` +
    (!mapFile(S.region) ? "" : `<div><i class="shape"></i>House or person</div><div><i class="shape arch"></i>Inside, by this entrance</div>`) + `</div></div>`;
}
function render() {
  $("#atlas").classList.toggle("big", S.big);
  $("#atlas").classList.toggle("five", LANDS.length > 4);
  $("#clear").hidden = !S.query;
  renderLands(); renderRegions(); renderHeader(); renderMap();
  if (!S.big) { renderList(); renderPanel(); }
}

/* ---- input ---- */
document.addEventListener("click", e => {
  const t = s => e.target.closest(s);
  let b;
  if (!t("#atlas")) return;
  S.keys = false;
  if ((b = t("[data-land]"))) setLand(b.dataset.land);
  else if ((b = t("[data-region]"))) { S.sel = null; setRegion(b.dataset.region); }
  else if ((b = t("[data-filter]"))) S.show[b.dataset.filter] = !S.show[b.dataset.filter];
  else if ((b = t("[data-tool]"))) {
    if (b.dataset.tool === "big") toggleBig(); else zoomBy(b.dataset.tool === "in" ? 1.6 : 1 / 1.6);
  }
  else if ((b = t("[data-goto]"))) select(S.sel, b.dataset.goto);
  else if ((b = t("[data-says]"))) S.says = b.dataset.says === "1";
  else if ((b = t("[data-off]"))) S.spot = regionQuests().filter(visible).filter(known).filter(q => !pinOf(q, S.region)).map(q => q.id);
  else if ((b = t("[data-cluster]"))) {
    const ids = b.dataset.cluster.split(",").map(Number);
    if (dragged) return;
    if (ids.length === 1) select(ids[0], S.region);
    else { if (S.big) toggleBig(); S.sel = null; S.says = false; S.spot = ids; }
  }
  else if ((b = t("[data-id]"))) select(Number(b.dataset.id), S.query && b.closest("#list") ? target(byId.get(Number(b.dataset.id))) : undefined);
  else if (t("#clear")) { S.query = ""; $("#q").value = ""; }
  else return;
  render();
});
function toggleBig() {
  S.big = !S.big; S.zoom = 1; S.cx = S.cy = .5;
}
function zoomBy(f) { S.zoom = Math.min(6, Math.max(1, S.zoom * f)); }
$("#mapbox").addEventListener("wheel", e => {
  if (!mapFile(S.region)) return;
  e.preventDefault(); zoomBy(e.deltaY < 0 ? 1.25 : .8); renderMap();
}, {passive: false});
$("#regions").addEventListener("scroll", markMore);
let drag = null, dragged = false;
$("#mapbox").addEventListener("pointerdown", e => { drag = {x: e.clientX, y: e.clientY, cx: S.cx, cy: S.cy}; dragged = false; });
window.addEventListener("pointermove", e => {
  if (!drag || S.zoom === 1) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  if (Math.hypot(dx, dy) < 6 && !dragged) return;
  dragged = true;
  const size = $("#mapbox").clientWidth * S.zoom / (1 - 2 * CROP) * scale;
  S.cx = drag.cx - dx / size; S.cy = drag.cy - dy / size; renderMap();
});
window.addEventListener("pointerup", () => { drag = null; setTimeout(() => { dragged = false; }, 0); });
function setQuery(text) {
  S.query = text.trim(); S.sel = null; S.spot = null;
  if (S.query) {
    const groups = searchResults(), here = groups.find(g => g.l === S.land && g.r === S.region);
    const first = here || groups[0];
    if (first && !here) { S.land = first.l; setRegion(first.r); }
  }
}
$("#q").addEventListener("input", e => { S.big = false; setQuery(e.target.value); render(); });
document.addEventListener("keydown", e => {
  const typing = e.target === $("#q");
  if (e.key === "Escape") {
    if (S.big) toggleBig();
    else if (S.says) S.says = false;
    else if (S.sel || S.spot) { S.sel = null; S.spot = null; }
    else if (S.query) { S.query = ""; $("#q").value = ""; }
    $("#q").blur(); render(); return;
  }
  if (typing && e.key !== "ArrowDown") return;
  if (typing) $("#q").blur();
  const step = {ArrowDown: 1, ArrowUp: -1}[e.key];
  S.keys = true;
  if (step && S.col === "regions" && !isFlat(S.land)) {
    const rs = regionsOf(S.land), i = rs.indexOf(S.region) + step;
    if (rs[i]) { S.sel = null; setRegion(rs[i]); }
  } else if (step) {
    const qs = listed(), i = qs.findIndex(q => q.id === S.sel);
    const q = qs[i < 0 ? (step > 0 ? 0 : qs.length - 1) : Math.max(0, Math.min(qs.length - 1, i + step))];
    if (q) select(q.id, S.query ? target(q) : undefined);
  } else if (e.key === "ArrowLeft") S.col = "regions";
  else if (e.key === "ArrowRight") { S.col = "list"; if (!S.sel && listed()[0]) select(listed()[0].id); }
  else if (e.key === "PageDown" || e.key === "PageUp") {
    const i = LANDS.indexOf(S.land) + (e.key === "PageDown" ? 1 : -1);
    setLand(LANDS[(i + LANDS.length) % LANDS.length]);
  } else if (e.key === "Enter" && !e.target.closest("button")) toggleBig();
  else return;
  e.preventDefault(); render();
});

/* ---- start ---- */
let scale = 1;
function fit() {
  scale = Math.min(innerWidth / 1600, innerHeight / 900);
  $("#stage").style.transform = `translate(${(innerWidth - 1600 * scale) / 2}px,${(innerHeight - 900 * scale) / 2}px) scale(${scale})`;
}
window.addEventListener("resize", fit);
function start() {
  if (CAPTURE) document.body.classList.add("capture");
  const want = P.get("state") || "overview", land = LANDS.includes(P.get("land")) ? P.get("land") : "Jadame";
  setLand(land);
  const qs = landQuests(land), first = s => qs.find(q => q.state === s);
  const preset = {ready: 129, map: 129, active: 39, done: 3, closed: 14, chain: 13}[want];
  if (preset) {
    const wanted = {map: "ready", chain: "active"}[want] || want;
    const q = land === "Jadame" ? byId.get(preset) : first(wanted);
    if (q) select(q.id, land === "Jadame" && want === "active" ? home(q) : target(q));
  }
  if (want === "unknown") {
    const q = regionQuests().find(x => !known(x) && (SPOILERS !== "hint" || pinOf(x, S.region))) || first("unknown");
    if (q) select(q.id);
  }
  if (want === "search") { $("#q").value = "dragon"; setQuery("dragon"); const g = searchResults()[0]; if (g) select(g.qs[0].id, g.r); }
  if (P.get("region") && regionsOf(land).includes(P.get("region"))) { S.sel = null; setRegion(P.get("region")); }
  if (P.get("quest") && byId.has(Number(P.get("quest")))) select(Number(P.get("quest")));
  if (P.get("spot")) S.spot = P.get("spot").split(",").map(Number);
  if (P.get("says") === "1") S.says = true;
  if (want === "map") S.big = true;
  fit();
  render();
}
start();
