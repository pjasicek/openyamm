"use strict";
/* The Open Book: left page = what to do now, or the log per place; right page = the selected quest's entry. */
const $ = s => document.querySelector(s);
const params = new URLSearchParams(location.search);
const SHARED = "../shared/";
const DATA = window.QUEST_DATA || {maps: {}, quests: []};
const LONG = params.get("long") === "1";
const SPOILERS = ["rows", "count", "hint"].includes(params.get("spoilers")) ? params.get("spoilers") : "rows";

/* Not in the data yet; the README says how a tool derives these from the event scripts. */
const CHAINS = [[85, 3, 9, 284, 11, 25, 13]];
const EITHER = [[14, 15], [16, 17], [31, 33]];
const TOGETHER = {13: [14, 15, 16, 17, 18]};   // one map event (out03, 197) sets all six
const PROGRESS = {1140: [1515, 1516, 1517, 1518, 1519, 1520, 1521, 1522, 1523]};
/* The player's own marks in the review save. */
const SAVED = {pins: [68], notes: {68: "Look for Dartin in the stone fields of Ravage Roaming."}};

const STATUS = {ready: "Ready to hand in", active: "Open", done: "Done", closed: "Can no longer be done", unknown: "Not met yet"};
const LINE = 5, MOST = 20;   // "???" on one line, and in one place before they become a number
const NO_PLACE = "Place not recorded", ANY_LAND = "Any land";
const LANDS = ["Jadame", "Antagarich", "Enroth", "Chedian"];

const esc = v => String(v ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"})[c]);
const number = n => Number(n).toLocaleString("en-US");
/* long=1: every label and title about 30 % longer, as a translation might be. */
function tr(text) {
  if (!LONG) return text;
  let budget = Math.ceil(text.length * 0.3);
  return text.replace(/[aeiou]/g, c => budget-- > 0 ? c + c : c);
}

/* ---------- The quests, prepared ---------- */
const folded = new Set(Object.values(PROGRESS).flat());
const raw = new Map(DATA.quests.map(q => [q.id, q]));
const quests = [];
const mapName = who => who && who.place && who.place.mapName || null;
for (const q of DATA.quests) {
  if (folded.has(q.id)) continue;
  const last = quests[quests.length - 1];
  // MM9 writes each step of a quest as its own row under one title: they are one quest here, at its latest step.
  if (q.continent === "Chedian" && last && last.continent === "Chedian" && last.title && last.title === q.title) {
    if (q.state !== "unknown") Object.assign(last, {text: q.text, state: q.state, handIn: q.handIn || last.handIn});
    last.giver = last.giver || q.giver;
    last.region = last.region || mapName(q.giver) || mapName(q.handIn);
    last.rows++;
    continue;
  }
  const quest = {...q, state: STATUS[q.state] ? q.state : "unknown", rows: 1};
  if (q.continent === "Shared") quest.region = ANY_LAND;
  // MM9 names its people's maps, not a region.
  if (q.continent === "Chedian") quest.region = q.region || mapName(q.giver) || mapName(q.handIn);
  quests.push(quest);
}
const byId = new Map(quests.map(q => [q.id, q]));

function clean(text) {
  return String(text || "").replace(/\s+/g, " ").trim();
}
function titleOf(q) {
  if (q.title) return tr(q.title.replace(/\.$/, ""));
  const first = clean(q.text).split(/(?<=[.!?]["”]?) /)[0];
  if (first.length <= 44) return tr(first.replace(/\.$/, ""));
  return tr(first.slice(0, 44).replace(/\s+\S*$/, "") + "…");
}
/* Where a person is, as a player would say it: the house, or the dungeon rather than its inner room's name. */
function spotName(place) {
  if (!place) return "";
  if (place.kind === "entrance" || place.kind === "indoor") return place.mapName || place.house || "";
  return place.house && place.house !== "House" ? place.house : place.mapName || "";   // MM6 names many homes just "House"
}
const mapOf = place => place ? place.markerMapName || place.mapName || "" : "";
const hasPin = place => Boolean(place && place.mapImage && typeof place.u === "number" && typeof place.v === "number");
const others = (who, list) => [...new Set((list || []).map(o => typeof o === "string" ? o : o && o.name).filter(n => n && n !== (who && who.name)))];
const isOpen = q => q.state === "ready" || q.state === "active";
/* The region the party must go to: the hand-in's, or the giver's when no hand-in is known. */
const goal = q => mapOf(q.handIn && q.handIn.place) || q.region || NO_PLACE;
const home = q => q.region || NO_PLACE;

/* ---------- State ---------- */
const S = {land: "Jadame", view: "now", sel: null, query: "", pins: new Set(SAVED.pins), notes: {...SAVED.notes},
  open: new Set(), partyLand: "Jadame", partyPlace: "Ravenshore", map: null, spot: null, words: false, editing: false};
const REGION_ORDER = Object.values(DATA.maps || {});
function order(a, b) {
  const rank = r => r === S.partyPlace && S.land === S.partyLand ? -1 : r === NO_PLACE ? 999 : r === ANY_LAND ? 1000 : REGION_ORDER.includes(r) ? REGION_ORDER.indexOf(r) : 900;
  return rank(a) - rank(b) || a.localeCompare(b);
}
const inLand = land => quests.filter(q => q.continent === land);
/* The log also carries the few quests of no land; the land's totals leave them out. */
const inLog = land => quests.filter(q => q.continent === land || (q.continent === "Shared" && land !== "Xeen"));
const selected = () => S.sel && S.sel[0] === "q" ? byId.get(Number(S.sel.slice(2))) : null;
function groupBy(list, key) {
  const map = new Map();
  for (const q of list) {
    const k = key(q);
    if (!map.has(k)) map.set(k, []);
    map.get(k).push(q);
  }
  return [...map.entries()].sort((a, b) => order(a[0], b[0]));
}

/* ---------- Left page ---------- */
function glyph(state) {
  return state === "ready" || state === "active" ? `<span class="gl ${state}"></span>`
    : `<span class="gl ${state}"><svg><use href="#g-${state}"/></svg></span>`;
}
function hl(text) {
  let html = esc(text);
  for (const word of S.query.toLowerCase().split(/\s+/).filter(Boolean)) {
    const at = html.toLowerCase().indexOf(esc(word));
    if (at >= 0 && !html.includes("<mark>")) html = html.slice(0, at) + "<mark>" + html.slice(at, at + word.length) + "</mark>" + html.slice(at + word.length);
  }
  return html;
}
function personLine(q, grouped) {
  const who = isOpen(q) ? q.handIn : q.handIn || q.giver;
  if (who && who.name) {
    const more = others(who, q.handInOthers);
    const names = who === q.handIn && more.length === 1 ? `${who.name} or ${more[0]}` : who.name;
    const spot = grouped ? spotName(who.place) : mapOf(who.place);
    return [names, spot && spot !== goal(q) || !grouped ? spot : ""];
  }
  if (q.giver && q.giver.name) return [`${tr("Given by")} ${q.giver.name}`];
  return [q.region ? `${tr("Given in")} ${q.region}` : tr("No name was noted")];
}
function row(q, line) {
  const unmet = q.state === "unknown";
  const title = unmet ? "???" : titleOf(q);
  return `<button type="button" class="row ${q.state}${line ? " two" : ""}${S.sel === "q:" + q.id ? " sel" : ""}" data-key="q:${q.id}" title="${tr(STATUS[q.state])}">` +
    `${glyph(q.state)}<span class="t">${unmet ? title : hl(title)}</span>${unmet ? "" : S.pins.has(q.id) ? "<u></u>" : "<span></span>"}` +
    `${line ? `<span class="p"><span>${hl(line[0])}</span>${line[1] ? `<span>, ${hl(line[1])}</span>` : ""}</span>` : ""}</button>`;
}
const section = (name, extra, cls) => `<div class="sec ${cls || ""}"><span>${esc(tr(name))}</span>${extra ? `<em>${esc(tr(extra))}</em>` : ""}</div>`;

function nowPage() {
  const list = inLog(S.land).filter(isOpen);
  const pinFirst = (a, b) => S.pins.has(b.id) - S.pins.has(a.id);
  let html = "";
  const ready = list.filter(q => q.state === "ready").sort((a, b) => pinFirst(a, b) || order(goal(a), goal(b)));
  if (ready.length) html += section("Ready to hand in", String(ready.length), "gold") + ready.map(q => row(q, personLine(q, false))).join("");
  const marked = list.filter(q => q.state === "active" && S.pins.has(q.id));
  if (marked.length) html += section("Bookmarked", "") + marked.map(q => row(q, personLine(q, false))).join("");
  for (const [place, group] of groupBy(list.filter(q => q.state === "active" && !S.pins.has(q.id)), goal)) {
    html += section(place, place === S.partyPlace && S.land === S.partyLand ? "you are here" : "") + group.map(q => row(q, personLine(q, true))).join("");
  }
  if (!list.length) {
    const next = LANDS.map(l => [l, inLand(l).filter(q => q.state === "ready").length]).find(([l, n]) => n && l !== S.land);
    html = `<div class="hush">${esc(tr(`You have no open quest in ${S.land}.`))}` +
      (next ? `<br>${tr("In")} ${next[0]}, ${next[1]} ${tr(next[1] === 1 ? "is ready to hand in." : "are ready to hand in.")}<br><button class="ob" type="button" data-land="${next[0]}"><span>${tr("Turn to")} ${next[0]}</span></button>` : "") + "</div>";
  } else if (list.length < 4) {
    html += `<div class="hush">${esc(tr("Talk to the people you meet: who needs help is written down here."))}</div>`;
  }
  return html;
}
function logPage() {
  let html = "";
  const groups = groupBy(inLog(S.land), home);
  for (const [place, group] of groups) {
    const open = S.open.has(place) || groups.length === 1;
    const done = group.filter(q => q.state === "done").length;
    const best = ["ready", "active"].find(s => group.some(q => q.state === s));
    html += `<div><button type="button" class="place${S.sel === "h:" + place ? " sel" : ""}" aria-expanded="${open}" data-key="h:${esc(place)}">` +
      `<span>${esc(tr(place))}${place === S.partyPlace && S.land === S.partyLand ? `<small>${tr("you are here")}</small>` : ""}</span>${best ? glyph(best) : "<span></span>"}` +
      `<span>${tr("done")} ${done} / ${group.length}</span></button>`;
    if (!open) { html += "</div>"; continue; }
    const known = group.filter(q => q.state !== "unknown"), unmet = group.filter(q => q.state === "unknown");
    const rank = ["ready", "active", "done", "closed"];
    html += known.sort((a, b) => rank.indexOf(a.state) - rank.indexOf(b.state)).map(q => row(q)).join("");
    // A long run of identical "???" says no more than its number.
    if (unmet.length && (SPOILERS === "count" || unmet.length > MOST)) {
      html += `<button type="button" class="row unknown${S.sel === "u:" + place ? " sel" : ""}" data-key="u:${esc(place)}">${glyph("unknown")}` +
        `<span class="t">${SPOILERS === "count" ? "" : "??? "}${unmet.length} ${tr("not met yet")}</span><span></span></button>`;
    } else if (unmet.length) html += `<div class="many">${unmet.map(q => row(q)).join("")}</div>`;
    html += "</div>";
  }
  return html || `<div class="hush">${tr("Nothing is recorded for this land.")}</div>`;
}
function matches(q) {
  if (q.state === "unknown") return false;   // the search must not give an unmet quest away
  const hay = [titleOf(q), clean(q.text), S.notes[q.id], q.giver && q.giver.name, q.handIn && q.handIn.name, ...others(null, q.handInOthers), q.region,
    spotName(q.giver && q.giver.place), spotName(q.handIn && q.handIn.place), mapOf(q.handIn && q.handIn.place)].filter(Boolean).join(" ").toLowerCase();
  return S.query.toLowerCase().split(/\s+/).filter(Boolean).every(w => hay.includes(w));
}
function searchPage() {
  const lands = [S.land, ...LANDS.filter(l => l !== S.land)];
  const rank = ["ready", "active", "done", "closed"];
  let html = "";
  for (const land of lands) {
    const hits = inLand(land).filter(matches).sort((a, b) => rank.indexOf(a.state) - rank.indexOf(b.state));
    if (hits.length) html += section(land, String(hits.length)) + hits.map(q => row(q, personLine(q, false))).join("");
  }
  return html || `<div class="hush">${esc(tr("No quest you know names"))} “${esc(S.query)}”.</div>`;
}
function renderLeft() {
  const list = $("#list"), top = list.scrollTop;
  $("#views").innerHTML = [["now", "To do"], ["log", "Quest log"]].map(([v, label]) =>
    `<button class="ob" type="button" role="tab" data-view="${v}" aria-pressed="${!S.query && S.view === v}"><span>${tr(label)}</span></button>`).join("");
  list.innerHTML = S.query ? searchPage() : S.view === "now" ? nowPage() : logPage();
  list.scrollTop = top;
  const all = inLand(S.land), count = s => all.filter(q => q.state === s).length;
  $("#folio").textContent = S.view === "now" && !S.query ? `${count("ready")} ${tr("ready")}, ${count("active")} ${tr("open")}`
    : [`${count("done")} ${tr("done")}`, count("closed") ? `${count("closed")} ${tr("closed")}` : "", `${all.length} ${tr("in all")}`].filter(Boolean).join(", ");
  syncBars();
}

/* ---------- Right page ---------- */
function placeEntry(label, who, more, on, kind) {
  const place = who && who.place;
  const spot = spotName(place), region = mapOf(place);
  const tag = hasPin(place) ? "button" : "div";
  return `<${tag} ${hasPin(place) ? `type="button" data-spot="${kind}"` : ""} class="spot${on ? " on" : ""}"><i>${esc(tr(label))}</i><strong>${esc(who && who.name)}</strong>` +
    `<em>${esc([spot, region !== spot ? region : ""].filter(Boolean).join(", ") || tr("The place was not noted"))}</em>${more.length ? `<em>${tr("or")} ${esc(more.join(` ${tr("or")} `))}</em>` : ""}</${tag}>`;
}
/* The two places of a quest that the page may show. An unmet quest shows its giver's only in the hint mode. */
function spotsOf(q) {
  if (q.state === "unknown") return SPOILERS === "hint" ? {giver: q.giver} : {};
  return {giver: q.giver, handIn: q.state === "closed" ? null : q.handIn};
}
function mapFor(q) {
  const spots = spotsOf(q), kinds = ["handIn", "giver"].filter(k => spots[k] && hasPin(spots[k].place));
  const kind = kinds.includes(S.spot) ? S.spot : kinds[0];
  return kind ? {kind, place: spots[kind].place, spots, kinds} : null;
}
function pins(q, map) {
  const {giver, handIn} = map.spots;
  const same = giver && handIn && hasPin(giver.place) && giver.place.u === (handIn.place || {}).u && giver.place.v === handIn.place.v;
  let html = "";
  for (const [kind, who] of [["giver", giver], ["handIn", handIn]]) {
    if (!who || !hasPin(who.place) || who.place.mapImage !== map.place.mapImage || (kind === "giver" && same)) continue;
    const icon = kind === "giver" ? "place" : q.state;
    html += `<div class="pin ${kind}" style="left:${who.place.u * 100}%;top:${who.place.v * 100}%">` +
      (icon === "place" ? `<span class="gl"><svg><use href="#g-place"/></svg></span>` : glyph(icon)) + "</div>";
  }
  return html;
}
function whereBlock(q) {
  const {giver, handIn} = spotsOf(q), map = mapFor(q), entries = [], unmet = q.state === "unknown";
  const same = giver && handIn && giver.name === handIn.name && !others(handIn, q.handInOthers).length;
  const back = q.state === "done" ? "Handed in to" : "Hand in to";
  if (unmet) {
    // The person stays unnamed: the town and the door are the hint.
    if (giver && giver.place) entries.push(`<div class="spot on"><i>${tr("Ask at")}</i><strong>${esc(spotName(giver.place))}</strong>${mapOf(giver.place) !== spotName(giver.place) ? `<em>${esc(mapOf(giver.place))}</em>` : ""}</div>`);
  } else {
    if (handIn) entries.push(placeEntry(same && q.state !== "done" ? "Return to" : back, handIn, others(handIn, q.handInOthers), map && map.kind === "handIn", "handIn"));
    if (giver && !same) entries.push(placeEntry("Given by", giver, [], map && map.kind === "giver", "giver"));
    if (!giver && entries.length && q.giverMaps && q.giverMaps.length) {
      entries.push(`<div class="spot"><i>${tr("Given in")}</i><strong>${esc(q.giverMaps.slice(0, 2).join(", "))}${q.giverMaps.length > 2 ? "…" : ""}</strong></div>`);
    }
  }
  if (!entries.length) return "";
  if (!map) return `<div class="where bare${entries.length > 1 ? " two" : ""}">${entries.join("")}</div>`;
  return `<div class="where"><button type="button" class="mini" data-map="${map.kind}" title="${tr("Unfold the map")}">` +
    `<img src="${SHARED}maps/${esc(map.place.mapImage)}" alt="${esc(mapOf(map.place))}">${pins(q, map)}<span class="lens"><svg><use href="#g-lens"/></svg></span></button>` +
    `<div class="spots">${entries.join("")}</div></div>`;
}
function facts(q) {
  const h = q.handIn, out = [];
  if (!h || q.state === "closed") return "";
  const items = (h.needsItems || []).filter(Boolean);
  if (items.length && q.state !== "done") out.push(`<div><i>${tr("Bring")}</i>${esc(items.join(", "))}</div>`);
  const pay = [h.gold ? `${number(h.gold)} ${tr("gold")}` : "", h.experience ? `${number(h.experience)} ${tr("experience")}` : ""].filter(Boolean);
  if (pay.length) out.push(`<div><i>${tr(q.state === "done" ? "Received" : "Reward")}</i>${pay.join(", ")}</div>`);
  return out.length ? `<div class="facts">${out.join("")}</div>` : "";
}
function plaque(id, current) {
  const q = byId.get(id);
  if (!q) return "";
  return `<button type="button" class="plaque ${q.state}${id === current ? " sel" : ""}" data-key="q:${id}">${glyph(q.state)}<span>${q.state === "unknown" ? "???" : esc(titleOf(q))}</span></button>`;
}
function pairHtml(pair, current) {
  const shown = pair.filter(id => byId.has(id) && (byId.get(id).state !== "unknown" || SPOILERS !== "count"));
  return shown.length === 2 ? `<div class="pair">${plaque(shown[0], current)}<em>${tr("or")}</em>${plaque(shown[1], current)}</div>` : "";
}
function choiceBlock(q) {
  if (TOGETHER[q.id]) {
    const rest = new Set(TOGETHER[q.id]);
    let html = "";
    for (const pair of EITHER) if (pair.every(id => rest.has(id))) { html += pairHtml(pair); pair.forEach(id => rest.delete(id)); }
    for (const id of rest) html += `<div class="pair">${plaque(id)}</div>`;
    return `<div class="pick"><h3>${tr("Given with it: one of each pair")}</h3>${html}</div>`;
  }
  const pair = EITHER.find(p => p.includes(q.id));
  const html = pair ? pairHtml(pair, q.id) : "";
  if (!html) return "";
  const chosen = pair.map(id => byId.get(id)).some(o => o.state === "done");
  return `<div class="pick"><h3>${tr(!chosen ? "A choice: one closes the other" : q.state === "done" ? "You chose this side" : "You took the other side")}</h3>${html}</div>`;
}
function chainBlock(q, tall) {
  const chain = CHAINS.find(c => c.includes(q.id));
  if (!chain) return "";
  const known = chain.filter(id => byId.has(id) && byId.get(id).state !== "unknown");
  const next = chain.find(id => byId.has(id) && byId.get(id).state === "unknown");
  const shown = next && SPOILERS !== "count" ? [...known, next] : known;   // never how many are still to come
  if (shown.length < 2) return "";
  if (tall) {
    return `<div class="tale"><h3>${tr("The story so far")}</h3><div class="steps">` +
      shown.filter(id => id !== q.id).map(id => row(byId.get(id))).join("") + "</div></div>";
  }
  const at = shown.indexOf(q.id), name = id => byId.get(id).state === "unknown" ? "???" : titleOf(byId.get(id));
  const lines = [at > 0 ? `${tr("After")} ${name(shown[at - 1])}` : "", at < shown.length - 1 ? `${tr("Then")} ${name(shown[at + 1])}` : ""].filter(Boolean);
  return `<div class="tale"><div class="beads">` + shown.map(id =>
    `<button type="button" class="bead${id === q.id ? " sel" : ""}" data-key="q:${id}" title="${esc(name(id))}">${glyph(byId.get(id).state)}</button>`).join("<s></s>") +
    `</div><small>${lines.map(esc).join("<br>")}</small></div>`;
}
function noteBlock(q) {
  const icon = `<svg><use href="#g-quill"/></svg>`;
  if (S.editing) return `<div class="note">${icon}<textarea id="pen" maxlength="110" aria-label="Your note">${esc(S.notes[q.id] || "")}</textarea></div>`;
  const note = S.notes[q.id];
  return `<button type="button" class="note${note ? "" : " none"}" id="write">${icon}<span>${note ? esc(note) : tr("Write a note")}</span></button>`;
}
const sentences = text => clean(text).replace(/([a-z][.!?]["”]?)(?=[A-Z])/g, "$1 ").match(/[^.!?]+[.!?]+["”]?\s*|[^.!?]+$/g) || [];

/* The first words of a speech, back to the end of a sentence when one is near. */
function opening(words, count) {
  if (count >= words.length) return words.join(" ");
  for (let n = count; n > Math.max(5, count - 9); n--) if (/[.!?]["”]?$/.test(words[n - 1])) return words.slice(0, n).join(" ");
  return words.slice(0, count).join(" ").replace(/[,;:—-]+$/, "") + "…";
}
function questPage(q, count) {
  const title = titleOf(q), says = q.giver && q.giver.says ? sentences(q.giver.says).join("").trim().split(/\s+/) : [];
  const portrait = q.giver && q.giver.portrait ? `<img src="${SHARED}portraits/${esc(q.giver.portrait)}" alt="">` : "<i></i>";
  let quote = "";
  if (count > 0 && says.length) {
    const cut = count < says.length;
    quote = `<button type="button" class="says" id="more">${portrait}<span>“${esc(opening(says, count))}${cut ? "" : "”"}${cut ? ` <b>${tr("Read on")}</b>` : ""}</span></button>`;
  }
  const lines = (PROGRESS[q.id] || []).map(id => raw.get(id)).filter(l => l && l.state === "active");
  const tall = !says.length && !mapFor(q);
  const from = !q.giver && q.giverMaps && q.giverMaps.length && (!q.handIn || q.state === "closed") ? `<em>${tr("given in")} ${esc(q.giverMaps[0])}</em>` : "";
  return `<h2 class="${title.length > 34 ? "long" : ""}">${esc(title)}</h2>` +
    `<div class="stat ${q.state}">${glyph(q.state)}<span>${tr(STATUS[q.state])}${from ? "," : ""}</span>${from}</div>` +
    `<p>${esc(clean(q.text))}</p>${lines.map(l => `<p class="quiet">${esc(clean(l.text))}</p>`).join("")}${quote}` +
    `${whereBlock(q)}${facts(q)}${chainBlock(q, tall)}${choiceBlock(q)}${noteBlock(q)}`;
}
function unmetPage(q) {
  const place = q.giver && q.giver.place;
  let text = q.region === ANY_LAND ? "This quest belongs to no one land, and nobody has asked you yet." : q.region ? `Somebody in ${q.region} has not asked you yet.` : "Nobody has asked you yet, and the book does not know where they live.";
  if (SPOILERS === "hint") text = place ? `Somebody in ${mapOf(place)} is waiting to ask you something.` : text;
  return `<h2>???</h2><div class="stat">${glyph("unknown")}<span>${tr(STATUS.unknown)}</span></div><p>${esc(tr(text))}</p>${whereBlock(q)}` +
    (SPOILERS === "hint" && place ? "" : `<p class="quiet">${tr("The entry is written when you take the quest.")}</p>`);
}
function placePage(place) {
  const group = place ? inLog(S.land).filter(q => home(q) === place) : inLand(S.land), count = s => group.filter(q => q.state === s).length;
  const names = {ready: "Ready to hand in", active: "Open", done: "Done", closed: "Can no longer be done", unknown: "Not met yet"};
  const unmet = count("unknown");
  return `<h2>${esc(tr(!place || place === NO_PLACE ? S.land : place))}</h2><div class="stat">${group.length} ${tr(place === NO_PLACE ? "quests without a recorded place" : place === ANY_LAND ? "quests of no one land" : place ? "quests begin here" : "quests in this land")}</div>` +
    `<div class="tally">${Object.keys(names).filter(count).map(s => `${glyph(s)}<span>${tr(names[s])}</span><span>${count(s)}</span>`).join("")}</div>` +
    (unmet ? `<p class="quiet">${tr(!place || place === NO_PLACE || place === ANY_LAND ? "Each gets its own entry when you take it." : "Knock on doors here: each gets its own entry when you take it.")}</p>` : "");
}
function wordsPage(q) {
  const paragraphs = clean(q.giver.says).replace(/([a-z][.!?]["”]?)(?=[A-Z])/g, "$1\n").split("\n");
  return `<h2>${esc(titleOf(q))}</h2><div class="who"><img src="${SHARED}portraits/${esc(q.giver.portrait)}" alt=""><div><p>${esc(q.giver.name)}</p>` +
    `<p class="quiet">${esc(spotName(q.giver.place))}</p></div></div>` +
    paragraphs.map((p, i) => `<p>${i ? "" : "“"}${esc(p)}${i === paragraphs.length - 1 ? "”" : ""}</p>`).join("") +
    `<button type="button" class="ob" id="less"><span>${tr("Back to the entry")}</span></button>`;
}
function renderRight() {
  const box = $("#entry"), q = selected();
  box.className = "scroll entry";
  box.scrollTop = 0;
  const ribbon = $("#ribbon");
  ribbon.hidden = !q || q.state === "unknown";
  if (q) {
    ribbon.setAttribute("aria-pressed", S.pins.has(q.id));
    ribbon.title = S.pins.has(q.id) ? "Take the bookmark out" : "Bookmark this quest";
  }
  if (!S.sel) {
    box.innerHTML = placePage("");
  } else if (!q) box.innerHTML = placePage(S.sel.slice(2));
  else if (q.state === "unknown") { box.classList.add("fit"); box.innerHTML = unmetPage(q); }
  else if (S.words && q.giver && q.giver.says) { box.classList.add("words"); box.innerHTML = wordsPage(q); }
  else {
    // As many of the giver's words as the page has room for.
    box.classList.add("fit");
    let n = q.giver && q.giver.says ? 60 : 0;
    do box.innerHTML = questPage(q, n); while (box.scrollHeight > box.clientHeight + 1 && (n -= 3) >= 0);
  }
  syncBars();
}

/* ---------- The unfolded map ---------- */
function clampMap() {
  const m = S.map, edge = 762 * (1 - m.zoom);
  m.x = Math.min(0, Math.max(edge, m.x)); m.y = Math.min(0, Math.max(edge, m.y));
}
function zoomTo(zoom, cx, cy) {
  const m = S.map, next = Math.min(3, Math.max(1, zoom));
  m.x = cx - (cx - m.x) * next / m.zoom; m.y = cy - (cy - m.y) * next / m.zoom; m.zoom = next;
  clampMap(); placeMap();
}
function placeMap() {
  const sheet = $("#sheetin"), m = S.map;
  if (!sheet) return;
  sheet.style.left = m.x + "px"; sheet.style.top = m.y + "px";
  sheet.style.width = sheet.style.height = 762 * m.zoom + "px";
  $("#zin").disabled = m.zoom >= 3; $("#zout").disabled = m.zoom <= 1;
}
function renderMap() {
  const box = $("#foldout"), q = selected(), map = S.map && q && mapFor(q);
  box.hidden = !map;
  if (!map) { S.map = null; return; }
  const {u, v} = map.place, label = map.place.kind === "entrance" ? `${tr("Entrance:")} ${map.place.mapName}` : spotName(map.place);
  const side = u > .7 ? `right:${(1 - u) * 100}%;margin-right:34px` : `left:${u * 100}%;margin-left:34px`;
  const {giver, handIn} = map.spots;
  const entry = (kind, who, text) => who ? placeEntry(text, q.state === "unknown" ? {place: who.place, name: spotName(who.place)} : who, [], map.kind === kind, kind) : "";
  const same = giver && handIn && giver.name === handIn.name;
  box.innerHTML = `<div class="sheet" id="sheet"><div id="sheetin"><img src="${SHARED}maps/${esc(map.place.mapImage)}" alt="${esc(mapOf(map.place))}" draggable="false">` +
    `${pins(q, map)}<div class="pinlabel" style="${side};top:${v * 100}%;margin-top:-16px">${esc(label)}</div></div></div>` +
    `<div class="side"><h3>${q.state === "unknown" ? "???" : esc(titleOf(q))}</h3>${entry("handIn", handIn, same ? "Return to" : q.state === "done" ? "Handed in to" : "Hand in to")}` +
    `${same ? "" : entry("giver", giver, q.state === "unknown" ? "Ask at" : "Given by")}` +
    `<button class="ob first" type="button" id="zin"><span>${tr("Zoom in")}</span></button><button class="ob" type="button" id="zout"><span>${tr("Zoom out")}</span></button>` +
    `<button class="ob" type="button" id="fold"><span>${tr("Fold up")}</span></button></div>`;
  placeMap();
}
function unfold() { const q = selected(); if (q && mapFor(q)) { S.map = {zoom: 1, x: 0, y: 0}; renderMap(); } }

/* ---------- The whole page ---------- */
function renderHead() {
  const tabs = S.land === "Xeen" ? [...LANDS, "Xeen"] : LANDS;
  $("#lands").innerHTML = tabs.map(l => {
    const n = inLand(l).filter(q => q.state === "ready").length;
    return `<button class="ob" type="button" role="tab" data-land="${l}" aria-pressed="${l === S.land}"><span>${l}</span>${n ? `${glyph("ready")}<b>${n}</b>` : ""}</button>`;
  }).join("");
  $("#clear").hidden = !S.query;
}
function render() { renderHead(); renderLeft(); renderRight(); renderMap(); }
function reveal() {
  const el = $("#list .sel");
  if (!el) return;
  const list = $("#list"), a = el.offsetTop, b = a + el.offsetHeight;
  if (a < list.scrollTop + 40) list.scrollTop = Math.max(0, a - 60);
  if (b > list.scrollTop + list.clientHeight - 20) list.scrollTop = b - list.clientHeight + 120;
}
function select(key, keep) {
  S.sel = key; S.words = false; S.editing = false; S.spot = null; S.map = null;
  const q = selected();
  if (q && !keep) {
    // A quest reached from the right page may be on the other view of the left one.
    if (q.continent !== S.land && q.continent !== "Shared") S.land = q.continent;
    if (!S.query && S.view === "now" && !isOpen(q)) S.view = "log";
    if (S.view === "log") S.open.add(home(q));
  }
  render(); reveal();
}
function firstOf(land) {
  const rows = [...document.querySelectorAll("#list [data-key]")].map(b => b.dataset.key);
  return rows.find(k => k[0] === "q") || (S.view === "log" ? rows[0] : null) || null;
}
function toLand(land) {
  S.land = land; S.sel = null; S.words = false; S.map = null; S.query = ""; $("#q").value = "";
  openLog(); $("#list").scrollTop = 0;
  renderLeft(); S.sel = firstOf(land); render();
}
function openLog() {
  const places = groupBy(inLog(S.land), home).map(g => g[0]);
  S.open = new Set(places.includes(S.partyPlace) && S.land === S.partyLand ? [S.partyPlace] : places.slice(0, 1));
}
function toView(view) {
  S.query = ""; $("#q").value = ""; S.view = view;
  const q = selected();
  if (view === "log" && q) S.open.add(home(q));
  if (view === "now" && (!q || !isOpen(q))) { renderLeft(); S.sel = firstOf(S.land); }
  $("#list").scrollTop = 0; render(); reveal();
}
function togglePin() {
  const q = selected();
  if (!q || q.state === "unknown") return;
  if (!S.pins.delete(q.id)) S.pins.add(q.id);
  render(); reveal();
}
function editNote(open) {
  const q = selected(), pen = $("#pen");
  if (!q || q.state === "unknown") return;
  if (!open && pen) { const text = pen.value.trim(); if (text) S.notes[q.id] = text; else delete S.notes[q.id]; }
  S.editing = open; S.words = false; renderRight();
  if (open) { $("#pen").focus(); $("#pen").setSelectionRange(999, 999); }
}
function step(by) {
  const rows = [...document.querySelectorAll("#list [data-key]")];
  if (!rows.length) return;
  const at = rows.findIndex(b => b.dataset.key === S.sel);
  select(rows[Math.min(rows.length - 1, Math.max(0, at < 0 ? 0 : at + by))].dataset.key, true);
}
/* The "???" stand several on a line: up and down change the line, left and right the quest on it. */
function vertical(by) {
  const cell = $("#list .many .sel");
  if (!cell) return step(by);
  const cells = [...cell.parentElement.children], at = cells.indexOf(cell), to = at + by * LINE;
  if (to >= 0 && to < cells.length) return step(by * LINE);
  if (by > 0 && Math.floor(at / LINE) < Math.floor((cells.length - 1) / LINE)) return step(cells.length - 1 - at);
  step(by > 0 ? cells.length - at : -at - 1);
}
function sideways(by) {
  const cell = $("#list .many .sel");
  if (!cell) return false;
  if (by > 0 ? cell.nextElementSibling : cell.previousElementSibling) step(by);
  return true;
}
function toggleFold(place, open) {
  const want = open ?? !S.open.has(place);
  if (want) S.open.add(place); else S.open.delete(place);
}

/* ---------- Scroll bars, drawn as two quads ---------- */
function syncBar(scroller, bar) {
  const more = scroller.scrollHeight > scroller.clientHeight + 2;
  bar.hidden = !more;
  if (!more) return;
  const h = bar.clientHeight, size = Math.max(44, h * scroller.clientHeight / scroller.scrollHeight);
  bar.firstElementChild.style.height = size + "px";
  bar.firstElementChild.style.top = (h - size) * scroller.scrollTop / (scroller.scrollHeight - scroller.clientHeight) + "px";
}
function syncBars() { syncBar($("#list"), $("#listbar")); syncBar($("#entry"), $("#entrybar")); }
let scale = 1;
for (const [box, bar] of [["#list", "#listbar"], ["#entry", "#entrybar"]]) {
  $(box).addEventListener("scroll", syncBars);
  $(bar).addEventListener("pointerdown", e => {
    const el = $(box), track = $(bar).getBoundingClientRect();
    const move = ev => { el.scrollTop = ((ev.clientY - track.top) / track.height - .5 * el.clientHeight / el.scrollHeight) * el.scrollHeight; };
    $(bar).setPointerCapture(e.pointerId); move(e);
    $(bar).onpointermove = move; $(bar).onpointerup = () => { $(bar).onpointermove = null; };
  });
}

/* ---------- Input ---------- */
document.addEventListener("click", e => {
  const hit = s => e.target.closest(s);
  let b;
  if ((b = hit("[data-land]"))) return toLand(b.dataset.land);
  if ((b = hit("[data-view]"))) return toView(b.dataset.view);
  if ((b = hit("#foldout [data-spot]"))) { S.spot = b.dataset.spot; S.map = {zoom: 1, x: 0, y: 0}; renderRight(); return renderMap(); }
  if ((b = hit("[data-spot]"))) { S.spot = b.dataset.spot; return renderRight(); }
  if (hit("[data-map]")) return unfold();
  if (hit("#zin")) return zoomTo(S.map.zoom + .5, 381, 381);
  if (hit("#zout")) return zoomTo(S.map.zoom - .5, 381, 381);
  if (hit("#fold")) { S.map = null; return renderMap(); }
  if (hit("#more")) { S.words = true; return renderRight(); }
  if (hit("#less")) { S.words = false; return renderRight(); }
  if (hit("#write")) return editNote(true);
  if (hit("#ribbon")) return togglePin();
  if (hit("#clear")) { S.query = ""; $("#q").value = ""; render(); return reveal(); }
  if ((b = hit("[data-key]"))) {
    const key = b.dataset.key;
    if (key[0] === "h") toggleFold(key.slice(2));
    select(key, Boolean(b.closest("#list")));
  }
});
document.addEventListener("focusout", e => { if (e.target.id === "pen" && S.editing) editNote(false); });
$("#q").addEventListener("input", e => {
  S.query = e.target.value.trim(); $("#list").scrollTop = 0; renderHead(); renderLeft();
  const first = S.query && firstOf(S.land);
  if (first) { S.sel = first; S.words = false; renderLeft(); renderRight(); }
});
document.addEventListener("wheel", e => {
  if (!e.target.closest("#sheet")) return;
  const r = $("#sheet").getBoundingClientRect();
  zoomTo(S.map.zoom - Math.sign(e.deltaY) * .25, (e.clientX - r.left) / scale, (e.clientY - r.top) / scale);
});
document.addEventListener("pointerdown", e => {
  const sheet = e.target.closest("#sheet");
  if (!sheet) return;
  let x = e.clientX, y = e.clientY;
  sheet.setPointerCapture(e.pointerId);
  sheet.onpointermove = ev => { S.map.x += (ev.clientX - x) / scale; S.map.y += (ev.clientY - y) / scale; x = ev.clientX; y = ev.clientY; clampMap(); placeMap(); };
  sheet.onpointerup = () => { sheet.onpointermove = null; };
});
document.addEventListener("keydown", e => {
  if (e.target.id === "pen") {
    if (e.key === "Enter" || e.key === "Escape") { e.preventDefault(); if (e.key === "Escape") e.target.value = S.notes[selected().id] || ""; editNote(false); }
    return;
  }
  if (e.target.id === "q") {
    if (e.key === "Escape") { S.query = ""; e.target.value = ""; e.target.blur(); render(); return; }
    if (e.key !== "ArrowDown" && e.key !== "Enter") return;
    e.target.blur();
    if (e.key === "Enter") return;
  }
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const lands = LANDS, at = lands.indexOf(S.land), fold = S.sel && S.sel[0] === "h" ? S.sel.slice(2) : null;
  const keys = {
    ArrowDown: () => S.map ? 0 : vertical(1), ArrowUp: () => S.map ? 0 : vertical(-1), PageDown: () => step(8), PageUp: () => step(-8),
    ArrowRight: () => { if (sideways(1)) return; if (fold) { toggleFold(fold, true); render(); } else if (S.view === "now" && !S.query) toView("log"); },
    ArrowLeft: () => { if (sideways(-1)) return; if (fold) { toggleFold(fold, false); render(); } else if (S.view === "log" && !S.query) toView("now"); },
    Tab: () => toView(S.view === "now" ? "log" : "now"),
    Enter: () => { if (fold) { toggleFold(fold); render(); } else if (S.map) { S.map = null; renderMap(); } else unfold(); },
    m: () => { if (S.map) { S.map = null; renderMap(); } else unfold(); }, b: togglePin, n: () => editNote(true),
    r: () => { S.words = !S.words; renderRight(); }, "/": () => $("#q").focus(),
    "[": () => toLand(lands[(at + lands.length - 1) % lands.length]), "]": () => toLand(lands[(at + 1) % lands.length]),
    "+": () => S.map && zoomTo(S.map.zoom + .5, 381, 381), "-": () => S.map && zoomTo(S.map.zoom - .5, 381, 381),
    Escape: () => { if (S.map) { S.map = null; renderMap(); } else if (S.words) { S.words = false; renderRight(); } else if (S.query) { S.query = ""; $("#q").value = ""; render(); } },
  };
  const act = keys[e.key];
  if (act) { e.preventDefault(); act(); }
});

function fitStage() {
  scale = Math.min(innerWidth / 1600, innerHeight / 900);
  const stage = $("#stage");
  stage.style.transform = scale === 1 ? "" : `scale(${scale})`;
  stage.style.left = (innerWidth - 1600 * scale) / 2 + "px";
  stage.style.top = (innerHeight - 900 * scale) / 2 + "px";
}
addEventListener("resize", fitStage);

/* ---------- Review states ---------- */
function start() {
  if (params.get("capture") === "1") document.body.classList.add("still");
  const land = params.get("land"), wanted = params.get("state") || "overview";
  if (land && [...LANDS, "Xeen"].includes(land)) S.land = land;
  if (wanted === "empty") {
    // A new game: nothing but the first quest, and none of the player's marks.
    for (const q of quests) q.state = q.id === 85 ? "active" : "unknown";
    S.pins.clear(); S.notes = {}; S.partyPlace = "Dagger Wound Island";
  }
  if (params.get("view") === "log") S.view = "log";
  openLog(); renderLeft();
  S.sel = firstOf(S.land);
  const here = inLand(S.land), pick = (state, ...ids) => ids.map(id => byId.get(id)).find(q => q && q.continent === S.land && q.state === state) || here.find(q => q.state === state);
  const target = {ready: () => pick("ready", 129), active: () => pick("active", 68, 39), done: () => pick("done", 3), closed: () => pick("closed", 14),
    unknown: () => pick("unknown", 117), chain: () => pick("active", 13), map: () => pick("ready", 129)}[wanted];
  const q = target && target();
  if (wanted === "unknown" && q && (SPOILERS === "count" || here.filter(o => o.state === "unknown" && home(o) === home(q)).length > MOST)) {
    S.view = "log"; S.open.add(home(q)); select("u:" + home(q), true);
  } else if (q) {
    if (wanted === "done" || wanted === "closed") S.view = "log";
    select("q:" + q.id);
    if (wanted === "map") unfold();
  } else if (wanted === "search") {
    S.query = "dragon"; $("#q").value = "dragon"; renderLeft(); S.sel = firstOf(S.land); render();
  } else render();
  if (params.get("words") === "1") { S.words = true; renderRight(); }
  if (params.get("note") === "1") editNote(true);
}
fitStage();
$("#q").placeholder = tr("Quest or person");
start();
document.fonts.ready.then(() => { if (!S.editing) { render(); reveal(); } });
