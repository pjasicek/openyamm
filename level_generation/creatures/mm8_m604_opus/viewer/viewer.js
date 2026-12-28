// Old and new characters of the wave side by side: one canvas with two halves, one camera, one clock.
// Models, bindings and tiers come from data.js (build_data.py). Tier colours follow the game's region masks and ramps.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

// ?set=gaits shows the repaired walks and runs of the earlier characters (build_gaits.py) instead of the wave.
// ?set=attackfix shows the repaired attacks of the elf and the mercenary against the installed ones (build_attackfix.py).
// ?set=batch2 and ?set=leadb show the ten characters of 24 December 2026 (build_batch2.py, build_leadb.py).
// ?set=leadc shows lead C's five of the same day before the install (build_leadc.py).
// ?set=leadd shows lead D's five of 25 December 2026 before the install (build_leadd.py).
// ?set=leade shows lead E's five of 26 December 2026 before the install (build_leade.py).
// ?set=leadf shows lead F's five of 26 December 2026 before the install (build_leadf.py).
const set = new URLSearchParams(location.search).get('set');
const gaits = set === 'gaits', other = ['batch2', 'leadb', 'leadc', 'leadd', 'leade', 'leadf', 'leadg', 'leadh', 'face', 'leadi', 'leadj', 'attackfix'].includes(set) ? set : undefined;
const {DATA: ALL, ROLES} = await import(gaits ? './data_gaits.js' : other ? `./data_${other}.js` : './data.js');

// ?only=mm7_m246,mm6_lch shows part of the list (used to split the automatic check).
const only = new URLSearchParams(location.search).get('only')?.split(',');
const DATA = only ? ALL.filter(d => only.includes(d.id)) : ALL;
const $ = id => document.getElementById(id);
const LOOPS = new Set(['standing', 'walking', 'run', 'sprint', 'fidget']);
const UNITS_PER_METRE = 115;     // only sets the size on screen; old and new use their game scales
const KEY = gaits ? 'openyamm:opus_wave:gaits' : other ? 'openyamm:opus_wave:' + other : 'openyamm:opus_wave:verdicts';
const WORDS = gaits ? {keep: 'take the repaired walk and run', fix: 'take it, but fix', old: 'keep the old walk and run'}
  : {keep: 'keep the new one', fix: 'keep, but fix', old: 'put the old one back'};
if (gaits) {
  document.title = 'Walks and runs, old and repaired';
  document.querySelector('nav h1').textContent = 'Walks and runs';
  document.querySelector('nav p').textContent = 'Installed on the left, repaired on the right. Dot: your verdict.';
  for (const [v, text] of [['keep', 'Take the repaired one'], ['fix', 'Take it, but fix something'], ['old', 'Keep the old one']]) document.querySelector(`#verdict [data-v=${v}]`).textContent = text;
}
let verdicts = {};
try { verdicts = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch {}

const renderer = new THREE.WebGLRenderer({canvas: $('model'), antialias: true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
renderer.setScissorTest(true);
const camera = new THREE.PerspectiveCamera(32, 1, 0.02, 100);
const controls = new OrbitControls(camera, $('model'));
controls.target0 = new THREE.Vector3(); controls.minDistance = 0.25; controls.maxDistance = 14;

// A plain sky and ground for metal to reflect; without it blades and mail turn black.
const environment = (() => {
  const room = new THREE.Scene(), generator = new THREE.PMREMGenerator(renderer);
  room.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 16), new THREE.ShaderMaterial({side: THREE.BackSide,
    vertexShader: 'varying float h; void main() { h = normalize(position).y; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
    fragmentShader: 'varying float h; void main() { gl_FragColor = vec4(mix(vec3(0.22, 0.20, 0.18), vec3(0.75, 0.82, 0.95), smoothstep(-0.25, 0.45, h)), 1.0); }'})));
  return generator.fromScene(room, 0.02).texture;
})();
function makeSide() {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#595c60'); scene.environment = environment; scene.environmentIntensity = 0.6;
  scene.add(new THREE.HemisphereLight(0xf2f5ff, 0x53534c, 1.4));
  for (const [position, power] of [[[3, 4, 4], 3], [[-4, 2, 1], 1.3], [[1, 3, -3], 2]]) {
    const light = new THREE.DirectionalLight(0xffffff, power);
    light.position.set(...position); scene.add(light);
  }
  const grid = new THREE.GridHelper(10, 40, 0x7e848c, 0x7e848c);
  grid.material.opacity = 0.45; grid.material.transparent = true; scene.add(grid);
  return {scene, grid};
}
const sides = {old: makeSide(), new: makeSide()};
let entry, role = gaits ? 'run' : 'standing', skin, lod = 0, mode = 'both', time = 0, playing = true, ready = false, serial = 0, previous;
let view = gaits ? 'front' : 'quarter', focus = 'body';
let dirty = true;                 // draw only when something changed, so an open page costs nothing while paused
controls.addEventListener('change', () => { dirty = true; });

// ---- materials: tier ramps and the per-texel specular mask, as in the game's fs_model shader
async function prepare(material, parser, own) {
  if (material.userData.prepared) return material;
  material.userData.prepared = true; own.materials.add(material);
  const extras = material.userData, ramps = extras.openyamm_region_ramps;
  const uniforms = {uSpecular: {value: extras.openyamm_specular ?? 1}, uSpecularMask: {value: extras.openyamm_specular_mask ? 1 : 0}};
  if (ramps) {
    const mask = await parser.getDependency('texture', extras.openyamm_region_mask.index);
    own.textures.add(mask);
    uniforms.uMask = {value: mask};
    uniforms.uCount = {value: ramps.length};
    uniforms.uRange = {value: Array.from({length: 4}, (_, i) => new THREE.Vector2(...(ramps[i]?.range || [0, 1])))};
    uniforms.uRamp = {value: Array.from({length: 64}, (_, i) => new THREE.Vector3(...(ramps[i >> 4]?.colors[i & 15] || [0, 0, 0])))};
  }
  material.onBeforeCompile = shader => {
    Object.assign(shader.uniforms, uniforms);
    let head = 'uniform float uSpecular; uniform float uSpecularMask;\n', colour = '';
    if (ramps) {
      head += `uniform sampler2D uMask; uniform int uCount; uniform vec2 uRange[4]; uniform vec3 uRamp[64];
vec3 rampAt(int row, float x) { float p = clamp(x, 0.0, 1.0) * 15.0; int i = int(min(floor(p), 14.0)); return mix(uRamp[row * 16 + i], uRamp[row * 16 + i + 1], p - float(i)); }\n`;
      colour = `
{ vec4 region = texture2D(uMask, vMapUv); float lum = dot(diffuseColor.rgb, vec3(0.2126, 0.7152, 0.0722));
  for (int r = 0; r < 4; r++) if (r < uCount) diffuseColor.rgb = mix(diffuseColor.rgb, rampAt(r, (lum - uRange[r].x) / max(uRange[r].y - uRange[r].x, 0.0001)), region[r]); }`;
    }
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + head)
      .replace('#include <map_fragment>', '#include <map_fragment>' + colour)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
{ float spec = uSpecular;
#ifdef USE_ROUGHNESSMAP
  if (uSpecularMask > 0.5) spec *= texture2D(roughnessMap, vRoughnessMapUv).r;
#endif
  material.specularColor *= spec; material.specularColorBlended *= spec; material.specularF90 *= spec; }`);
  };
  material.customProgramCacheKey = () => 'wave' + (ramps ? 'ramps' : '');
  material.needsUpdate = true;
  return material;
}

// Rebuilds the drawn meshes of a file: every detail step, each primitive with its material for the chosen tier.
async function unpack(gltf, own) {
  const {parser} = gltf, json = parser.json, variants = (json.extensions?.KHR_materials_variants?.variants || []).map(v => v.name);
  const nodeIndex = json.nodes.findIndex(n => n.mesh !== undefined && n.skin !== undefined);
  const drawn = [];
  gltf.scene.traverse(o => { if (o.isMesh) drawn.push(o); });
  const mainIndex = nodeIndex >= 0 ? json.nodes[nodeIndex].mesh : json.nodes.find(n => n.mesh !== undefined).mesh;
  const reference = drawn[0], steps = [mainIndex, ...(json.meshes[mainIndex].extras?.openyamm_lods || [])];
  const parent = reference.parent, parts = [];
  for (const [step, meshIndex] of steps.entries()) {
    const object = await parser.getDependency('mesh', meshIndex);
    const pieces = object.isMesh ? [object] : object.children.filter(c => c.isMesh);
    const list = step === 0 ? drawn : pieces;
    for (const [i, primitive] of json.meshes[meshIndex].primitives.entries()) {
      const geometry = list[i].geometry; own.geometries.add(geometry);
      const mesh = reference.isSkinnedMesh ? new THREE.SkinnedMesh(geometry) : new THREE.Mesh(geometry);
      if (reference.isSkinnedMesh) { mesh.normalizeSkinWeights(); mesh.bind(reference.skeleton, reference.bindMatrix); }
      mesh.position.copy(reference.position); mesh.quaternion.copy(reference.quaternion); mesh.scale.copy(reference.scale);
      mesh.frustumCulled = false;
      const mappings = primitive.extensions?.KHR_materials_variants?.mappings || [];
      parts.push({mesh, step, index: name => mappings.find(m => m.variants.includes(variants.indexOf(name)))?.material ?? primitive.material});
    }
  }
  for (const o of drawn) o.removeFromParent();
  for (const p of parts) parent.add(p.mesh);
  return {parts, steps: steps.length, async dress(name) {
    for (const p of parts) {
      p.mesh.material = await parser.getDependency('material', p.index(name));
      parser.assignFinalMaterial(p.mesh);
      await prepare(p.mesh.material, parser, own);
    }
  }};
}

function release(side) {
  if (!side.root) return;
  side.mixer.stopAllAction(); side.scene.remove(side.root);
  for (const m of side.own.materials) { for (const v of Object.values(m)) if (v?.isTexture) v.dispose(); m.dispose(); }
  for (const t of side.own.textures) t.dispose();
  for (const g of side.own.geometries) g.dispose();
  side.root = undefined;
}

async function loadSide(info) {
  const own = {materials: new Set(), textures: new Set(), geometries: new Set()}, loader = new GLTFLoader();
  const [body, ...items] = await Promise.all([info, ...info.attachments].map(i => loader.loadAsync(i.url)));
  const files = [await unpack(body, own)], held = [];
  for (const [i, item] of items.entries()) {
    const unpacked = await unpack(item, own), wanted = THREE.PropertyBinding.sanitizeNodeName(info.attachments[i].node);
    const node = body.scene.getObjectByName(wanted);
    if (!node) throw new Error('No node ' + wanted + ' in ' + info.url);
    node.add(item.scene); held.push(item.scene); files.push(unpacked);
  }
  const root = new THREE.Group(); root.add(body.scene); root.scale.setScalar(info.scale / UNITS_PER_METRE);
  await Promise.all(files.map(f => f.dress(skin)));
  return {root, info, files, held, own, animations: body.animations, mixer: new THREE.AnimationMixer(body.scene)};
}

// ---- clips
const clipOf = (info, r) => r.startsWith('+') ? (info.extra.includes(r.slice(1)) ? r.slice(1) : info.clips.standing) : (info.clips[r] || info.clips.standing);
function roleList() {
  const c = entry.new.clips, list = [];
  for (const [id, label] of ROLES) {
    if (!c[id] || (id !== 'standing' && c[id] === c.standing)) continue;
    if (id === 'attack_ranged' && (c[id] === c.attack_melee || c[id] === c.walking)) continue;
    if (id === 'cast' && c[id] === c.attack_ranged) continue;
    list.push([id, id === 'attack_melee' && (c.attack_ranged === c.attack_melee || c.attack_ranged === c.walking) ? 'Attack' : id === 'attack_ranged' && c.cast === c[id] ? 'Cast (also its ranged attack)' : label]);
  }
  return [...list, ...entry.new.extra.map(n => ['+' + n, 'Extra: ' + n + ' (not used in the game yet)'])];
}
const lengthOf = (info, r) => info.seconds[clipOf(info, r)];
const loops = () => LOOPS.has(role);
const span = () => loops() ? lengthOf(entry.new, role) : Math.max(lengthOf(entry.new, role), lengthOf(entry.old, role));
function selectRole(next) {
  role = next; $('clip').value = next; time = 0;
  for (const side of Object.values(sides)) {
    side.mixer.stopAllAction();
    const clip = side.animations.find(a => a.name === clipOf(side.info, role));
    side.action = side.mixer.clipAction(clip); side.action.reset(); side.action.setLoop(THREE.LoopOnce, 1); side.action.clampWhenFinished = true;
    side.action.play(); side.action.paused = true;
  }
  const impact = entry.new.impact[role];
  $('blow').hidden = impact === undefined;
  tags(); pose();
}
function tags() {
  for (const [key, id, label] of [['old', 'tagOld', 'Old'], ['new', 'tagNew', 'New']]) {
    const info = entry[key], clip = clipOf(info, role);
    let text = `${(info.triangles[Math.min(lod, info.triangles.length - 1)]).toLocaleString('en')} triangles`;
    const same = r => role !== r && clip === info.clips[r];
    if (role.startsWith('+') && !info.extra.includes(role.slice(1))) text += '<br>has no such animation';
    else if (['attack_melee', 'attack_ranged', 'cast'].includes(role) && same('standing')) text += '<br>only stands still here';
    else if (['attack_melee', 'attack_ranged', 'cast'].includes(role) && (same('walking') || same('run') || /^Walk/.test(clip))) text += '<br>has no attack, only walks';
    $(id).innerHTML = `<b>${label}</b><br>${text}`;
    $(id).hidden = mode !== 'both' && mode !== key;
  }
}
function pose() {
  const cell = 0.25;
  for (const side of Object.values(sides)) {
    const length = lengthOf(side.info, role), t = loops() ? time % length : Math.min(time, length);
    side.action.enabled = true; side.action.paused = true; side.action.time = t; side.mixer.update(0);
    // The ground runs back under the walk at the game's own pace: a planted foot should stay on its line.
    const stride = side.info.stride[role];
    side.grid.position.z = stride ? -((time / length * stride * side.info.scale / UNITS_PER_METRE) % cell) : 0;
  }
  follow();
  $('timeline').max = span(); $('timeline').value = loops() ? time % span() : Math.min(time, span());
  $('readout').textContent = `${Number($('timeline').value).toFixed(2)} / ${span().toFixed(2)} s`;
}
function setPlaying(on) { playing = on; previous = undefined; $('play').textContent = on ? 'Pause' : 'Play'; }

// ---- camera
const VIEWS = {quarter: ['Three-quarter', [-0.6, 0.12, 1]], front: ['Front', [0, 0.06, 1]], side: ['Side', [-1, 0.06, 0]], quarter2: ['Other three-quarter', [0.6, 0.12, 1]], side2: ['Other side', [1, 0.06, 0]], back: ['Back', [0, 0.06, -1]]};
const FOCUS = {body: 'Body', head: 'Head', right: 'Right hand', left: 'Left hand', feet: 'Feet'};
const BONES = {head: ['B_Head', 'Head', 'Bip01_Head', 'mixamorigHead'], right: ['B_R_Hand', 'RightHand', 'Bip01_R_Hand', 'mixamorigRightHand'],
    left: ['B_L_Hand', 'LeftHand', 'Bip01_L_Hand', 'mixamorigLeftHand']};  // three.js drops the colon of 'mixamorig:Head'
// Close views follow the bone on each side, so both characters stay centred whatever their height or pose.
function follow() {
  dirty = true;
  for (const side of Object.values(sides)) {
    side.scene.position.set(0, 0, 0);
    const bone = (BONES[focus] || []).map(n => side.root?.getObjectByName(n)).find(Boolean);
    if (!bone) { side.scene.updateMatrixWorld(true); continue; }
    side.scene.updateMatrixWorld(true);
    const at = bone.getWorldPosition(new THREE.Vector3());
    side.scene.position.copy(controls.target0).sub(at); side.scene.updateMatrixWorld(true);
  }
}
// Taller of the two in their modelled pose, on the scale shown (every material's part: the head is often its own).
function tall() {
  let top = 0;
  for (const side of Object.values(sides)) for (const p of side.files[0].parts) if (p.step === 0) {
    p.mesh.geometry.computeBoundingBox(); top = Math.max(top, p.mesh.geometry.boundingBox.max.y * side.info.scale / UNITS_PER_METRE);
  }
  return top || 1.7;
}
function aim() {
  if (!ready) return;
  const height = tall(), target = new THREE.Vector3(0, height * 0.52, 0);
  let size = height * 1.25;
  if (focus === 'head') size = height * 0.36;
  if (focus === 'right' || focus === 'left') size = height * 0.26;
  if (focus === 'feet') { target.y = height * 0.12; size = height * 0.42; }
  const rect = $('stage').getBoundingClientRect(), aspect = rect.width / (mode === 'both' ? 2 : 1) / rect.height;
  const fit = focus === 'body' ? Math.max(size, height * 0.85 / aspect) : Math.max(size, size / aspect);
  controls.target.copy(target); controls.target0.copy(target);
  if (focus === 'head') controls.target.y += height * 0.04;
  camera.position.copy(controls.target).addScaledVector(new THREE.Vector3(...VIEWS[view][1]).normalize(), fit / 2 / Math.tan(camera.fov * Math.PI / 360));
  controls.update(); follow();
}
function resize() {
  dirty = true;
  const r = $('stage').getBoundingClientRect();
  renderer.setSize(r.width, r.height, false);
  camera.aspect = r.width / (mode === 'both' ? 2 : 1) / r.height; camera.updateProjectionMatrix();
}
new ResizeObserver(() => { resize(); }).observe($('stage'));

// ---- controls
function group(id, items, current, pick) {
  const box = $(id);
  for (const b of box.querySelectorAll('button')) b.remove();
  for (const [value, label, title] of items) {
    const b = document.createElement('button'); b.textContent = label; b.dataset.value = value; if (title) b.title = title;
    b.classList.toggle('on', value === current);
    b.onclick = () => { for (const o of box.querySelectorAll('button')) o.classList.toggle('on', o === b); pick(value); };
    box.append(b);
  }
}
function applyVisibility() {
  dirty = true;
  for (const side of Object.values(sides)) {
    if (!side.files) continue;
    for (const file of side.files) for (const p of file.parts) { p.mesh.visible = p.step === Math.min(lod, file.steps - 1); p.mesh.material.wireframe = $('wire').checked; }
    for (const h of side.held) h.visible = $('held').checked;
  }
}
async function setSkin(name) {
  const mine = serial; skin = name;
  try {
    await Promise.all(Object.values(sides).flatMap(s => s.files.map(f => f.dress(name))));
    if (mine === serial) applyVisibility();
  } catch (error) { fail(error); }
}
function fail(error) { $('error').hidden = false; $('error').textContent = 'Could not load.\n' + error.message; console.error(error); }

group('views', Object.entries(VIEWS).map(([k, v]) => [k, v[0]]), view, v => { view = v; aim(); });
group('focus', Object.entries(FOCUS), focus, v => { focus = v; aim(); });
group('lods', [[0, 'Near', 'The version seen up close'], [1, '1'], [2, '2'], [3, 'Far', 'The farthest version']], lod, v => { lod = v; applyVisibility(); tags(); });
group('modes', [['both', 'Both'], ['old', 'Old only'], ['new', 'New only']], mode, v => {
  mode = v; $('split').hidden = v !== 'both'; $('stage').classList.toggle('one', v !== 'both'); resize(); aim(); tags(); dirty = true; });
$('wire').onchange = applyVisibility; $('held').onchange = applyVisibility;
$('play').onclick = () => setPlaying(!playing);
$('clip').onchange = () => selectRole($('clip').value);
$('timeline').oninput = () => { setPlaying(false); time = Number($('timeline').value); pose(); };
$('blow').onclick = () => { setPlaying(false); time = entry.new.impact[role]; pose(); };

// ---- verdicts
function saveVerdicts() {
  try { localStorage.setItem(KEY, JSON.stringify(verdicts)); } catch { $('notice').textContent = 'This browser cannot save. Copy your verdicts before you close the page.'; }
  showVerdicts();
}
function showVerdicts() {
  const v = verdicts[entry.id] || {};
  for (const b of $('verdict').querySelectorAll('button')) b.classList.toggle('on', b.dataset.v === v.verdict);
  for (const b of $('nav').querySelectorAll('.c')) b.querySelector('.dot').className = 'dot ' + (verdicts[b.dataset.id]?.verdict || '');
  const given = DATA.filter(d => verdicts[d.id]?.verdict || verdicts[d.id]?.note);
  $('count').textContent = `${DATA.filter(d => verdicts[d.id]?.verdict).length} of ${DATA.length} judged. Saved in this browser.`;
  $('answers').value = given.map(d => `${d.name} (${d.id}): ${WORDS[verdicts[d.id].verdict] || 'no verdict yet'}${verdicts[d.id].note ? '. ' + verdicts[d.id].note.trim() : ''}`).join('\n');
}
for (const b of $('verdict').querySelectorAll('button')) b.onclick = () => {
  const v = verdicts[entry.id] ||= {}; v.verdict = v.verdict === b.dataset.v ? undefined : b.dataset.v; saveVerdicts(); };
$('note').oninput = () => { (verdicts[entry.id] ||= {}).note = $('note').value; saveVerdicts(); };
$('stamp').onclick = () => {
  const tier = entry.tiers.find(t => t.skin === skin);
  $('note').value = ($('note').value ? $('note').value.trimEnd() + ' ' : '') + `[${$('clip').selectedOptions[0].text} at ${Number($('timeline').value).toFixed(2)} s, ${tier.label}, detail ${lod}, ${VIEWS[view][0].toLowerCase()}] `;
  $('note').dispatchEvent(new Event('input')); $('note').focus();
};
$('copy').onclick = async () => {
  try { await navigator.clipboard.writeText($('answers').value); $('notice').textContent = 'Copied.'; }
  catch { $('answers').focus(); $('answers').select(); $('notice').textContent = 'Press Ctrl+C to copy.'; }
};

// ---- characters
async function show(id) {
  const next = DATA.find(d => d.id === id) || DATA[0], mine = ++serial;
  ready = false; document.body.dataset.ready = 'false'; entry = next; skin = next.tiers[0].skin;
  $('modelRevision').value = next.id; history.replaceState(null, '', '#' + next.id);
  for (const b of $('nav').querySelectorAll('.c')) { b.classList.toggle('on', b.dataset.id === next.id); if (b.dataset.id === next.id) b.scrollIntoView({block: 'nearest'}); }
  $('name').textContent = next.name; $('vname').textContent = 'the ' + next.name; $('look').textContent = next.look;
  $('note').value = verdicts[next.id]?.note || ''; showVerdicts();
  group('tiers', next.tiers.map((t, i) => [t.skin, String(i + 1), t.label]), skin, setSkin);
  $('clip').replaceChildren(...roleList().map(([value, label]) => new Option(label, value)));
  $('pics').replaceChildren(...next.pictures.map(([url, text]) => {
    const a = document.createElement('a'), img = document.createElement('img'), s = document.createElement('span');
    a.href = url; a.target = '_blank'; a.rel = 'noopener'; img.src = url; img.alt = text; img.loading = 'lazy'; s.textContent = text; a.append(img, s); return a; }));
  $('error').hidden = false; $('error').textContent = `Loading the ${next.name}…`;
  try {
    const loaded = await Promise.all([loadSide(next.old), loadSide(next.new)]);
    if (mine !== serial) { for (const l of loaded) release({...l, scene: new THREE.Scene()}); return; }
    ['old', 'new'].forEach((key, i) => { release(sides[key]); Object.assign(sides[key], loaded[i]); sides[key].scene.add(loaded[i].root); });
    ready = true; applyVisibility(); selectRole(roleList().some(([r]) => r === role) ? role : 'standing');
    for (const s of Object.values(sides)) s.root.updateMatrixWorld(true);
    resize(); aim(); $('error').hidden = true; document.body.dataset.ready = 'true';
  } catch (error) { if (mine === serial) fail(error); }
}
for (const d of DATA) {
  const b = document.createElement('button'); b.className = 'c'; b.dataset.id = d.id;
  const label = document.createElement('span'), world = document.createElement('small'), dot = document.createElement('i');
  label.textContent = d.name; world.textContent = d.world; label.append(world); dot.className = 'dot'; b.append(label, dot);
  b.onclick = () => show(d.id); $('nav').append(b);
  $('modelRevision').add(new Option(d.name, d.id));
}
$('modelRevision').onchange = () => show($('modelRevision').value);
addEventListener('hashchange', () => { if (location.hash.slice(1) !== entry.id) show(location.hash.slice(1)); });
addEventListener('keydown', e => {
  if (/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) return;
  if (e.code === 'Space') { e.preventDefault(); setPlaying(!playing); }
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); const i = DATA.indexOf(entry) + (e.key === 'ArrowDown' ? 1 : -1); show(DATA[(i + DATA.length) % DATA.length].id); }
});

function draw(now) {
  requestAnimationFrame(draw);
  if (!ready) return;
  if (playing) {
    const dt = previous === undefined ? 0 : Math.min((now - previous) / 1000, 0.1) * Number($('speed').value);
    time += dt; if (!loops() && time > span() + 0.8) time = 0;     // one-shot actions hold their last pose for a moment
    pose();
  }
  previous = now; controls.update();
  if (!dirty) return;
  dirty = false;
  const r = $('stage').getBoundingClientRect(), half = Math.floor(r.width / 2);
  const areas = mode === 'both' ? [['old', 0, half], ['new', half, r.width - half]] : [[mode, 0, r.width]];
  for (const [key, x, width] of areas) { renderer.setViewport(x, 0, width, r.height); renderer.setScissor(x, 0, width, r.height); renderer.render(sides[key].scene, camera); }
}
requestAnimationFrame(draw);
window.viewer = {show, selectRole, setPlaying, setTime(t) { setPlaying(false); time = t; pose(); }, setSkin, click(id, value) { for (const b of $(id).querySelectorAll('button')) if (b.dataset.value === String(value)) b.click(); }};
show(location.hash.slice(1));
