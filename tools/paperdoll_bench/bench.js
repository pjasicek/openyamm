(() => {
const S = D.scale, W = D.canvas[0], H = D.canvas[1], LW = W / S, LH = H / S;
const SLOTS = ["Armor", "Helm", "Belt", "Boots", "Cloak"];
const st = { t: 0, pose: "weapon", slot: "Armor", art: {}, off: {}, body: {}, all: false, tainted: false };
// Body and hand layers come from the chosen portrait of the body type; every portrait of a type shares the offsets.
const bodyPrefix = t => { const b = D.dolls[t].bodies; return b ? b[st.body[t] || 0].prefix : D.dolls[t].prefix; };
SLOTS.forEach(s => st.off[s] = {});
const $ = id => document.getElementById(id);
const canvas = $("stage"), ctx = canvas.getContext("2d");
ctx.imageSmoothingEnabled = false;

const suffix = (slot, t, pose) => slot === "Armor" ? `v${t + 1}${pose === "weapon" ? "" : "a"}`
  : slot === "Cloak" ? `v${t === 2 || t === 3 ? 1 : t + 1}a` : `v${t + 1}`;
const canWear = (slot, t) => !!D.dolls[t].can[slot];
const refFor = (slot, t, pose) => { const r = D.refs[slot].dolls[t]; return r ? r[pose] : null; };

const imgCache = {};
function img(src) {
  if (!imgCache[src]) imgCache[src] = new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src; });
  return imgCache[src];
}
const gridCache = {};
function readPixels(source) {
  const c = document.createElement("canvas"); c.width = source.width; c.height = source.height;
  const x = c.getContext("2d"); x.drawImage(source, 0, 0);
  try { return x.getImageData(0, 0, c.width, c.height); }
  catch (e) { st.tainted = true; $("taint").hidden = false; return null; }
}
// Logical (1x) occupancy grid: a game pixel counts when any of its 2x2 physical pixels is opaque (or bright, for masks).
function logicalGrid(data, w, h, useLuma) {
  const gw = Math.ceil(w / S), gh = Math.ceil(h / S), g = new Uint8Array(gw * gh);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4, on = useLuma ? data[i] > 127 : data[i + 3] > 0;
    if (on) g[((y / S) | 0) * gw + ((x / S) | 0)] = 1;
  }
  return { g, w: gw, h: gh };
}
async function gridOf(src, useLuma) {
  if (gridCache[src] !== undefined) return gridCache[src];
  const i = await img(src); const p = i && readPixels(i);
  return (gridCache[src] = p ? logicalGrid(p.data, i.width, i.height, useLuma) : null);
}

function isKey(r, g, b) { return (r > 170 && g < 100 && b > 170) || (r < 80 && g > 170 && b > 170); }
function processArt(entry) {
  const raw = entry.raw, f = +$("artscale").value === 1 ? S : 1;
  const c = document.createElement("canvas"); c.width = raw.width * f; c.height = raw.height * f;
  const x = c.getContext("2d"); x.imageSmoothingEnabled = false; x.drawImage(raw, 0, 0, c.width, c.height);
  const p = x.getImageData(0, 0, c.width, c.height), d = p.data;
  let keyed = 0, transparent = 0;
  for (let i = 0; i < d.length; i += 4) {
    if (d[i + 3] === 0) { transparent++; continue; }
    if (isKey(d[i], d[i + 1], d[i + 2])) { keyed++; if ($("keyout").checked) d[i + 3] = 0; }
  }
  x.putImageData(p, 0, 0);
  entry.canvas = c; entry.keyed = keyed; entry.transparent = transparent;
  entry.grid = logicalGrid(p.data, c.width, c.height, false);
}

function addFiles(files) {
  [...files].forEach(file => {
    const m = file.name.match(/v([1-5])(a?)\.[a-z0-9]+$/i);
    let suf, slot = st.slot;
    if (m) suf = `v${m[1]}${m[2].toLowerCase()}`; else suf = suffix(slot, st.t, st.pose);
    const reader = new FileReader();
    reader.onload = () => { const i = new Image(); i.onload = () => {
      const e = { raw: i, name: file.name, slot, suf }; processArt(e); st.art[`${slot}|${suf}`] = e;
      if (m && files.length === 1 && suffix(slot, st.t, st.pose) !== suf) {
        outer: for (let t = 0; t < 5; t++) for (const pose of ["weapon", "empty"])
          if (suffix(slot, t, pose) === suf && canWear(slot, t)) { st.t = t; st.pose = pose; break outer; }
      }
      ensureOffset(); update(); }; i.src = reader.result; };
    reader.readAsDataURL(file);
  });
}

const curArt = () => st.art[`${st.slot}|${suffix(st.slot, st.t, st.pose)}`];
function ensureOffset() {
  for (let t = 0; t < 5; t++) {
    if (st.off[st.slot][t]) continue;
    const has = ["weapon", "empty"].some(p => st.art[`${st.slot}|${suffix(st.slot, t, p)}`]);
    if (!has) continue;
    const r = refFor(st.slot, t, "weapon");
    st.off[st.slot][t] = r ? { x: r.x, y: r.y } : { x: 0, y: 0 };
  }
}

async function draw() {
  const doll = D.dolls[st.t], pre = doll.prefix, bp = bodyPrefix(st.t), art = curArt(), ref = refFor(st.slot, st.t, st.pose);
  const [bg, body, rh, lh, fing, feet, refImg] = await Promise.all([
    img(pre + "bg.png"), img(bp + "body.png"), img(bp + (st.pose === "weapon" ? "rhand_hold.png" : "rhand_open.png")),
    img(bp + "lhand.png"), img(bp + "fingers.png"), img(pre + "feet.png"), ref ? img(ref.file) : null]);
  ctx.clearRect(0, 0, W, H);
  if ($("ov-bg").checked && bg) ctx.drawImage(bg, 0, 0);
  const o = st.off[st.slot][st.t];
  const item = () => {
    if (art && o) ctx.drawImage(art.canvas, o.x * S, o.y * S);
    else if (!art && refImg) ctx.drawImage(refImg, ref.x * S, ref.y * S);
  };
  const slotArt = slot => {
    if (slot === st.slot) { item(); return; }
    const a = st.art[`${slot}|${suffix(slot, st.t, st.pose)}`], q = st.off[slot][st.t];
    if (a && q && canWear(slot, st.t)) ctx.drawImage(a.canvas, q.x * S, q.y * S);
  };
  const shown = st.all ? SLOTS.filter(s => s === st.slot || (canWear(s, st.t) && st.art[`${s}|${suffix(s, st.t, st.pose)}`])) : [st.slot];
  if (shown.includes("Cloak")) slotArt("Cloak");
  ctx.drawImage(body, 0, 0); ctx.drawImage(rh, 0, 0); ctx.drawImage(lh, 0, 0);
  ["Armor", "Helm", "Boots", "Belt"].filter(s => shown.includes(s)).forEach(slotArt);
  if (st.pose === "weapon") ctx.drawImage(fing, 0, 0);
  if (art && refImg && $("ov-ref").checked) { ctx.globalAlpha = 0.35; ctx.drawImage(refImg, ref.x * S, ref.y * S); ctx.globalAlpha = 1; }
  if ($("ov-feet").checked && feet) { ctx.globalAlpha = 0.55; ctx.drawImage(feet, 0, 0); ctx.globalAlpha = 1; }
  if ($("ov-lines").checked) {
    const cols = { short_torso: "#ffdc00", hip_length: "#00c8ff", thigh_length: "#78ff78" };
    for (const [k, c] of Object.entries(cols)) {
      const y = D.profiles[k][st.t] * S; ctx.fillStyle = c; ctx.fillRect(0, y - 1, W, 2);
      ctx.font = "12px sans-serif"; ctx.fillText(k.replace("_", " "), 4, y - 5);
    }
  }
  if (art && o) { ctx.setLineDash([4, 4]); ctx.strokeStyle = "#ff3b8d"; ctx.lineWidth = 1;
    ctx.strokeRect(o.x * S + 0.5, o.y * S + 0.5, art.canvas.width - 1, art.canvas.height - 1); ctx.setLineDash([]); }
  $("stagecap").textContent = art
    ? `Your art: ${art.name} (${art.canvas.width} × ${art.canvas.height}) at X ${o.x}, Y ${o.y}.` + (refImg && $("ov-ref").checked ? ` Ghost: reference ${D.refs[st.slot].name}.` : "")
    : refImg ? `Showing the reference item ${D.refs[st.slot].name} (${ref.suffix}) at X ${ref.x}, Y ${ref.y}. Drop your art to replace it.`
    : "This body cannot wear this slot.";
  if (st.all) { const others = SLOTS.filter(s => s !== st.slot && canWear(s, st.t) && st.art[`${s}|${suffix(s, st.t, st.pose)}`]);
    $("stagecap").textContent += others.length ? ` Also showing: ${others.join(", ")}.` : " No other slot has art for this body yet."; }
}

function placedCount(grid, ox, oy, test) {
  let n = 0;
  for (let y = 0; y < grid.h; y++) for (let x = 0; x < grid.w; x++) {
    if (!grid.g[y * grid.w + x]) continue;
    if (test(ox + x, oy + y)) n++;
  }
  return n;
}
function iou(a, ax, ay, b, bx, by) {
  let inter = 0, na = 0, nb = 0;
  for (let i = 0; i < b.g.length; i++) nb += b.g[i];
  for (let y = 0; y < a.h; y++) for (let x = 0; x < a.w; x++) {
    if (!a.g[y * a.w + x]) continue; na++;
    const u = ax + x - bx, v = ay + y - by;
    if (u >= 0 && v >= 0 && u < b.w && v < b.h && b.g[v * b.w + u]) inter++;
  }
  return { iou: inter / Math.max(1, na + nb - inter), inter, na, nb };
}
function bbox(g) {
  let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
  for (let y = 0; y < g.h; y++) for (let x = 0; x < g.w; x++) if (g.g[y * g.w + x]) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  return x1 < 0 ? null : { w: x1 - x0 + 1, h: y1 - y0 + 1 };
}

async function checks() {
  const ul = $("checks"), art = curArt(), ref = refFor(st.slot, st.t, st.pose), out = [];
  const add = (k, t) => out.push(`<li><span class="pill ${k}">${{ ok: "ok", warn: "check", bad: "fix", info: "info" }[k]}</span><span>${t}</span></li>`);
  if (!canWear(st.slot, st.t)) { add("info", `${D.dolls[st.t].name} cannot wear this slot. No file needed.`); ul.innerHTML = out.join(""); return; }
  if (!art) { add("info", "No art loaded for this body and pose yet. Drop a file to run the checks."); ul.innerHTML = out.join(""); return; }
  const o = st.off[st.slot][st.t], g = art.grid;
  if (art.canvas.width % 2 || art.canvas.height % 2) add("warn", `Size ${art.canvas.width} × ${art.canvas.height} is odd. 2× art should have even width and height.`);
  if (art.transparent === 0 && art.keyed === 0) add("bad", "The image has no transparent pixels. Save it with a transparent background.");
  if (art.keyed > 0) add($("keyout").checked ? "warn" : "bad", `${art.keyed} magenta or cyan pixels. The game does not remove a coloured background from PNG files: save with real transparency.`);
  const outside = placedCount(g, o.x, o.y, (x, y) => x < 0 || y < 0 || x >= LW || y >= LH);
  add(outside ? "bad" : "ok", outside ? `${outside} game pixels fall outside the doll area and will be cut off.` : "Inside the doll area.");
  const feet = await gridOf(D.dolls[st.t].foot, true);
  if (feet) {
    const onFeet = placedCount(g, o.x, o.y, (x, y) => x >= 0 && y >= 0 && x < feet.w && y < feet.h && feet.g[y * feet.w + x]);
    if (st.slot === "Boots") {
      let total = 0; feet.g.forEach(v => total += v);
      add("info", `Covers ${Math.round(100 * onFeet / Math.max(1, total))}% of the feet zone.`);
    } else if (st.slot === "Armor") {
      add(onFeet ? "bad" : "ok", onFeet ? `${onFeet} game pixels paint over the feet. Armor must leave boots, feet and hooves visible.` : "Leaves the feet visible.");
    }
  }
  if (st.slot === "Armor") {
    const p = $("profile").value, lim = D.profiles[p] ? D.profiles[p][st.t] : null;
    if (lim != null) {
      const below = placedCount(g, o.x, o.y, (x, y) => y >= lim);
      add(below ? "bad" : "ok", below ? `${below} game pixels hang below the ${p.replace("_", " ")} line (y ${lim}).` : `Ends above the ${p.replace("_", " ")} line.`);
    }
  }
  if (ref) {
    const rg = await gridOf(ref.file, false);
    if (rg) {
      const r = iou(g, o.x, o.y, rg, ref.x, ref.y), pct = Math.round(r.iou * 100);
      add(pct >= 70 ? "ok" : pct >= 45 ? "warn" : "info", `Shape overlaps the reference ${D.refs[st.slot].name} by ${pct}%. Different designs can legitimately differ; a low value after snapping usually means wrong scale or pose.`);
      const a = bbox(g), b = bbox(rg);
      if (a && b) { const sh = a.h / b.h; if (sh < 0.8 || sh > 1.25) add("warn", `Height is ${Math.round(sh * 100)}% of the reference. Check the art scale setting.`); }
    }
  }
  const other = st.pose === "weapon" ? "empty" : "weapon";
  if (st.slot === "Armor" && !st.art[`Armor|${suffix("Armor", st.t, other)}`]) add("info", `Armor needs a ${other === "empty" ? "empty-hand" : "weapon"} image too (${suffix("Armor", st.t, other)}).`);
  ul.innerHTML = out.join("");
}

async function autofit() {
  const art = curArt(), ref = refFor(st.slot, st.t, st.pose);
  if (!art || !ref) return;
  const rg = await gridOf(ref.file, false); if (!rg) return;
  const o = st.off[st.slot][st.t]; let best = { s: -1, x: o.x, y: o.y };
  const tryAt = (x, y) => { const s = iou(art.grid, x, y, rg, ref.x, ref.y).iou; if (s > best.s) best = { s, x, y }; };
  for (let dy = -60; dy <= 60; dy += 3) for (let dx = -60; dx <= 60; dx += 3) tryAt(o.x + dx, o.y + dy);
  const c = { ...best };
  for (let dy = -3; dy <= 3; dy++) for (let dx = -3; dx <= 3; dx++) tryAt(c.x + dx, c.y + dy);
  st.off[st.slot][st.t] = { x: best.x, y: best.y }; update();
}

function tableRow() {
  const pairs = [];
  for (let t = 0; t < 5; t++) { const o = st.off[st.slot][t]; pairs.push(o && canWear(st.slot, t) ? `${o.x}\t${o.y}` : "0\t0"); }
  return [$("rowid").value, $("itemid").value, $("itemname").value, st.slot, ...pairs, "0\t0"].join("\t");
}

function renderControls() {
  $("seg-doll").innerHTML = D.dolls.map(d => `<button type="button" data-v="${d.t}" aria-pressed="${d.t === st.t}">${d.v} ${d.name}</button>`).join("");
  const vb = D.dolls[st.t].bodies;
  $("bodypick").hidden = !vb;
  if (vb) $("bodyvar").innerHTML = vb.map((b, i) => `<option value="${i}"${i === (st.body[st.t] || 0) ? " selected" : ""}>${b.name}</option>`).join("");
  $("seg-slot").innerHTML = SLOTS.map(s => `<button type="button" data-v="${s}" aria-pressed="${s === st.slot}" ${canWear(s, st.t) ? "" : "disabled"}>${s}</button>`).join("");
  document.querySelectorAll("#seg-pose button").forEach(b => b.setAttribute("aria-pressed", b.dataset.v === st.pose));
  const suf = suffix(st.slot, st.t, st.pose);
  $("expect").textContent = canWear(st.slot, st.t) ? `<item>${suf}.png` + (st.slot === "Armor" ? "" : "  (same file for both hand poses)") : "none: this body cannot wear it";
  const o = st.off[st.slot][st.t];
  $("ox").value = o ? o.x : ""; $("oy").value = o ? o.y : "";
  $("ox").disabled = $("oy").disabled = !o;
  $("fittable").querySelector("tbody").innerHTML = D.dolls.map(d => {
    if (!canWear(st.slot, d.t)) return `<tr><td>${d.v} ${d.name}</td><td colspan="3" class="no">cannot wear</td></tr>`;
    const files = [...new Set(["weapon", "empty"].map(p => suffix(st.slot, d.t, p)))]
      .map(s => st.art[`${st.slot}|${s}`] ? `<b>${s}</b>` : `<span class="no">${s} missing</span>`).join(" · ");
    const q = st.off[st.slot][d.t];
    return `<tr><td>${d.v} ${d.name}</td><td>${files}</td><td>${q ? q.x : "–"}</td><td>${q ? q.y : "–"}</td></tr>`;
  }).join("");
  $("rowout").value = tableRow();
}

function update() { if (!canWear(st.slot, st.t)) st.slot = SLOTS.find(s => canWear(s, st.t)); renderControls(); draw(); checks(); }

$("seg-doll").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { st.t = +b.dataset.v; update(); } });
$("bodyvar").addEventListener("change", () => { st.body[st.t] = +$("bodyvar").value; draw(); });
$("showall").addEventListener("change", () => { st.all = $("showall").checked; draw(); });
$("seg-pose").addEventListener("click", e => { const b = e.target.closest("button"); if (b) { st.pose = b.dataset.v; update(); } });
$("seg-slot").addEventListener("click", e => { const b = e.target.closest("button"); if (b && !b.disabled) { st.slot = b.dataset.v; update(); } });
["ov-bg", "ov-ref", "ov-feet", "ov-lines"].forEach(id => $(id).addEventListener("change", draw));
$("profile").addEventListener("change", () => { if ($("profile").value !== "full_harness") $("ov-lines").checked = true; update(); });
["keyout", "artscale"].forEach(id => $(id).addEventListener("change", () => { Object.values(st.art).forEach(processArt); update(); }));
["ox", "oy"].forEach(id => $(id).addEventListener("input", () => {
  const o = st.off[st.slot][st.t]; if (!o) return; o.x = parseInt($("ox").value) || 0; o.y = parseInt($("oy").value) || 0; draw(); checks(); $("rowout").value = tableRow(); }));
["rowid", "itemid", "itemname"].forEach(id => $(id).addEventListener("input", () => $("rowout").value = tableRow()));
$("autofit").addEventListener("click", autofit);
$("resetpos").addEventListener("click", () => { const r = refFor(st.slot, st.t, "weapon"); if (r && st.off[st.slot][st.t]) { st.off[st.slot][st.t] = { x: r.x, y: r.y }; update(); } });
$("clearart").addEventListener("click", () => { delete st.art[`${st.slot}|${suffix(st.slot, st.t, st.pose)}`];
  if (!["weapon", "empty"].some(p => st.art[`${st.slot}|${suffix(st.slot, st.t, p)}`])) delete st.off[st.slot][st.t]; update(); });
$("zoom").addEventListener("change", () => canvas.style.width = (W * +$("zoom").value) + "px");
canvas.style.width = (W * 1.5) + "px";
$("file").addEventListener("change", e => { addFiles(e.target.files); e.target.value = ""; });
const drop = $("drop");
["dragenter", "dragover"].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.add("over"); }));
["dragleave", "drop"].forEach(ev => drop.addEventListener(ev, e => { e.preventDefault(); drop.classList.remove("over"); }));
drop.addEventListener("drop", e => addFiles(e.dataTransfer.files));
canvas.addEventListener("dragover", e => e.preventDefault());
canvas.addEventListener("drop", e => { e.preventDefault(); addFiles(e.dataTransfer.files); });

let drag = null;
canvas.addEventListener("pointerdown", e => {
  const o = st.off[st.slot][st.t]; if (!o || !curArt()) return;
  canvas.setPointerCapture(e.pointerId); canvas.classList.add("dragging");
  drag = { sx: e.clientX, sy: e.clientY, ox: o.x, oy: o.y };
});
canvas.addEventListener("pointermove", e => {
  if (!drag) return;
  const r = canvas.getBoundingClientRect(), k = W / r.width / S, o = st.off[st.slot][st.t];
  o.x = drag.ox + Math.round((e.clientX - drag.sx) * k); o.y = drag.oy + Math.round((e.clientY - drag.sy) * k);
  $("ox").value = o.x; $("oy").value = o.y; draw();
});
const endDrag = () => { if (drag) { drag = null; canvas.classList.remove("dragging"); update(); } };
canvas.addEventListener("pointerup", endDrag); canvas.addEventListener("pointercancel", endDrag);
canvas.addEventListener("keydown", e => {
  const o = st.off[st.slot][st.t]; if (!o) return;
  const step = e.shiftKey ? 10 : 1, k = { ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step] }[e.key];
  if (!k) return; e.preventDefault(); o.x += k[0]; o.y += k[1]; update();
});

$("copyrow").addEventListener("click", () => {
  const ta = $("rowout"), done = m => $("copymsg").textContent = m;
  navigator.clipboard.writeText(ta.value).then(() => done("Copied.")).catch(() => { ta.select(); done("Selected. Press Ctrl+C to copy."); });
});
if (window.top === window) {
  $("savepng").hidden = false;
  $("savepng").addEventListener("click", () => { const a = curArt(); if (!a) return;
    a.canvas.toBlob(b => { const l = document.createElement("a"); l.href = URL.createObjectURL(b); l.download = a.name.replace(/\.[^.]+$/, "") + "_clean.png"; l.click(); }); });
}
update();
})();
