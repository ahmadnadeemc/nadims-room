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
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 0.85;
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
  const m = s.unlit
    ? new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide, toneMapped: false })
    : new THREE.MeshPhysicalMaterial({ color: s.color, map, roughness: s.rough, metalness: s.metal, side: THREE.DoubleSide,
      clearcoat: s.rough < 0.1 ? 1 : 0, envMapIntensity: 0.9 });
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
  (groups[p.layer] ||= []).push(mesh);
  scene.add(mesh);
}

function show(view, button) {
  for (const [layer, meshes] of Object.entries(groups)) {
    const hidden = view.hide.includes(`layer:${layer}`) || layer === 'table';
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
