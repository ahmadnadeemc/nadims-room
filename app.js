// Viewer application: cameras, interface, drawings, report and exports.
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { BokehPass } from 'three/addons/postprocessing/BokehPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';
import { Room, CABLE_COLORS } from './scene.js';

const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];
const el = (tag, props = {}, ...kids) => { const n = Object.assign(document.createElement(tag), props); n.append(...kids); return n; };
const V = a => new THREE.Vector3(...a);

const SHEETS = [['D01', 'Complete room overhead plan'], ['D02', 'Wall A front elevation'], ['D03', 'Wall A overhead detail'], ['D04', 'Wall B front elevation'],
  ['D05', 'Wall B overhead detail'], ['D06', 'Wall C front elevation'], ['D07', 'Wall C overhead detail'], ['D08', 'Wall D front elevation'], ['D09', 'Wall D overhead detail'], ['W01', 'Workstation postures'],
  ['T01', 'Power, data and AV services'], ['T02', 'Dolby Atmos layout'], ['L01', 'Lighting plan']];
const SCHEDULES = [['dimension_schedule.csv', 'Dimension schedule'], ['furniture_schedule.csv', 'Furniture schedule'], ['equipment_schedule.csv', 'Equipment schedule'],
  ['cable_schedule.csv', 'Cable schedule'], ['outlet_schedule.csv', 'Outlet schedule'], ['lighting_scenes.csv', 'Lighting scenes'], ['power_budget.csv', 'Power budget'], ['clearance_report.md', 'Clearance report']];
const LAYERS = [['Joinery', ['cabinetry', 'library']], ['Library contents and plants', ['decor', 'planting']], ['Sofa', ['sofa']], ['Chair', ['seating']], ['Desk', ['desk']],
  ['Equipment', ['equipment']], ['Monitor arms', ['arms']], ['Keyboard platform and arm', ['platform']], ['Walking pad', ['walkpad']], ['Displays', ['displays']], ['Audio', ['audio']], ['Light fittings', ['lamps']], ['Air conditioner', ['climate']], ['Ceiling fan', ['fan']],
  ['Ceiling and cove', ['ceiling']], ['Floor and rug', ['floor', 'rug']], ['Doors', ['doors']], ['Window', ['window', 'blind', 'exterior']], ['Wall panels', ['linings']], ['Scale figure', ['subject']]];
const TECH = [['power', 'Power circuits'], ['hdmi', 'HDMI'], ['dp', 'DisplayPort'], ['ethernet', 'Ethernet'], ['audio', 'Audio'], ['data', 'USB and Thunderbolt']];
const GROUP_NAMES = { daylight: 'Daylight', sun: 'Direct sun', cove: 'Room light (stand-in)', library: 'Library', under_counter: 'Toe-kick', under_desk: 'Under desk', desk_bias: 'Desk wash',
  bias: 'Monitor bias', bias_tv: 'TV bias', key: 'Camera key', fill: 'Camera fill', reading: 'Reading', pc: 'PC accent', band: 'Trunk line', screen: 'Screens', brand: 'Wordmark' };
const CAMERA_SLIDERS = { cam_side: 'Camera position along monitor', cam_lift: 'Camera raised above monitor', cam_fov: 'Horizontal field of view', cam_tilt: 'Camera tilt', chair_dist: 'Seated distance from corner', chair_side: 'Seated side offset', eye_h: 'Seated eye height', key_az: 'Key light angle', key_el: 'Key light elevation' };
const DESIGN_SLIDERS = { mon_pull: 'Screens pulled forward', arm_travel: 'Monitor arm height travel', user_height: 'Your height (standing and walking)', mon_dist: 'Centre screen distance from corner', mon_bottom: 'Screen lower edge, seated', chair_dist: 'Chair distance', chair_side: 'Chair side offset', pad_len: 'Walking pad length', pad_w: 'Walking pad width', pad_h: 'Walking pad height', desk_cove: 'Desk cove depth', lib_base: 'Shelf underside (clear gap)', tv_bottom: 'TV lower edge', sofa_depth: 'Sofa depth (Wall D)', sofa_c_depth: 'Sofa depth (Wall C)', ac_y: 'AC centre from Wall C', ac_w: 'AC width', ac_h: 'AC height', ac_d: 'AC depth', ac_gap: 'AC gap below ceiling' };

const saved = (() => { try { return JSON.parse(localStorage.getItem('studio-design') || '{}'); } catch { return {}; } })();
const state = { data: null, overrides: saved, mode: 'orbit', ortho: false, preset: 'meeting', tweaks: {}, exposure: 0, ev: 0, layers: { subject: true }, walls: {}, hide: [], cutaway: true,
  quality: 'medium', view: null, pip: false, fstop: 0, tech: {}, wallColor: null, static: false };

// ------------------------------------------------------------------ renderer
const viewport = $('#viewport');
let renderer;
try { renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' }); }
catch (e) { $('#status').textContent = 'This browser could not start WebGL, so the 3D view is unavailable. The drawings and renders are in the out folder.'; throw e; }
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
viewport.append(renderer.domElement);
const labels = new CSS2DRenderer();
Object.assign(labels.domElement.style, { position: 'absolute', top: 0, left: 0, pointerEvents: 'none' });
viewport.append(labels.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x101216);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
const persp = new THREE.PerspectiveCamera(32, 1, 1, 4000);
const ortho = new THREE.OrthographicCamera(-100, 100, 100, -100, 1, 4000);
let camera = persp, controls = null, orthoSpan = [200, 160], dirty = true;
const invalidate = () => { dirty = true; };
const room = new Room(scene, invalidate);
let composer = null, composerKey = '';

function makeControls(rotate = true) {
  controls?.dispose();
  controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true; controls.dampingFactor = 0.12;
  controls.enableRotate = rotate; controls.screenSpacePanning = true;
  controls.minDistance = 8; controls.maxDistance = 1200; controls.zoomSpeed = 0.9;
  if (!rotate) controls.mouseButtons = { LEFT: THREE.MOUSE.PAN, MIDDLE: THREE.MOUSE.DOLLY, RIGHT: THREE.MOUSE.PAN };
  if (!rotate) controls.touches = { ONE: THREE.TOUCH.PAN, TWO: THREE.TOUCH.DOLLY_PAN };
  controls.addEventListener('change', () => { invalidate(); refreshVisibility(); });
}

function size() { return [viewport.clientWidth || 1, viewport.clientHeight || 1]; }

function resize() {
  const [w, h] = size(), ratio = state.quality === 'low' ? 1 : Math.min(devicePixelRatio, state.quality === 'high' ? 2 : 1.4);
  renderer.setPixelRatio(ratio); renderer.setSize(w, h); labels.setSize(w, h);
  fitCamera(); composerKey = ''; invalidate();
}

function fitCamera() {
  const [w, h] = size(), aspect = w / h, v = state.view;
  persp.aspect = aspect;
  if (v) {
    const t = Math.tan(THREE.MathUtils.degToRad(v.hfov / 2));
    persp.fov = THREE.MathUtils.radToDeg(2 * Math.atan(t / Math.min(aspect, v.aspect)));
  }
  persp.updateProjectionMatrix();
  const [sw, sh] = orthoSpan, half = Math.max(sh, sw / aspect) / 2;
  ortho.left = -half * aspect; ortho.right = half * aspect; ortho.top = half; ortho.bottom = -half; ortho.updateProjectionMatrix();
  const frame = $('#frame'), showFrame = v && v.id.startsWith('04');
  frame.hidden = !showFrame;
  if (showFrame) {
    const fw = aspect > v.aspect ? h * v.aspect : w, fh = fw / v.aspect;
    Object.assign(frame.style, { left: `${(w - fw) / 2}px`, top: `${(h - fh) / 2}px`, width: `${fw}px`, height: `${fh}px` });
    const f = 18 / Math.tan(THREE.MathUtils.degToRad(state.data.params.cam_fov / 2));
    $('#frameinfo').textContent = `${state.data.params.cam_fov}° horizontal  ≈ ${f.toFixed(0)} mm full-frame equivalent`;
    frame.classList.toggle('guides', $('#guides').checked);
  }
}

function refreshVisibility() {
  if (!state.data) return;
  const cutaway = state.cutaway && !state.mode.startsWith('wall');
  room.updateVisibility({ layers: state.layers, walls: state.walls, hide: state.hide, cutaway, cam: state.mode === 'top' ? V([72, 72, 600]) : camera.position });
}

// ------------------------------------------------------------------ camera modes
const WALLS = { A: { pos: [72, -400, 66], target: [72, 144, 66], near: 522, far: 560 }, B: { pos: [-400, 72, 66], target: [144, 72, 66], near: 511, far: 560 },
  C: { pos: [72, 544, 66], target: [72, 0, 66], near: 502, far: 560 }, D: { pos: [544, 72, 66], target: [0, 72, 66], near: 496.5, far: 560 } };
const HINTS = { orbit: 'Drag to orbit · right-drag to pan · scroll to zoom · click an object to inspect', walk: 'Drag to look · W A S D or arrows to move · Q / E lower and raise',
  top: 'Drag to pan · scroll to zoom', wall: 'Orthographic section · drag to pan · scroll to zoom', view: 'Drag to look around from this view' };
const walk = { yaw: -2.35, pitch: -0.12 };

function setMode(mode, keepView = false) {
  state.mode = mode;
  if (!keepView) { state.view = null; state.hide = []; state.ev = 0; $$('#viewlist button').forEach(b => b.classList.remove('on')); }
  $$('#modes button[data-mode]').forEach(b => b.classList.toggle('on', b.dataset.mode === mode));
  $('#hint').textContent = HINTS[mode.startsWith('wall') ? 'wall' : mode] || '';
  ortho.near = 1; ortho.far = 4000; ortho.zoom = 1; persp.zoom = 1; persp.near = 1;
  if (mode === 'orbit') {
    camera = state.ortho ? ortho : persp; camera.up.set(0, 0, 1); camera.position.set(330, -190, 275); persp.fov = 32; orthoSpan = [235, 215];
    fitCamera(); makeControls(); controls.target.set(70, 76, 48);
  } else if (mode === 'top') {
    camera = ortho; camera.up.set(0, 1, 0); camera.position.set(72, 72, 700); orthoSpan = [185, 185]; fitCamera(); makeControls(false); controls.target.set(72, 72, 0);
  } else if (mode.startsWith('wall')) {
    const w = WALLS[mode.slice(4)];
    camera = ortho; camera.up.set(0, 0, 1); camera.position.set(...w.pos); ortho.near = w.near; ortho.far = w.far; orthoSpan = [162, 164]; fitCamera(); makeControls(false); controls.target.set(...w.target);
  } else if (mode === 'walk') {
    controls?.dispose(); controls = null; camera = persp; camera.up.set(0, 0, 1); persp.near = 0.8; persp.fov = 72; persp.updateProjectionMatrix();
    camera.position.set(112, 106, 64); walk.yaw = -2.3; walk.pitch = -0.2; fitCamera(); applyWalk();
  }
  $('#ortho').textContent = camera === ortho ? 'Orthographic' : 'Perspective';
  controls?.update(); refreshVisibility(); composerKey = ''; invalidate();
}

function applyWalk() {
  const c = Math.cos(walk.pitch);
  camera.lookAt(camera.position.x + Math.cos(walk.yaw) * c, camera.position.y + Math.sin(walk.yaw) * c, camera.position.z + Math.sin(walk.pitch));
  refreshVisibility(); invalidate();
}

function goView(id, { preset = true } = {}) {
  const v = state.data.views.find(x => x.id === id);
  if (!v) return;
  setMode('view', true);
  state.view = v; state.hide = v.hide.filter(r => !(id.startsWith('04') && r === 'layer:subject')); state.ev = v.ev || 0;
  camera = v.ortho ? ortho : persp; camera.up.set(0, 0, 1); camera.position.set(...v.pos);
  if (v.ortho) orthoSpan = [v.ortho, v.ortho / v.aspect]; else persp.near = 0.8;
  fitCamera(); makeControls(); controls.target.set(...v.target);
  if (!v.ortho) controls.minDistance = 1;
  controls.update();
  if (id.startsWith('04')) { state.fstop = +$('#fstop').value || v.aperture; $('#fstop').value = state.fstop; $('#fstop').previousElementSibling.textContent = state.fstop || 'off'; }
  if (preset) setPreset(v.preset); else applyLighting();
  $$('#viewlist button').forEach(b => b.classList.toggle('on', b.dataset.id === id));
  $('#ortho').textContent = camera === ortho ? 'Orthographic' : 'Perspective';
  refreshVisibility(); composerKey = ''; invalidate();
}

function toggleProjection() {
  if (state.mode !== 'orbit' && state.mode !== 'view') return;
  const target = controls.target.clone(), pos = camera.position.clone();
  const toOrtho = camera === persp;
  if (toOrtho) { const d = pos.distanceTo(target), h = 2 * d * Math.tan(THREE.MathUtils.degToRad(persp.fov / 2)); orthoSpan = [h, h]; }
  state.ortho = toOrtho; camera = toOrtho ? ortho : persp; camera.up.set(0, 0, 1); camera.position.copy(pos); ortho.zoom = 1;
  fitCamera(); makeControls(); controls.target.copy(target); controls.update();
  $('#ortho').textContent = toOrtho ? 'Orthographic' : 'Perspective'; composerKey = ''; invalidate();
}

// ------------------------------------------------------------------ lighting
function applyLighting() {
  const preset = state.data.presets[state.preset];
  room.applyPreset(preset, state.tweaks, state.quality);
  const cut = state.mode === 'orbit' || state.mode === 'top' || state.mode.startsWith('wall') || state.view?.ortho;
  renderer.toneMappingExposure = Math.pow(2, preset.exposure * 0.65 + state.exposure + (state.view?.ev || 0) * 0.5 + (cut ? 0.35 : 0));
  scene.environmentIntensity = room.envLevel + (cut ? 0.12 : 0);
  if (cut) room.hemi.intensity += 0.25;
  if (state.wallColor) room.materials.forEach(m => { if (m.userData.name === 'wall') m.color.set(state.wallColor); });
  refreshVisibility(); invalidate();
}

function setPreset(id) {
  state.preset = id; state.tweaks = {};
  $$('#presets button').forEach(b => b.classList.toggle('on', b.dataset.id === id));
  $('#presetnote').textContent = state.data.presets[id].note;
  buildGroupSliders(); applyLighting();
}

function buildGroupSliders() {
  const box = $('#groups'); box.replaceChildren();
  const preset = state.data.presets[state.preset];
  for (const [key, label] of Object.entries(GROUP_NAMES)) {
    const [level, color] = preset.groups[key];
    const cur = state.tweaks[key]?.level ?? level;
    const out = el('output', { textContent: `${Math.round(cur * 100)}%` });
    const input = el('input', { type: 'range', min: 0, max: 1.5, step: 0.05, value: cur, ariaLabel: `${label} intensity` });
    input.oninput = () => { (state.tweaks[key] ||= {}).level = +input.value; out.textContent = `${Math.round(input.value * 100)}%`; applyLighting(); };
    box.append(el('div', { className: 'group' }, el('span', { textContent: label }), input, out));
    if (['key', 'fill', 'cove', 'library'].includes(key) && typeof color === 'number') {
      const t = state.tweaks[key]?.color ?? color;
      const to = el('output', { textContent: `${t}K` });
      const temp = el('input', { type: 'range', min: 2200, max: 6500, step: 100, value: t, ariaLabel: `${label} colour temperature` });
      temp.oninput = () => { (state.tweaks[key] ||= {}).color = +temp.value; to.textContent = `${temp.value}K`; applyLighting(); };
      box.append(el('div', { className: 'group' }, el('span', { className: 'note', textContent: '  temperature' }), temp, to));
    }
  }
}

// ------------------------------------------------------------------ model loading
const query = () => `o=${encodeURIComponent(JSON.stringify(state.overrides))}`;
// set by build_site.py in the web copy, which has no server: only the prebuilt postures and screen positions exist
const SITE = window.STUDIO_SITE || null;
const variant = () => `${state.overrides.posture ?? SITE.posture}_${state.overrides.mon_pull ?? SITE.pull}`;
let loadSeq = 0, pending = null;

async function fetchModel() {
  if (SITE) {
    const r = await fetch(`api/model/${variant()}.json`);
    if (!r.ok) throw new Error(`model file missing (${r.status})`);
    return r.json();
  }
  try {
    const r = await fetch(`/api/model?${query()}`);
    if (!r.ok || !r.headers.get('content-type')?.includes('json')) throw new Error('no api');
    return await r.json();
  } catch {
    state.static = true;
    return (await fetch('model.json')).json();
  }
}

async function load(first = false) {
  const seq = ++loadSeq;
  const data = await fetchModel();
  if (seq !== loadSeq) return;
  state.data = data;
  room.build(data);
  for (const [a, b] of room.dimList) {
    const length = V(a).distanceTo(V(b));
    const label = new CSS2DObject(el('div', { className: 'dim-label', textContent: ftin(length) }));
    label.position.copy(V(a).add(V(b)).multiplyScalar(0.5)); room.dimGroup.add(label);
  }
  applyOverlays();
  buildPanels();
  if (first) setMode('orbit');
  if (state.view) { const id = state.view.id; const keep = camera.position.clone(); if (id.startsWith('04') || id.startsWith('03')) goView(id, { preset: false }); else camera.position.copy(keep); }
  applyLighting();
  $('#status').textContent = state.static ? 'Showing the saved model. Start serve.py to change dimensions and view live drawings.' : '';
  if (state.static) setTimeout(() => { $('#status').textContent = ''; }, 6000);
  loadReport();
}

function change(key, value) {
  state.overrides[key] = value;
  try { localStorage.setItem('studio-design', JSON.stringify(state.overrides)); } catch { /* storage unavailable */ }
  clearTimeout(pending); pending = setTimeout(() => load(), 220);
}

function ftin(v) {
  let n = Math.round(Math.abs(v) * 8); const ft = Math.floor(n / 96); n %= 96;
  const inch = Math.floor(n / 8); let f = n % 8, d = 8;
  while (f && f % 2 === 0) { f /= 2; d /= 2; }
  const frac = f ? ` ${f}/${d}` : '';
  return ft ? `${ft}'-${inch}${frac}"` : `${inch}${frac}"`;
}

// ------------------------------------------------------------------ panels
function slider(key, label, host) {
  const [min, max, step] = state.data.sliders[key];
  const value = state.data.params[key];
  const unit = /fov|tilt|key_/.test(key) ? '°' : '"';
  const out = el('output', { textContent: `${value}${unit}` });
  const input = el('input', { type: 'range', min, max, step, value });
  input.oninput = () => { out.textContent = `${input.value}${unit}`; change(key, +input.value); };
  const wrap = el('label', { className: 'slider' }, label, out, input);
  host.append(wrap);
}

let panelsBuilt = false;
function buildPanels() {
  const D = state.data;
  // the list of views and the posture buttons follow the model
  $('#viewlist').replaceChildren(...D.views.map(v => {
    const b = el('button', { className: state.view?.id === v.id ? 'on' : '' }, el('span', { textContent: v.name }), el('small', { textContent: v.id.slice(0, 2) }));
    b.dataset.id = v.id; b.onclick = () => goView(v.id); return b;
  }));
  $('#postures').replaceChildren(...D.options.posture.choices.map(([value, label]) => {
    const b = el('button', { textContent: label, className: D.params.posture === value ? 'on' : '' });
    b.onclick = () => change('posture', value); return b;
  }));
  $('#screenpos').replaceChildren(...[[0, 'Screens pushed back'], [8, 'Screens pulled forward']].map(([value, label]) => {
    const b = el('button', { textContent: label, className: D.params.mon_pull === value ? 'on' : '' });
    b.onclick = () => change('mon_pull', value); return b;
  }));
  if (!panelsBuilt) {
    for (const [id, p] of Object.entries(D.presets)) {
      const b = el('button', { textContent: p.name }); b.dataset.id = id; b.onclick = () => setPreset(id); $('#presets').append(b);
    }
    for (const w of 'ABCD') {
      const c = el('input', { type: 'checkbox', checked: true });
      c.onchange = () => { state.walls[w] = c.checked; refreshVisibility(); invalidate(); };
      $('#walltoggles').append(el('label', { className: 'check' }, c, `Wall ${w}`));
    }
    for (const [label, keys] of LAYERS) {
      const c = el('input', { type: 'checkbox', checked: true });
      c.onchange = () => { keys.forEach(k => { state.layers[k] = c.checked; }); refreshVisibility(); invalidate(); };
      $('#layertoggles').append(el('label', { className: 'check' }, c, label));
    }
    for (const [key, label] of [...TECH, ['outlets', 'Outlets and entry points'], ['trunk', 'Trunking']]) {
      const c = el('input', { type: 'checkbox', checked: key === 'trunk' });
      c.dataset.tech = key;
      c.onchange = () => { state.tech[key] = c.checked; applyOverlays(); };
      const sw = el('span', { className: 'swatch' }); sw.style.background = CABLE_COLORS[key] ? `#${CABLE_COLORS[key].toString(16).padStart(6, '0')}` : '#999';
      $('#techtoggles').append(el('label', { className: 'check' }, c, sw, label));
    }
    SHEETS.forEach(([id, name], i) => { const b = el('button', {}, el('span', { textContent: name }), el('small', { textContent: id })); b.onclick = () => openSheet(i); $('#sheets').append(b); });
    loadRenders();
  }
  // controls whose values follow the model
  $('#camsliders').replaceChildren(); Object.entries(CAMERA_SLIDERS).forEach(([k, l]) => slider(k, l, $('#camsliders')));
  $('#sliders').replaceChildren(); Object.entries(DESIGN_SLIDERS).forEach(([k, l]) => slider(k, l, $('#sliders')));
  const opts = $('#options'); opts.replaceChildren();
  for (const [key, o] of Object.entries(D.options)) {
    const value = D.params[key];
    if (o.choices) {
      const s = el('select', {}, ...o.choices.map(([v, l]) => el('option', { value: v, textContent: l, selected: v === value })));
      s.onchange = () => change(key, s.value);
      opts.append(el('label', { className: 'field' }, el('span', { textContent: o.label }), s));
    } else if (o.range) {
      const [min, max, step] = o.range, out = el('output', { textContent: `${value}°` }), i = el('input', { type: 'range', min, max, step, value });
      i.oninput = () => { out.textContent = `${i.value}°`; change(key, +i.value); };
      opts.append(el('label', { className: 'slider' }, o.label, out, i));
    } else {
      const i = el('input', { type: 'text', value, maxLength: 24 });
      i.onchange = () => change(key, i.value.toUpperCase());
      opts.append(el('label', { className: 'field' }, el('span', { textContent: o.label }), i));
    }
  }
  $('#wallcolor').value = state.wallColor || D.materials.wall.color;
  const sched = $('#schedules'); sched.replaceChildren();
  for (const [file, name] of state.static ? [] : SCHEDULES) sched.append(el('a', { href: SITE ? `api/schedules/${file}` : `/api/schedules/${file}?${query()}`, download: file }, el('span', { textContent: name }), el('small', { textContent: file.split('.').pop().toUpperCase() })));
  if (SITE) {
    $$('#camsliders input, #sliders input, #options input, #options select').forEach(i => { i.disabled = true; });
    $('#camsliders').prepend(el('p', { className: 'note', textContent: 'These camera settings are fixed in the web copy.' }));
    $('#designnote').textContent = 'This web copy shows the saved design. Change posture and screen position in the Views tab; other dimensions need the local version. Drawings and schedules show the default design.';
  }
  if (!panelsBuilt) setPreset(state.preset);
  panelsBuilt = true;
}

async function loadRenders() {
  const box = $('#renders');
  try {
    const files = SITE ? SITE.renders : await (await fetch('/api/renders')).json();
    if (!files.length) throw new Error('none');
    const base = SITE ? 'renders/' : '/out/renders/';
    box.replaceChildren(...files.map(f => el('a', { href: base + f, target: '_blank' }, el('img', { src: base + f, loading: 'lazy', alt: f }), el('span', { textContent: f.replace(/\.(png|jpg)$/, '').replace(/^\d+_/, '').replace(/_/g, ' ') }))));
  } catch { box.replaceChildren(el('p', { className: 'note', textContent: 'No renders yet. Run: python build.py --render' })); }
}

async function loadReport() {
  const box = $('#report'), cam = $('#camreport');
  let r;
  try { const res = await fetch(SITE ? `api/analysis/${variant()}.json` : `/api/analysis?${query()}`); if (!res.ok) throw new Error(); r = await res.json(); }
  catch { box.replaceChildren(el('p', { className: 'note', textContent: 'Start serve.py for the live report, or open out/schedules/clearance_report.md.' })); return; }
  const row = c => el('div', { className: `check-row ${c.status}` }, el('b', { textContent: `${c.item}: ${c.value}` }), el('span', { textContent: `Target: ${c.target}${c.note ? ` — ${c.note}` : ''}` }));
  const table = (head, rows) => el('table', {}, el('tr', {}, ...head.map(h => el('th', { textContent: h }))), ...rows.map(cells => el('tr', {}, ...cells.map(c => el('td', { textContent: c })))));
  const nodes = [el('div', { className: 'pills' }, el('span', { textContent: `${r.summary.ok} pass` }), el('span', { textContent: `${r.summary.watch} to watch` }), el('span', { textContent: `${r.summary.fail} fail` }))];
  const attention = r.checks.filter(c => c.status !== 'ok');
  if (attention.length) nodes.push(el('h3', { textContent: 'Needs attention' }), ...attention.map(row));
  for (const cat of [...new Set(r.checks.map(c => c.category))]) nodes.push(el('h3', { textContent: cat }), ...r.checks.filter(c => c.category === cat).map(row));
  nodes.push(el('h3', { textContent: 'Workstation postures' }), table(['Posture', 'Eye', 'Screen distance', 'Platform'], r.postures.map(p => [p.name, p.eye, p.screen_distance, p.platform_height])));
  nodes.push(el('h3', { textContent: 'Source and display connections' }), table(['Source → display', 'Video', 'Audio'], r.connections.map(c => [`${c.source} → ${c.display}`, c.video, c.audio])));
  nodes.push(el('h3', { textContent: 'Battery backup' }), table(['Scenario', 'Load', 'Runtime'], r.power.scenarios.map(s => [s.scenario, `${s.load_w} W`, `${s.runtime_h} h`])), el('p', { className: 'note', textContent: r.power.assumptions }));
  nodes.push(el('h3', { textContent: 'Climate' }), el('p', { className: 'note', textContent: r.climate }));
  nodes.push(el('h3', { textContent: 'Cables' }), table(['ID', 'Route', 'Length'], r.cables.map(c => [c.id, c.route, `${c.order_length_m} m`])));
  box.replaceChildren(...nodes);
  cam.replaceChildren(...r.checks.filter(c => c.category === 'Camera').map(row));
}

function applyOverlays() {
  const xray = $('#xray').checked;
  room.cables?.forEach((mesh, kind) => { mesh.visible = !!state.tech[kind]; mesh.material.depthTest = !xray; });
  if (room.outletGroup) { room.outletGroup.visible = !!state.tech.outlets; room.outletGroup.children.forEach(m => { m.material.depthTest = !xray; }); }
  state.layers.conduit = state.tech.trunk !== false;
  if (room.dimGroup) room.dimGroup.visible = $('#dims').checked;
  if (room.sound) room.sound.visible = $('#sound').checked;
  refreshVisibility(); invalidate();
}

// ------------------------------------------------------------------ drawings
let sheet = 0;
const sheetURL = id => (SITE ? `api/drawing/${id}.svg` : `/api/drawing/${id}.svg?${query()}`);
function openSheet(i) {
  if (state.static) { $('#status').textContent = 'Start serve.py to view drawings here, or open the files in out/drawings.'; setTimeout(() => { $('#status').textContent = ''; }, 5000); return; }
  sheet = (i + SHEETS.length) % SHEETS.length;
  const [id, name] = SHEETS[sheet];
  $('#sheettitle').textContent = `${id} — ${name}`;
  $('#sheetimg').src = sheetURL(id);
  if (!$('#sheetview').open) $('#sheetview').showModal();
}
function save(blob, name) { const a = el('a', { href: URL.createObjectURL(blob), download: name }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }
$('#dlsvg').onclick = async () => save(await (await fetch(sheetURL(SHEETS[sheet][0]))).blob(), `${SHEETS[sheet][0]}.svg`);
$('#dlpng').onclick = () => {
  const img = $('#sheetimg'), c = el('canvas', { width: 3968, height: 2806 });
  c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
  c.toBlob(b => save(b, `${SHEETS[sheet][0]}.png`));
};
$('#closesheet').onclick = () => $('#sheetview').close();
$('#prevsheet').onclick = () => openSheet(sheet - 1);
$('#nextsheet').onclick = () => openSheet(sheet + 1);
$('#zoomsheet').onclick = () => $('#sheetimg').classList.toggle('zoom');

// ------------------------------------------------------------------ rendering
function passes() {
  const dof = state.fstop > 0 && camera === persp && state.view && /^(04|10)/.test(state.view.id);
  const bloom = state.quality === 'high';
  if (!dof && !bloom) { composer = null; composerKey = ''; return null; }
  const [w, h] = size(), key = `${dof}${bloom}${w}x${h}${state.fstop}${state.view?.id}`;
  if (key !== composerKey) {
    composer?.dispose?.();
    const target = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 });
    composer = new EffectComposer(renderer, target); composer.setPixelRatio(renderer.getPixelRatio()); composer.setSize(w, h);
    composer.addPass(new RenderPass(scene, camera));
    if (dof) {
      const focus = state.view.id.startsWith('04') ? V(state.data.camera.face) : V([127, 17, 42]);
      composer.addPass(new BokehPass(scene, camera, { focus: camera.position.distanceTo(focus), aperture: 0.00022 / state.fstop, maxblur: 0.011 }));
    }
    if (bloom) composer.addPass(new UnrealBloomPass(new THREE.Vector2(w, h), 0.22, 0.35, 0.92));
    composer.addPass(new OutputPass());
    composerKey = key;
  }
  return composer;
}

const pipCam = new THREE.PerspectiveCamera(50, 16 / 9, 0.8, 2000);
function renderScene() {
  const c = passes();
  if (c) c.render(); else renderer.render(scene, camera);
  labels.render(scene, camera);
  if (state.pip && state.data) {
    const v = state.data.views.find(x => x.id.startsWith('04')), box = $('#pip').getBoundingClientRect(), host = viewport.getBoundingClientRect();
    const x = box.left - host.left, y = host.bottom - box.bottom;
    pipCam.position.set(...v.pos); pipCam.up.set(0, 0, 1); pipCam.lookAt(...v.target);
    pipCam.aspect = box.width / box.height;
    pipCam.fov = THREE.MathUtils.radToDeg(2 * Math.atan(Math.tan(THREE.MathUtils.degToRad(v.hfov / 2)) / pipCam.aspect)); pipCam.updateProjectionMatrix();
    const overlays = [room.dimGroup, room.sound, room.outletGroup, ...room.cables.values()].map(o => [o, o.visible]);
    overlays.forEach(([o]) => { o.visible = false; });
    room.updateVisibility({ layers: { ...state.layers, subject: true }, walls: {}, hide: ['part:campart'], cutaway: false, cam: pipCam.position });
    renderer.setScissorTest(true); renderer.setScissor(x, y, box.width, box.height); renderer.setViewport(x, y, box.width, box.height);
    renderer.render(scene, pipCam);
    renderer.setScissorTest(false); renderer.setViewport(0, 0, ...size());
    overlays.forEach(([o, v_]) => { o.visible = v_; });
    refreshVisibility();
  }
}

const keys = new Set();
let last = performance.now();
function loop(now) {
  requestAnimationFrame(loop);
  const dt = Math.min(0.05, (now - last) / 1000); last = now;
  if (state.mode === 'walk' && keys.size) {
    const f = new THREE.Vector3(Math.cos(walk.yaw), Math.sin(walk.yaw), 0), r = new THREE.Vector3(f.y, -f.x, 0), m = new THREE.Vector3();
    if (keys.has('w') || keys.has('arrowup')) m.add(f); if (keys.has('s') || keys.has('arrowdown')) m.sub(f);
    if (keys.has('d') || keys.has('arrowright')) m.add(r); if (keys.has('a') || keys.has('arrowleft')) m.sub(r);
    if (keys.has('e')) m.z += 0.7; if (keys.has('q')) m.z -= 0.7;
    if (m.lengthSq()) {
      camera.position.addScaledVector(m, 55 * dt);
      camera.position.x = THREE.MathUtils.clamp(camera.position.x, 3, 141); camera.position.y = THREE.MathUtils.clamp(camera.position.y, 3, 141); camera.position.z = THREE.MathUtils.clamp(camera.position.z, 20, 100);
      applyWalk();
    }
  }
  controls?.update();
  if (dirty && state.data) { dirty = false; renderScene(); }
}

// ------------------------------------------------------------------ interaction
let down = null;
renderer.domElement.addEventListener('pointerdown', e => { down = { x: e.clientX, y: e.clientY, yaw: walk.yaw, pitch: walk.pitch }; if (state.mode === 'walk') renderer.domElement.setPointerCapture(e.pointerId); });
renderer.domElement.addEventListener('pointermove', e => {
  if (state.mode !== 'walk' || !down) return;
  walk.yaw = down.yaw + (e.clientX - down.x) * 0.0045;
  walk.pitch = THREE.MathUtils.clamp(down.pitch + (e.clientY - down.y) * 0.0035, -1.35, 1.35);
  applyWalk();
});
renderer.domElement.addEventListener('pointerup', e => {
  const click = down && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 4;
  down = null;
  if (click && e.button === 0) inspect(e);
});
addEventListener('keydown', e => { if (!/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) { keys.add(e.key.toLowerCase()); if (state.mode === 'walk' && e.key.startsWith('Arrow')) e.preventDefault(); } });
addEventListener('keyup', e => keys.delete(e.key.toLowerCase()));
addEventListener('blur', () => keys.clear());

const ray = new THREE.Raycaster();
let helper = null;
function inspect(e) {
  const r = renderer.domElement.getBoundingClientRect();
  ray.setFromCamera(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1), camera);
  ray.near = camera === ortho ? ortho.near : 0;
  const targets = room.meshes.filter(m => m.visible && !['walls', 'floor', 'ceiling', 'exterior'].includes(m.userData.layer));
  if (room.outletGroup.visible) targets.push(...room.outletGroup.children);
  const hit = ray.intersectObjects(targets, false)[0];
  if (helper) { scene.remove(helper); helper = null; }
  const info = $('#info');
  if (!hit) { info.hidden = true; invalidate(); return; }
  const close = el('button', { textContent: '×', ariaLabel: 'Close' });
  close.onclick = () => { info.hidden = true; if (helper) scene.remove(helper); helper = null; invalidate(); };
  const rows = [];
  let title;
  const box = new THREE.Box3();
  if (hit.object.userData.outlet) {
    const o = hit.object.userData.outlet; title = `Outlet ${o.id}`;
    rows.push(['Type', o.kind], ['Serves', o.serves || '—'], ['Circuit', o.circuit || '—'], ['Height', ftin(o.pos[2])]); box.setFromObject(hit.object);
  } else {
    const comp = hit.object.userData.comp, c = state.data.components[comp] || {};
    room.meshes.filter(m => m.userData.comp === comp).forEach(m => box.expandByObject(m));
    const s = box.getSize(new THREE.Vector3());
    title = c.name || comp;
    rows.push(['Category', c.category || '—'], ['Stated size', c.size || '—'], ['Envelope', `${ftin(s.x)} × ${ftin(s.y)} × ${ftin(s.z)} h`],
      ['Metric', `${Math.round(s.x * 25.4)} × ${Math.round(s.y * 25.4)} × ${Math.round(s.z * 25.4)} mm`], ['Height off floor', ftin(Math.max(0, box.min.z))], ['Basis', c.status || '—']);
    if (c.notes) rows.push(['Note', c.notes]);
  }
  helper = new THREE.Box3Helper(box, 0xc9a46a); scene.add(helper);
  info.replaceChildren(close, el('h4', { textContent: title }), el('dl', {}, ...rows.flatMap(([k, v]) => [el('dt', { textContent: k }), el('dd', { textContent: v })])));
  info.hidden = false; invalidate();
}

// ------------------------------------------------------------------ exports
$('#shot').onclick = () => {
  const ratio = renderer.getPixelRatio(), [w, h] = size(), big = Math.min(3, 6000 / Math.max(w, h));
  renderer.setPixelRatio(big); renderer.setSize(w, h); composerKey = ''; const pip = state.pip; state.pip = false; renderScene();
  renderer.domElement.toBlob(b => save(b, `founder-studio-${state.view?.id || state.mode}.png`));
  state.pip = pip; renderer.setPixelRatio(ratio); renderer.setSize(w, h); composerKey = ''; invalidate();
};
$('#glb').onclick = () => {
  const group = new THREE.Group(); group.name = 'founder_studio';
  for (const m of room.meshes) if (m.visible && m.userData.layer !== 'exterior') { const c = m.clone(); c.name = `${m.userData.layer}.${m.userData.comp}`; c.userData = { component: state.data.components[m.userData.comp]?.name || m.userData.comp }; group.add(c); }
  group.scale.setScalar(0.0254); group.rotation.x = -Math.PI / 2; group.updateMatrixWorld(true);
  new GLTFExporter().parse(group, out => save(new Blob([out], { type: 'model/gltf-binary' }), 'founder-studio-view.glb'), err => { $('#status').textContent = `Export failed: ${err.message}`; }, { binary: true });
};

// ------------------------------------------------------------------ wiring
$$('#modes button[data-mode]').forEach(b => { b.onclick = () => { setMode(b.dataset.mode); applyLighting(); }; });
$('#ortho').onclick = toggleProjection;
$('#panelToggle').onclick = () => { document.body.classList.toggle('nopanel'); resize(); };
$$('#tabs button').forEach(b => { b.onclick = () => { $$('#tabs button').forEach(x => x.classList.toggle('on', x === b)); $$('#panel section').forEach(s => { s.hidden = s.dataset.tab !== b.dataset.tab; }); }; });
const setExposure = e => {
  state.exposure = +e.target.value;
  for (const input of [$('#exposure'), $('#camexposure')]) { input.value = state.exposure; input.previousElementSibling.textContent = `${state.exposure.toFixed(2)} EV`; }
  applyLighting();
};
$('#exposure').oninput = setExposure; $('#camexposure').oninput = setExposure;
$('#cutaway').onchange = e => { state.cutaway = e.target.checked; refreshVisibility(); invalidate(); };
['#xray', '#dims', '#sound'].forEach(s => { $(s).onchange = applyOverlays; });
$('#quality').onchange = e => { state.quality = e.target.value; renderer.shadowMap.needsUpdate = true; resize(); applyLighting(); };
$('#camview').onclick = () => goView('04_founder_camera');
$('#pipbtn').onclick = e => { state.pip = !state.pip; e.target.classList.toggle('on', state.pip); $('#pip').hidden = !state.pip; invalidate(); };
$('#fstop').oninput = e => { state.fstop = +e.target.value; e.target.previousElementSibling.textContent = state.fstop || 'off'; composerKey = ''; invalidate(); };
$('#guides').onchange = () => { fitCamera(); };
$('#wallcolor').oninput = e => { state.wallColor = e.target.value; applyLighting(); };
$('#reset').onclick = () => { state.overrides = {}; state.wallColor = null; try { localStorage.removeItem('studio-design'); } catch { /* ignore */ } load(); };
new ResizeObserver(resize).observe(viewport);

window.studio = { state, goView, setMode, setPreset, applyLighting, renderer, room, change, invalidate, renderNow: () => { renderScene(); } };
resize();
load(true).then(() => {
  const q = new URLSearchParams(location.search);
  if (q.get('view')) goView(state.data.views.find(v => v.id.startsWith(q.get('view')))?.id);
  requestAnimationFrame(loop);
}).catch(e => { console.error(e); $('#status').textContent = `The model could not be loaded: ${e.message}`; });
