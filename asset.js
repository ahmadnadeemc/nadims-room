// One object on a turntable-style stage, sharing the room viewer's geometry builder.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { geometry } from './scene.js';

const $ = s => document.querySelector(s);
const host = $('#view');
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
host.append(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color('#2a2d34');
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const camera = new THREE.PerspectiveCamera(30, 1, 0.5, 400);
camera.up.set(0, 0, 1);
const controls = new OrbitControls(camera, renderer.domElement);
controls.minDistance = 2.5;
const sun = new THREE.DirectionalLight(0xffffff, 0.8); sun.position.set(-8, -12, 18); scene.add(sun);

const data = await (await fetch('assets/iphone.json')).json();
$('#title').textContent = data.title;

const loader = new THREE.TextureLoader();
const materials = new Map();
function material(name) {
  if (materials.has(name)) return materials.get(name);
  const s = data.materials[name];
  let map = null;
  if (s.tex) { map = loader.load(`tex/${s.tex}.png`, draw); map.colorSpace = THREE.SRGBColorSpace; map.anisotropy = 8; }
  const m = s.pane
    ? new THREE.MeshPhysicalMaterial({ color: s.color, roughness: 0.02, transparent: true, opacity: 0.07, depthWrite: false, side: THREE.DoubleSide })
    : s.unlit
    ? new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide, toneMapped: false })
    : new THREE.MeshPhysicalMaterial({ color: s.color, map, roughness: s.rough, metalness: s.metal, side: THREE.DoubleSide,
      clearcoat: s.rough < 0.1 && s.env === undefined ? 1 : 0, envMapIntensity: s.env ?? 0.9,
      specularIntensity: s.spec === undefined ? 1 : s.spec });
  if (s.pane) m.envMapIntensity = 0.5;
  if (s.env !== undefined) m.envMap = scene.environment;   // strength only applies to a material's own map
  materials.set(name, m);
  return m;
}

const groups = {};
const bins = new Map();
for (const p of data.parts) {
  const key = `${p.layer}|${p.mat}`;
  if (!bins.has(key)) bins.set(key, { p, geos: [] });
  bins.get(key).geos.push(geometry(p, data.materials[p.mat]));
}
for (const { p, geos } of bins.values()) {
  const mesh = new THREE.Mesh(geos.length > 1 ? mergeGeometries(geos, false) : geos[0], material(p.mat));
  mesh.userData.mat = p.mat;
  (groups[p.layer] ||= []).push(mesh);
  scene.add(mesh);
}
// copies of the phone in other places, some in another finish
for (const inst of data.instances || []) {
  const place = new THREE.Matrix4().set(...inst.r.flatMap((row, i) => [...row, inst.t[i]]), 0, 0, 0, 1);
  for (const source of groups.iphone) {
    let look = source.material;
    const colour = inst.finish && data.finishes[inst.finish][source.userData.mat];
    if (colour) { look = look.clone(); look.color.set(colour); }
    const mesh = new THREE.Mesh(source.geometry.clone().applyMatrix4(place), look);
    (groups[inst.layer] ||= []).push(mesh);
    scene.add(mesh);
  }
}

function show(view, button) {
  for (const [layer, meshes] of Object.entries(groups)) {
    const hidden = view.hide.includes(`layer:${layer}`) || layer.startsWith('bg_');
    meshes.forEach(m => { m.visible = !hidden; });
  }
  camera.position.set(...view.pos);
  controls.target.set(...view.target);
  const aspect = host.clientWidth / host.clientHeight;
  // keep the whole framed width and height of the named view visible in any pane shape
  const h = 2 * Math.tan(THREE.MathUtils.degToRad(view.hfov) / 2);
  const v = Math.max(h / view.aspect, h / aspect);
  camera.fov = THREE.MathUtils.radToDeg(2 * Math.atan(v / 2));
  camera.updateProjectionMatrix();
  controls.update();
  document.querySelectorAll('#views button').forEach(b => b.classList.toggle('on', b === button));
  draw();
}

function finish(key, button) {
  for (const [name, colour] of Object.entries(data.finishes[key])) if (name !== 'name' && materials.has(name)) materials.get(name).color.set(colour);
  document.querySelectorAll('#finishes button').forEach(b => b.classList.toggle('on', b === button));
  draw();
}

for (const [key, f] of Object.entries(data.finishes)) {
  const b = Object.assign(document.createElement('button'), { textContent: f.name });
  b.onclick = () => finish(key, b);
  if (key === data.finish) b.classList.add('on');
  $('#finishes').append(b);
}
let current;
for (const view of data.views) {
  const b = Object.assign(document.createElement('button'), { textContent: view.name });
  b.onclick = () => { current = [view, b]; show(view, b); };
  $('#views').append(b);
}
for (const [label, value] of data.dimensions) {
  const tr = document.createElement('tr');
  tr.append(Object.assign(document.createElement('td'), { textContent: label }), Object.assign(document.createElement('td'), { textContent: value.toFixed(2) }));
  $('#dims').append(tr);
}

function draw() { renderer.render(scene, camera); }
function resize() {
  renderer.setSize(host.clientWidth, host.clientHeight, false);
  camera.aspect = host.clientWidth / host.clientHeight;
  camera.updateProjectionMatrix();
  if (current) show(...current); else draw();
}
controls.addEventListener('change', draw);
addEventListener('resize', resize);
const first = document.querySelectorAll('#views button')[2];
current = [data.views[2], first];
resize();
window.assetViews = n => document.querySelectorAll('#views button')[n].click();
// one picture from any camera, as a PNG data address (for contact sheets); call resize afterwards to restore the page
window.assetShot = ({ pos, target, hfov = 20, w = 900, h = 900, twin = false }) => {
  for (const [layer, meshes] of Object.entries(groups)) meshes.forEach(m => { m.visible = layer === 'iphone' || (twin && layer === 'twin'); });
  const far = Math.hypot(pos[0] - target[0], pos[1] - target[1], pos[2] - target[2]);   // tight depth range keeps long lenses clean
  const cam = new THREE.PerspectiveCamera(THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(hfov) / 2) * h / w)), w / h,
    Math.max(0.2, far - 12), far + 40);
  cam.up.set(0, 0, 1);
  cam.position.set(...pos);
  cam.lookAt(...target);
  renderer.setPixelRatio(1);
  renderer.setSize(w, h, false);
  renderer.render(scene, cam);
  return renderer.domElement.toDataURL('image/png');
};
window.assetRestore = () => { renderer.setPixelRatio(Math.min(devicePixelRatio, 2)); resize(); };
