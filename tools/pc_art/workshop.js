(() => {
"use strict";
const $ = id => document.getElementById(id);
const {frames, clips, bodies, hud, gear: catalog} = pcData;
const equipment = document.querySelector(".wrap");
const roles = {body:"Body", open:"R · Open", hold:"R · Holding", fingers:"R · Fingers",
  left:"L · Open", shield:"L · Shield", grip:"L · Grip"};
const digits = n => String(n).padStart(2, "0");
const faces = frames.map((_, i) => digits(i + 1));
const drafts = bodies.map(() => new Map()), portraits = new Map(), images = new Map();
let face = true, current = "01", part = "body", type = 0, ready = false, timer;
const body = () => bodies[type];
const draft = () => face ? portraits : drafts[type];
const suffix = key => body().parts[key].file.slice(body().prefix.length - 1, -4);
const keys = () => face ? faces : [...new Set(Object.keys(roles).map(suffix))];
const selected = () => face ? current : suffix(part);
const prefix = () => $("prefix").value.toLowerCase();
const filename = key => prefix() + (face ? "-" : "") + key + ".png";
const reference = key => images.get("pc/" + (face ? body().prefix + key : body().prefix.slice(0,-1) + key) + ".png");
const art = key => draft().get(key)?.canvas || (($("examples").checked && face || $("substitute").checked && !face)
  ? reference(key) : null);
const ctx = canvas => canvas.getContext("2d", {willReadFrequently:true});
function canvas(w, h) {
  const c = document.createElement("canvas");
  c.width = w; c.height = h;
  return c;
}
function paint(c, img) {
  const x = ctx(c);
  x.clearRect(0, 0, c.width, c.height);
  if (img) x.drawImage(img, 0, 0, c.width, c.height);
}
function pixels(c) { return ctx(c).getImageData(0, 0, c.width, c.height); }
function download(name, blob) {
  const link = document.createElement("a");
  link.download = name;
  link.href = URL.createObjectURL(blob);
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 30000);
}
const png = c => new Promise((resolve, reject) => c.toBlob(b => b ? resolve(b) : reject(Error("PNG export failed"))));
function report(message) { $("notice").textContent = message; }
function stop() { clearTimeout(timer); timer = null; $("play").textContent = "Play"; }

const groups = [[1,12,"Neutral & conditions"], [13,20,"Idle"], [21,24,"Speech & idle"],
  [25,29,"Shake head"], [30,33,"Nod"], [34,39,"Dodge & injury"], [40,56,"Reactions"]];
function tile(parent, id, label, action) {
  const button = document.createElement("button");
  button.id = "tile-" + id;
  button.append(canvas(156,176), document.createElement("span"));
  button.lastChild.textContent = label;
  button.onclick = action;
  parent.append(button);
}
for (const [first, last, name] of groups) {
  const title = document.createElement("h2"), grid = document.createElement("div");
  title.textContent = name;
  $("groups").append(title, grid);
  for (let n = first; n <= last; n++) {
    const id = digits(n);
    const label = frames[n-1].label;
    tile(grid, id, id + " · " + label, () => {
      stop(); current = id; draw();
      if (matchMedia("(max-width:900px)").matches) $("portraitPanel").scrollIntoView();
    });
  }
}
for (const [key,label] of Object.entries(roles)) {
  tile($("parts"), key, label, () => {
    part = key;
    if (["open","hold","fingers"].includes(key)) $("right").value = key === "open" ? "empty_hand" : "weapon";
    if (["left","shield","grip"].includes(key)) $("left").value = key;
    draw();
  });
}
for (const [i,b] of bodies.entries()) {
  $("example").add(new Option(b.name + " · " + b.prefix.slice(0,-1), i));
  $("backdrop").add(new Option(b.name, b.bg));
}
const slots = ["Armor","Helm","Belt","Boots","Cloak"];
const worn = {};
for (const slot of slots) {
  const label = document.createElement("label"), pick = document.createElement("select");
  pick.dataset.slot = slot;
  label.append(slot, pick);
  $("outfit").append(label);
  $("compareSlot").add(new Option(slot, slot));
}
const picker = slot => $("outfit").querySelector(`select[data-slot=${slot}]`);
const fitted = slot => catalog[slot].filter(item => item.dolls[type]);
// Placement of one game item on the current body type, in canvas pixels, for one right-hand pose.
function placement(slot, id, holding) {
  const item = catalog[slot].find(i => i.id === id), d = item?.dolls[type];
  return d && {file:"pc/gear/" + d[holding ? 2 : 3] + ".png", x:d[0]*2, y:d[1]*2};
}
const holdingNow = () => $("right").value === "weapon";
const wornFiles = holding => slots.filter(s => worn[s]).map(s => placement(s, worn[s], holding)?.file).filter(Boolean);
async function fetchImages(paths) {
  await Promise.all([...new Set(paths)].map(async path => {
    if (images.has(path)) return;
    const image = new Image();
    image.src = path;
    await image.decode();
    images.set(path, image);
  }));
}
function fillPickers() {
  for (const slot of slots) {
    const pick = picker(slot), items = fitted(slot);
    pick.replaceChildren(new Option(items.length ? "None" : "Cannot wear", ""));
    for (const world of ["", "MM9"]) {
      const group = document.createElement("optgroup");
      group.label = world || "MM6–MM8";
      for (const item of items.filter(i => i.world === world)) group.append(new Option(item.name + " · " + item.id, item.id));
      if (group.children.length) pick.append(group);
    }
    pick.disabled = !items.length;
    if (!items.some(i => i.id === worn[slot])) delete worn[slot];
    pick.value = worn[slot] || "";
  }
}
const maskName = pose => "pc/v" + (type+1) + "_" + pose + ".png";
let generation = 0;
async function load() {
  const token = ++generation;
  stop(); ready = false;
  $("workshop").inert = true;
  report("Loading references…");
  const files = face ? ["pc/diamond.png", ...faces.map(id => "pc/" + body().prefix + id + ".png")]
    : [...bodies.map(b => "pc/" + b.bg), ...Object.values(body().parts).map(p => "pc/" + p.file),
       maskName("weapon"), maskName("empty_hand")];
  if (!face) {
    fillPickers();
    files.push(...wornFiles(true), ...wornFiles(false));
  }
  try {
    await fetchImages(files);
    if (token !== generation) return;
    if (!face) $("backdrop").value = body().bg;
    ready = true;
    report(""); draw();
  } catch (e) { report("Could not load the examples. Reload the page. " + e.message); }
  finally { if (token === generation) $("workshop").inert = false; }
}
function route() {
  const tab = ["#portraits","#paperdolls"].includes(location.hash) ? location.hash : "#equipment";
  for (const link of document.querySelectorAll(".toolnav a")) {
    if (link.hash === tab) link.setAttribute("aria-current","page");
    else link.removeAttribute("aria-current");
  }
  stop();
  equipment.hidden = tab !== "#equipment";
  $("workshop").hidden = !equipment.hidden;
  face = tab === "#portraits";
  $("portraitPanel").hidden = !face;
  $("dollPanel").hidden = face;
  $("gallery").hidden = true;
  $("heading").textContent = face ? "PC portrait maker" : "Paperdoll maker";
  document.title = "OpenYAMM · " + ($("workshop").hidden ? "Equipment fitting" : $("heading").textContent);
  $("intro").textContent = face
    ? "Choose an example, then paint 56 expressions. Select a frame to check its crop and see when it appears."
    : "Build a character in layers. Check the silhouette, inspect each wrist and try on equipment.";
  if (!$("workshop").hidden) load();
  else { ++generation; ready = false; }
  window.scrollTo(0,0);
}
$("example").onchange = () => { type = +$("example").value; load(); };
window.addEventListener("hashchange", route);

function ring(c, image, highlight) {
  const x = ctx(c);
  x.save();
  x.clearRect(0,0,c.width,c.height);
  x.scale(c.width/78, c.height/88);
  const ellipse = (r, a = 0, b = 360) => {
    const rad = Math.PI / 180;
    x.beginPath();
    x.ellipse(r.offset_x + r.width/2, r.offset_y + r.height/2, r.width/2, r.height/2, 0, a*rad, (a+b)*rad, b<0);
  };
  x.save(); ellipse(hud.Face); x.clip();
  if (image) {
    const f = hud.Face;
    x.drawImage(image, f.offset_x, f.offset_y, f.width, f.height);
    if ($("dim").checked) { x.fillStyle = "#0007"; x.fillRect(0,0,78,88); }
  }
  x.restore();
  for (const [r,color] of [[hud.Rim,highlight ? "#ffd789" : "#bba778"], [hud.Health,"#61bb84"], [hud.Mana,"#589ddf"]]) {
    const a = r.meter_arc;
    ellipse(r,a.start_degrees,a.sweep_degrees);
    x.lineWidth = a.stroke_width + 1.8; x.strokeStyle = "#0e1618"; x.stroke();
    x.lineWidth = r === hud.Rim && highlight ? 1.5 : a.stroke_width;
    const gradient = x.createLinearGradient(0,0,0,86);
    gradient.addColorStop(0,"#fff4c8"); gradient.addColorStop(.28,color); gradient.addColorStop(1,color);
    x.strokeStyle = gradient; x.stroke();
  }
  const s = hud.Selection;
  if (highlight) x.drawImage(images.get("pc/diamond.png"),s.offset_x,s.offset_y,s.width,s.height);
  x.restore();
}
function mark(id, active, mine) {
  const tile = $("tile-" + id);
  tile.setAttribute("aria-pressed", active);
  tile.classList.toggle("done",mine);
  tile.lastChild.textContent = (mine ? "✓ " : "") + tile.lastChild.textContent.replace(/^✓ /,"");
  return tile;
}
function showFrame(key) {
  const frame = frames[+key-1];
  paint($("portrait"), art(key));
  if ($("ghost").checked) {
    const x = ctx($("portrait"));
    x.globalAlpha = .4; x.drawImage(reference(key),0,0); x.globalAlpha = 1;
  }
  ring($("hud"),art(key),true);
  $("number").textContent = "Frame " + key + " / 56";
  $("expression").textContent = frame.label;
  $("tip").textContent = frame.tip;
  $("source").textContent = (draft().has(key) ? "Yours" : art(key) ? "Example" : "Missing") + " · 118 × 158";
  $("usage").textContent = frame.events.length ? "Used for " +
    frame.events.map(e => e.replace(/([a-z])([A-Z])/g,"$1 $2").toLowerCase()).join(", ") + "." : "";
}
function drawFaces() {
  for (const key of faces) {
    const mine = portraits.has(key), tile = mark(key,key === current,mine);
    tile.hidden = $("filter").selectedIndex === (mine ? 1 : 2);
    ring(tile.firstChild,art(key),key === current);
  }
  for (const group of $("groups").querySelectorAll("div")) {
    group.previousElementSibling.hidden = !group.querySelector("button:not([hidden])");
  }
  showFrame(current);
}
const loops = {Idle:[[1,16],[13,2],[1,14],[18,8],[1,14],[19,8]], Speech:[[21,3],[22,3],[23,3],[24,3],[22,3]], ...clips};
for (const name of Object.keys(loops)) $("clips").add(new Option(name,name));
$("play").onclick = () => {
  if (timer) { stop(); draw(); return; }
  $("play").textContent = "Stop";
  let i = 0;
  const tick = () => {
    const seq = loops[$("clips").value], [n,t] = seq[i++ % seq.length];
    showFrame(digits(n)); timer = setTimeout(tick, t*62.5);
  };
  $("editFace").hidden = true; tick();
};
for (const [id,delta] of [["prev",-1],["next",1]]) $(id).onclick = () => {
  current = digits((+current-1 + delta + 56)%56 + 1); draw();
};
for (const id of ["filter","examples","ghost","dim"]) $(id).onchange = () => draw();
function sheet() {
  const c = canvas(826,1264);
  faces.forEach((key,i) => ctx(c).drawImage(reference(key),i%7*118,Math.floor(i/7)*158));
  return c;
}
$("sheet").onclick = async () => download("example-sheet.png",await png(sheet()));

function hands() {
  const left = $("left").value, holding = holdingNow();
  const active = ["body",holding ? "hold":"open"];
  if (left !== "grip") active.push(left);
  const front = [];
  if (holding) front.push("fingers");
  if (left === "grip") front.push("grip");
  return {left, holding, active, front};
}
// The game's order: cloak, body and hands, then armor, helm, boots and belt, then the fingers and grip in front.
function assemble(x, wear, pose) {
  const parts = body().parts;
  const equip = slot => {
    const r = wear(slot), image = r && images.get(r.file);
    if (image) x.drawImage(image,r.x,r.y);
  };
  const layer = key => {
    const p = parts[key], image = art(suffix(key));
    if (image) x.drawImage(image,p.x,p.y);
  };
  equip("Cloak");
  pose.active.forEach(layer);
  ["Armor","Helm","Boots","Belt"].forEach(equip);
  pose.front.forEach(layer);
}
function drawDoll() {
  const pose = hands(), {left, active, front} = pose, right = $("right").value;
  const parts = body().parts, mode = $("inspect").value;
  const base = canvas(350,756), actual = canvas(350,756), target = canvas(350,756);
  const x = ctx($("doll"));
  paint($("doll"),images.get("pc/" + $("backdrop").value));
  if (mode === "Assembly") assemble(x, slot => worn[slot] && placement(slot, worn[slot], pose.holding), pose);
  for (const key of [...active,...front]) {
    const p = parts[key], image = art(suffix(key));
    ctx(target).drawImage(reference(suffix(key)),p.x,p.y);
    if (image) {
      ctx(actual).drawImage(image,p.x,p.y);
      if (key === "body") ctx(base).drawImage(image,p.x,p.y);
    }
  }
  const joins = canvas(350,756);
  for (const key of [...active,...front].slice(1)) {
    const p = parts[key], image = art(suffix(key));
    if (image) ctx(joins).drawImage(image,p.x,p.y);
  }
  if (left === "left") paint(target, images.get(maskName(right)));
  const mask = pixels(target).data, result = pixels(actual), a = result.data;
  const torso = pixels(base).data, limbs = pixels(joins).data;
  let missing = 0, extra = 0, overlap = 0, expected = 0;
  for (let i=0; i<a.length; i+=4) {
    const want = left === "left" ? mask[i] > 127 : !!mask[i+3], have = !!a[i+3];
    const join = !!(torso[i+3] && limbs[i+3]);
    if (want) expected++;
    if (want && !have) missing++;
    if (!want && have) extra++;
    if (join) overlap++;
    if (mode === "Mask") {
      a[i] = a[i+1] = a[i+2] = want ? 255 : 0; a[i+3] = 255;
    } else if (mode === "Differences" && have !== want) {
      a[i] = have ? 255 : 0; a[i+1] = have ? 64 : 220; a[i+2] = have ? 105 : 255; a[i+3] = 255;
    } else if (mode === "Joins" && join) {
      a[i] = 255; a[i+1] = 210; a[i+2] = 0; a[i+3] = 255;
    }
  }
  if (mode !== "Assembly") { ctx(actual).putImageData(result,0,0); x.drawImage(actual,0,0); }
  $("metrics").textContent = ((expected-missing)*100/(expected+extra)).toFixed(2) + "% silhouette match · " +
    missing + " missing pixels · " + extra + " outside";
  const filled = [...active,...front].filter(k => !draft().has(suffix(k)) && art(suffix(k)));
  $("legend").textContent = (filled.length ? filled.length + " example layers. " : "") + ({
    Assembly:"Checks use the bare silhouette. Try Differences to locate gaps.",
    Mask:"White shows the target without gear. Hair and horns may vary.",
    Differences:"Cyan marks gaps. Pink marks spills. Check the wrists and ankles first.",
    Joins:"Gold shows " + overlap + " pixels where limbs overlap the body. Inspect the edges for seams."
  })[mode];
  for (const key of Object.keys(roles)) {
    const tile = mark(key,key === part,draft().has(suffix(key)));
    const pic = tile.firstChild, img = reference(suffix(key));
    pic.width = img.width; pic.height = img.height;
    paint(pic,art(suffix(key)));
  }
  const ref = reference(selected()), p = parts[part];
  $("piece").width = ref.width; $("piece").height = ref.height;
  paint($("piece"),art(selected()));
  if ($("trace").checked) {
    const x = ctx($("piece"));
    x.globalAlpha = .45; x.drawImage(ref,0,0); x.globalAlpha = 1;
  }
  const shared = Object.keys(roles).filter(k => k !== part && suffix(k) === selected());
  $("size").textContent = ref.width + " × " + ref.height + " at " + p.x + ", " + p.y +
    (shared.length ? " · Also " + roles[shared[0]] : "");
  const j = ctx($("joint"));
  j.clearRect(0,0,170,154);
  const arm = part === "body" ? parts[active[1]] : p;
  const cx = arm.x + (arm.x < 175 ? reference(suffix(part === "body" ? active[1] : part)).width : 0);
  j.drawImage($("doll"),cx-85,arm.y-46,170,154,0,0,170,154);
  if (!$("gallery").hidden) requestGallery();
}
let galleryFrame = 0, galleryToken = 0;
function requestGallery() {
  if (!galleryFrame) galleryFrame = requestAnimationFrame(() => { galleryFrame = 0; drawGallery(); });
}
// Every item of one slot on the doll in the current poses; the other worn items stay on.
async function drawGallery() {
  const slot = $("compareSlot").value, items = fitted(slot), pose = hands(), token = ++galleryToken;
  $("galleryTitle").textContent = "Every " + slot.toLowerCase() + " on " + body().name + " · " + items.length;
  try {
    await fetchImages([...items.map(i => placement(slot, i.id, pose.holding).file), ...wornFiles(pose.holding)]);
  } catch (e) { report("Could not load the items. Reload the page. " + e.message); return; }
  if (token !== galleryToken || $("gallery").hidden) return;
  const grid = $("galleryGrid");
  while (grid.children.length > items.length) grid.lastChild.remove();
  while (grid.children.length < items.length) {
    const tile = document.createElement("button");
    tile.append(canvas(175,378), document.createElement("span"));
    grid.append(tile);
  }
  const backdrop = images.get("pc/" + $("backdrop").value);
  items.forEach((item, i) => {
    const tile = grid.children[i], c = tile.firstChild, x = ctx(c);
    tile.lastChild.textContent = item.name + " · " + item.id;
    tile.setAttribute("aria-pressed", worn[slot] === item.id);
    tile.onclick = () => {
      picker(slot).value = item.id; picker(slot).dispatchEvent(new Event("change", {bubbles:true}));
      $("dollPanel").scrollIntoView();
    };
    x.save(); x.clearRect(0,0,175,378); x.scale(.5,.5); x.imageSmoothingEnabled = true;
    if (backdrop) x.drawImage(backdrop,0,0);
    assemble(x, s => s === slot ? placement(slot, item.id, pose.holding)
      : worn[s] && placement(s, worn[s], pose.holding), pose);
    x.restore();
  });
}
$("compare").onclick = () => { $("gallery").hidden = false; requestGallery(); $("gallery").scrollIntoView(); };
$("closeGallery").onclick = () => { $("gallery").hidden = true; ++galleryToken; };
$("compareSlot").onchange = () => { if (!$("gallery").hidden) requestGallery(); };
$("dollPanel").addEventListener("change", async e => {
  if (e.target.closest("#editPart") || e.target.id === "compareSlot") return;
  if (e.target.dataset.slot) {
    const slot = e.target.dataset.slot;
    if (e.target.value) worn[slot] = +e.target.value; else delete worn[slot];
  }
  if (e.target.dataset.slot || e.target.id === "right") {
    const token = generation;
    try { await fetchImages(wornFiles(holdingNow())); }
    catch (err) { report("Could not load the item. Reload the page. " + err.message); return; }
    if (token !== generation) return;
    draw();
  } else if (e.target.id === "magnify") {
    $("doll").classList.toggle("fit", !$("magnify").selectedIndex);
    $("doll").style.width = $("magnify").selectedIndex ? 350 * +$("magnify").value + "px" : "";
  } else draw();
});
$("doll").classList.add("fit");
$("snapshot").onclick = async () => download("preview.png", await png($("doll")));

function renderEntry(e) {
  const c = e.canvas, x = ctx(c);
  x.clearRect(0,0,c.width,c.height);
  x.drawImage(e.raw,e.x,e.y,e.raw.width*e.scale/100,e.raw.height*e.scale/100);
  if (e.clip) {
    x.globalCompositeOperation = "destination-in";
    x.drawImage(e.ref,0,0); x.globalCompositeOperation = "source-over";
  }
}
function check(c) {
  const data = pixels(c).data;
  let visible = 0;
  for (let i=3;i<data.length;i+=4) if (data[i]) visible++;
  if (!visible) return "Blank canvas";
  if (visible === data.length/4) return "No transparent background";
  return "";
}
function editor() {
  const box = $(face ? "editFace" : "editPart"), key = selected(), entry = draft().get(key);
  box.hidden = false;
  box.innerHTML = '<div class="adjust"><b></b><div class="inline"><button class="btn">Choose this PNG</button>' +
    '<button class="btn">Example PNG</button></div></div>';
  const panel = box.firstChild;
  panel.firstChild.textContent = filename(key);
  panel.querySelector("button").onclick = () => $("singleFile").click();
  panel.querySelectorAll("button")[1].onclick = () => {
    const link = document.createElement("a");
    link.href = reference(key).src; link.download = filename(key); link.click();
  };
  if (!entry) return;
  const fields = document.createElement("div");
  fields.className = "inline";
  fields.innerHTML = '<label>X <input type="number" step="1"></label><label>Y <input type="number" step="1"></label>' +
    '<label>% <input type="number" min="1" max="800"></label>' +
    (face ? "" : '<label><input type="checkbox"> Clip to example</label>') +
    '<button class="btn">Save PNG</button><button class="btn">Remove</button>';
  const note = document.createElement("p");
  note.className = "small";
  panel.append(fields,note);
  const inputs = fields.querySelectorAll("input");
  function update() {
    renderEntry(entry);
    note.textContent = (check(entry.canvas) || "Source " + entry.raw.width + " × " + entry.raw.height) +
      " · Drag the cutout or adjust in pixels. Export crops to the canvas.";
    if (face) {
      showFrame(key);
      ring($("tile-" + key).firstChild,entry.canvas,true);
    } else drawDoll();
  }
  ["x","y","scale"].forEach((prop,i) => {
    inputs[i].value = entry[prop];
    inputs[i].oninput = () => {
      if (inputs[i].value && inputs[i].validity.valid) { entry[prop] = +inputs[i].value; update(); }
    };
  });
  if (!face) {
    inputs[3].checked = entry.clip;
    inputs[3].onchange = () => { entry.clip = inputs[3].checked; update(); };
  }
  const [save,remove] = fields.querySelectorAll("button");
  save.onclick = async () => download(filename(key),await png(entry.canvas));
  remove.onclick = () => { draft().delete(key); draw(); };
  update();
}
for (const el of [$("portrait"),$("piece")]) {
  el.onpointerdown = e => {
    const entry = draft().get(selected());
    if (!entry || timer) return;
    el.setPointerCapture(e.pointerId);
    const k = Math.max(el.width/el.clientWidth, el.height/el.clientHeight);
    const {x,y} = entry;
    el.onpointermove = move => {
      if (!el.hasPointerCapture(move.pointerId)) return;
      entry.x = Math.round(x+(move.clientX-e.clientX)*k);
      entry.y = Math.round(y+(move.clientY-e.clientY)*k);
      editor();
    };
  };
}
function draw() {
  if (!ready) return;
  stop();
  const count = draft().size;
  $("progress").textContent = count + " / " + keys().length + (face ? " frames" : " files") + " supplied";
  $("hint").textContent = "Drop " + (face ? "01–56.png or a 7 × 8 sheet" : "layers by suffix, e.g. " + filename("bod")) +
    ". One unnamed PNG goes to " + filename(selected()) + ".";
  $("save").disabled = !count;
  if (face) drawFaces(); else drawDoll();
  editor();
}

function add(key, raw) {
  const ref = reference(key);
  const scale = Math.max(1, Math.min(100, Math.floor(100 * Math.min(ref.width/raw.width,ref.height/raw.height))));
  const entry = {raw, ref, canvas:canvas(ref.width,ref.height), scale, clip:false,
    x:Math.round((ref.width-raw.width*scale/100)/2), y:Math.round((ref.height-raw.height*scale/100)/2)};
  renderEntry(entry);
  draft().set(key,entry);
}
async function importFiles(files, single = false) {
  if (!ready || !files.length) return;
  const token = generation, errors = [], seen = new Set();
  const activeKey = selected();
  const insert = (key,raw) => {
    if (seen.has(key)) throw Error("Duplicate slot " + key);
    if (check(raw) === "Blank canvas") throw Error("Empty " + key);
    seen.add(key); add(key,raw);
  };
  stop();
  $("workshop").inert = true;
  try {
    for (const file of files) {
      try {
        const header = new DataView(await file.slice(0,24).arrayBuffer());
        if (header.byteLength < 24 || header.getUint32(0) !== 0x89504e47 ||
            header.getUint32(16)*header.getUint32(20) > 16777216) throw Error("Use a PNG up to 16 megapixels");
        const img = await createImageBitmap(file);
        if (token !== generation) { img.close(); return; }
        const raw = canvas(img.width,img.height);
        ctx(raw).drawImage(img,0,0); img.close();
        if (face && raw.width === 826 && raw.height === 1264) {
          if (portraits.size && !confirm("Replace matching frames with every painted cell from this sheet?")) continue;
          faces.forEach((key,i) => {
            const cell = canvas(118,158);
            ctx(cell).drawImage(raw,-(i%7)*118,-Math.floor(i/7)*158);
            if (check(cell) !== "Blank canvas") insert(key,cell);
          });
          continue;
        }
        const stem = file.name.toLowerCase().replace(/\.png$/,"");
        const match = face ? stem.match(/(\d{2})$/)?.[1] : keys().find(k => stem.endsWith(k));
        const key = single || (!match && files.length === 1) ? activeKey : match;
        if (!keys().includes(key)) throw Error("No matching slot");
        insert(key,raw);
      } catch (e) { errors.push(file.name + " — " + e.message); }
    }
    if (token !== generation) return;
    if (seen.size === 1) {
      const [key] = seen;
      if (face) current = key;
      else if (key !== activeKey) $("tile-" + Object.keys(roles).find(k => suffix(k) === key)).click();
    }
    draw();
    report("Loaded " + seen.size + ". " + errors.join(" · "));
  } finally { if (token === generation) $("workshop").inert = false; }
}
$("choose").onclick = () => $("files").click();
for (const el of [$("files"), $("singleFile")]) el.onchange = () => {
  importFiles([...el.files],el.id === "singleFile"); el.value = "";
};
$("workshop").ondragover = e => e.preventDefault();
$("workshop").ondrop = e => {
  e.preventDefault();
  const tile = e.target.closest("button[id^=tile-]");
  if (tile) tile.click();
  importFiles([...e.dataTransfer.files], !!tile && e.dataTransfer.files.length === 1);
};
$("prefix").oninput = () => {
  $("prefix").value = prefix().replace(/[^a-z0-9_]/g,""); draw();
};
async function original(path) {
  const response = await fetch(path, {cache:"force-cache"});
  if (!response.ok) throw Error("Could not download " + path);
  return response.blob();
}
async function exportZip(example) {
  if (!prefix()) { report("Enter a file prefix before exporting."); return; }
  const token = generation;
  const files = {}, lines = [], names = keys();
  stop(); draw(); $("workshop").inert = true;
  try {
    for (const key of names) {
      const image = example ? reference(key) : draft().get(key)?.canvas;
      const label = face ? frames[+key-1].label + " — " + frames[+key-1].tip :
        Object.keys(roles).filter(k => suffix(k) === key).map(k => roles[k]).join(", ");
      const warning = image && !example ? check(image) : "";
      const ref = reference(key);
      lines.push([filename(key),label,ref.width,ref.height,!image ? "missing" : warning || "included"].join("\t"));
      if (!image) continue;
      if (warning) throw Error(filename(key) + " — " + warning + ". Fix or remove it before exporting.");
      files[filename(key)] = example ? await original(image.src) : await png(image);
      if (token !== generation) return;
    }
    files["checklist.tsv"] = new Blob([["File\tRole\tWidth\tHeight\tStatus",...lines].join("\n")]);
    if (face) {
      if (example) {
        files["guides/example-sheet.png"] = await png(sheet());
        const guide = canvas(7*178,8*211), x = ctx(guide);
        x.fillStyle = "#162b29"; x.fillRect(0,0,guide.width,guide.height);
        x.textAlign = "center"; x.fillStyle = "#f8e3b2"; x.font = "16px system-ui";
        faces.forEach((key,i) => {
          const cx = i%7*178 + 89, y = Math.floor(i/7)*211;
          x.drawImage(reference(key),cx-59,y+10);
          x.fillText(key + " · " + frames[i].label,cx,y+192,174);
        });
        files["guides/expressions.png"] = await png(guide);
      }
    } else {
      const layout = {};
      for (const [k,p] of Object.entries(body().parts)) layout[k] = {...p,file:filename(suffix(k))};
      files["layout.json"] = new Blob([JSON.stringify({bodyType:type, canvas:[350,756], background:body().bg,
        origin:"top left, x2 pixels", parts:layout},null,2)]);
      if (example) {
        for (const file of ["pc/"+body().bg,maskName("weapon"),maskName("empty_hand")]) {
          files["guides/"+file.slice(3)] = await original(file);
        }
      }
    }
    const name = prefix() + (face ? "-portraits" : "-v"+(type+1)) + (example ? "-starter" : "") + ".zip";
    const archive = await artArchive(files);
    if (token === generation) { download(name, archive); report("Saved " + name); }
  } catch (e) { report(e.message); }
  finally { if (token === generation) $("workshop").inert = false; }
}
$("kit").onclick = () => exportZip(true);
$("save").onclick = () => exportZip(false);
route();
})();
