// Builds the three.js scene from the model JSON. Units are inches, +Z is up.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RectAreaLightUniformsLib } from 'three/addons/lights/RectAreaLightUniformsLib.js';

RectAreaLightUniformsLib.init();

export const CABLE_COLORS = { power: 0xff4b4b, hdmi: 0xff9a1f, dp: 0xb06bff, ethernet: 0x35d07f, audio: 0x22cfe0, data: 0x5d8bff };
const POWER = { daylight: 3.0, sun: 2.6, cove: 1.6, down: 0.9, library: 1.5, under_counter: 1.0, under_desk: 1.3, desk_bias: 1.5, bias: 1.1, bias_tv: 1.5, key: 1.8, fill: 1.8, rim: 1.8, reading: 1.5, pc: 1.4, screen: 1.4 };
const LED_GAIN = { cove: 0.55, library: 0.5, under_desk: 0.4, under_counter: 0.4, desk_bias: 0.45, bias_tv: 0.45, pc: 0.55, band: 0.3, down: 0.9, key: 0.55, fill: 0.4, reading: 0.7, screen: 0.5 };
const ARCH = new Set(['walls', 'doors', 'window', 'linings', 'electrical', 'conduit', 'blind', 'climate']);
const JOINERY = new Set(['library', 'cabinetry', 'decor', 'displays', 'planting']);

export function tone(v) {
  const c = new THREE.Color();
  if (typeof v === 'string') return c.set(v);
  const t = v / 100;
  const r = t <= 66 ? 255 : 329.698727446 * Math.pow(t - 60, -0.1332047592);
  const g = t <= 66 ? 99.4708025861 * Math.log(t) - 161.1195681661 : 288.1221695283 * Math.pow(t - 60, -0.0755148492);
  const b = t >= 66 ? 255 : t <= 19 ? 0 : 138.5177312231 * Math.log(t - 10) - 305.0447927307;
  const k = x => Math.min(255, Math.max(0, x)) / 255;
  return c.setRGB(k(r), k(g), k(b), THREE.SRGBColorSpace);
}

const loader = new THREE.TextureLoader();
const textures = new Map();
function texture(url, repeat, onload) {
  if (!textures.has(url)) {
    const t = loader.load(url, onload);
    t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = repeat ? THREE.RepeatWrapping : THREE.ClampToEdgeWrapping;
    t.anisotropy = 8;
    textures.set(url, t);
  }
  return textures.get(url);
}

function boxUV(geo, part, spec, bounds) {
  const pos = geo.getAttribute('position');
  const uv = new Float32Array(pos.count * 2);
  if (spec.tile) {
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3(), e = new THREE.Vector3();
    const timber = !!spec.wood;
    for (let i = 0; i < pos.count; i += 3) {
      a.fromBufferAttribute(pos, i); b.fromBufferAttribute(pos, i + 1); c.fromBufferAttribute(pos, i + 2);
      n.subVectors(b, a).cross(e.subVectors(c, a));
      const m = [Math.abs(n.x), Math.abs(n.y), Math.abs(n.z)];
      const axis = m.indexOf(Math.max(...m));
      let [ua, ub] = [0, 1, 2].filter(k => k !== axis);
      const g = 'xyz'.indexOf(part.grain);
      if (part.grain && g >= 0) { if (g === ub) [ua, ub] = [ub, ua]; }
      else if (timber && part.grain !== 'diag' && bounds[ub] > bounds[ua]) [ua, ub] = [ub, ua];
      [a, b, c].forEach((p, k) => {
        let u = p.getComponent(ua), v = p.getComponent(ub);
        if (part.grain === 'diag' && axis === 2) { u = (p.x - p.y) * 0.7071; v = (p.x + p.y) * 0.7071; }
        uv[(i + k) * 2] = u / spec.tile[0]; uv[(i + k) * 2 + 1] = v / spec.tile[1];
      });
    }
  }
  geo.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
}

function rectOf(poly) {
  if (poly.length !== 4) return null;
  const e = i => [poly[(i + 1) % 4][0] - poly[i][0], poly[(i + 1) % 4][1] - poly[i][1]];
  for (let i = 0; i < 4; i++) { const a = e(i), b = e((i + 1) % 4); if (Math.abs(a[0] * b[0] + a[1] * b[1]) > 0.05 * Math.hypot(...a) * Math.hypot(...b)) return null; }
  const cx = poly.reduce((s, p) => s + p[0], 0) / 4, cy = poly.reduce((s, p) => s + p[1], 0) / 4;
  const e0 = e(0), e1 = e(1);
  return { cx, cy, w: Math.hypot(...e0), d: Math.hypot(...e1), angle: Math.atan2(e0[1], e0[0]) };
}

export function geometry(part, spec) {
  let geo;
  if (part.t === 'prism') {
    const h = part.z1 - part.z0;
    const r = part.bevel ? rectOf(part.poly) : null;
    if (r) {
      const radius = Math.max(0.02, Math.min(part.bevel, r.w / 2 - 0.02, r.d / 2 - 0.02, h / 2 - 0.02));
      geo = new RoundedBoxGeometry(r.w, r.d, h, 3, radius);
      geo.rotateZ(r.angle); geo.translate(r.cx, r.cy, part.z0 + h / 2);
    } else {
      const shape = new THREE.Shape(part.poly.map(p => new THREE.Vector2(p[0], p[1])));
      geo = new THREE.ExtrudeGeometry(shape, { depth: h, bevelEnabled: false });
      geo.translate(0, 0, part.z0);
    }
    if (geo.index) geo = geo.toNonIndexed();
  } else {
    const index = [], faceOf = [];
    part.f.forEach((f, fi) => { for (let k = 1; k < f.length - 1; k++) { index.push(f[0], f[k], f[k + 1]); faceOf.push([fi, 0, k, k + 1]); } });
    geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(part.v.flat(), 3));
    geo.setIndex(index);
    if (part.smooth) geo.computeVertexNormals();
    geo = geo.toNonIndexed();
    if (!part.smooth) geo.computeVertexNormals();
    if (part.uv) {
      const uv = [];
      faceOf.forEach(([fi, a, b, c]) => [a, b, c].forEach(k => uv.push(...part.uv[fi][k])));
      geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
    }
  }
  if (!part.uv) {
    geo.computeBoundingBox();
    const s = geo.boundingBox.getSize(new THREE.Vector3());
    boxUV(geo, part, spec, [s.x, s.y, s.z]);
  }
  for (const key of Object.keys(geo.attributes)) if (!['position', 'normal', 'uv'].includes(key)) geo.deleteAttribute(key);
  geo.clearGroups();
  return geo;
}

export class Room {
  constructor(scene, onTexture) {
    this.scene = scene; this.onTexture = onTexture;
    this.root = new THREE.Group(); scene.add(this.root);
    this.meshes = []; this.materials = new Map(); this.lights = [];
  }

  material(name, lg) {
    const key = `${name}|${lg || ''}`;
    if (this.materials.has(key)) return this.materials.get(key);
    const s = this.data.materials[name];
    let url = s.tex ? `tex/${s.tex}.png` : null;
    if (name === 'brand' && this.data.params.brand !== 'FOUNDER STUDIO') url = `/api/brand.png?text=${encodeURIComponent(this.data.params.brand)}`;
    const map = url ? texture(url, !s.screen, this.onTexture) : null;
    let m;
    if (s.pane) m = new THREE.MeshStandardMaterial({ color: s.color, roughness: 0.03, metalness: 0, transparent: true, opacity: 0.07, depthWrite: false });
    else if (s.unlit) m = new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide });
    else if (s.emit) m = new THREE.MeshStandardMaterial({ color: 0x1a1612, emissive: new THREE.Color(s.color), roughness: 0.6 });
    else if (s.transmission) m = new THREE.MeshStandardMaterial({ color: s.color, roughness: 0.06, metalness: 0, transparent: true, opacity: name === 'glass' ? 0.08 : 0.28, depthWrite: false });
    else m = new THREE.MeshStandardMaterial({ color: s.color, map, roughness: s.rough, metalness: s.metal });
    m.userData = { name, lg, spec: s };
    this.materials.set(key, m);
    return m;
  }

  build(data) {
    this.data = data;
    this.root.traverse(o => { if (o.geometry) o.geometry.dispose(); if (o.element) o.element.remove(); });
    this.materials.forEach(m => m.dispose()); this.materials.clear();
    this.root.clear(); this.meshes = []; this.lights = [];
    const bins = new Map();
    for (const p of data.parts) {
      if (p.proxy) continue;
      const campart = !!p.campart;
      const key = [p.layer, p.wall || '', p.comp, p.mat, p.lg || '', p.door || '', p.blind ? 1 : '', campart ? 1 : '', p.t === 'mesh' ? 1 : ''].join('|');
      if (!bins.has(key)) bins.set(key, { part: p, geos: [] });
      bins.get(key).geos.push(geometry(p, data.materials[p.mat]));
    }
    for (const { part: p, geos } of bins.values()) {
      const geo = geos.length > 1 ? mergeGeometries(geos, false) : geos[0];
      if (geos.length > 1) geos.forEach(g => g.dispose());
      const mat = this.material(p.mat, p.lg);
      const mesh = new THREE.Mesh(geo, mat);
      if (p.t === 'mesh' && !mat.userData.spec.unlit) mat.side = THREE.DoubleSide;
      const spec = data.materials[p.mat];
      mesh.castShadow = !spec.emit && !spec.transmission && !spec.pane && p.layer !== 'exterior' && p.layer !== 'ceiling';
      mesh.receiveShadow = !spec.emit;
      geo.computeBoundingBox();
      mesh.userData = { layer: p.layer, wall: p.wall, comp: p.comp, door: p.door, blind: p.blind, campart: !!p.campart, top: p.z1, zmin: geo.boundingBox.min.z };
      this.root.add(mesh); this.meshes.push(mesh);
    }
    this.buildLights(); this.buildCables(); this.buildSound(); this.buildDims();
  }

  buildLights() {
    const g = this.lightGroup = new THREE.Group(); this.root.add(g);
    this.hemi = new THREE.HemisphereLight(0xdfe6f2, 0x4a3a2c, 0.2); this.hemi.position.set(0, 0, 1); g.add(this.hemi);
    const skipRect = new Set(['bias_tv_low', 'tv_bias_low', 'under_c', 'bias_wall_c', 'toe_a', 'libD_disp']);
    for (const L of this.data.lights) {
      if (L.detail || skipRect.has(L.id)) continue;
      let light;
      const d = new THREE.Vector3(...L.dir), p = new THREE.Vector3(...L.pos);
      if (L.type === 'rect') {
        let w = L.w, h = L.h;
        if (L.proxy) { if (L.along === 'y') { w = L.span; h = L.h; } else { w = L.span; h = L.h; } }
        light = new THREE.RectAreaLight(0xffffff, 0, w, h);
        light.up.set(0, Math.abs(d.z) > 0.9 ? 1 : 0, Math.abs(d.z) > 0.9 ? 0 : 1);
        light.position.copy(p); light.lookAt(p.clone().add(d));
      } else if (L.type === 'spot') {
        light = new THREE.SpotLight(0xffffff, 0, 0, THREE.MathUtils.degToRad((L.angle || 70) / 2) * 1.25, 0.75, 2);
        light.position.copy(p); light.target.position.copy(p.clone().addScaledVector(d, 40)); g.add(light.target);
        light.shadow.mapSize.set(1024, 1024); light.shadow.bias = -0.0004; light.shadow.normalBias = 0.4;
        light.shadow.camera.near = 3; light.shadow.camera.far = 260;
      } else if (L.type === 'sun') {
        light = new THREE.DirectionalLight(0xffffff, 0);
        const c = new THREE.Vector3(60, 40, 20);
        light.position.copy(c.clone().addScaledVector(d, -260)); light.target.position.copy(c); g.add(light.target);
        Object.assign(light.shadow.camera, { left: -150, right: 150, top: 150, bottom: -150, near: 20, far: 600 });
        light.shadow.mapSize.set(2048, 2048); light.shadow.bias = -0.0003; light.shadow.normalBias = 0.5;
      } else {
        light = new THREE.PointLight(0xffffff, 0, 0, 2); light.position.copy(p);
      }
      light.userData = L; g.add(light); this.lights.push(light);
    }
  }

  buildCables() {
    this.cables = new Map(); this.outletGroup = new THREE.Group(); this.root.add(this.outletGroup);
    const up = new THREE.Vector3(0, 1, 0);
    const bins = {};
    for (const c of this.data.cables) {
      const list = bins[c.kind] ||= [];
      for (let i = 0; i < c.pts.length - 1; i++) {
        const a = new THREE.Vector3(...c.pts[i]), b = new THREE.Vector3(...c.pts[i + 1]), d = b.clone().sub(a), len = d.length();
        if (len < 0.05) continue;
        const geo = new THREE.CylinderGeometry(0.28, 0.28, len, 6, 1, true);
        geo.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(up, d.normalize()));
        geo.translate(...a.clone().add(b).multiplyScalar(0.5).toArray());
        list.push(geo.toNonIndexed());
      }
      for (const end of [c.pts[0], c.pts[c.pts.length - 1]]) { const s = new THREE.SphereGeometry(0.75, 10, 8); s.translate(...end); list.push(s.toNonIndexed()); }
    }
    for (const [kind, geos] of Object.entries(bins)) {
      const mesh = new THREE.Mesh(mergeGeometries(geos), new THREE.MeshBasicMaterial({ color: CABLE_COLORS[kind], transparent: true, opacity: 0.95, toneMapped: false }));
      mesh.visible = false; mesh.renderOrder = 20; this.root.add(mesh); this.cables.set(kind, mesh);
    }
    for (const o of this.data.outlets) {
      const color = o.kind === 'power' ? CABLE_COLORS.power : o.kind === 'hdmi' ? CABLE_COLORS.hdmi : CABLE_COLORS.ethernet;
      const mesh = new THREE.Mesh(new THREE.OctahedronGeometry(1.7), new THREE.MeshBasicMaterial({ color, toneMapped: false, transparent: true }));
      mesh.position.set(...o.pos); mesh.renderOrder = 21; mesh.userData = { outlet: o }; this.outletGroup.add(mesh);
    }
    this.outletGroup.visible = false;
  }

  buildSound() {
    const g = this.sound = new THREE.Group(); this.root.add(g); g.visible = false;
    const mlp = new THREE.Vector3(...this.data.listener);
    const head = new THREE.Mesh(new THREE.SphereGeometry(3, 20, 14), new THREE.MeshBasicMaterial({ color: 0xe055c8, toneMapped: false }));
    head.position.copy(mlp); g.add(head);
    const centre = (comp, mat) => {
      const box = new THREE.Box3();
      this.data.parts.filter(p => p.comp === comp && (!mat || p.mat === mat)).forEach(p => {
        if (p.t === 'prism') p.poly.forEach(q => { box.expandByPoint(new THREE.Vector3(q[0], q[1], p.z0)); box.expandByPoint(new THREE.Vector3(q[0], q[1], p.z1)); });
        else p.v.forEach(v => box.expandByPoint(new THREE.Vector3(...v)));
      });
      return box.getCenter(new THREE.Vector3());
    };
    const rears = this.data.parts.filter(p => p.comp === 'rears' && p.mat === 'black_matte').map(p => new THREE.Vector3(p.poly.reduce((s, q) => s + q[0], 0) / p.poly.length, p.poly.reduce((s, q) => s + q[1], 0) / p.poly.length, (p.z0 + p.z1) / 2));
    const speakers = [[centre('soundbar', 'black_matte'), 0x22cfe0], ...rears.map(r => [r, 0xb06bff]), [centre('sub', 'black_matte'), 0xff6a5a]];
    speakers.forEach(([s, color], i) => {
      g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([s, mlp]), new THREE.LineBasicMaterial({ color, toneMapped: false })));
      const mat = new THREE.MeshBasicMaterial({ color, transparent: true, opacity: 0.1, side: THREE.DoubleSide, depthWrite: false, toneMapped: false });
      if (i === speakers.length - 1) {
        for (const r of [10, 18, 26]) { const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.25, 6, 60), mat.clone()); ring.material.opacity = 0.35; ring.position.set(s.x, s.y, 1); g.add(ring); }
        return;
      }
      const d = mlp.clone().sub(s), len = d.length() * 0.95;
      const cone = new THREE.ConeGeometry(len * Math.tan(THREE.MathUtils.degToRad(17)), len, 32, 1, true);
      cone.translate(0, -len / 2, 0);
      const mesh = new THREE.Mesh(cone, mat);
      mesh.position.copy(s); mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, -1, 0), d.normalize()); g.add(mesh);
    });
  }

  buildDims() {
    const P = this.data.params, g = this.dimGroup = new THREE.Group(); this.root.add(g); g.visible = false;
    const tl = P.room_l, tv0 = 46.94 - P.tv_w / 2;
    this.dimList = [
      [[0, -7, 0], [144, -7, 0]], [[151, 0, 0], [151, 144, 0]], [[0, 144, 0], [0, 144, 132]],
      [[0, 127, 31], [101, 127, 31]], [[17, 0, 31], [17, 144, 31]], [[101, 127, 0], [101, 127, 30]],
      [[115, 143, 83], [144, 143, 83]], [[143, tl - 58, 83], [143, tl - 17, 83]],
      [[18, 1, 105], [90, 1, 105]], [[18, 1, 0], [18, 1, 31]],
      [[114, 0, 33], [114, P.desk_b_len, 33]], [[90, 26, 33], [144, 26, 33]],
      [[17 + P.sofa_depth, 0, 19], [17 + P.sofa_depth, P.sofa_d_len, 19]], [[17 + P.sofa_depth, P.sofa_c_depth + 1, 19], [90, P.sofa_c_depth + 1, 19]],
      [[101, 127, 30], [101, 127, P.lib_base]], [[16, 0, 25], [16 + P.sofa_depth, 0, 25]],
      [[tv0, 139, 76.5], [tv0 + P.tv_w, 139, 76.5]], [[81, 139, 0], [81, 139, P.tv_bottom]], [[101, 131, 0], [101, 131, P.lib_top]],
    ];
    for (const [a, b] of this.dimList) {
      const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A).normalize();
      const side = Math.abs(d.z) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 0, 1);
      const pts = [A, B, A.clone().addScaledVector(side, 2), A.clone().addScaledVector(side, -2), B.clone().addScaledVector(side, 2), B.clone().addScaledVector(side, -2)];
      const line = new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts), new THREE.LineBasicMaterial({ color: 0xffd08a, depthTest: false, toneMapped: false }));
      line.renderOrder = 30; g.add(line);
    }
  }

  applyPreset(preset, tweaks, quality) {
    const group = name => {
      const base = preset.groups[name] || [0, 3000], t = tweaks[name] || {};
      return [t.level ?? base[0], t.color ?? base[1]];
    };
    this.materials.forEach(m => {
      const { name, lg, spec } = m.userData;
      if (name === 'sky') { m.color.copy(tone(preset.sky[0])).multiplyScalar(Math.min(1.6, 0.15 + preset.sky[1] * 0.4)); return; }
      const [level, color] = lg ? group(lg) : [1, 6500];
      if (spec.unlit) {
        m.color.setScalar(Math.max(0.03, level * (name === 'brand' ? 0.85 : 0.95)));
        if (name === 'scr_tv') { const t = texture(`tex/${preset.tv}.png`, false, this.onTexture); if (m.map !== t) { m.map = t; m.needsUpdate = true; } }
      } else if (spec.emit) {
        m.emissive.copy(lg === 'screen' ? new THREE.Color(spec.color) : tone(color));
        m.emissiveIntensity = spec.emit * level * (LED_GAIN[lg] ?? 1);
      }
    });
    const keep = quality === 'low' ? new Set(['room1', 'room2', 'libD_lo', 'libA', 'key', 'sky_portal', 'sun']) : null;
    let shadowSpots = quality === 'high' ? 4 : quality === 'medium' ? 2 : 0;
    for (const light of this.lights) {
      const L = light.userData;
      let [level, color] = group(L.group);
      if (L.color && L.group !== 'pc') color = L.color;
      let p = L.power * (POWER[L.group] || 1) * level;
      if (L.proxy) p *= 1.5;
      light.color.copy(tone(color));
      if (light.isRectAreaLight) {
        const area = Math.max(0.02, light.width * light.height * 0.00064516);
        light.intensity = Math.min(60, p / (Math.PI * area) * 0.75);
      } else if (light.isDirectionalLight) light.intensity = p * 1.1;
      else light.intensity = p / (4 * Math.PI) * 1550 * 0.9;
      light.visible = level > 0.02 && (!keep || keep.has(L.id));
      if (light.isDirectionalLight) { light.visible = light.visible && preset.blind < 0.9; light.castShadow = quality !== 'low'; }
      if (light.isSpotLight) light.castShadow = light.visible && shadowSpots-- > 0;
    }
    const lv = n => group(n)[0];
    this.hemi.intensity = 0.05 + 0.22 * lv('cove') + 0.18 * lv('down') + 0.9 * lv('daylight') * (1 - preset.blind) + 0.08 * lv('library');
    this.envLevel = 0.05 + 0.12 * lv('cove') + 0.1 * lv('down') + 0.3 * lv('daylight') * (1 - preset.blind);
    for (const mesh of this.meshes) if (mesh.userData.blind) {
      const drop = Math.max(preset.blind, 0.001), top = mesh.userData.top;
      mesh.scale.z = drop; mesh.position.z = top * (1 - drop);
    }
    this.blindUp = preset.blind <= 0.01;
  }

  // layers: {key:boolean}; walls: {A:boolean}; hide: view rules; cam: camera position or null
  updateVisibility({ layers, walls, hide, cutaway, cam }) {
    const outside = cam && cutaway ? { A: cam.y > 146, B: cam.x > 146, C: cam.y < -2, D: cam.x < -2 } : {};
    const above = cam && cutaway && cam.z > 131;
    const rules = hide.map(r => r.split(':'));
    for (const mesh of this.meshes) {
      const u = mesh.userData;
      let v = layers[u.layer] !== false;
      if (u.wall) {
        if (walls[u.wall] === false && (ARCH.has(u.layer) || JOINERY.has(u.layer))) v = false;
        if (outside[u.wall] && (ARCH.has(u.layer) || JOINERY.has(u.layer))) v = false;
      }
      if (above && (u.layer === 'ceiling' || u.layer === 'fan' || (u.layer === 'lamps' && u.zmin > 100))) v = false;
      if (u.blind && this.blindUp) v = false;
      if (u.layer === 'exterior' && cam && (cam.x < 0 || cam.x > 144 || cam.y < 0 || cam.y > 144 || cam.z > 132)) v = false;
      for (const [kind, val] of rules) {
        if (kind === 'wall' && u.wall === val && ARCH.has(u.layer)) v = false;
        if (kind === 'layer' && (u.layer === val || (val === 'lamps_ceiling' && u.layer === 'lamps' && u.zmin > 100))) v = false;
        if (kind === 'door' && u.door === val) v = false;
        if (kind === 'comp' && u.comp === val) v = false;
        if (kind === 'part' && u[val]) v = false;
      }
      mesh.visible = v;
    }
  }
}
