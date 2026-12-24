"use strict";
/* Quest journal A, "The Ledger": places and quests on the left, the picked quest on the right. */
const $ = s => document.querySelector(s);
const params = new URLSearchParams(location.search);
const DATA = window.QUEST_DATA || {maps: {}, quests: []};
const SPOILERS = ["rows", "count", "hint"].includes(params.get("spoilers")) ? params.get("spoilers") : "rows";
const PRESET = params.get("state") || "overview";
const ORDER = ["ready", "active", "done", "closed", "unknown"];
const STATUS = {ready: "Ready to hand in", active: "In progress", done: "Done", closed: "Can no longer be done",
  unknown: "Not met yet"};
const FILTERS = {all: ["All", null, ORDER], open: ["Open", "active", ["ready", "active"]], ready: ["Ready", "ready", ["ready"]],
  done: ["Done", "done", ["done", "closed"]], unknown: ["???", null, ["unknown"]]};
const NOWHERE = "Place not recorded";
// A native version reads both from the quest rows' conditions (Required and Forbidden QBits) or a small table.
const CHAINS = [[85, 3, 9, 284, 11, 25, 13]];
const RIVALS = [[14, 15], [16, 17], [31, 33]];
const PRICE_FIXING = {quest: 1140, first: 1515, last: 1523};

const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]);
// long=1: every name and label about 30 % longer, as a translation would be.
const LONG = params.get("long") === "1";
const tr = text => LONG ? String(text).replace(/[aeiou]/g, c => c + c) : text;
// The exported speeches lost the space after a full stop.
const clean = v => String(v ?? "").replace(/([.!?])([A-Z])/g, "$1 $2").replace(/\s+/g, " ").trim();

/* ---------- data ---------- */
function titleOf(q) {
  const title = clean(q.title).replace(/\.$/, "");
  if (title) return title;
  // No title in the data: the first sentence of the journal text, cut at a word.
  const first = clean(q.text).split(/(?<=[.!?])\s/)[0].replace(/\.$/, "");
  return first.length <= 46 ? first || "Untitled quest" : first.slice(0, 46).replace(/\s+\S*$/, "") + "…";
}
function prepare() {
  const rows = DATA.quests.map(q => ({...q}));
  const byId = new Map(rows.map(q => [q.id, q]));
  if (PRESET === "empty") rows.forEach(q => { q.state = q.id === 85 ? "active" : "unknown"; });
  const prices = rows.filter(q => q.id >= PRICE_FIXING.first && q.id <= PRICE_FIXING.last);
  if (byId.has(PRICE_FIXING.quest)) byId.get(PRICE_FIXING.quest).progress = prices;
  const result = [], steps = new Map();
  for (const q of rows) {
    if (prices.includes(q)) continue;
    if (!ORDER.includes(q.state)) q.state = "unknown";
    q.name = tr(titleOf(q));
    q.place = q.region || q.giver?.place?.mapName || q.handIn?.place?.mapName || NOWHERE;
    // MM9 writes a new journal line for every step of a quest, under the same title: one quest here.
    const key = q.continent === "Chedian" && q.title ? q.name : null;
    const first = key && steps.get(key);
    if (!first) {
      q.steps = [q];
      if (key) steps.set(key, q);
      result.push(q);
      continue;
    }
    first.steps.push(q);
    first.giver ??= q.giver;
    first.handIn = q.handIn || first.handIn;
    if (first.place === NOWHERE) first.place = q.place;
    if (ORDER.indexOf(q.state) < ORDER.indexOf(first.state)) Object.assign(first, {state: q.state, text: q.text});
  }
  return result;
}
const quests = prepare();
const find = id => quests.find(q => q.id === id);
const mapFiles = Object.fromEntries(Object.entries(DATA.maps).map(([stem, name]) => [name, stem + ".jpg"]));

const LANDS = ["Jadame", "Antagarich", "Enroth", "Chedian"];
if (params.get("land") && !LANDS.includes(params.get("land")) && quests.some(q => q.continent === params.get("land")))
  LANDS.push(params.get("land"));
const HERE = PRESET === "empty" ? "Dagger Wound Island" : "Ravenshore";
const HERE_LAND = "Jadame";

const view = {land: LANDS.includes(params.get("land")) ? params.get("land") : "Jadame", filter: "all", query: "", picked: null,
  cursor: null, folds: new Map(), person: null, said: false, map: false, zoom: 1, pan: [0.5, 0.5]};

/* ---------- list ---------- */
const words = () => view.query.toLowerCase().split(/\s+/).filter(Boolean);
function placeText(place) {
  if (!place) return "";
  const parts = [];
  // Inside a dungeon or castle the house names are technical ("Council Chamber Door"): name the building.
  for (const part of [place.kind === "entrance" ? "" : place.house, place.mapName, place.markerMapName])
    if (part && !parts.includes(part)) parts.push(part);
  return parts.join(", ");
}
function matches(q, list) {
  if (!list.length) return true;
  if (q.state === "unknown") return false;  // a search must not give away what has not been met
  const text = [q.name, q.text, q.place, q.giver?.name, placeText(q.giver?.place), q.handIn?.name,
    placeText(q.handIn?.place)].join(" ").toLowerCase();
  return list.every(w => text.includes(w));
}
const score = group => {
  const open = group.filter(q => q.state !== "closed");  // a closed quest can never be done: it does not count
  return [open.filter(q => q.state === "done").length, open.length];
};
function groups() {
  const list = words(), states = FILTERS[view.filter][2];
  const all = quests.filter(q => q.continent === view.land);
  const places = [...new Set(all.map(q => q.place))];
  const plain = name => name.replace(/^The /, "");
  const here = name => view.land === HERE_LAND && name === HERE;
  const open = name => all.some(q => q.place === name && (q.state === "ready" || q.state === "active"));
  // Where the party stands, then the places with something to do, then the rest; each part by name.
  places.sort((a, b) => here(b) - here(a) || open(b) - open(a) || (a === NOWHERE) - (b === NOWHERE) || plain(a).localeCompare(plain(b)));
  return places.map(name => {
    const whole = all.filter(q => q.place === name);
    const shown = whole.filter(q => states.includes(q.state) && matches(q, list));
    const items = shown.filter(q => q.state !== "unknown");
    items.sort((a, b) => ORDER.indexOf(a.state) - ORDER.indexOf(b.state));
    const unmet = shown.filter(q => q.state === "unknown");
    // Without a place a row of "???" says nothing, so these are always one line.
    if (unmet.length && (SPOILERS === "count" || name === NOWHERE)) items.push({id: "n:" + name, count: unmet, state: "unknown", place: name});
    else items.push(...unmet);
    return {name, whole, items, here: here(name), narrowed: list.length > 0 || view.filter !== "all"};
  }).filter(g => g.items.length);
}
function isOpen(group) {
  if (view.query) return true;
  if (view.folds.has(group.name)) return view.folds.get(group.name);
  if (view.filter !== "all") return true;
  return group.here || group.whole.some(q => q.state === "ready" || q.state === "active");
}
function glyph(state) {
  if (state === "ready" || state === "active") return `<i class="g ${state}"></i>`;
  const path = {done: "M5 14 11 20 21 7", closed: "M7 7 19 19M19 7 7 19", unknown: "M13 6.5a6.5 6.5 0 1 0 .01 0"}[state];
  return `<svg class="g ${state}" viewBox="0 0 26 26" aria-hidden="true"><path d="${path}"/></svg>`;
}
function mark(text) {
  const lower = text.toLowerCase(), hits = [];
  for (const w of words()) for (let i = lower.indexOf(w); i >= 0; i = lower.indexOf(w, i + w.length)) hits.push([i, i + w.length]);
  hits.sort((a, b) => a[0] - b[0]);
  let html = "", at = 0;
  for (const [from, to] of hits) {
    if (from < at) continue;
    html += esc(text.slice(at, from)) + "<mark>" + esc(text.slice(from, to)) + "</mark>";
    at = to;
  }
  return html + esc(text.slice(at));
}
const unmetName = item => item.count ? `${item.count.length} ${item.count.length === 1 ? "quest" : "quests"} not met yet` : "???";
const COLUMNS = 3;  // rows of "???" have nothing else to say: three share a line
const packed = item => item.state === "unknown" && !item.count;
function row(item) {
  return `<button type="button" tabindex="-1" class="row ${item.state}${view.picked?.id === item.id ? " picked" : ""}" data-id="${esc(item.id)}">
    ${glyph(item.state)}<span class="t">${item.state === "unknown" ? unmetName(item) : mark(item.name)}</span></button>`;
}
function rows(items) {
  const unmet = items.filter(packed);
  return items.filter(i => !packed(i)).map(row).join("") + (unmet.length ? `<div class="unmet">${unmet.map(row).join("")}</div>` : "");
}

let shown = [];
function drawList() {
  shown = groups();
  if (shown.length && !view.folds.size && !shown.some(isOpen)) view.folds.set(shown[0].name, true);
  const visible = shown.flatMap(g => isOpen(g) ? g.items : []);
  if (!visible.includes(view.picked) && !(view.picked && shown.some(g => g.items.some(i => i.id === view.picked.id)))) {
    view.picked = visible[0] || shown[0]?.items[0] || null;
    view.person = null;
    view.said = false;
  }
  $("#list").innerHTML = shown.map(g => {
    const open = isOpen(g), [done, total] = score(g.whole);
    const tally = !open && !g.narrowed ? ["ready", "active"].map(s => [s, g.whole.filter(q => q.state === s).length])
      .filter(([, n]) => n).map(([s, n]) => glyph(s) + n).join("") : "";
    const count = g.narrowed ? g.items.reduce((n, i) => n + (i.count?.length || 1), 0) : `${done}/${total}`;
    return `<div class="place"><button type="button" tabindex="-1" class="placehead${view.cursor === "h:" + g.name ? " cursor" : ""}"
      data-place="${esc(g.name)}" aria-expanded="${open}">
      <svg class="tri" viewBox="0 0 16 16" aria-hidden="true"><path d="${open ? "M1 4h14l-7 9z" : "M4 1v14l9-7z"}"/></svg>
      <span class="name">${esc(tr(g.name))}</span>${g.here ? `<span class="here">${tr("Here")}</span>` : ""}
      ${tally ? `<span class="tally">${tally}</span>` : ""}
      <span class="count">${count}</span>${g.narrowed ? "" : `<i class="meter" style="width:${total ? done / total * 100 : 0}%"></i>`}</button>
      ${open ? rows(g.items) : ""}</div>`;
  }).join("") || `<p class="none">${view.query ? `Nothing the party has met matches “${esc(view.query)}” in ${esc(view.land)}.`
    : "Nothing of this kind here."}</p>`;
  drawBar();
}
function drawTools() {
  const list = words();
  $("#lands").innerHTML = LANDS.map(land => {
    const all = quests.filter(q => q.continent === land);
    const hits = list.length ? all.filter(q => matches(q, list)).length : score(all).join("/");
    return `<button class="ob" type="button" role="tab" data-land="${land}" aria-pressed="${land === view.land}">
      ${all.some(q => q.state === "ready") ? glyph("ready") : ""}<span>${tr(land)}</span><span class="count">${hits}</span></button>`;
  }).join("");
  const all = quests.filter(q => q.continent === view.land && matches(q, list));
  $("#filters").innerHTML = Object.entries(FILTERS).map(([key, [name, icon, states]]) =>
    `<button class="ob" type="button" data-filter="${key}" aria-pressed="${key === view.filter}">${icon ? glyph(icon) : ""}<span>${tr(name)}</span>
      <span class="count">${all.filter(q => states.includes(q.state)).length}</span></button>`).join("");
  for (const bar of [$("#lands"), $("#filters")]) {  // long translations: the smaller size for the whole bar
    bar.classList.remove("tight");
    if ([bar, ...bar.children].some(b => b.scrollWidth > b.clientWidth)) bar.classList.add("tight");
  }
  const anyOpen = groups().some(isOpen);
  $("#foldall").innerHTML = `<svg viewBox="0 0 26 26" aria-hidden="true"><path d="${anyOpen ? "M4 6h18M4 20h18M8 13h10" : "M4 6h18M4 20h18M8 13h10M13 8v10"}"/></svg>`;
  $("#foldall").setAttribute("aria-label", anyOpen ? "Fold all places" : "Unfold all places");
  $("#foldall").title = anyOpen ? "Fold all places" : "Unfold all places";
  $("#foldall").disabled = Boolean(view.query);
  $("#clear").hidden = !view.query;
}
function drawBar() {
  const list = $("#list"), track = 714, size = Math.max(40, track * list.clientHeight / Math.max(1, list.scrollHeight));
  const room = list.scrollHeight - list.clientHeight;
  $("#bar").hidden = room <= 1;
  $("#thumb").style.height = size + "px";
  $("#thumb").style.top = (room > 0 ? list.scrollTop / room * (track - size) : 0) + "px";
}

/* ---------- right pane ---------- */
const FACE = '<span class="face"><svg viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="15" r="9"/><path d="M4 44c0-12 8-18 18-18s18 6 18 18z"/></svg></span>';
const face = who => who?.portrait ? `<img class="face" src="../shared/portraits/${esc(who.portrait)}" alt="">` : FACE;
const hasSpot = who => Boolean(who?.place?.mapImage && who.place.u != null && who.place.v != null);
const same = q => q.giver && q.handIn && q.giver.name === q.handIn.name && placeText(q.giver.place) === placeText(q.handIn.place);

// The people whose place can be shown for a quest: [key, person].
function people(q) {
  if (!q || q.count) return [];
  if (q.state === "unknown") return SPOILERS === "hint" && q.giver ? [["giver", q.giver]] : [];
  if (q.state === "closed") return q.giver ? [["giver", q.giver]] : [];
  if (same(q)) return [["handIn", {...q.giver, ...q.handIn}]];
  return [["giver", q.giver], ["handIn", q.handIn]].filter(([, who]) => who);
}
function current(q) {
  const list = people(q);
  return list.find(([key]) => key === view.person) || list.filter(([key, who]) => key === "handIn" && hasSpot(who))[0]
    || list.find(([, who]) => hasSpot(who)) || list[list.length - 1] || null;
}
function personRow(q, key, who, picked) {
  const ended = q.state === "done";
  const role = key === "giver" ? "Gave it" : ended ? (same(q) ? "Gave it and received it" : "Received it")
    : same(q) ? "Gave it, hand it in here" : "Hand it in to";
  const says = clean(q.giver?.says);
  const button = says && (key === "giver" || same(q))
    ? `<button class="ob words" type="button" data-said title="What was said" aria-label="What was said"><svg viewBox="0 0 30 30"><path d="M4 5h22v15H14l-6 6v-6H4zM9 10h12M9 15h8"/></svg></button>` : "";
  return `<div class="person"><button type="button" class="who${picked ? " shown" : ""}" data-person="${key}">${face(who)}
    <span class="lines"><span class="role">${tr(role)}</span><span class="name">${esc(who.name || "Somebody")}</span>
    <span class="at">${esc(placeText(who.place) || "Whereabouts unknown")}</span></span></button>${button}</div>`;
}
function facts(q) {
  const rows = [], hand = q.handIn || {};
  const items = new Map();
  for (const item of hand.needsItems || []) items.set(item, (items.get(item) || 0) + 1);
  if (items.size && q.state !== "closed")
    rows.push([q.state === "done" ? "Asked for" : "Bring", [...items].map(([name, n]) => n > 1 ? `${name} × ${n}` : name).join(", ")]);
  const pay = [hand.gold && `${hand.gold} gold`, hand.experience && `${hand.experience} experience`].filter(Boolean);
  if (pay.length && q.state !== "closed") rows.push([q.state === "done" ? "Paid" : "Pays", pay.join(", ")]);
  if (q.state === "done" && hand.award) rows.push(["Award", clean(hand.award)]);
  return rows.length ? `<dl class="facts">${rows.map(([a, b]) => `<dt>${tr(a)}</dt><dd>${esc(tr(b))}</dd>`).join("")}</dl>` : "";
}
const link = (q, lead) => q.state === "unknown"
  ? `<div class="link" style="cursor:default">${lead ? `<span class="lead">${lead}</span>` : ""}${glyph("unknown")}<span>???</span></div>`
  : `<button type="button" class="link" data-go="${q.id}">${lead ? `<span class="lead">${lead}</span>` : ""}${glyph(q.state)}<span>${esc(q.name)}</span></button>`;
function history(q, roomy) {
  const chain = CHAINS.find(c => c.includes(q.id));
  if (!chain) return "";
  const at = chain.indexOf(q.id), before = chain.slice(0, at).map(find).filter(Boolean), next = find(chain[at + 1]);
  let html = "";
  if (roomy && before.length > 1) html += `<div class="links"><h3>What led here</h3>${before.map(p => link(p)).join("")}</div>`;
  else if (before.length) html += link(before[before.length - 1], "After");
  if (next) html += link(next, "Then");
  return roomy ? html : `<div class="links">${html}</div>`;
}
function rival(q) {
  const pair = RIVALS.find(p => p.includes(q.id)), other = pair && find(pair.find(id => id !== q.id));
  if (q.state === "closed" && other?.state !== "done") return '<p class="note">The party took another path.</p>';
  if (!other || q.state === "done") return "";
  if (q.state === "closed") return `<p class="note">The party chose the other side.</p><div class="links">${link(other, "Instead")}</div>`;
  return other.state === "unknown" ? '<p class="note">Finishing this closes another quest.</p>'
    : `<p class="note">Only one of the two can be finished: this, or ${esc(other.name)}.</p>`;
}
const LENS = '<span class="lens"><svg viewBox="0 0 26 26"><circle cx="11" cy="11" r="7.5"/><path d="m16.5 16.5 7 7M11 7.5v7M7.5 11h7"/></svg></span>';
function smallMap(q, region) {
  const spot = current(q);
  if (spot && hasSpot(spot[1])) return `<button type="button" class="mapbox small" id="small" data-map aria-label="Open the map">${LENS}</button>`;
  const where = spot ? spot[1].place?.markerMapName || spot[1].place?.mapName : region;
  if (mapFiles[where]) return `<div class="mapbox small" id="small" data-file="${mapFiles[where]}" style="cursor:default"><span class="cap">${esc(where)}${spot ? " · house not marked" : ""}</span></div>`;
  return "";
}
function tallies(place) {
  const all = quests.filter(q => q.continent === view.land && q.place === place);
  const rows = ORDER.map(s => [s, all.filter(q => q.state === s).length]).filter(([, n]) => n);
  const short = {ready: "ready to hand in", active: "in progress", done: "done", closed: "closed", unknown: "not met yet"};
  return `<div class="tallies"><h3>Quests of ${esc(place)}</h3>${rows.map(([s, n]) => `<div>${glyph(s)}<span>${n} ${short[s]}</span></div>`).join("")}</div>`;
}
function unmetDetail(q) {
  const known = q.place !== NOWHERE, n = q.count?.length || 1;
  let text = !known ? "The party has not come across these quests, and nobody has said where they begin."
    : n > 1 ? `There are ${n} quests in ${q.place} that the party has not come across. Talk to the people there.`
    : `There is a quest in ${q.place} that the party has not come across. Talk to the people there.`;
  if (SPOILERS === "hint" && !q.count) {
    const place = q.giver?.place;
    if (q.giverMaps?.length && !q.giver) text = `This one begins by itself, somewhere in ${q.place}.`;
    else if (place?.kind === "entrance") text = `Somebody has work for the party. Ask in ${place.mapName}, ${place.markerMapName}.`;
    else if (place?.house) text = `Somebody has work for the party. Ask at this house in ${place.mapName}: ${place.house}.`;
    else if (place?.mapName) text = `Somebody in ${place.mapName} has work for the party.`;
  }
  return `<div class="status unknown">${glyph("unknown")}<span>${STATUS.unknown}</span></div><h2>${unmetName(q)}</h2><div class="rule"></div>
    <p>${esc(text)}</p>${known ? tallies(q.place) : ""}${known ? smallMap(q, q.place) : ""}`;
}
function drawDetail() {
  const q = view.picked, box = $("#detail");
  if (!q) {
    box.innerHTML = '<p class="note">Pick another filter, land or search to see a quest here.</p>';
    return;
  }
  if (q.state === "unknown") box.innerHTML = unmetDetail(q);
  else if (view.said) {
    box.innerHTML = `<div class="saidhead">${face(q.giver)}<div class="lines">${esc(q.giver?.name)}<small>${esc(q.name)}</small></div>
      <button class="ob" type="button" data-unsaid><span>Back</span></button></div><div class="said">${esc(clean(q.giver?.says))}</div>`;
  } else {
    const list = people(q), spot = current(q), map = smallMap(q, null);
    const begins = !q.giver && q.giverMaps?.length ? `Nobody gave this: it began in ${q.giverMaps[0]}.` : "";
    const progress = (q.progress || []).filter(p => p.state === "active");
    const steps = q.steps.filter(s => s.text !== q.text && s.state === "done");
    box.innerHTML = `<div class="status ${q.state}">${glyph(q.state)}<span>${tr(STATUS[q.state])}</span></div>
      <h2>${esc(q.name)}</h2><div class="rule"></div><p>${mark(tr(clean(q.text)))}</p>
      ${steps.map(s => `<p class="note">Earlier: ${esc(clean(s.text))}</p>`).join("")}
      ${progress.length ? `<p class="note">Not yet settled: ${esc(progress.map(p => p.name.replace(/^Prices: /, "")).join(", "))}.</p>` : ""}
      ${list.length ? `<div class="people">${list.map(([key, who]) => personRow(q, key, who, list.length > 1 && spot?.[0] === key)).join("")}</div>` : ""}
      ${begins ? `<p class="note">${esc(begins)}</p>` : ""}
      ${facts(q)}${rival(q)}${history(q, !map)}${map}`;
  }
  fillSmall(q);
}
function pins(q, spot, left, top, size) {
  const all = people(q).filter(([, who]) => hasSpot(who) && who.place.mapImage === spot[1].place.mapImage);
  let html = "";
  for (const [key, who] of all) {
    const on = key === spot[0], [u, v] = [who.place.u, who.place.v];
    if (!on && Math.hypot(u - spot[1].place.u, v - spot[1].place.v) < 0.01) continue;
    const x = left + u * size, y = top + v * size;
    html += `<div class="pin ${key} ${q.state} ${on ? "on" : "other"}" style="left:${x}px;top:${y}px">${key === "giver" ? '<i class="dot"></i>' : `<i class="disc">${glyph(q.state)}</i>`}</div>`;
    if (on) html += `<div class="pinlabel" data-x="${x}" data-y="${y}">${esc(who.place.kind === "entrance" ? who.place.mapName : who.place.house || who.name)}</div>`;
  }
  return html;
}
function settleLabels(box) {
  for (const label of box.querySelectorAll(".pinlabel")) {
    const w = label.offsetWidth, h = label.offsetHeight, x = +label.dataset.x, y = +label.dataset.y;
    label.style.left = Math.min(Math.max(6, x - w / 2), box.clientWidth - w - 6) + "px";
    label.style.top = (y - 30 - h < 4 ? y + 28 : y - 30 - h) + "px";
  }
}
// Some map images have a white line along an edge: the outer 4 of their 768 pixels stay outside the box.
const EDGE = 4 / 768;
const mapSize = width => width / (1 - 2 * EDGE);
const slide = (at, size, room) => Math.min(-EDGE * size, Math.max(room - size + EDGE * size, room / 2 - at * size));
function fillSmall(q) {
  const box = $("#small");
  if (!box) return;
  const width = box.clientWidth, height = box.clientHeight, spot = current(q);
  const file = box.dataset.file || spot[1].place.mapImage;
  const v = box.dataset.file ? 0.5 : spot[1].place.v;
  const size = mapSize(width), left = slide(0.5, size, width), top = slide(v, size, height);  // full width, slid to the marker
  box.insertAdjacentHTML("afterbegin", `<img class="land" src="../shared/maps/${esc(file)}" alt="" style="left:${left}px;top:${top}px;width:${size}px;height:${size}px">`
    + (box.dataset.file ? "" : pins(q, spot, left, top, size)));
  settleLabels(box);
}

/* ---------- the large map ---------- */
const ZOOMS = [1, 1.5, 2, 3];
function openMap() {
  const spot = current(view.picked);
  if (!spot || !hasSpot(spot[1])) return;
  Object.assign(view, {map: true, zoom: 1, pan: [spot[1].place.u, spot[1].place.v]});
  drawMap();
}
function drawMap() {
  const box = $("#bigmap");
  box.hidden = !view.map;
  if (!view.map) return;
  const q = view.picked, spot = current(q), size = mapSize(710) * view.zoom, unmet = q.state === "unknown";
  const left = slide(view.pan[0], size, 710), top = slide(view.pan[1], size, 710);
  const side = people(q).filter(([, who]) => hasSpot(who)).map(([key, who]) => unmet
    ? `<div class="who"><span class="lines"><span class="role">Ask at</span><span class="name">${esc(who.place.kind !== "entrance" && who.place.house || who.place.mapName)}</span><span class="at">${esc(who.place.markerMapName)}</span></span></div>`
    : personRow(q, key, who, spot[0] === key).replace(/<button class="ob words"[\s\S]*?<\/button>/, "")).join("");
  box.innerHTML = `<div class="head"><h2>${unmet ? "???" : esc(q.name)}</h2><button class="ob" type="button" data-unmap><span>Close</span></button></div>
    <div class="mapbox" id="big"><img class="land" src="../shared/maps/${esc(spot[1].place.mapImage)}" alt="" draggable="false" style="left:${left}px;top:${top}px;width:${size}px;height:${size}px">
      ${pins(q, spot, left, top, size)}</div>
    <div class="side">${side}<div class="grow"></div>
      <button class="ob" type="button" data-zoom="1"${view.zoom === 3 ? " disabled" : ""}><svg viewBox="0 0 26 26"><circle cx="11" cy="11" r="7.5"/><path d="m16.5 16.5 7 7M11 7.5v7M7.5 11h7"/></svg><span>Zoom in</span></button>
      <button class="ob" type="button" data-zoom="-1"${view.zoom === 1 ? " disabled" : ""}><svg viewBox="0 0 26 26"><circle cx="11" cy="11" r="7.5"/><path d="m16.5 16.5 7 7M7.5 11h7"/></svg><span>Zoom out</span></button></div>`;
  settleLabels($("#big"));
}
function zoom(step) {
  const next = ZOOMS[Math.min(ZOOMS.length - 1, Math.max(0, ZOOMS.indexOf(view.zoom) + step))];
  if (next === view.zoom) return;
  view.zoom = next;
  drawMap();
}

/* ---------- input ---------- */
function draw() { drawTools(); drawList(); drawDetail(); drawMap(); }
function reveal(whole) {
  const row = $("#list .cursor") || $("#list .picked"), list = $("#list");
  if (!row) return;
  const place = row.closest(".place"), head = row.classList.contains("row") ? place.firstElementChild.offsetHeight : 0;
  const top = place.offsetTop + (head ? row.offsetTop : 0);
  // Coming from elsewhere: show the place from its heading when the row still fits.
  if (whole) list.scrollTop = Math.max(0, Math.min(place.offsetTop, top - head));
  if (top - head < list.scrollTop) list.scrollTop = top - head;
  else if (top + row.offsetHeight > list.scrollTop + list.clientHeight) list.scrollTop = top + row.offsetHeight - list.clientHeight + 4;
  drawBar();
}
function pick(item) {
  Object.assign(view, {picked: item, cursor: null, person: null, said: false, map: false});
  drawList(); drawDetail(); drawMap();
}
function setLand(land) {
  const first = quests.filter(q => q.continent === land);
  Object.assign(view, {land, folds: new Map(), picked: null, cursor: null, person: null, said: false, map: false});
  if (view.filter !== "all" && !first.some(q => FILTERS[view.filter][2].includes(q.state))) view.filter = "all";
  $("#list").scrollTop = 0;
  draw();
}
function toggle(name, open) {
  const group = shown.find(g => g.name === name);
  if (!group || view.query) return;
  view.folds.set(name, open ?? !isOpen(group));
  drawTools(); drawList();
}
function foldAll(open) { shown.forEach(g => view.folds.set(g.name, open)); drawTools(); drawList(); }
function go(id) {
  const q = find(id);
  if (!q) return;
  Object.assign(view, {filter: "all", query: ""});
  $("#q").value = "";
  if (q.continent !== view.land) setLand(q.continent);
  view.folds.set(q.place, true);
  view.picked = q;
  view.cursor = null;
  view.person = null;
  draw();
  reveal(true);
}

document.addEventListener("click", event => {
  const hit = s => event.target.closest(s);
  let t;
  if ((t = hit("[data-land]"))) setLand(t.dataset.land);
  else if ((t = hit("[data-filter]"))) { Object.assign(view, {filter: t.dataset.filter, folds: new Map(), cursor: null}); $("#list").scrollTop = 0; draw(); }
  else if ((t = hit("[data-place]"))) { view.cursor = null; toggle(t.dataset.place); }
  else if ((t = hit("[data-id]"))) pick(shown.flatMap(g => g.items).find(i => String(i.id) === t.dataset.id));
  else if (hit("#foldall")) foldAll(!shown.some(isOpen));
  else if (hit("#clear")) { view.query = $("#q").value = ""; draw(); reveal(); }
  else if (hit("[data-said]")) { view.said = true; drawDetail(); }
  else if (hit("[data-unsaid]")) { view.said = false; drawDetail(); }
  else if ((t = hit("[data-person]"))) { view.person = t.dataset.person; if (view.map) openMap(); drawDetail(); }
  else if ((t = hit("[data-go]"))) go(+t.dataset.go);
  else if (hit("[data-map]")) openMap();
  else if (hit("[data-unmap]")) { view.map = false; drawMap(); }
  else if ((t = hit("[data-zoom]"))) zoom(+t.dataset.zoom);
});
$("#q").addEventListener("input", event => { view.query = event.target.value; view.cursor = null; $("#list").scrollTop = 0; draw(); });
$("#list").addEventListener("scroll", drawBar);
$("#thumb").addEventListener("pointerdown", event => {
  const list = $("#list"), from = event.clientY, top = list.scrollTop, thumb = $("#thumb");
  const ratio = (list.scrollHeight - list.clientHeight) / Math.max(1, 714 - thumb.offsetHeight) / scale;
  thumb.setPointerCapture(event.pointerId);
  thumb.onpointermove = e => { list.scrollTop = top + (e.clientY - from) * ratio; };
  thumb.onpointerup = () => { thumb.onpointermove = thumb.onpointerup = null; };
});
$("#bigmap").addEventListener("wheel", event => { event.preventDefault(); zoom(event.deltaY < 0 ? 1 : -1); }, {passive: false});
$("#bigmap").addEventListener("pointerdown", event => {
  if (!event.target.closest("#big") || view.zoom === 1) return;
  const from = [event.clientX, event.clientY], size = mapSize(710) * view.zoom, half = 355 / size + EDGE;
  const start = view.pan.map(p => Math.min(1 - half, Math.max(half, p)));
  const move = e => { view.pan = [start[0] - (e.clientX - from[0]) / scale / size, start[1] - (e.clientY - from[1]) / scale / size]; drawMap(); };
  const stop = () => { removeEventListener("pointermove", move); removeEventListener("pointerup", stop); };
  addEventListener("pointermove", move); addEventListener("pointerup", stop);
});
// The list as lines: a heading, a quest, or up to three "???" side by side.
function lines() {
  const result = [];
  for (const g of shown) {
    result.push(["h:" + g.name]);
    if (!isOpen(g)) continue;
    let run = null;
    for (const item of g.items) {
      if (!packed(item)) result.push([item]);
      else if (run && run.length < COLUMNS) run.push(item);
      else result.push(run = [item]);
    }
  }
  return result;
}
const isCurrent = stop => view.cursor ? stop === view.cursor : stop.id !== undefined && stop.id === view.picked?.id;
function step(by) {
  const all = lines(), at = all.findIndex(line => line.some(isCurrent));
  const line = all[Math.min(all.length - 1, Math.max(0, at + by))];
  if (!line) return;
  const next = line[Math.min(line.length - 1, Math.max(0, at < 0 ? 0 : all[at].findIndex(isCurrent)))];
  if (typeof next === "string") { view.cursor = next; drawList(); } else pick(next);
  reveal();
}
function beside(by) {
  const line = lines().find(l => l.some(isCurrent)) || [], next = line[line.findIndex(isCurrent) + by];
  if (!next) return false;
  pick(next);
  return true;
}
function stepPlace(by) {
  const name = view.cursor ? view.cursor.slice(2) : shown.find(g => g.items.some(i => i.id === view.picked?.id))?.name;
  const next = shown[Math.min(shown.length - 1, Math.max(0, shown.findIndex(g => g.name === name) + by))];
  if (!next) return;
  view.cursor = "h:" + next.name;
  drawList();
  reveal();
}
addEventListener("keydown", event => {
  const typing = document.activeElement === $("#q"), key = event.key;
  if (key === "Escape") {
    if (view.map) { view.map = false; drawMap(); }
    else if (view.said) { view.said = false; drawDetail(); }
    else if (view.query) { view.query = $("#q").value = ""; draw(); reveal(); }
    $("#q").blur();
    return;
  }
  if (view.map) {
    if (key === "+" || key === "=") zoom(1); else if (key === "-") zoom(-1); else if (key === "Enter") { view.map = false; drawMap(); }
    else return;
    event.preventDefault();
    return;
  }
  const heading = view.cursor?.slice(2);
  if (key === "ArrowDown" || key === "ArrowUp") { $("#q").blur(); step(key === "ArrowDown" ? 1 : -1); }
  else if (key === "PageDown" || key === "PageUp") stepPlace(key === "PageDown" ? 1 : -1);
  else if (typing) return;
  else if ((key === "ArrowLeft" || key === "ArrowRight") && !heading && beside(key === "ArrowLeft" ? -1 : 1)) reveal();
  else if (key === "ArrowLeft") { if (heading) toggle(heading, false); else stepPlace(0); }
  else if (key === "ArrowRight") { if (heading) toggle(heading, true); }
  else if (key === "Enter") { if (event.target.closest?.(".ob,.who,.link,.small")) return; if (heading) toggle(heading); else openMap(); }
  else if (key === "/") $("#q").focus();
  else if (key === "[" || key === "]") setLand(LANDS[(LANDS.indexOf(view.land) + (key === "]" ? 1 : LANDS.length - 1)) % LANDS.length]);
  else return;
  event.preventDefault();
});

let scale = 1;
function fit() {
  scale = Math.min(innerWidth / 1600, innerHeight / 900);
  $("#stage").style.transform = `translate(${(innerWidth - 1600 * scale) / 2}px,${(innerHeight - 900 * scale) / 2}px) scale(${scale})`;
}
addEventListener("resize", fit);

/* ---------- the review states ---------- */
function start() {
  document.body.classList.toggle("still", params.get("capture") === "1");
  fit();
  const wanted = {ready: [129], active: [68, 39], done: [3], closed: [14], chain: [13], map: [129]}[PRESET] || [];
  const land = quests.filter(q => q.continent === view.land);
  if (params.get("quest")) wanted.unshift(+params.get("quest"));
  view.picked = wanted.map(find).find(q => q?.continent === view.land) || null;
  const kind = {map: "ready", chain: "active"}[PRESET] || PRESET;
  if (!view.picked && ORDER.includes(kind)) {
    const same = groups().flatMap(g => g.items).filter(i => i.state === kind);
    view.picked = same.find(i => hasSpot(i.giver)) || same[0] || null;
  }
  if (PRESET === "map" && !hasSpot(current(view.picked)?.[1]))
    view.picked = land.find(q => q.state !== "unknown" && hasSpot(current(q)?.[1])) || view.picked;
  if (PRESET === "search") view.query = $("#q").value = "dragon";
  if (FILTERS[params.get("filter")]) view.filter = params.get("filter");
  if (["open", "closed"].includes(params.get("fold"))) groups().forEach(g => view.folds.set(g.name, params.get("fold") === "open"));
  if (view.picked && params.get("fold") !== "closed") view.folds.set(view.picked.place, true);
  if (params.get("person")) view.person = params.get("person");
  view.said = params.get("said") === "1";
  draw();
  reveal(true);
  if (PRESET === "map") openMap();
}
start();
document.fonts?.ready.then(() => { draw(); reveal(true); });
