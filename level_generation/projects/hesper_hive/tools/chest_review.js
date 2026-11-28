import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";

const data = JSON.parse(document.getElementById("chest-data").textContent);
const get = id => document.getElementById(id);
const stage = get("stage");
const poster = get("poster");
const canvas = get("model");
const models = new Map();
const loader = new GLTFLoader();
let renderer, camera, scene, controls, active, selected, frame = 0;
globalThis.hesperChestFiles = {};

function draw() {
  if (!renderer || !active) return;
  renderer.render(scene, camera);
}

function resize() {
  if (!renderer) return;
  camera.aspect = stage.clientWidth / stage.clientHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(stage.clientWidth, stage.clientHeight, false);
  draw();
}

function resetCamera() {
  if (!active) return;
  const {center, radius} = active;
  const halfFov = THREE.MathUtils.degToRad(camera.fov / 2);
  const distance = radius / Math.sin(Math.min(halfFov, Math.atan(Math.tan(halfFov) * camera.aspect)));
  controls.target.copy(center);
  camera.position.copy(center).addScaledVector(new THREE.Vector3(.70, .53, 1.45).normalize(), distance * .87);
  controls.minDistance = radius * .50;
  controls.maxDistance = radius * 7;
  camera.near = radius / 90;
  camera.far = radius * 40;
  camera.updateProjectionMatrix();
  controls.update();
}

function setup() {
  renderer = new THREE.WebGLRenderer({canvas, alpha: true, antialias: true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  scene = new THREE.Scene();
  const room = new RoomEnvironment();
  const generator = new THREE.PMREMGenerator(renderer);
  scene.environment = generator.fromScene(room, .04).texture;
  scene.environmentIntensity = .6;
  generator.dispose();
  room.dispose();
  const key = new THREE.DirectionalLight(0xffdfbf, 2.35);
  key.position.set(-2, 3, 4);
  const rim = new THREE.DirectionalLight(0xc8acff, 1.5);
  rim.position.set(3, 1.8, -3);
  scene.add(key, rim, new THREE.HemisphereLight(0xe1dcef, 0x9c3734, .62));
  camera = new THREE.PerspectiveCamera(32, 1, .01, 100);
  controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.maxPolarAngle = Math.PI * .91;
  controls.addEventListener("change", draw);
  new ResizeObserver(resize).observe(stage);
  resize();
}

async function loadPart(name) {
  await new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = "parts/" + name + ".js";
    script.onload = resolve;
    script.onerror = () => reject(new Error("Missing model part: " + name));
    document.head.appendChild(script);
  });
  const encoded = globalThis.hesperChestFiles[name];
  const bytes = Uint8Array.fromBase64 ? Uint8Array.fromBase64(encoded) :
    new Uint8Array(await (await fetch("data:application/octet-stream;base64," + encoded)).arrayBuffer());
  delete globalThis.hesperChestFiles[name];
  return loader.parseAsync(bytes.buffer, "");
}

async function loadModel(design) {
  const parts = await Promise.all(design.parts.map(loadPart));
  const root = new THREE.Group();
  const hinges = [];
  for (const gltf of parts) {
    root.add(gltf.scene);
    const clip = THREE.AnimationClip.findByName(gltf.animations, "open");
    if (clip) {
      const mixer = new THREE.AnimationMixer(gltf.scene);
      const action = mixer.clipAction(clip);
      action.setLoop(THREE.LoopOnce, 1);
      action.clampWhenFinished = true;
      action.play().paused = true;
      hinges.push({mixer, action, duration: clip.duration});
    }
  }
  if (hinges.length !== design.parts.length - 1) throw new Error("A chest opening clip is missing");
  const box = new THREE.Box3().setFromObject(root, true);
  const sphere = box.getBoundingSphere(new THREE.Sphere());
  let core;
  if (design.core) {
    const [r, g, b] = design.core.color;
    const color = new THREE.Color(r / 255, g / 255, b / 255);
    // Native decoration lights use unit diffuse irradiance. Three's Lambert term divides by pi.
    core = new THREE.PointLight(color, Math.PI * 1.35 * 208 / 255, design.core.radius, 0);
    core.position.y = design.core.height;
    root.add(core);
  }
  const duration = Math.max(...hinges.map(hinge => hinge.duration));
  return {root, hinges, core, duration, center: sphere.center, radius: sphere.radius, fraction: 0};
}

function pose(fraction) {
  active.fraction = fraction;
  for (const {mixer, action, duration} of active.hinges) {
    action.time = duration * fraction;
    mixer.update(0);
  }
  draw();
}

function setLid(open, animate) {
  cancelAnimationFrame(frame);
  const goal = open ? 1 : 0;
  document.querySelectorAll("[data-pose]").forEach(button => button.setAttribute("aria-pressed", String(Number(button.dataset.pose) === goal)));
  if (!active) {
    const state = open ? "open" : "closed";
    const unlit = data[selected].core && get("model-core").getAttribute("aria-pressed") === "false";
    poster.src = data[selected].stills[unlit ? state + "_unlit" : state];
    poster.alt = data[selected].title + ", " + state + (unlit ? ", core light off" : "");
    return;
  }
  const start = active.fraction;
  const length = Math.abs(goal - start) * active.duration * 1000;
  if (!animate || length < 1 || matchMedia("(prefers-reduced-motion: reduce)").matches) return pose(goal);
  const origin = performance.now();
  function tick(now) {
    const t = Math.min(1, (now - origin) / length);
    pose(start + (goal - start) * t);
    if (t < 1) frame = requestAnimationFrame(tick);
  }
  frame = requestAnimationFrame(tick);
}

function photograph() {
  const shot = data[selected].locations[Number(get("location").value)];
  for (const option of get("photo-state").options) option.text = shot.views[option.value][1];
  const state = get("photo-state").value;
  const earlier = shot.views[state + "_unlit"];
  get("core-compare").hidden = !earlier;
  const [image, label] = earlier && !get("core-light").checked ? earlier : shot.views[state];
  get("photo").src = image;
  get("photo").alt = shot.name + " · " + label;
  get("photo-link").href = image;
}

async function select(key) {
  const design = data[key];
  selected = key;
  cancelAnimationFrame(frame);
  if (active) scene.remove(active.root);
  active = undefined;
  get("model-core").hidden = !design.core;
  get("model-core").setAttribute("aria-pressed", "true");
  canvas.hidden = true;
  poster.hidden = false;
  setLid(false, false);
  get("concept").src = design.concept;
  get("concept").alt = design.title + " concept, closed on the left and open on the right";
  get("status").textContent = "Loading the 3D model…";
  document.querySelectorAll("[data-design]").forEach(button => button.setAttribute("aria-pressed", String(button.dataset.design === key)));
  get("title").textContent = design.title;
  get("description").textContent = design.description;
  get("material").textContent = design.material;
  get("coverage").textContent = design.coverage;
  get("triangles").textContent = design.triangles;
  get("placement").textContent = design.placement;
  get("inspection").textContent = design.inspection;
  get("location").replaceChildren(...design.locations.map((shot, i) => new Option(shot.name, i)));
  photograph();
  try {
    if (!renderer) setup();
    if (!models.has(key)) models.set(key, loadModel(design));
    const model = await models.get(key);
    if (key !== selected) return;
    active = model;
    if (model.core) model.core.visible = get("model-core").getAttribute("aria-pressed") === "true";
    scene.add(model.root);
    canvas.hidden = false;
    poster.hidden = true;
    resize();
    resetCamera();
    setLid(get("opened").getAttribute("aria-pressed") === "true", false);
    get("status").textContent = "";
  } catch (error) {
    if (key !== selected) return;
    get("status").textContent = "Showing stills. WebGL is unavailable.";
    console.error(error);
  }
}

document.querySelectorAll("[data-design]").forEach(button => button.addEventListener("click", () => select(button.dataset.design)));
document.querySelectorAll("[data-pose]").forEach(button => button.addEventListener("click", () => setLid(button.dataset.pose === "1", true)));
get("reset").addEventListener("click", resetCamera);
get("model-core").addEventListener("click", () => {
  const on = get("model-core").getAttribute("aria-pressed") === "false";
  get("model-core").setAttribute("aria-pressed", String(on));
  if (active?.core) {
    active.core.visible = on;
    draw();
  } else {
    setLid(get("opened").getAttribute("aria-pressed") === "true", false);
  }
});
get("location").addEventListener("change", photograph);
get("photo-state").addEventListener("change", photograph);
get("core-light").addEventListener("change", photograph);
canvas.addEventListener("keydown", event => {
  if (!active) return;
  const offset = camera.position.clone().sub(controls.target);
  const orbit = new THREE.Spherical().setFromVector3(offset);
  switch (event.key) {
    case "ArrowLeft": orbit.theta -= .15; break;
    case "ArrowRight": orbit.theta += .15; break;
    case "ArrowUp": orbit.phi = Math.max(.02, orbit.phi - .14); break;
    case "ArrowDown": orbit.phi = Math.min(controls.maxPolarAngle, orbit.phi + .14); break;
    case "+": case "=": orbit.radius = Math.max(controls.minDistance, orbit.radius * .85); break;
    case "-": orbit.radius = Math.min(controls.maxDistance, orbit.radius / .85); break;
    default: return;
  }
  event.preventDefault();
  camera.position.copy(controls.target).add(offset.setFromSpherical(orbit));
  controls.update();
});
select("spoils");
