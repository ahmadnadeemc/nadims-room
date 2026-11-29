"""Blender (Cycles) renderer and 3D exporter for the authoritative model.

blender -b --factory-startup --python blender/render.py -- --model out/models/model.json
        [--views all|none|01,04] [--width 2400] [--samples 160] [--export] [--out out/renders]
        [--device gpu|cpu]   gpu (default) stops with an error if no GPU is available
"""
import argparse
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

IN = 0.0254
ROOT = Path(__file__).resolve().parent.parent
TEX = ROOT / "web" / "tex"

ap = argparse.ArgumentParser()
ap.add_argument("--model", default=str(ROOT / "out" / "models" / "model.json"))
ap.add_argument("--views", default="all")
ap.add_argument("--width", type=int, default=2400)
ap.add_argument("--samples", type=int, default=160)
ap.add_argument("--out", default=str(ROOT / "out" / "renders"))
ap.add_argument("--export", action="store_true")
ap.add_argument("--threads", type=int, default=0, help="0 = all CPU threads")
ap.add_argument("--device", choices=["gpu", "cpu"], default="gpu")
ap.add_argument("--preset", default=None, help="override the lighting preset of the chosen views")
ap.add_argument("--suffix", default="")
ap.add_argument("--name", default="founder_studio", help="file name for exported 3D files")
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])

D = json.loads(Path(args.model).read_text(encoding="utf-8"))

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


# ------------------------------------------------------------------ colour helpers
def lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


def tone(v):
    """Kelvin number or '#rrggbb' to linear RGB."""
    if isinstance(v, str):
        return [lin(c) for c in hex_rgb(v)]
    t = v / 100
    r = 255 if t <= 66 else 329.698727446 * (t - 60) ** -0.1332047592
    g = 99.4708025861 * math.log(t) - 161.1195681661 if t <= 66 else 288.1221695283 * (t - 60) ** -0.0755148492
    b = 255 if t >= 66 else (0 if t <= 19 else 138.5177312231 * math.log(t - 10) - 305.0447927307)
    return [lin(min(255, max(0, c)) / 255) for c in (r, g, b)]


# ------------------------------------------------------------------ materials
images = {}


def image(name, tint=None):
    key = (name, tint)
    if key in images:
        return images[key]
    src = bpy.data.images.load(str(TEX / f"{name}.png"), check_existing=True)
    if tint and tint.lower() != "#ffffff":
        w, h = src.size
        a = np.empty(w * h * 4, dtype=np.float32)
        src.pixels.foreach_get(a)
        a = a.reshape(-1, 4)
        a[:, :3] *= np.array(hex_rgb(tint), dtype=np.float32)
        out = bpy.data.images.new(f"{name}_{tint[1:]}", w, h, alpha=True)
        out.pixels.foreach_set(a.ravel())
        out.pack()
        src = out
    images[key] = src
    return src


materials = {}
emitters = []  # (material, spec, group)


def material(name, group, colour=None):
    key = (name, group) if colour is None else (name, group, colour)
    if key in materials:
        return materials[key]
    s = D["materials"][name]
    mat = bpy.data.materials.new((name if not group else f"{name}.{group}") + (f".{colour[1:]}" if colour else ""))
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    col = [lin(c) for c in hex_rgb(colour or s["color"])]
    bsdf.inputs["Base Color"].default_value = (*col, 1)
    bsdf.inputs["Roughness"].default_value = s["rough"]
    bsdf.inputs["Metallic"].default_value = s["metal"]
    if "spec" in s or "rspec" in s:                      # "rspec" overrides "spec" for the renderer only
        bsdf.inputs["Specular IOR Level"].default_value = s.get("rspec", s.get("spec"))
    tex = None
    if s.get("tex"):
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = image(s["tex"], None if s.get("screen") else s["color"])
        if s.get("screen"):
            tex.extension = "EXTEND"
    if s.get("transmission"):
        bsdf.inputs["Alpha"].default_value = 0.06 if name == "glass" else 0.28
        bsdf.inputs["Roughness"].default_value = 0.02
    if s.get("grain"):                                   # bead-blasted anodising: cells about a tenth of a millimetre
        coords = nt.nodes.new("ShaderNodeTexCoord")
        cells, noise = nt.nodes.new("ShaderNodeTexVoronoi"), nt.nodes.new("ShaderNodeTexNoise")
        cells.inputs["Scale"].default_value = 9000.0
        noise.inputs["Scale"].default_value = 5200.0
        for node in (cells, noise):
            nt.links.new(coords.outputs["Object"], node.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = s["grain"]
        bump.inputs["Distance"].default_value = 0.000022
        nt.links.new(cells.outputs["Distance"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

        def spread(low, high):
            node = nt.nodes.new("ShaderNodeMapRange")
            node.inputs["From Min"].default_value, node.inputs["From Max"].default_value = 0.35, 0.65
            node.inputs["To Min"].default_value, node.inputs["To Max"].default_value = low, high
            nt.links.new(noise.outputs["Fac"], node.inputs["Value"])
            return node.outputs["Result"]

        speckle = nt.nodes.new("ShaderNodeVectorMath")
        speckle.operation = "SCALE"
        speckle.inputs[0].default_value = col
        nt.links.new(spread(1 - 0.22 * s["grain"], 1 + 0.22 * s["grain"]), speckle.inputs["Scale"])
        nt.links.new(speckle.outputs["Vector"], bsdf.inputs["Base Color"])
        nt.links.new(spread(s["rough"] - 0.14 * s["grain"], s["rough"] + 0.14 * s["grain"]), bsdf.inputs["Roughness"])
    if s.get("pane"):                                    # clear glass: lets light through, mirrors a little (Fresnel)
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        fresnel, clear = nt.nodes.new("ShaderNodeFresnel"), nt.nodes.new("ShaderNodeBsdfTransparent")
        gloss, mix = nt.nodes.new("ShaderNodeBsdfGlossy"), nt.nodes.new("ShaderNodeMixShader")
        fresnel.inputs["IOR"].default_value = s.get("ior", 1.45)
        gloss.inputs["Color"].default_value = (*col, 1)
        gloss.inputs["Roughness"].default_value = s["rough"]
        nt.links.new(fresnel.outputs[0], mix.inputs["Fac"])
        nt.links.new(clear.outputs[0], mix.inputs[1])
        nt.links.new(gloss.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    emit = s.get("emit", 0)
    if s.get("unlit"):
        bsdf.inputs["Base Color"].default_value = (0.004, 0.004, 0.005, 1)
        bsdf.inputs["Specular IOR Level"].default_value = s.get("spec", 0.15)
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
    elif tex:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        if s.get("wood") or s["tex"] in ("fabric", "leather", "floor", "plaster", "rug"):
            bump = nt.nodes.new("ShaderNodeBump")
            bump.inputs["Strength"].default_value = {"fabric": 0.5, "rug": 0.7, "leather": 0.25}.get(s["tex"], 0.08)
            bump.inputs["Distance"].default_value = 0.0025
            nt.links.new(tex.outputs["Color"], bump.inputs["Height"])
            nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    if emit:
        if not s.get("unlit"):
            bsdf.inputs["Emission Color"].default_value = (*col, 1)
        bsdf.inputs["Emission Strength"].default_value = emit
        emitters.append((mat, s, group, name, bsdf, tex))
    materials[key] = mat
    return mat


# ------------------------------------------------------------------ geometry
def uv_for(mesh, part, spec):
    layer = mesh.uv_layers.new(name="UVMap")
    if part.get("uv"):
        flat = {}
        for fi, poly in enumerate(mesh.polygons):
            src = part["uv"][fi]
            order = part["f"][fi]
            for li in poly.loop_indices:
                vi = mesh.loops[li].vertex_index
                layer.data[li].uv = src[order.index(vi)]
        return
    tile = spec.get("tile")
    if not tile:
        return
    grain = part.get("grain")
    for poly in mesh.polygons:
        n = poly.normal
        axis = max(range(3), key=lambda i: abs(n[i]))
        a, b = [i for i in range(3) if i != axis]
        pts = [mesh.vertices[mesh.loops[li].vertex_index].co / IN for li in poly.loop_indices]
        ua, ub = a, b
        if grain in ("x", "y", "z"):
            want = "xyz".index(grain)
            if want == b:
                ua, ub = b, a
        elif grain != "diag" and spec.get("wood"):
            ext = [max(p[i] for p in pts) - min(p[i] for p in pts) for i in (a, b)]
            if ext[1] > ext[0]:
                ua, ub = b, a
        for li, p in zip(poly.loop_indices, pts):
            if grain == "diag" and axis == 2:
                u, v = (p[0] - p[1]) * 0.7071, (p[0] + p[1]) * 0.7071
            else:
                u, v = p[ua], p[ub]
            layer.data[li].uv = (u / tile[0], v / tile[1])


objects = []
for part in D["parts"]:
    if part.get("proxy"):
        continue
    spec = D["materials"][part["mat"]]
    name = f"{part['comp']}.{part['i']}"
    mesh = bpy.data.meshes.new(name)
    if part["t"] == "prism":
        poly = part["poly"]
        n = len(poly)
        z0, z1 = part["z0"], part["z1"]
        verts = [(x * IN, y * IN, z0 * IN) for x, y in poly] + [(x * IN, y * IN, z1 * IN) for x, y in poly]
        faces = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
    else:
        verts = [(x * IN, y * IN, z * IN) for x, y, z in part["v"]]
        faces = part["f"]
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    if part["t"] == "mesh" and not part.get("uv") and not part.get("twoside"):
        bm = bmesh.new()
        bm.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(mesh)
        bm.free()
    uv_for(mesh, part, spec)
    mesh.materials.append(material(part["mat"], part.get("lg")))
    ob = bpy.data.objects.new(name, mesh)
    scene.collection.objects.link(ob)
    bevel = part.get("bevel")
    if part["t"] == "prism" and not bevel and part["layer"] in ("cabinetry", "library", "desk", "doors", "decor", "sofa", "equipment", "displays"):
        thin = min(part["z1"] - part["z0"], max(p[0] for p in part["poly"]) - min(p[0] for p in part["poly"]), max(p[1] for p in part["poly"]) - min(p[1] for p in part["poly"]))
        if thin > 0.3:
            bevel = 0.06
    if bevel:
        mod = ob.modifiers.new("bevel", "BEVEL")
        mod.width = bevel * IN
        mod.segments = 5 if bevel > 0.5 else 2
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(40)
        mod.harden_normals = True
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    elif part.get("smooth"):
        mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
        try:
            mesh.set_sharp_from_angle(angle=math.radians(50))
        except AttributeError:
            pass
    ob["layer"] = part["layer"]
    ob["component"] = D["components"].get(part["comp"], {}).get("name", part["comp"])
    objects.append((ob, part))

# ------------------------------------------------------------------ copies of an object, placed elsewhere
originals = [(ob, part) for ob, part in objects if part["layer"] == "iphone"]
for inst in D.get("instances", []):
    r, t = inst["r"], inst["t"]
    place = Matrix([[*r[i], t[i] * IN] for i in range(3)] + [[0, 0, 0, 1]])
    colours = D["finishes"][inst["finish"]] if inst.get("finish") else {}
    for ob, part in originals:
        copy = ob.copy()                                  # shares the mesh and keeps the modifiers
        scene.collection.objects.link(copy)
        copy.matrix_world = place
        if part["mat"] in colours:
            copy.material_slots[0].link = "OBJECT"
            copy.material_slots[0].material = material(part["mat"], part.get("lg"), colours[part["mat"]])
        objects.append((copy, dict(part, layer=inst["layer"])))

# ------------------------------------------------------------------ lights
lights = []
for L in D["lights"]:
    if L.get("proxy") or L.get("glow"):
        continue
    kind = {"rect": "AREA", "spot": "SPOT", "point": "POINT", "sun": "SUN"}[L["type"]]
    data = bpy.data.lights.new(L["id"], kind)
    ob = bpy.data.objects.new(L["id"], data)
    scene.collection.objects.link(ob)
    ob.location = Vector(L["pos"]) * IN
    ob.rotation_euler = Vector(L["dir"]).to_track_quat("-Z", "Y").to_euler()
    if kind == "AREA":
        data.shape = "RECTANGLE"
        data.size, data.size_y = L["w"] * IN, L["h"] * IN
    elif kind == "SPOT":
        data.spot_size = math.radians(L.get("angle", 70))
        data.spot_blend = 0.65
        data.shadow_soft_size = L["w"] * IN / 2
    elif kind == "SUN":
        data.angle = math.radians(1.2)
    else:
        data.shadow_soft_size = L["w"] * IN / 2
    ob.visible_camera = False
    if L.get("noshadow") and hasattr(data, "use_shadow"):
        data.use_shadow = False
    lights.append((ob, data, L))

world = bpy.data.worlds.new("world")
scene.world = world
if world.node_tree is None:
    world.use_nodes = True


SOFTBOXES = (  # azimuth from the camera, elevation, half width, half height (degrees), brightness
    (-52, 34, 26, 20, 2.3), (62, 8, 14, 34, 0.9), (-122, 14, 5, 42, 2.4), (128, 14, 5, 42, 2.7), (0, 78, 180, 11, 0.8),
    (14, -4, 46, 2.5, 0.55), (158, 66, 26, 10, 0.7), (0, -62, 40, 16, 0.35))
studio_image = None


def studio_environment():
    global studio_image
    if studio_image is None:
        w, h = 1024, 512
        az = (0.5 - (np.arange(w) + 0.5) / w) * 360.0
        el = ((np.arange(h) + 0.5) / h - 0.5) * 180.0
        az, el = np.meshgrid(az, el)
        light = 0.028 + 0.075 * np.clip(np.sin(np.radians(el)), 0, 1)
        for a, e, hw, hh, power in SOFTBOXES:
            da = np.abs((az - a + 180.0) % 360.0 - 180.0)
            soft = lambda x: np.clip(x / 7.0 + 0.5, 0, 1) ** 2 * (3 - 2 * np.clip(x / 7.0 + 0.5, 0, 1))
            light += power * soft(hw - da) * soft(hh - np.abs(el - e))
        rgba = np.ones((h, w, 4), dtype=np.float32)
        rgba[..., :3] = light[..., None]
        studio_image = bpy.data.images.new("studio_reflections", w, h, alpha=True, float_buffer=True)
        studio_image.pixels.foreach_set(rgba.ravel())
        studio_image.pack()
    return studio_image


def set_world(cutaway, sky, env=None, turn=0.0):
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    if env:
        coords, mapping = nt.nodes.new("ShaderNodeTexCoord"), nt.nodes.new("ShaderNodeMapping")
        picture, room = nt.nodes.new("ShaderNodeTexEnvironment"), nt.nodes.new("ShaderNodeBackground")
        plain, mix, path = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeLightPath")
        mapping.inputs["Rotation"].default_value = (0, 0, -turn)
        picture.image = studio_environment()
        room.inputs["Strength"].default_value = env["strength"]
        plain.inputs["Color"].default_value = (*[lin(c) for c in hex_rgb(env["backdrop"])], 1)
        nt.links.new(coords.outputs["Generated"], mapping.inputs["Vector"])
        nt.links.new(mapping.outputs["Vector"], picture.inputs["Vector"])
        nt.links.new(picture.outputs["Color"], room.inputs["Color"])
        nt.links.new(path.outputs["Is Camera Ray"], mix.inputs["Fac"])
        nt.links.new(room.outputs[0], mix.inputs[1])
        nt.links.new(plain.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    elif cutaway:
        mix = nt.nodes.new("ShaderNodeMixShader")
        path = nt.nodes.new("ShaderNodeLightPath")
        amb, back = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeBackground")
        amb.inputs["Color"].default_value = (0.75, 0.78, 0.85, 1)
        amb.inputs["Strength"].default_value = 0.42
        back.inputs["Color"].default_value = (0.018, 0.02, 0.025, 1)
        nt.links.new(path.outputs["Is Camera Ray"], mix.inputs["Fac"])
        nt.links.new(amb.outputs[0], mix.inputs[1])
        nt.links.new(back.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
    else:
        bg = nt.nodes.new("ShaderNodeBackground")
        bg.inputs["Color"].default_value = (*tone(sky[0]), 1)
        bg.inputs["Strength"].default_value = sky[1] * 0.35
        nt.links.new(bg.outputs[0], out.inputs["Surface"])


POWER = {"daylight": 3.0, "sun": 2.6, "cove": 1.6, "down": 0.9, "library": 1.5, "under_counter": 1.0, "under_desk": 1.3, "desk_bias": 1.5,
         "bias": 1.1, "bias_tv": 1.5, "key": 1.8, "fill": 1.8, "rim": 1.8, "reading": 1.5, "pc": 1.4, "screen": 1.4}
LED_GAIN = {"cove": 1.0, "library": 0.8, "under_desk": 0.55, "under_counter": 0.55, "desk_bias": 0.6, "bias_tv": 0.6, "pc": 0.7, "band": 0.35,
            "down": 1.6, "key": 1.1, "fill": 0.7, "reading": 1.0, "screen": 1.0, "brand": 0.8}


def apply_preset(pid):
    pr = D["presets"][pid]
    g = pr["groups"]
    for ob, data, L in lights:
        mult, col = g.get(L["group"], [0, 3000])
        if L.get("color"):
            col = L["color"] if L["group"] != "pc" else col
        data.energy = L["power"] * mult * POWER.get(L["group"], 1.0)
        data.color = tone(col)
        ob.hide_render = mult <= 0.001
    for mat, s, group, name, bsdf, tex in emitters:
        if name == "sky":
            bsdf.inputs["Emission Strength"].default_value = pr["sky"][1] * 0.75
            continue
        mult, col = g.get(group, [1.0, 6500]) if group else [1.0, 6500]
        if s.get("unlit"):
            gain = 1.15 if name != "brand" else 0.9
            bsdf.inputs["Emission Strength"].default_value = gain * mult
            if name == "scr_tv":
                tex.image = image(pr["tv"])
        else:
            c = tone(col) if group != "screen" else [lin(v) for v in hex_rgb(s["color"])]
            bsdf.inputs["Emission Color"].default_value = (*c, 1)
            base = s.get("emit", 1)
            bsdf.inputs["Emission Strength"].default_value = base * mult * LED_GAIN.get(group, 1.0)
            bsdf.inputs["Base Color"].default_value = (0.35 * c[0], 0.35 * c[1], 0.35 * c[2], 1)
    for ob, part in objects:
        if part.get("blind"):
            drop = pr["blind"]
            top = part["z1"] * IN
            ob.scale.z = max(drop, 0.001)
            ob.location.z = top * (1 - max(drop, 0.001))
    scene.view_settings.exposure = pr["exposure"]
    try:                                            # product scenes ask for true-colour tone mapping
        scene.view_settings.view_transform = pr.get("view", "AgX")
    except TypeError:
        scene.view_settings.view_transform = "AgX"
    return pr


ARCH = {"walls", "doors", "window", "linings", "electrical", "conduit", "blind", "climate"}


def apply_visibility(hide):
    for ob, part in objects:
        h = False
        for rule in hide:
            kind, val = rule.split(":")
            if kind == "wall" and part.get("wall") == val and part["layer"] in ARCH:
                h = True
            elif kind == "layer":
                if val == "lamps_ceiling":
                    h = h or (part["layer"] == "lamps" and part["t"] == "mesh" and min(v[2] for v in part["v"]) > 100) or (part["layer"] == "lamps" and part["t"] == "prism" and part["z0"] > 100)
                else:
                    h = h or part["layer"] == val
            elif kind == "comp":
                h = h or part["comp"] == val
            elif kind == "door":
                h = h or part.get("door") == val
            elif kind == "part":
                h = h or bool(part.get(val))
        if part.get("blind") and D["presets"][current]["blind"] <= 0.001:
            h = True
        ob.hide_render = h
        ob.hide_viewport = h


# ------------------------------------------------------------------ render settings
scene.render.engine = "CYCLES"
c = scene.cycles
def use_gpu():
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try:
            prefs.compute_device_type = kind
        except TypeError:
            continue
        (prefs.refresh_devices if hasattr(prefs, "refresh_devices") else prefs.get_devices)()
        found = [d for d in prefs.devices if d.type == kind]
        if found:
            for d in prefs.devices:
                d.use = d.type == kind
            c.device = "GPU"
            print(f"DEVICE {kind}: " + ", ".join(d.name for d in found), flush=True)
            return True
    return False


c.device = "CPU"
rendering = args.views != "none"
if rendering and args.device == "gpu":
    if not use_gpu():
        print("NO GPU: this computer has no GPU that Blender can use. Nothing was rendered. "
              "Run on a GPU machine, or pass --device cpu on purpose.", flush=True)
        sys.exit(3)
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = True
elif rendering:
    print("DEVICE CPU (requested)", flush=True)
c.samples = args.samples
c.use_adaptive_sampling = True
c.adaptive_threshold = 0.015
c.use_denoising = True
try:
    c.denoiser = "OPENIMAGEDENOISE"
except TypeError:
    pass
c.max_bounces = 8
c.diffuse_bounces = 4
c.glossy_bounces = 4
c.transparent_max_bounces = 24
c.sample_clamp_indirect = 6.0
c.caustics_reflective = False
c.caustics_refractive = False
scene.render.use_persistent_data = True
if args.threads > 0:
    scene.render.threads_mode = "FIXED"
    scene.render.threads = args.threads
scene.render.image_settings.file_format = "PNG"
try:
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "None"
except TypeError:
    pass

cam_data = bpy.data.cameras.new("camera")
cam = bpy.data.objects.new("camera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam

current = "meeting"
views = D["views"]
wanted = [] if args.views == "none" else views if args.views == "all" else [v for v in views if any(v["id"].startswith(k) for k in args.views.split(","))]

if args.export:
    models = ROOT / "out" / "models"
    models.mkdir(parents=True, exist_ok=True)
    apply_preset("meeting" if "meeting" in D["presets"] else next(iter(D["presets"])))
    apply_visibility(["layer:exterior", "layer:subject", "layer:blind"])
    for ob, part in objects:
        ob.hide_viewport = False
    bpy.ops.object.select_all(action="DESELECT")
    for ob, part in objects:
        if part["layer"] not in ("exterior", "subject", "blind"):
            ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(models / f"{args.name}.glb"), export_format="GLB", use_selection=True, export_apply=True, export_extras=True)
    bpy.ops.wm.obj_export(filepath=str(models / f"{args.name}.obj"), export_selected_objects=True, apply_modifiers=True, path_mode="COPY",
                          forward_axis="NEGATIVE_Z", up_axis="Y")
    # .blend keeps the lights and a camera for every named view
    for v in views:
        cd = bpy.data.cameras.new(v["id"])
        co = bpy.data.objects.new(v["id"], cd)
        scene.collection.objects.link(co)
        co.location = Vector(v["pos"]) * IN
        co.rotation_euler = (Vector(v["target"]) - Vector(v["pos"])).to_track_quat("-Z", "Y").to_euler()
        cd.sensor_fit = "HORIZONTAL"
        cd.clip_start = 0.02
        if v.get("ortho"):
            cd.type, cd.ortho_scale = "ORTHO", v["ortho"] * IN
        else:
            cd.angle = math.radians(v["hfov"])
        if v["id"].startswith("09"):
            scene.camera = co
    for img_ in bpy.data.images:
        if img_.source == "FILE" and not img_.packed_file:
            img_.pack()
    bpy.ops.wm.save_as_mainfile(filepath=str(models / f"{args.name}.blend"), compress=True)
    scene.camera = cam
    print("EXPORTED", models, flush=True)

out = Path(args.out)
out.mkdir(parents=True, exist_ok=True)
for v in wanted:
    t = time.time()
    current = args.preset or v["preset"]
    pr = apply_preset(current)
    scene.view_settings.exposure = pr["exposure"] + v.get("ev", 0)
    apply_visibility(v["hide"])
    cut = bool(v.get("ortho"))
    set_world(cut, pr["sky"], pr.get("env"), math.atan2(v["pos"][1] - v["target"][1], v["pos"][0] - v["target"][0]))
    cam.location = Vector(v["pos"]) * IN
    cam.rotation_euler = (Vector(v["target"]) - Vector(v["pos"])).to_track_quat("-Z", "Y").to_euler()
    cam_data.sensor_fit = "HORIZONTAL"
    cam_data.clip_start = 0.02
    if cut:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = v["ortho"] * IN
    else:
        cam_data.type = "PERSP"
        cam_data.angle = math.radians(v["hfov"])
    cam_data.dof.use_dof = bool(v["aperture"])
    if v["aperture"]:
        focus = v.get("focus") or (D["camera"]["face"] if v["id"].startswith("04") else [127, 17, 42])
        cam_data.dof.focus_distance = (Vector(focus) - Vector(v["pos"])).length * IN
        cam_data.dof.aperture_fstop = v["aperture"]
    scene.render.resolution_x = args.width
    scene.render.resolution_y = int(round(args.width / v["aspect"] / 2) * 2)
    scene.render.filepath = str(out / f"{v['id']}{args.suffix}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {v['id']} {time.time() - t:.0f}s", flush=True)
print("DONE", flush=True)
