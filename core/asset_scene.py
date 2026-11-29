"""Stand-alone product scenes for judging one object at a time. The room model is not involved.

    python -m core.asset_scene                 writes web/assets/iphone.json and one render model per finish

The phone is built once. Other pictures reuse it through "instances": a rotation, a position and, for the
colour line-up, another finish.
"""
import json
import math
from pathlib import Path

from . import textures
from .assets import iphone
from .geom import Model
from .materials import library
from .params import resolve

ROOT = Path(__file__).resolve().parent.parent
CZ = iphone.HL * iphone.MM                        # height of the body centre when the phone stands on the floor
FLAT_Z = 4.53 * iphone.MM                         # centre height when it lies on its screen
PAIR_X = 3.7
ARTWORK = ("scr_iphone", "ip_core_a", "ip_core_b", "ip_core_c", "ip_flash", "ip_selfie", "oak")

# softboxes placed around each camera: (name, group, right, toward camera, up, width, height, power, casts shadow)
GREY = (("key", "key", -10.0, 7.0, 8.0, 16.0, 18.0, 1.35, True), ("fill", "key", 11.0, 8.0, 2.0, 10.0, 15.0, 0.50, False),
        ("rim_l", "rim", -8.5, -4.5, 3.0, 1.4, 14.0, 0.55, False), ("rim_r", "rim", 8.5, -4.5, 3.0, 1.4, 14.0, 0.70, False),
        ("top", "key", 0.0, -1.0, 12.0, 15.0, 13.0, 0.55, True))
BLACK = (("key", "key", -11.0, 6.0, 9.0, 12.0, 14.0, 0.85, True), ("rim_l", "rim", -8.0, -5.0, 2.0, 1.2, 16.0, 1.25, False),
         ("rim_r", "rim", 8.0, -5.0, 2.0, 1.2, 16.0, 1.45, False), ("top", "key", 0.0, -3.0, 12.0, 14.0, 5.0, 0.70, False),
         ("low", "key", 4.0, 10.0, -1.0, 12.0, 3.0, 0.22, False))
WOOD = (("key", "key", -13.0, 3.0, 13.0, 14.0, 14.0, 1.55, True), ("fill", "key", 12.0, 7.0, 7.0, 10.0, 10.0, 0.40, False),
        ("rim", "rim", 14.0, -3.0, 6.0, 3.0, 12.0, 0.65, False), ("top", "key", -2.0, 3.0, 17.0, 15.0, 13.0, 1.15, False))
# the backs are metal and matte glass, which need a broad light near the lens; screens would only glare from it
FACE = ("face", "key", 3.0, 13.0, 5.0, 12.0, 9.0, 0.45, False)
UNDER = (("under", "key", 0.0, 8.0, -8.0, 10.0, 8.0, 2.80, False), ("under_side", "rim", -9.0, 3.0, -5.0, 3.0, 9.0, 1.20, False))
BACK_VIEWS = ("02_back", "03_pair", "04_cameras", "08_lenses", "09_back_angle")
# environment strength and what the camera sees where nothing stands
SETS = {"grey": (0.50, "#4b4a4a"), "bottom": (1.50, "#57575a"), "black": (0.75, "#000000"), "wood": (1.05, "#6d655b")}


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def _rz(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]


def _ry(deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [[c, 0.0, s], [0.0, 1.0, 0.0], [-s, 0.0, c]]


LYING = [[-1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]]      # back upwards, top of the phone away from the viewer


def _place(layer, rotation, centre, finish=None):
    """Move the standing phone: rotate it about its own centre, then put that centre somewhere."""
    home = (0.0, 0.0, CZ)
    shift = [centre[i] - sum(rotation[i][j] * home[j] for j in range(3)) for i in range(3)]
    return {"layer": layer, "finish": finish, "r": [[round(v, 6) for v in row] for row in rotation], "t": [round(v, 6) for v in shift]}


def instances():
    back = _rz(180)
    return [_place("twin", back, (PAIR_X, 0.0, CZ)),
            _place("line_blue", back, (-2.45, 1.30, CZ), "deep_blue"),
            _place("line_orange", back, (0.0, 0.65, CZ), "cosmic_orange"),
            _place("line_silver", back, (2.45, 0.0, CZ), "silver"),
            _place("hero_back", _mul(_ry(-9), _mul(_rz(-20), back)), (-1.25, 0.0, CZ + 1.35)),
            _place("hero_front", _mul(_ry(8), _rz(18)), (1.75, 1.7, CZ + 0.75)),
            _place("flat", _mul(_rz(-28), LYING), (0.0, 0.0, FLAT_Z))]


def _views():
    V = []

    def v(vid, name, pos, target, hfov, show=("iphone",), aspect=1.5, kind="grey", aperture=0, focus=None, main=False):
        V.append({"id": vid, "name": name, "pos": [round(c, 3) for c in pos], "target": [round(c, 3) for c in target], "hfov": hfov,
                  "preset": f"studio_{vid}", "show": list(show), "set": kind, "aperture": aperture, "ortho": None, "aspect": aspect, "ev": 0.0,
                  "focus": [round(c, 3) for c in (focus or target)], "main": main})

    mid = [0, 0, CZ]
    top = lambda mm: CZ + (iphone.HL - mm) * iphone.MM              # height of a point mm below the top edge
    v("01_front", "Front", [0, -21, CZ + 1.6], mid, 22, aspect=0.8, main=True)
    v("02_back", "Back", [0, 21, CZ + 1.6], mid, 22, aspect=0.8, main=True)
    v("03_pair", "Front and back together", [PAIR_X / 2, -24, CZ + 3.4], [PAIR_X / 2, 0, CZ - 0.1], 26, ("iphone", "twin"), 1.4, main=True)
    v("04_cameras", "Camera system", [2.9, 7.4, CZ + 0.5], [0.15, 0.2, CZ + 2.2], 27, main=True)
    v("05_buttons", "Action and volume buttons", [-10.5, -4.4, top(30)], [-1.0, 0.0, top(50)], 22, aspect=0.8)
    v("06_bottom", "USB-C, speakers and microphones", [1.2, -4.2, -3.1], [0, 0, 0.12], 33, kind="bottom")
    v("07_profile", "Side profile", [60, 0, CZ], mid, 6.6, aspect=0.8)
    v("08_lenses", "Lenses close up", [2.1, 4.5, CZ + 3.4], [0.55, 0.3, CZ + 2.35], 25, aperture=24, focus=[0.97, 0.33, top(14.4)])
    v("09_back_angle", "Back at an angle", [9.5, 14.5, CZ + 4.2], [0, 0, CZ + 0.15], 28, aspect=0.8)
    v("10_hero", "Floating pair", [0.3, -25, CZ + 1.7], [0.25, 0.4, CZ + 1.1], 27, ("hero_back", "hero_front"), 1.5, "black", main=True)
    v("11_launch", "Back on black", [-6.5, 20, CZ + 0.4], mid, 21, aspect=0.8, kind="black", main=True)
    v("12_lineup", "Three finishes", [0, -27, CZ + 1.3], [0, 0.6, CZ], 25, ("line_blue", "line_orange", "line_silver"), 1.5, "black", main=True)
    v("13_table", "On a wooden table", [7.8, -9.4, 8.6], [0.1, 0.35, 0.15], 34, ("flat",), 1.5, "wood", aperture=30,
      focus=[0.55, 1.55, 0.3], main=True)
    return V


def _frame(view):
    """Horizontal axes of a view: right of the camera, and from the subject toward the camera."""
    dx, dy = view["pos"][0] - view["target"][0], view["pos"][1] - view["target"][1]
    n = math.hypot(dx, dy) or 1
    toward = (dx / n, dy / n)
    return (-toward[1], toward[0]), toward


def _studio(m, view):
    """The backdrop and softboxes that belong to one view."""
    right, toward = _frame(view)
    tx, ty, tz = view["target"]
    vid, kind = view["id"], view["set"]
    if kind == "grey":
        radius, start = 11.0, 8.0                       # the floor turns up this far behind the subject
        prof = [(-90.0, 0.0), (-20.0, 0.0), (0.0, 0.0), (start, 0.0)]
        prof += [(start + radius * math.sin(a), radius - radius * math.cos(a)) for a in (math.pi / 2 * i / 14 for i in range(1, 15))]
        prof += [(start + radius, 90.0)]
        verts = [(tx - toward[0] * s + right[0] * w, ty - toward[1] * s + right[1] * w, z - 0.002) for s, z in prof for w in (-70.0, 70.0)]
        faces = [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(len(prof) - 1)]
        m.comp(f"sweep_{vid}", "Studio sweep", "Scene")
        m.mesh(verts, faces, "ip_sweep", f"bg_{vid}", smooth=True)
    elif kind == "wood":
        m.comp(f"table_{vid}", "Wooden table", "Scene")
        m.box(-26, 26, -22, 20, -0.8, 0.0, "ip_table", f"bg_{vid}")
    rig = {"grey": GREY, "bottom": GREY + UNDER, "black": BLACK, "wood": WOOD}[kind] + ((FACE,) if vid in BACK_VIEWS else ())
    for name, group, r, t, up, w, h, power, shadow in rig:
        pos = (tx + right[0] * r + toward[0] * t, ty + right[1] * r + toward[1] * t, tz + up)
        m.light(f"{name}_{vid}", f"{group}_{vid}", "rect", pos, (tx - pos[0], ty - pos[1], tz - pos[2]), w, h, power,
                **({} if shadow else {"noshadow": True}))
    if kind == "grey":                                    # soft wash that gives the sweep its gradient
        pos = (tx - toward[0] * 1.0, ty - toward[1] * 1.0, tz + 13.0)
        aim = (tx - toward[0] * 17.0, ty - toward[1] * 17.0, 3.0)
        m.light(f"wash_{vid}", f"key_{vid}", "rect", pos, tuple(aim[i] - pos[i] for i in range(3)), 14.0, 6.0, 0.45, noshadow=True)


def scene(finish="cosmic_orange"):
    P = resolve()
    textures.generate(only=ARTWORK)
    m = Model(P)
    m.digits = 6
    m.comp("iphone", "iPhone 17 Pro Max", "Equipment", "77.98 x 163.43 x 8.75 mm", "product", "Apple dimensional drawing")
    iphone.build(m, (0, 0, CZ))
    views = _views()
    copies = instances()
    for view in views:
        _studio(m, view)
    layers = ["iphone"] + [c["layer"] for c in copies]
    for view in views:
        view["hide"] = [f"layer:{name}" for name in layers if name not in view["show"]]
        view["hide"] += [f"layer:bg_{o['id']}" for o in views if o is not view and o["set"] in ("grey", "wood")]
    mats = library(P)
    for key, col in iphone.FINISHES[finish].items():
        if key != "name":
            mats[key] = dict(mats[key], color=col, draw=col)
    presets = {}
    for v in views:
        strength, backdrop = SETS[v["set"]]
        presets[v["preset"]] = {"name": v["name"], "note": "", "exposure": 0.0, "sky": [backdrop, 0.9], "blind": 0.0, "tv": "scr_tv",
                                "view": "Khronos PBR Neutral", "env": {"strength": strength, "backdrop": backdrop},
                                "groups": {f"key_{v['id']}": [1.0, 5700], f"rim_{v['id']}": [1.0, 6500], "screen": [1.0, 6500]}}
    used = {p["mat"] for p in m.parts}
    return {"units": "inch", "params": P, "materials": {k: v for k, v in mats.items() if k in used or k.startswith("scr_")},
            "parts": m.parts, "instances": copies, "components": m.components, "lights": m.lights, "presets": presets, "views": views,
            "camera": {"face": [0, 0, CZ]}, "finish": finish, "finishes": iphone.FINISHES,
            "title": "iPhone 17 Pro Max",
            "dimensions": [["Width", iphone.WIDTH], ["Length", iphone.LENGTH], ["Thickness", iphone.DEPTH], ["Display active width", iphone.ACTIVE[0]],
                           ["Display active length", iphone.ACTIVE[1]], ["Camera plateau above back", iphone.PLATEAU],
                           ["Lens glass above plateau", iphone.LENS_UP], ["Lens ring diameter", iphone.LENS_D], ["Button stand-out", iphone.PROUD]]}


def write(finishes=("cosmic_orange", "deep_blue", "silver")):
    web, models = ROOT / "web" / "assets", ROOT / "out" / "models"
    web.mkdir(parents=True, exist_ok=True)
    models.mkdir(parents=True, exist_ok=True)
    paths = []
    for i, finish in enumerate(finishes):
        data = scene(finish)
        text = json.dumps(data, separators=(",", ":"))
        if i == 0:
            (web / "iphone.json").write_text(text, encoding="utf-8")
        path = models / f"asset_iphone_{finish}.json"
        path.write_text(text, encoding="utf-8")
        paths.append(path)
    return paths


if __name__ == "__main__":
    for p in write():
        print("wrote", p.name, round(p.stat().st_size / 1e6, 2), "MB")
