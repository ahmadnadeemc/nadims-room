"""Stand-alone product scenes for judging one object at a time. The room model is not involved.

    python -m core.asset_scene                 writes web/assets/iphone.json and one render model per finish
"""
import json
from pathlib import Path

from . import textures
from .assets import iphone
from .geom import Model
from .materials import library
from .params import resolve

ROOT = Path(__file__).resolve().parent.parent
LIFT = 1.0                                        # inches between the table and the bottom of the phone
CZ = LIFT + iphone.HL * iphone.MM                 # height of the body centre
PAIR_X = 3.7


def _views():
    V = []

    def v(vid, name, pos, target, hfov, hide=("layer:twin",), aspect=1.5, ev=0.0):
        V.append({"id": vid, "name": name, "pos": pos, "target": target, "hfov": hfov, "preset": "studio", "hide": list(hide),
                  "aperture": 0, "ortho": None, "aspect": aspect, "ev": ev})

    mid = [0, 0, round(CZ, 3)]
    v("01_front", "Front", [0, -21, CZ], mid, 22, aspect=0.8)
    v("02_back", "Back", [0, 21, CZ], mid, 22, aspect=0.8)
    v("03_pair", "Front and back together", [PAIR_X / 2, -24, CZ + 3.4], [PAIR_X / 2, 0, CZ - 0.1], 26, hide=(), aspect=1.4)
    v("04_cameras", "Camera system", [5.4, 6.6, CZ + 3.6], [0.35, 0.2, CZ + 2.15], 27)
    v("05_right_side", "Side button and Camera Control", [11.5, -5.2, CZ + 0.6], [1.2, 0, CZ + 0.1], 34, aspect=0.8)
    v("06_left_side", "Action and volume buttons", [-11.5, -5.2, CZ + 1.6], [-1.2, 0, CZ + 0.7], 30, aspect=0.8)
    v("07_bottom", "USB-C, speakers and microphones", [1.4, -4.6, LIFT - 3.4], [0, 0, LIFT + 0.1], 36, hide=("layer:twin", "layer:table"))
    return V


def scene(finish="cosmic_orange"):
    P = resolve()
    textures.generate(only=("scr_iphone",))
    m = Model(P)
    m.comp("iphone", "iPhone 17 Pro Max", "Equipment", "77.98 x 163.43 x 8.75 mm", "product", "Apple dimensional drawing")
    iphone.build(m, (0, 0, CZ))
    m.comp("iphone_twin", "iPhone 17 Pro Max (back)", "Equipment", "", "product")
    iphone.build(m, (PAIR_X, 0, CZ), facing=(0, 1, 0), layer="twin")
    m.comp("table", "Studio table", "Scene")
    m.box(-60, 60, -60, 60, -0.4, 0, "ip_floor", "table")
    for lid, group, pos, w, h, power in (("key_f", "key", (-9, -11, CZ + 9), 8, 8, 0.55), ("fill_f", "fill", (12, -7, CZ + 1), 5, 11, 0.22),
                                         ("key_b", "key", (9, 11, CZ + 8), 8, 8, 0.5), ("fill_b", "fill", (-12, 8, CZ), 5, 11, 0.2),
                                         ("rim_r", "rim", (10, 3, CZ + 5), 1.2, 12, 0.3), ("rim_l", "rim", (-10, -2, CZ + 4), 1.2, 12, 0.22),
                                         ("top", "fill", (0, 0, CZ + 13), 9, 9, 0.2)):
        m.light(lid, group, "rect", pos, (-pos[0], -pos[1], CZ - pos[2]), w, h, power)
    mats = library(P)
    for key, col in iphone.FINISHES[finish].items():
        if key != "name":
            mats[key] = dict(mats[key], color=col, draw=col)
    studio = {"name": "Product studio", "note": "", "exposure": 0.0, "sky": ["#5b616c", 1.0], "blind": 0.0, "tv": "scr_tv",
              "groups": {"key": [1.0, 5300], "fill": [1.0, 6500], "rim": [1.0, 7000], "screen": [1.0, 6500]}}
    used = {p["mat"] for p in m.parts}
    return {"units": "inch", "params": P, "materials": {k: v for k, v in mats.items() if k in used or k.startswith("scr_")},
            "parts": m.parts, "components": m.components, "lights": m.lights, "presets": {"studio": studio}, "views": _views(),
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
