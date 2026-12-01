// Xeen model remake viewer: every model from manifest.json (build_manifest.py), its skins, clips, LODs, shadow LODs and
// the monsters bound to it with their attachments. Draws the accepted source GLBs from assets_source.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

const $ = id => document.getElementById(id);
const fmt = n => (n === undefined || n === null) ? '–' : n.toLocaleString('en-US');
const ATTACH_URL = stem => manifest.models[stem]?.url;

let manifest;
let stem = null, monsterIndex = -1, skin = '', lodKey = 'L0', playing = true;
let body = null, attachments = [], mixer = null, action = null, loadSerial = 0;
const state = window.viewerState = {ready: false, error: ''};

// Scene
const canvas = $('canvas'), stage = $('stage');
const renderer = new THREE.WebGLRenderer({canvas, antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.1;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#595c60');
scene.add(new THREE.HemisphereLight(0xf2f5ff, 0x53534c, 2));
for (const [position, power] of [[[3, 4, 4], 3], [[-4, 2, 1], 1.3], [[1, 3, -3], 2]]) {
  const light = new THREE.DirectionalLight(0xffffff, power);
  light.position.set(...position);
  scene.add(light);
}
const grid = new THREE.GridHelper(4, 16, 0x959ba3, 0x70777f);
grid.material.opacity = 0.35;
grid.material.transparent = true;
scene.add(grid);
const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 500);
const controls = new OrbitControls(camera, canvas);
const shadowMaterial = new THREE.MeshStandardMaterial({color: 0x8f97a3, roughness: 0.9});
let fit = {center: new THREE.Vector3(0, 1, 0), size: 2};
const VIEWS = {front: [0, 0, 1], quarter: [0.7, 0.25, 1], side: [1, 0, 0], back: [0, 0, -1], top: [0, 1, 0.001]};
let view = 'quarter';

new ResizeObserver(() => {
  const r = stage.getBoundingClientRect();
  renderer.setSize(r.width, r.height, false);
  camera.aspect = r.width / Math.max(1, r.height);
  camera.updateProjectionMatrix();
}).observe(stage);

function cameraView(name = view) {
  view = name;
  const direction = new THREE.Vector3(...VIEWS[name]).normalize();
  controls.target.copy(fit.center);
  camera.position.copy(fit.center).addScaledVector(direction, fit.size * 2.1);
  camera.near = fit.size / 200;
  camera.far = fit.size * 50;
  camera.updateProjectionMatrix();
  controls.update();
  for (const b of $('views').children) b.classList.toggle('active', b.dataset.view === name);
}
for (const name of Object.keys(VIEWS)) {
  const b = document.createElement('button');
  b.className = 'b';
  b.textContent = name;
  b.dataset.view = name;
  b.onclick = () => cameraView(name);
  $('views').append(b);
}

// Loading
const loader = new GLTFLoader();
const buffers = new Map();
function fetchBuffer(url) {
  if (!buffers.has(url)) {
    buffers.set(url, fetch(url).then(r => {
      if (!r.ok) throw new Error(`${url}: HTTP ${r.status}`);
      return r.arrayBuffer();
    }));
  }
  return buffers.get(url);
}
async function loadInstance(url) {
  const buffer = await fetchBuffer(url);
  const gltf = await new Promise((resolve, reject) => loader.parse(buffer, '', resolve, reject));
  const parser = gltf.parser;
  const slots = [];
  gltf.scene.traverse(o => {
    const a = o.isMesh && parser.associations.get(o);
    if (a && a.meshes !== undefined) slots.push({obj: o, mesh: a.meshes});
  });
  return {gltf, parser, json: parser.json, root: gltf.scene, slots, sets: {L0: slots.map(s => s.obj)},
    variants: (parser.json.extensions?.KHR_materials_variants?.variants || []).map(v => v.name)};
}

// LOD meshes are listed in the LOD0 mesh's extras and drawn on the same node and skeleton.
async function lodSet(instance, key) {
  if (instance.sets[key]) return instance.sets[key];
  const shadow = key[0] === 'S', level = Number(key.slice(1));
  const out = [], seen = new Set();
  for (const slot of instance.slots) {
    if (seen.has(slot.mesh)) continue;
    seen.add(slot.mesh);
    const extras = instance.json.meshes[slot.mesh].extras || {};
    const list = shadow ? extras.openyamm_shadow_lods : extras.openyamm_lods;
    const index = list ? list[shadow ? level : level - 1] : undefined;
    if (index === undefined) continue;
    const loaded = await instance.parser.getDependency('mesh', index);
    const primitives = loaded.isMesh ? [loaded] : loaded.children.filter(c => c.isMesh);
    for (const primitive of primitives) {
      let mesh;
      if (slot.obj.isSkinnedMesh) {
        mesh = new THREE.SkinnedMesh(primitive.geometry, primitive.material);
        mesh.bind(slot.obj.skeleton, slot.obj.bindMatrix);
      } else {
        mesh = new THREE.Mesh(primitive.geometry, primitive.material);
      }
      mesh.position.copy(slot.obj.position);
      mesh.quaternion.copy(slot.obj.quaternion);
      mesh.scale.copy(slot.obj.scale);
      mesh.frustumCulled = false;
      const association = instance.parser.associations.get(primitive);
      if (association) instance.parser.associations.set(mesh, association);
      if (shadow) mesh.material = shadowMaterial;
      mesh.visible = false;
      slot.obj.parent.add(mesh);
      out.push(mesh);
    }
  }
  instance.sets[key] = out;
  return out;
}

async function showLod(instance, key) {
  let set = await lodSet(instance, key);
  if (!set.length) set = instance.sets.L0;   // attachments without that level keep LOD0
  for (const objects of Object.values(instance.sets)) for (const o of objects) o.visible = false;
  for (const o of set) o.visible = true;
  instance.shown = set;
}

async function applySkin(instance, name) {
  const variant = instance.variants.indexOf(name);
  for (const objects of Object.values(instance.sets)) {
    for (const o of objects) {
      if (o.material === shadowMaterial) continue;
      const a = instance.parser.associations.get(o);
      if (!a || a.meshes === undefined) continue;
      const primitive = instance.json.meshes[a.meshes].primitives[a.primitives];
      const mappings = primitive.extensions?.KHR_materials_variants?.mappings || [];
      if (!o.userData.baseMaterial) o.userData.baseMaterial = o.material;
      const mapping = variant < 0 ? null : mappings.find(m => m.variants.includes(variant));
      if (!mapping) {
        o.material = o.userData.baseMaterial;
        continue;
      }
      o.material = await instance.parser.getDependency('material', mapping.material);
      instance.parser.assignFinalMaterial(o);
    }
  }
}

function setWireframe() {
  const on = $('wire').checked;
  for (const instance of [body, ...attachments]) {
    if (!instance) continue;
    instance.root.traverse(o => {
      if (o.isMesh) for (const m of [].concat(o.material)) m.wireframe = on;
    });
  }
}

// Selection
function model() { return manifest.models[stem]; }
function binding() { return monsterIndex >= 0 ? model().monsters[monsterIndex] : null; }

async function selectModel(newStem, newMonster = 0) {
  stem = newStem;
  const m = model();
  monsterIndex = m.monsters.length ? Math.min(newMonster, m.monsters.length - 1) : -1;
  for (const b of $('nav').querySelectorAll('button')) b.classList.toggle('active', b.dataset.stem === stem);
  for (const tr of $('allTable').querySelectorAll('tr.click')) tr.classList.toggle('sel', tr.dataset.stem === stem);
  $('title').textContent = stem;
  const where = m.attached_to.length ? `Attachment on ${m.attached_to.join(', ')}. ` : '';
  $('sub').textContent = `${where}Installed ${m.installed_at}, ${(m.installed_bytes / 1048576).toFixed(1)} MB` +
    (m.problems.length ? ` · ${m.problems.join('; ')}` : '');
  $('monster').replaceChildren(...m.monsters.map((b, i) => new Option(monsterLabel(b), i)),
    new Option('Model only (no binding)', -1));
  $('monster').value = monsterIndex;
  $('pics').replaceChildren(...(m.sheets.length ? m.sheets.map(src => {
    const img = document.createElement('img');
    img.src = src;
    img.alt = src;
    img.loading = 'lazy';
    img.onclick = () => { $('overlay').querySelector('img').src = src; $('overlay').style.display = 'flex'; };
    return img;
  }) : [Object.assign(document.createElement('span'), {className: 'muted', textContent: 'No sheet linked.'})]));
  renderMonsterTable();
  location.hash = stem;
  await rebuild(true);
}

function monsterLabel(b) {
  const rows = b.rows.map(r => `${r[0]} ${r[1]}`).join(', ') || b.descriptor;
  return `${rows} · ${b.skin || 'default skin'}`;
}

async function rebuild(refit) {
  const serial = ++loadSerial;
  state.ready = false;
  state.error = '';
  $('error').hidden = true;
  const m = model(), b = binding();
  skin = b ? b.skin : (m.skins[0] || '');
  try {
    const instance = await loadInstance(m.url);
    const attached = [];
    for (const a of b ? b.attachments : []) {
      const url = ATTACH_URL(a.stem);
      if (!url) throw new Error(`attachment ${a.stem} is not in the manifest`);
      const piece = await loadInstance(url);
      piece.stem = a.stem;
      piece.node = a.node;
      attached.push(piece);
    }
    if (serial !== loadSerial) return;
    if (body) scene.remove(body.root);
    if (mixer) mixer.stopAllAction();
    body = instance;
    attachments = [];
    scene.add(body.root);
    for (const piece of attached) {
      // GLTFLoader sanitizes node names (mixamorig:Head -> mixamorigHead).
      const node = body.root.getObjectByName(THREE.PropertyBinding.sanitizeNodeName(piece.node));
      if (!node) throw new Error(`${stem} has no node ${piece.node} for ${piece.stem}`);
      node.add(piece.root);
      attachments.push(piece);
    }
    mixer = new THREE.AnimationMixer(body.root);
    const clips = body.gltf.animations.map(c => c.name);
    const previous = $('clip').value;
    $('clip').replaceChildren(new Option('(bind pose)', ''), ...clips.map(c => new Option(c, c)));
    $('clip').value = clips.includes(previous) ? previous : (clips.includes('Standing') ? 'Standing' : (clips[0] || ''));
    renderSkins();
    renderLods();
    await applyAll();
    if (refit) {
      playClip('');
      body.root.updateMatrixWorld(true);
      const box = new THREE.Box3().setFromObject(body.root);
      const size = box.getSize(new THREE.Vector3());
      fit = {center: box.getCenter(new THREE.Vector3()), size: Math.max(size.x, size.y, size.z, 0.05)};
      const gridSize = Math.max(1, Math.ceil(fit.size * 2));
      grid.scale.setScalar(gridSize / 4);
      grid.position.y = box.min.y;
      cameraView();
    }
    playClip($('clip').value);
    state.ready = true;
    state.loaded = stem;
  } catch (e) {
    if (serial !== loadSerial) return;
    state.error = String(e?.stack || e);
    $('error').textContent = `Could not load ${stem}:\n${e?.message || e}`;
    $('error').hidden = false;
    console.error(e);
  }
  updateReadout();
}

async function applyAll() {
  for (const instance of [body, ...attachments]) {
    await showLod(instance, lodKey);
    await applySkin(instance, skin);
  }
  setWireframe();
}

function playClip(name) {
  if (!mixer) return;
  mixer.stopAllAction();
  action = null;
  const clip = body.gltf.animations.find(c => c.name === name);
  if (clip) {
    action = mixer.clipAction(clip);
    action.play();
  }
  mixer.setTime(0);
}

function renderSkins() {
  const names = body.variants.length ? body.variants : [''];
  $('skins').replaceChildren(...names.map(name => {
    const b = document.createElement('button');
    b.className = 'b' + (name === skin ? ' active' : '');
    b.textContent = name || 'default';
    b.onclick = async () => {
      skin = name;
      renderSkins();
      for (const instance of [body, ...attachments]) await applySkin(instance, skin);
      setWireframe();
      updateReadout();
    };
    return b;
  }));
}

function lodKeys() {
  const m = model();
  return [...m.lods.map((_, i) => 'L' + i), ...m.shadow_lods.map((_, i) => 'S' + i)];
}
function renderLods() {
  if (!lodKeys().includes(lodKey)) lodKey = 'L0';
  $('lods').replaceChildren(...lodKeys().map(key => {
    const b = document.createElement('button');
    b.className = 'b' + (key === lodKey ? ' active' : '');
    b.textContent = key[0] === 'L' ? `LOD${key.slice(1)}` : `Shadow ${key.slice(1)}`;
    b.onclick = async () => {
      lodKey = key;
      renderLods();
      await applyAll();
      updateReadout();
    };
    return b;
  }));
}

// Triangles of a manifest entry at a level; attachments without that level are drawn at LOD0.
function tris(entry, key) {
  const list = key[0] === 'L' ? entry.lods : entry.shadow_lods;
  const value = list[Number(key.slice(1))];
  return value !== undefined ? value : entry.lods[0];
}

function updateReadout() {
  const m = model(), b = binding();
  if (!m) return;
  const parts = [[stem, m]].concat((b ? b.attachments : []).map(a => [a.stem, manifest.models[a.stem]]));
  const rows = parts.map(([name, entry]) => `<tr><td>${name}</td>` +
    entry.lods.map((n, i) => `<td class="n">${fmt(n)}${entry.source_lods && entry.source_lods[i] !== n ?
      `<br><small>${fmt(entry.source_lods[i])}</small>` : ''}</td>`).join('') +
    `<td class="n">${fmt(entry.shadow_lods[0])}</td></tr>`);
  const width = Math.max(...parts.map(([, e]) => e.lods.length));
  const totals = [];
  for (let i = 0; i < width; i++) totals.push(parts.reduce((sum, [, e]) => sum + tris(e, 'L' + i), 0));
  $('triTable').innerHTML = `<tr><th>Part</th>${totals.map((_, i) => `<th class="n">LOD${i}</th>`).join('')}` +
    `<th class="n">Shadow</th></tr>${rows.join('')}` +
    (parts.length > 1 ? `<tr><th>Total</th>${totals.map(t => `<th class="n">${fmt(t)}</th>`).join('')}<th></th></tr>`
      : '') + `<tr><td colspan="${width + 2}"><small>Small numbers: the source GLB where it has fewer.</small></td></tr>`;
  let live = 0;
  for (const instance of [body, ...attachments]) {
    for (const o of instance?.shown || []) {
      live += o.geometry.index ? o.geometry.index.count / 3 : o.geometry.attributes.position.count / 3;
    }
  }
  const drawn = parts.reduce((sum, [, e]) => sum + tris(e, lodKey), 0);
  const height = b ? `\ncollision ${b.height} tall, radius ${b.radius}; scale ${b.scale}` : '';
  $('badge').textContent = `${stem} · ${skin || 'default'} · ${lodKey[0] === 'L' ? 'LOD' + lodKey.slice(1) :
    'Shadow ' + lodKey.slice(1)}\n${fmt(drawn)} triangles installed, ${fmt(live)} in this source view${height}`;
  $('monsterInfo').textContent = b ? `Descriptor ${b.descriptor}; attachments: ` +
    (b.attachments.map(a => `${a.stem} on ${a.node}`).join(', ') || 'none') : 'Bare model, no attachments.';
}

function renderMonsterTable() {
  const m = model();
  $('monTable').innerHTML = '<tr><th>Rows</th><th>Descriptor</th><th>Skin</th><th class="n">Scale</th>' +
    '<th class="n">Height</th><th class="n">Radius</th><th>Attachments</th></tr>' +
    (m.monsters.map((b, i) => `<tr class="click" data-i="${i}"><td>${b.rows.map(r => `${r[0]} ${r[1]}`).join('<br>')}` +
      `</td><td>${b.descriptor}</td><td>${b.skin}</td><td class="n">${b.scale ?? ''}</td><td class="n">${b.height}</td>` +
      `<td class="n">${b.radius}</td><td>${b.attachments.map(a => a.stem).join(', ')}</td></tr>`).join('') ||
      `<tr><td colspan="7" class="muted">${m.attached_to.length ? 'An attachment: open its body to see it worn.' :
        'Nothing binds this model yet.'}</td></tr>`);
  for (const tr of $('monTable').querySelectorAll('tr.click')) {
    tr.onclick = () => { $('monster').value = tr.dataset.i; $('monster').onchange(); };
  }
}

let sortKey = 'lod0', sortDescending = true;
function renderAllTable() {
  const columns = [['Model', 'stem'], ['Group', 'group'], ['Skins', 'skins'], ['Monsters', 'monsters'],
    ['LOD0', 'lod0'], ['LOD1', 'lod1'], ['LOD2', 'lod2'], ['LOD3', 'lod3'], ['Shadow 0', 'shadow0'],
    ['Source LOD0', 'src0'], ['MB', 'mb']];
  const rows = [];
  for (const group of manifest.groups) {
    for (const s of group.stems) {
      const m = manifest.models[s];
      rows.push({stem: s, group: group.title, skins: m.skins.length, monsters: m.monsters.length,
        lod0: m.lods[0], lod1: m.lods[1], lod2: m.lods[2], lod3: m.lods[3], shadow0: m.shadow_lods[0],
        src0: m.source_lods?.[0], mb: +(m.installed_bytes / 1048576).toFixed(1)});
    }
  }
  rows.sort((a, b) => {
    const x = a[sortKey] ?? -1, y = b[sortKey] ?? -1;
    const order = typeof x === 'string' ? x.localeCompare(y) : x - y;
    return sortDescending ? -order : order;
  });
  const numeric = k => !['stem', 'group'].includes(k);
  $('allTable').innerHTML = `<tr>${columns.map(([label, key]) => `<th data-k="${key}"${numeric(key) ? ' class="n"' : ''}>` +
    `${label}${key === sortKey ? (sortDescending ? ' ▾' : ' ▴') : ''}</th>`).join('')}</tr>` +
    rows.map(r => `<tr class="click${r.stem === stem ? ' sel' : ''}" data-stem="${r.stem}">` +
      columns.map(([, key]) => `<td${numeric(key) ? ' class="n"' : ''}>${typeof r[key] === 'number' && key !== 'mb' ?
        fmt(r[key]) : (r[key] ?? '–')}</td>`).join('') + '</tr>').join('');
  for (const th of $('allTable').querySelectorAll('th')) {
    th.onclick = () => {
      sortDescending = th.dataset.k === sortKey ? !sortDescending : numeric(th.dataset.k);
      sortKey = th.dataset.k;
      renderAllTable();
    };
  }
  for (const tr of $('allTable').querySelectorAll('tr.click')) {
    tr.onclick = () => { selectModel(tr.dataset.stem); window.scrollTo({top: 0}); };
  }
}

// Controls
$('monster').onchange = async () => {
  monsterIndex = Number($('monster').value);
  await rebuild(false);
};
$('clip').onchange = () => playClip($('clip').value);
$('play').onclick = () => { playing = !playing; $('play').textContent = playing ? 'Pause' : 'Play'; };
$('wire').onchange = setWireframe;
$('grid').onchange = () => { grid.visible = $('grid').checked; };
$('overlay').onclick = () => { $('overlay').style.display = 'none'; };

const clock = new THREE.Clock();
renderer.setAnimationLoop(() => {
  const dt = clock.getDelta();
  if (mixer && playing && action) mixer.update(dt);
  controls.update();
  renderer.render(scene, camera);
});

// Self-test for check.mjs: every model, binding, skin and LOD level, with one clip each.
window.selfTest = async () => {
  const problems = [];
  try {
  for (const group of manifest.groups) {
    for (const s of group.stems) {
      const m = manifest.models[s];
      const choices = m.monsters.length ? m.monsters.map((_, i) => i) : [-1];
      for (const i of choices) {
        if (stem !== s) await selectModel(s, i); else { monsterIndex = i; await rebuild(false); }
        if (!state.ready) { problems.push(`${s} #${i}: ${state.error}`); continue; }
        for (const key of lodKeys()) {
          lodKey = key;
          await applyAll();
          const empty = [body, ...attachments].filter(x => !x.shown?.length).length;
          if (empty) problems.push(`${s} #${i} ${key}: nothing shown`);
        }
        lodKey = 'L0';
        await applyAll();
        if (i === choices[0]) {
          for (const name of body.variants) {
            await applySkin(body, name);
            if (!body.shown.every(o => o.material)) problems.push(`${s} ${name}: no material`);
          }
          await applySkin(body, skin);
        }
      }
      buffers.clear();
    }
  }
  } catch (e) {
    problems.push(`self-test stopped: ${e?.stack || e}`);
  }
  return problems;
};

// Start
manifest = await (await fetch('manifest.json', {cache: 'no-store'})).json();
const allModels = Object.values(manifest.models);
const bodies = manifest.groups.filter(g => !g.title.includes('ttachments')).flatMap(g => g.stems);
const older = manifest.groups.find(g => g.title.startsWith('Older'))?.stems.length || 0;
$('summary').textContent = `${allModels.length - older} models installed since ${manifest.since} (${bodies.length} ` +
  `bodies, ${allModels.length - older - bodies.length} attachments) and ${older} older attachments they wear; ` +
  `${allModels.reduce((n, m) => n + m.monsters.length, 0)} monster bindings · manifest ${manifest.generated}`;
for (const group of manifest.groups) {
  const title = document.createElement('div');
  title.className = 'group';
  title.textContent = group.title;
  $('nav').append(title);
  for (const s of group.stems) {
    const b = document.createElement('button');
    b.dataset.stem = s;
    b.innerHTML = `<span>${s.replace(/^xeen_/, '')}</span><span>${fmt(manifest.models[s].lods[0])}</span>`;
    b.onclick = () => selectModel(s);
    $('nav').append(b);
  }
}
renderAllTable();
const start = decodeURIComponent(location.hash.slice(1));
await selectModel(manifest.models[start] ? start : manifest.groups[0].stems[0]);
