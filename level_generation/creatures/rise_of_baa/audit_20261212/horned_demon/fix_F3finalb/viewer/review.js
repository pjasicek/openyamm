import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';

const $ = id => document.getElementById(id);
const stage = $('stage'), canvas = $('model'), marks = $('marks');
let manifest, selectedModel, model, mixer, action, skeleton, current, time = 0, playing = false, ready = false;
let loadSerial = 0;
let view = 'front', boxes = [], drawing = false, drawingStart, previousTick;
const storageKey = 'openyamm:mm6-natm-claude:notes';
let notes;
try { notes = JSON.parse(localStorage.getItem(storageKey) || '[]'); if (!Array.isArray(notes)) notes = []; }
catch { notes = []; }
const renderer = new THREE.WebGLRenderer({canvas, antialias: true, preserveDrawingBuffer: true});
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.15;
const scene = new THREE.Scene();
scene.background = new THREE.Color('#595c60');
scene.add(new THREE.HemisphereLight(0xf2f5ff, 0x53534c, 1.5));
// Environment for reflections (the game's models reflect its environment cubemap; without one, metal reads black):
// a sky/ground gradient sphere and one bright panel, prefiltered by PMREM.
{
  const pmrem = new THREE.PMREMGenerator(renderer), envScene = new THREE.Scene();
  const sphere = new THREE.SphereGeometry(10, 32, 16), p = sphere.attributes.position, colours = [];
  const low = new THREE.Color(0x2e2a24), high = new THREE.Color(0xd4dceb);
  for (let i = 0; i < p.count; i++) {
    const c = new THREE.Color().lerpColors(low, high, Math.min(1, Math.max(0, p.getY(i) / 10 * 0.8 + 0.45)));
    colours.push(c.r, c.g, c.b);
  }
  sphere.setAttribute('color', new THREE.Float32BufferAttribute(colours, 3));
  envScene.add(new THREE.Mesh(sphere, new THREE.MeshBasicMaterial({side: THREE.BackSide, vertexColors: true})));
  const panel = new THREE.Mesh(new THREE.PlaneGeometry(7, 3), new THREE.MeshBasicMaterial({color: new THREE.Color(4, 4, 3.8)}));
  panel.position.set(3, 6, 5); panel.lookAt(0, 0, 0); envScene.add(panel);
  scene.environment = pmrem.fromScene(envScene, 0.03).texture;
  scene.environmentIntensity = 0.6;
}
for (const [position, power] of [[[3, 4, 4], 3], [[-4, 2, 1], 1.3], [[1, 3, -3], 2]]) {
  const light = new THREE.DirectionalLight(0xffffff, power);
  light.position.set(...position); scene.add(light);
}
const grid = new THREE.GridHelper(5, 20, 0x959ba3, 0x70777f);
grid.material.opacity = 0.3; grid.material.transparent = true; scene.add(grid);
const camera = new THREE.PerspectiveCamera(35, 1, 0.01, 100);
const controls = new OrbitControls(camera, canvas);
controls.enableDamping = false; controls.minDistance = 0.02; controls.maxDistance = 12;
controls.addEventListener('start', () => { view = 'orbit'; clearMarks(); });
controls.addEventListener('change', () => { if (ready) updateUI(); });
const views = {front:[0,0,1], right:[-1,0,0], left:[1,0,0], back:[0,0,-1], quarter:[-0.7,0,1], rear:[-0.7,0,-1]};
const focuses = {body:[0,1.3,0,5.4], head:[0,2.1,0.2,1.2], arms:[0,1.45,0,2.6], shoulders:[0,1.9,0.05,1.6], skirt:[0,0.7,0,2.8], feet:[0,0.25,0.1,1.6]};
function cameraView(name = view, focus = $('focus').value) {
  view = views[name] ? name : 'front';
  const [x,y,z,distance] = focuses[focus] || focuses.body;
  controls.target.set(x,y,z);
  camera.position.copy(controls.target).add(new THREE.Vector3(...views[view]).normalize().multiplyScalar(distance));
  controls.update(); clearMarks();
  for (const b of $('views').querySelectorAll('button')) b.classList.toggle('active', b.dataset.view === view);
  updateUI();
}
cameraView();
new ResizeObserver(() => {
  const r = stage.getBoundingClientRect();
  renderer.setSize(r.width, r.height, false); camera.aspect = r.width / r.height; camera.updateProjectionMatrix();
}).observe(stage);
function fps() { return Number($('fps').value); }
function pause() { playing = false; $('play').textContent = 'Play'; }
function clearMarks() { boxes = []; marks.replaceChildren(); }
function drawMarks() {
  marks.replaceChildren();
  for (const box of boxes) {
    const rect = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    for (const [key,value] of Object.entries({x:box[0]*100+'%', y:box[1]*100+'%', width:box[2]*100+'%', height:box[3]*100+'%', fill:'none', stroke:'#ff3737', 'stroke-width':'4'})) rect.setAttribute(key,value);
    marks.append(rect);
  }
}
function state() {
  return {revision:selectedModel.revision, model_id:selectedModel.id, model_sha256:selectedModel.sha256, clip: current, time_seconds: Number(time.toFixed(6)), frame: Math.round(time*fps()), fps:fps(), view, focus:$('focus').value, camera:camera.position.toArray(), target:controls.target.toArray(), highlights:boxes.map(b => b.map(n => Number(n.toFixed(4)))), note:$('note').value};
}
function link(s = state()) { return location.href.split('#')[0] + '#' + encodeURIComponent(JSON.stringify(s)); }
function feedback(s = state()) { return `Horned Demon · ${s.revision}\n${s.clip} · frame ${s.frame} at ${s.fps} fps · ${s.time_seconds.toFixed(6)} s · ${s.view} / ${s.focus}\n${s.note || 'Describe the problem here.'}\n${link(s)}`; }
async function restore(s) {
  if (!s || typeof s !== 'object' || !manifest.clips[s.clip]) return;
  const version=manifest.models.find(m=>m.sha256===s.model_sha256);
  if (version && version.id!==selectedModel?.id) await loadModel(version.id);
  if (!ready) return;
  if (s.model_sha256 && !version) $('notice').textContent='This link refers to a different model revision. Check the selected model before comparing.';
  if ([48,192].includes(s.fps)) $('fps').value = s.fps;
  if (focuses[s.focus]) $('focus').value = s.focus;
  selectClip(s.clip);
  seek(Number(s.time_seconds) || 0);
  cameraView(s.view, s.focus);
  if (Array.isArray(s.camera) && Array.isArray(s.target) && s.camera.length===3 && s.target.length===3 && [...s.camera,...s.target].every(Number.isFinite)) {
    camera.position.fromArray(s.camera); controls.target.fromArray(s.target); controls.update();
    view = views[s.view] ? s.view : 'orbit';
  }
  boxes = Array.isArray(s.highlights) ? s.highlights.filter(b => Array.isArray(b) && b.length===4 && b.every(n => Number.isFinite(n) && n>=0 && n<=1)) : [];
  $('note').value = typeof s.note === 'string' ? s.note : ''; drawMarks(); updateUI();
}
function seek(value, stop = true) {
  if (!ready || !Number.isFinite(value)) return;
  if (stop) pause();
  time = Math.min(manifest.clips[current].duration, Math.max(0,value));
  // Scrub the action directly: endpoint must remain the exact endpoint, including loop clips.
  action.enabled = true; action.paused = true; action.time = time; mixer.update(0);
  model.updateMatrixWorld(true); updateUI();
}
function selectClip(name) {
  if (!ready || !manifest.clips[name]) return;
  pause(); clearMarks(); current = name; $('clip').value = name;
  mixer.stopAllAction();
  const clip = model.animations.find(c => c.name === name);
  if (!clip) throw new Error('Missing animation: ' + name);
  action = mixer.clipAction(clip); action.reset(); action.setLoop(THREE.LoopOnce,1); action.clampWhenFinished = true; action.play(); action.paused = true;
  const info = manifest.clips[name]; $('loop').checked = info.mode === 'loop';
  $('provenance').textContent = info.provenance;
  $('anchors').replaceChildren();
  for (const a of info.anchors) {
    const b = document.createElement('button'); b.textContent = a.label; b.title = `${a.time.toFixed(3)} s · ${a.phase}`;
    b.onclick = () => { clearMarks(); seek(a.time); }; $('anchors').append(b);
  }
  seek(0);
}
let nativeKey = '';
function updateNative() {
  const info = manifest.clips[current];
  if (!info.anchors.length) {
    $('native').hidden = true; $('nativeView').hidden = true; $('nativeViewLabel').hidden = true;
    $('nativeCaption').textContent = 'Meshy preset. No native running animation and no claimed sprite-frame correspondence.'; nativeKey = ''; return;
  }
  const anchor = [...info.anchors].reverse().find(a => a.time <= time + 1e-6) || info.anchors[0];
  const key = current + ':' + anchor.label;
  if (key !== nativeKey) {
    const selected = Number($('nativeView').value) || 0;
    $('nativeView').replaceChildren();
    const names = ['Front','¾ front','Right profile','¾ back','Back'];
    anchor.source_images.forEach((image,i) => $('nativeView').add(new Option(names[i] || 'View '+i, i)));
    $('nativeView').value = String(Math.min(selected, anchor.source_images.length-1)); nativeKey = key;
  }
  $('native').src = anchor.source_images[Number($('nativeView').value) || 0];
  $('native').hidden = false; $('nativeView').hidden = anchor.source_images.length===1; $('nativeViewLabel').hidden = $('nativeView').hidden;
  $('nativeCaption').textContent = `${anchor.label} · ${anchor.time.toFixed(3)} s · ${anchor.phase}${anchor.source_images.length===1 ? ' · Only a genuine front sprite exists.' : ''}`;
}
function updateUI() {
  if (!ready) return;
  const duration = manifest.clips[current].duration, count = Math.round(duration*fps()), frame = Math.round(time*fps());
  $('timeline').max = count; $('timeline').value = frame; $('frame').max = count; $('frame').value = frame;
  $('time').max = duration; $('time').value = Number(time.toFixed(6));
  $('readout').textContent = `Frame ${frame} / ${count} at ${fps()} fps · ${time.toFixed(6)} / ${duration.toFixed(6)} s`;
  $('badge').textContent = `${selectedModel.label}\n${manifest.clips[current].label} · ${time.toFixed(6)} s · frame ${frame} @ ${fps()} fps`;
  $('feedbackText').value = feedback(); updateNative();
  document.body.dataset.ready = 'true';
  window.reviewState = {...state(), playing, duration};
}
$('clip').onchange = () => selectClip($('clip').value);
$('nativeView').onchange = updateNative;
$('play').onclick = () => {
  if (playing) pause(); else { clearMarks(); if (time >= manifest.clips[current].duration) seek(0); playing = true; previousTick = undefined; $('play').textContent = 'Pause'; }
  updateUI();
};
$('restart').onclick = () => { clearMarks(); seek(0); };
$('end').onclick = () => { clearMarks(); seek(manifest.clips[current].duration); };
function step(delta) { clearMarks(); seek((Math.round(time*fps())+delta)/fps()); }
$('prev').onclick = () => step(-1); $('next').onclick = () => step(1);
$('timeline').oninput = () => { clearMarks(); seek(Number($('timeline').value)/fps()); };
$('frame').onchange = () => { clearMarks(); seek(Number($('frame').value)/fps()); };
$('time').onchange = () => { clearMarks(); seek(Number($('time').value)); };
$('fps').onchange = updateUI;
$('focus').onchange = () => cameraView(view);
for (const b of $('views').querySelectorAll('button')) b.onclick = () => { cameraView(b.dataset.view); updateUI(); };
$('skeleton').onchange = () => { if (skeleton) skeleton.visible = $('skeleton').checked; };
$('wire').onchange = () => { if (model) model.traverse(o => { if (o.isMesh) for (const m of (Array.isArray(o.material)?o.material:[o.material])) m.wireframe = $('wire').checked; }); };
document.addEventListener('keydown', e => {
  if (!ready || /INPUT|TEXTAREA|SELECT|BUTTON/.test(document.activeElement.tagName)) return;
  if (e.code==='Space') { e.preventDefault(); $('play').click(); }
  if (['ArrowLeft','ArrowRight'].includes(e.key)) { e.preventDefault(); step((e.key==='ArrowLeft'?-1:1)*(e.shiftKey?6:1)); }
});
$('mark').onclick = () => { pause(); drawing = !drawing; marks.classList.toggle('drawing',drawing); $('mark').classList.toggle('active',drawing); $('mark').textContent = drawing ? 'Done highlighting' : 'Highlight area'; updateUI(); };
$('clear').onclick = () => { clearMarks(); updateUI(); };
function point(e) { const r = marks.getBoundingClientRect(); return [Math.max(0,Math.min(1,(e.clientX-r.left)/r.width)),Math.max(0,Math.min(1,(e.clientY-r.top)/r.height))]; }
marks.onpointerdown = e => { if (!drawing) return; drawingStart = point(e); boxes.push([...drawingStart,0,0]); marks.setPointerCapture(e.pointerId); };
marks.onpointermove = e => { if (!drawingStart) return; const p=point(e); boxes[boxes.length-1]=[Math.min(p[0],drawingStart[0]),Math.min(p[1],drawingStart[1]),Math.abs(p[0]-drawingStart[0]),Math.abs(p[1]-drawingStart[1])]; drawMarks(); };
marks.onpointerup = () => { drawingStart = null; boxes = boxes.filter(b => b[2]>.003 && b[3]>.003); drawMarks(); updateUI(); };
marks.onpointercancel = marks.onpointerup;
$('note').oninput = updateUI;
async function copy(text) {
  $('feedbackText').value = text;
  try { await navigator.clipboard.writeText(text); $('notice').textContent = 'Copied. Paste this into the chat.'; }
  catch { $('feedbackText').focus(); $('feedbackText').select(); $('notice').textContent = 'Select the text below and copy it with Ctrl+C.'; }
}
$('copy').onclick = () => copy(feedback());
function showNotes() {
  $('saved').replaceChildren();
  notes.forEach((n,i) => {
    const b = document.createElement('button'); b.textContent = `${i+1}. ${n.clip} · ${n.time_seconds.toFixed(3)} s · ${n.note || 'Marked frame'}`;
    b.onclick = () => restore(n); $('saved').append(b);
  });
}
$('save').onclick = () => {
  const n = state(); notes.push(n);
  try { localStorage.setItem(storageKey,JSON.stringify(notes)); $('notice').textContent = 'Note saved in this browser.'; }
  catch { $('notice').textContent = 'Browser storage unavailable. Download or copy notes before closing.'; }
  showNotes();
};
function download(blob,name) { const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name; a.click(); setTimeout(()=>URL.revokeObjectURL(a.href),1000); }
$('download').onclick = () => download(new Blob([JSON.stringify({creature:'mm7:m274-texpass',revision:manifest.revision,notes},null,2)],{type:'application/json'}),'mm7_m274_texpass_claude_frame_feedback.json');
$('copyAll').onclick = () => copy(notes.map(n=>feedback(n)).join('\n\n'));
$('screenshot').onclick = () => {
  renderer.render(scene,camera);
  const shot=document.createElement('canvas'); shot.width=canvas.width; shot.height=canvas.height;
  const ctx=shot.getContext('2d'); ctx.drawImage(canvas,0,0); ctx.strokeStyle='#ff3737'; ctx.lineWidth=4*renderer.getPixelRatio();
  for (const [x,y,w,h] of boxes) ctx.strokeRect(x*shot.width,y*shot.height,w*shot.width,h*shot.height);
  const scale=renderer.getPixelRatio(); ctx.fillStyle='#111a'; ctx.fillRect(0,shot.height-50*scale,shot.width,50*scale); ctx.fillStyle='#fff'; ctx.font=`${14*scale}px monospace`;
  ctx.fillText(`Horned Demon · ${current} · frame ${Math.round(time*fps())} @ ${fps()} fps · ${time.toFixed(6)} s`,12*scale,shot.height-28*scale);
  ctx.fillText(`${selectedModel.revision} · ${view} / ${$('focus').value}`,12*scale,shot.height-9*scale);
  shot.toBlob(blob=>{if(blob)download(blob,`barbarian_${current}_${time.toFixed(6)}s.png`);},'image/png');
};
function tick(now) {
  if (ready && playing) {
    const dt=previousTick===undefined?0:Math.min((now-previousTick)/1000,0.1), duration=manifest.clips[current].duration;
    let next=time+dt*Number($('speed').value);
    if (next>=duration) { if ($('loop').checked && duration>0) next%=duration; else {next=duration;pause();} }
    seek(next,false);
  }
  previousTick=now; controls.update(); renderer.render(scene,camera); requestAnimationFrame(tick);
}
requestAnimationFrame(tick);
function disposeModel(root) {
  const textures=new Set(),materials=new Set(),geometries=new Set();
  root.traverse(o=>{if(o.isMesh){geometries.add(o.geometry);for(const m of(Array.isArray(o.material)?o.material:[o.material])){materials.add(m);for(const value of Object.values(m))if(value?.isTexture)textures.add(value);}}});
  for(const t of textures)t.dispose();for(const m of materials)m.dispose();for(const g of geometries)g.dispose();
}
async function loadModel(id, pose = null) {
  const info=manifest.models.find(m=>m.id===id);
  if(!info)throw new Error('Unknown model revision: '+id);
  const serial=++loadSerial;
  pause();ready=false;document.body.dataset.ready='false';$('feedbackControls').disabled=true;
  for(const key of ['clip','play','restart','prev','next','timeline','frame','time','end'])$(key).disabled=true;
  $('error').hidden=false;$('error').textContent='Loading '+info.label+'…';
  const gltf=await new GLTFLoader().loadAsync(info.url);
  if(serial!==loadSerial){disposeModel(gltf.scene);return;}
  for(const [name,c] of Object.entries(manifest.clips)){
    const clip=gltf.animations.find(a=>a.name===name);
    if(!clip||Math.abs(clip.duration-c.duration)>1e-5){disposeModel(gltf.scene);throw new Error('Missing animation or incorrect duration: '+name);}
  }
  if(model){mixer.stopAllAction();mixer.uncacheRoot(model);scene.remove(model);disposeModel(model);}
  if(skeleton){scene.remove(skeleton);skeleton.geometry.dispose();skeleton.material.dispose();}
  selectedModel=info;$('modelRevision').value=id;
  model=gltf.scene;model.animations=gltf.animations;scene.add(model);mixer=new THREE.AnimationMixer(model);
  skeleton=new THREE.SkeletonHelper(model);skeleton.visible=$('skeleton').checked;skeleton.material.depthTest=false;skeleton.renderOrder=10;scene.add(skeleton);
  ready=true;$('feedbackControls').disabled=false;for(const key of ['clip','play','restart','prev','next','timeline','frame','time','end'])$(key).disabled=false;
  selectClip(pose?.clip||manifest.default_clip);
  if(pose){seek(pose.time_seconds);boxes=pose.highlights||[];drawMarks();}
  $('wire').dispatchEvent(new Event('change'));$('error').hidden=true;updateUI();
}
$('modelRevision').onchange=async()=>{
  const pose=ready?state():null;
  try{await loadModel($('modelRevision').value,pose);}catch(error){$('error').hidden=false;$('error').textContent='Cannot load model revision.\n'+error.message;console.error(error);}
};
try {
  const response=await fetch('manifest.json'); if(!response.ok)throw new Error('Cannot load manifest: '+response.status);
  manifest=await response.json();
  for(const [name,info] of Object.entries(manifest.clips)) {
    $('clip').add(new Option(info.label,name));
  }
  for(const info of manifest.models)$('modelRevision').add(new Option(info.label,info.id));
  let initialPose;
  if(location.hash){try{initialPose=JSON.parse(decodeURIComponent(location.hash.slice(1)));}catch{$('notice').textContent='This saved frame link could not be read.';}}
  const initialVersion=manifest.models.find(m=>m.sha256===initialPose?.model_sha256);
  const requested=new URLSearchParams(location.search).get('model');
  await loadModel(initialVersion?.id||(manifest.models.some(m=>m.id===requested)?requested:manifest.default_model));
  if(initialPose)await restore(initialPose);
  window.addEventListener('hashchange',async()=>{try{await restore(JSON.parse(decodeURIComponent(location.hash.slice(1))));}catch{$('notice').textContent='Invalid saved frame link.';}});
  showNotes();
  const feedbackResponse=await fetch(manifest.feedback); if(!feedbackResponse.ok)throw new Error('Cannot load reported findings');
  const reported=await feedbackResponse.json();
  for(const f of reported.findings) {
    const item=document.createElement('li'); item.textContent=`${f.id} · ${f.region}: ${f.observed} `;
    for(const [i,image] of f.evidence.entries()) {const a=document.createElement('a');a.href=image;a.target='_blank';a.rel='noopener';a.textContent=`Screenshot ${i+1} `;item.append(a);} $('issues').append(item);
  }
} catch(error) { $('error').hidden=false; $('error').textContent='Viewer could not load.\n'+error.message; document.body.dataset.ready='false'; console.error(error); }
