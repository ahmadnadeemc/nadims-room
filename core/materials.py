"""Material library shared by the viewer, the drawings and Blender.

The counter, cabinets, shelves, desk and back panels each have their own finish slot. Defaults follow
the timber option; finishes.json overrides any slot, for example from a reference picture.

color  sRGB hex        draw  flat fill used on architectural drawings
rough / metal          PBR values
tex / tile             texture name and tile size in inches
emit                   emissive strength (scaled per lighting preset through the part's light group)
"""
import json
from pathlib import Path


SLOTS = {"m_counter": "Counter worktop", "m_cabinet": "Cabinet doors and drawers", "m_cabinet_body": "Cabinet carcass",
         "m_shelf": "Shelves and uprights", "m_shelf_back": "Shelf back panels", "m_desk": "Desk and keyboard platform",
         "m_panel": "Media and gap back panels"}
FINISH_FILE = Path(__file__).resolve().parent.parent / "finishes.json"


def overrides_from_file():
    try:
        data = json.loads(FINISH_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: v for k, v in data.items() if k in SLOTS and isinstance(v, dict)}


def _m(color, rough=0.6, metal=0.0, draw=None, **kw):
    return dict(color=color, rough=rough, metal=metal, draw=draw or color, **kw)


def library(P):
    timber = {"walnut": ("walnut", "#ffffff", "#9c7456"), "smoked": ("walnut", "#9a938e", "#7d6a5d"), "oak": ("oak", "#ffffff", "#c8a67c")}[P["finish"]]
    tex, tint, draw = timber
    sofa = {
        "charcoal": ("fabric", "#4a4846", "#8a8682", 0.95),
        "oat": ("fabric", "#c4b59f", "#d9cfbd", 0.95),
        "forest": ("fabric", "#33483c", "#7d9083", 0.95),
        "cognac": ("leather", "#8a4f2a", "#b98a63", 0.45),
    }[P["upholstery"]]
    M = {
        "wall": _m("#c9c0b2", 0.92, draw="#efebe4", tex="plaster", tile=[48, 48]),
        "wall_cut": _m("#57534d", 0.9, draw="#57534d"),
        "ceiling": _m("#e7e1d6", 0.95, draw="#f4f1ea"),
        "floor": _m("#ffffff", 0.45, draw="#e7dccb", tex="floor", tile=[64, 64]),
        "rug": _m("#ffffff", 1.0, draw="#d7d3cd", tex="rug", tile=[24, 24]),
        "timber": _m(tint, 0.42, draw=draw, tex=tex, tile=[48, 24], wood=True),
        "timber_dark": _m("#6d625a", 0.5, draw="#7c5f4b", tex=tex, tile=[48, 24], wood=True),
        "graphite": _m("#2c2e31", 0.55, draw="#8d9095"),
        "charcoal": _m("#1f2023", 0.8, draw="#76787c"),
        "metal": _m("#232427", 0.32, 0.9, draw="#5f6267"),
        "brass": _m("#b08d57", 0.28, 1.0, draw="#c6a773"),
        "alu": _m("#aeb2b7", 0.3, 0.95, draw="#c9ccd0"),
        "black": _m("#0c0d0f", 0.35, draw="#3d3f43"),
        "black_matte": _m("#141517", 0.75, draw="#4a4c50"),
        "white": _m("#e8e8ea", 0.32, draw="#fafafa"),
        "glass": _m("#dfeaf0", 0.03, draw="#d4e6f0", transmission=0.95, opacity=0.16),
        "glass_smoked": _m("#3a4248", 0.05, draw="#aab4bb", transmission=0.9, opacity=0.22),
        "sofa": _m(sofa[1], sofa[3], draw=sofa[2], tex=sofa[0], tile=[14, 14]),
        "leather": _m("#8d5330", 0.45, draw="#b57d55", tex="leather", tile=[14, 14]),
        "chair_fabric": _m("#222325", 0.85, draw="#8f9196", tex="fabric", tile=[8, 8]),
        "felt": _m("#26272a", 1.0, draw="#9a9c9f", tex="fabric", tile=[10, 10]),
        "mat": _m("#2a2c30", 1.0, draw="#b4b6ba", tex="fabric", tile=[10, 10]),
        "speaker": _m("#1b1c1e", 0.7, 0.2, draw="#55585d", tex="grille", tile=[3, 3]),
        "stone": _m("#8c867d", 0.65, draw="#cfc9bf", tex="plaster", tile=[12, 12]),
        "ceramic": _m("#d8d1c4", 0.35, draw="#e7e1d5"),
        "soil": _m("#2a2019", 1.0, draw="#6d5c4e"),
        "leaf": _m("#3f6b3a", 0.55, draw="#8fb585"),
        "leaf_light": _m("#6d9250", 0.55, draw="#aecb94"),
        "paper": _m("#e9e3d5", 0.9, draw="#f2eee3"),
        "frame": _m("#18191b", 0.4, draw="#55575b"),
        "skin": _m("#a57d66", 0.7, draw="#c99c82"),
        "sweater": _m("#26303c", 0.95, draw="#8392a6", tex="fabric", tile=[7, 7]),
        "trousers": _m("#2e2d2c", 0.9, draw="#908d89", tex="fabric", tile=[7, 7]),
        "hair": _m("#15100d", 0.6, draw="#4b4039"),
        "blind": _m("#8f877b", 0.95, draw="#cfc8bb", tex="fabric", tile=[12, 12]),
        "ps_white": _m("#e4e6ea", 0.3, draw="#f6f7f9"),
        # detailed equipment
        "keycap_dark": _m("#0a0a0c", 0.45, draw="#3a3b3e"),
        "keycap": _m("#18191c", 0.5, draw="#46484c"),
        "chin": _m("#73767c", 0.45, draw="#9a9ea4"),
        "plastic": _m("#121315", 0.42, draw="#44464a"),
        "plastic_soft": _m("#1b1c1f", 0.62, draw="#505257"),
        "plastic_gloss": _m("#07080a", 0.1, draw="#35373b"),
        "gunmetal": _m("#34363b", 0.34, 0.75, draw="#6d7076"),
        "brushed": _m("#ffffff", 0.36, 0.7, draw="#55575c", tex="brushed", tile=[5, 5]),
        "space": _m("#73767c", 0.34, 0.9, draw="#9a9ea4"),
        "space_dark": _m("#53565c", 0.28, 0.9, draw="#7c8086"),
        "chrome": _m("#d9dce0", 0.14, 1.0, draw="#dfe2e6"),
        "rubber": _m("#0b0b0c", 0.85, draw="#333436"),
        "foam": _m("#18181a", 1.0, draw="#47484b", tex="fabric", tile=[1.4, 1.4]),
        "pad_cloth": _m("#2b2d31", 1.0, draw="#6c6f75", tex="fabric", tile=[3, 3]),
        "vent": _m("#ffffff", 0.55, 0.3, draw="#3d3f43", tex="vent", tile=[1.6, 1.6]),
        "pcb": _m("#ffffff", 0.5, 0.2, draw="#33404a", tex="pcb", tile=[9, 9]),
        "belt": _m("#ffffff", 0.9, draw="#3a3b3d", tex="belt", tile=[4, 4]),
        "copper": _m("#b87348", 0.3, 1.0, draw="#c78a63"),
        "red_dot": _m("#c3161c", 0.35, draw="#d0424a"),
        "lens": _m("#071a33", 0.04, 0.6, draw="#28405c"),
        "page": _m("#ffffff", 0.9, draw="#eee8da", tex="pages", tile=[2, 0.5]),
        "led_white": _m("#f4f7ff", 0.5, draw="#e8eefc", emit=3.0),
        "led_violet": _m("#8a5cff", 0.5, draw="#a58cf0", emit=4.0),
        "led_green": _m("#3dff8a", 0.5, draw="#66d995", emit=3.0),
        # phone (finish colours are approximate)
        "ip_frame": _m("#c65a22", 0.36, 0.92, draw="#c65a22"),
        "ip_back": _m("#d96d33", 0.3, 0.35, draw="#d96d33"),
        "ip_ring": _m("#d4733c", 0.2, 1.0, draw="#d4733c"),
        "ip_mark": _m("#e9955f", 0.12, 1.0, draw="#e9955f"),
        "ip_glass": _m("#030304", 0.04, draw="#222327"),
        "ip_lensglass": _m("#05070c", 0.03, 0.35, draw="#161b26"),
        "ip_ring_dark": _m("#171a21", 0.24, 0.8, draw="#30343d"),
        "ip_hole": _m("#010101", 0.9, draw="#0d0d0d"),
        "ip_steel": _m("#c6c9ce", 0.22, 1.0, draw="#c6c9ce"),
        "ip_antenna": _m("#9a8f88", 0.5, 0.2, draw="#9a8f88"),
        "ip_flash": _m("#e8e0c4", 0.18, draw="#e8e0c4"),
        "ip_led": _m("#f0c860", 0.3, 0.2, draw="#f0c860"),
        "ip_floor": _m("#14161a", 0.42, draw="#14161a"),
        # planting
        "leaf_deep": _m("#ffffff", 0.3, draw="#5e8c5a", tex="leaf_deep", screen=True),
        "leaf_mid": _m("#ffffff", 0.34, draw="#7da971", tex="leaf_mid", screen=True),
        "leaf_under": _m("#ffffff", 0.7, draw="#9bb98a", tex="leaf_under", screen=True),
        "stem": _m("#4b5a2c", 0.65, draw="#7f8f5c"),
        "bark": _m("#ffffff", 0.9, draw="#8b745c", tex="bark", tile=[2, 4]),
        "bud": _m("#7a2f2a", 0.45, draw="#a45d57"),
        "pot_clay": _m("#d9d0c0", 0.55, draw="#ddd5c6", tex="plaster", tile=[5, 5]),
        "soil_rich": _m("#ffffff", 1.0, draw="#6d5c4e", tex="soil", tile=[4, 4]),
        "pebble": _m("#8d8479", 0.8, draw="#aea69b"),
        # books
        "bk_navy": _m("#1e2c47", 0.7, draw="#5f7094"),
        "bk_oxblood": _m("#5a1f22", 0.7, draw="#a86a6c"),
        "bk_forest": _m("#25422f", 0.7, draw="#6f9079"),
        "bk_ochre": _m("#a87b30", 0.7, draw="#cfab6c"),
        "bk_cream": _m("#d9ceb4", 0.75, draw="#e9e1cd"),
        "bk_black": _m("#17181a", 0.6, draw="#55575b"),
        "bk_slate": _m("#4a5660", 0.7, draw="#93a0aa"),
        "bk_teal": _m("#17505a", 0.7, draw="#649da6"),
        # light emitters
        "led": _m("#ffd9a8", 0.5, draw="#ffd27a", emit=6.0),
        "led_cool": _m("#dfeaff", 0.5, draw="#bcd3ff", emit=4.0),
        "led_cyan": _m("#42d9ff", 0.5, draw="#58c9e8", emit=5.0),
        "led_blue": _m("#2d6bff", 0.5, draw="#5b86e8", emit=5.0),
        "sky": _m("#ffffff", 1.0, draw="#dcebf5", tex="sky", emit=1.0, unlit=True),
    }
    # screens and artwork: unit textures stretched over one quad
    for name in ("scr_m1", "scr_m2", "scr_m3", "scr_tv", "scr_tv_movie", "scr_tv_game", "scr_aux", "scr_d43", "scr_mac"):
        M[name] = _m("#ffffff", 0.2, draw="#34506e", tex=name, emit=1.0, screen=True, unlit=True)
    for name in ("quote1", "quote2", "quote3", "quote4"):
        M[name] = _m("#ffffff", 0.8, draw="#efe9dc", tex=name, screen=True)
    # printed marks: dark or white grounds that match the surface they sit on
    for name in ("keys", "keys_mac", "mark_msi", "mark_msi_chin", "mark_mpg", "mark_mag", "mark_ps", "mark_pro", "mark_dot", "mark_ifc", "mark_studio"):
        M[name] = _m("#ffffff", 0.45, draw="#55575c", tex=name, screen=True)
    for name in ("rgb_strip", "scr_phone", "scr_pad"):
        M[name] = _m("#ffffff", 0.3, draw="#6a6f9a", tex=name, emit=1.3, screen=True, unlit=True)
    M["scr_iphone"] = _m("#ffffff", 0.1, draw="#34506e", tex="scr_iphone", emit=1.0, screen=True, unlit=True)
    M["brand"] = _m("#ffffff", 0.5, draw="#c6a773", tex="brand", emit=1.2, screen=True, unlit=True)
    base = {"m_counter": "timber", "m_cabinet": "timber", "m_cabinet_body": "timber_dark", "m_shelf": "timber",
            "m_shelf_back": "timber_dark", "m_desk": "timber", "m_panel": "charcoal"}
    custom = overrides_from_file()
    for slot, source in base.items():
        M[slot] = dict(M[source])
        if slot in custom:
            o = custom[slot]
            if "tex" in o and not o["tex"]:
                M[slot].pop("tex", None)
                M[slot].pop("wood", None)
            M[slot].update({k: v for k, v in o.items() if k in ("color", "rough", "metal", "draw", "tex", "tile", "wood") and (k != "tex" or v)})
            if "color" in o and "draw" not in o:
                M[slot]["draw"] = o["color"]
    return M
