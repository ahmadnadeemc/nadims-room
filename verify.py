"""Consistency tests: brief dimensions, clashes, option variants and drawing output.

    python verify.py
"""
import math
import sys
import xml.dom.minidom
from collections import defaultdict

from core import asset_scene
from core.analysis import report
from core.assets import iphone
from core.drawings import SHEETS, Ctx
from core.geom import part_bounds, part_footprint, poly_overlap
from core.model import build_model
from core.params import OPTIONS
from core.joinery import d_columns
from core.materials import library
from core.posture import POSTURES

passed = failed = 0


def check(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print("FAIL", name, detail)


def comp_bounds(m, cid, mat=None):
    bs = [part_bounds(p) for p in m.parts if p["comp"] == cid and (mat is None or p["mat"] == mat)]
    return tuple(f(b[i] for b in bs) for i, f in enumerate((min, max, min, max, min, max)))


def near(a, b, tol=0.02):
    return abs(a - b) <= tol


# intended joints: furniture that is meant to interpenetrate or touch with shared volume
ALLOWED = {
    ("cabinets", "counter"), ("cabinets", "led_counter"), ("desk", "desk_support"), ("casing", "wall_a"), ("casing", "wall_b"),
    ("desk", "mic"), ("pc", "desk"), ("camera", "mon_c"),
    ("cabinets", "router"),  # network gear lives inside the ventilated AV cabinet
    ("arm_c", "mon_c"), ("arm_l", "mon_l"), ("arm_r", "mon_r"),
}
SOFT_LAYERS = ("walls", "floor", "ceiling", "exterior", "rug", "blind", "electrical", "conduit", "cables")


def clashes(m, depth=0.3):
    solid = [p for p in m.parts if p["t"] == "prism" and p["layer"] not in SOFT_LAYERS]
    boxes = [part_bounds(p) for p in solid]
    order = sorted(range(len(solid)), key=lambda i: boxes[i][0])
    hits = defaultdict(float)
    for n, i in enumerate(order):
        a = boxes[i]
        for j in order[n + 1:]:
            b = boxes[j]
            if b[0] > a[1] - depth:
                break
            if solid[i]["comp"] == solid[j]["comp"]:
                continue
            oy, oz = min(a[3], b[3]) - max(a[2], b[2]), min(a[5], b[5]) - max(a[4], b[4])
            ox = min(a[1], b[1]) - max(a[0], b[0])
            if min(ox, oy, oz) < depth or not poly_overlap(part_footprint(solid[i]), part_footprint(solid[j]), depth):
                continue
            key = tuple(sorted((solid[i]["comp"], solid[j]["comp"])))
            if key in ALLOWED or key[::-1] in ALLOWED:
                continue
            hits[key] = max(hits[key], round(min(ox, oy, oz), 2))
    return dict(hits)


def main():
    m = build_model()
    P = m.P
    # ---------------------------------------------------- measured architecture
    check("room 144 x 144 x 132", (P["room_w"], P["room_l"], P["room_h"]) == (144, 144, 132))
    check("wall A split", P["ctr_a_len"] + 14 + P["bath_w"] == 144 and P["bath_x0"] == 115)
    check("wall B split", P["ent_from_a"] + P["ent_w"] + P["desk_b_len"] == 144)
    check("wall C split", P["win_from_d"] + P["win_w"] + P["desk_c_len"] == 144)
    f = comp_bounds(m, "window", "glass")
    w = [part_bounds(p) for p in m.parts if p["comp"] == "window" and p["mat"] == "metal"]
    check("window opening x 18..90", near(min(b[0] for b in w), 18) and near(max(b[1] for b in w), 90))
    check("window sill 31, head 103", near(min(b[4] for b in w), 31) and near(max(b[5] for b in w), 103), f)
    for cid, x0, x1 in (("door_bath", 115, 144),):
        b = comp_bounds(m, cid, "timber_dark")
        check("bathroom leaf spans 115..144", near(b[0], x0) and near(b[1], x1), b)
    b = comp_bounds(m, "door_ent", "timber_dark")
    check("entrance leaf spans y 86..127", near(b[2], 86) and near(b[3], 127), b)
    # ---------------------------------------------------- brief dimensions
    b = comp_bounds(m, "counter")
    check("counter envelope 101 x 144 x 30", near(b[1], 101) and near(b[2], 0) and near(b[3], 144) and near(b[5], 30), b)
    top = [p for p in m.parts if p["comp"] == "counter"][0]["poly"]
    check("counter 16 deep both legs", [16.0, 128.0] in top and [101.0, 128.0] in top, top)
    b = comp_bounds(m, "desk", "m_desk")
    check("desk: B wing 86, C wing 54, height 30", near(b[3], 86) and near(b[0], 90) and near(b[1], 144) and near(b[5], 30), b)
    b = comp_bounds(m, "sofa")
    check("sofa D run 86, D depth to param, C run ends 90, back 29", near(b[3], 86, 0.2) and near(b[1], 90, 0.2) and near(b[5], 29), b)
    seats = [part_bounds(p) for p in m.parts if p["comp"] == "sofa" and near(part_bounds(p)[5], P["sofa_seat_h"])]
    check("one continuous full-depth seat on Wall D", any(near(s[0], 16, 0.2) and near(s[1], 16 + P["sofa_depth"], 0.2) and s[3] - s[2] >= 78 for s in seats), seats)
    tv = comp_bounds(m, "tv", "black")
    check("TV 65.75 x 37.7, lower edge 37", near(tv[1] - tv[0], 65.75) and near(tv[5] - tv[4], 37.7) and near(tv[4], 37), tv)
    check("library top 121", near(comp_bounds(m, "lib_a")[5], 121) and near(comp_bounds(m, "lib_d")[5], 121))
    for key, w, h in (("mon_c", 28.27, 16.46), ("mon_l", 28.11, 16.54), ("mon_r", 28.11, 16.54)):
        p = [q for q in m.parts if q["comp"] == key and q["t"] == "prism"][0]
        edge = max(math.dist(a, c) for a, c in zip(p["poly"], p["poly"][1:] + p["poly"][:1]))
        check(f"{key} is {w} x {h}", near(edge, w) and near(p["z1"] - p["z0"], h), (edge, p["z1"] - p["z0"]))
    for cid in ("pc", "ps5", "macbook", "interface", "dock", "controllers"):
        check(f"{cid} sits on the desktop", near(min(part_bounds(p)[4] for p in m.parts if p["comp"] == cid), 30, 0.75))
    check("no keyboard or mouse on the desktop", all(part_bounds(p)[5] < 28 for p in m.parts if p["comp"] in ("keyboard", "mouse", "kbd_platform")))
    # ---------------------------------------------------- continuous counter gap, library, air conditioner
    for ov in ({}, {"sec_display": "none", "disp43": "off"}):
        mg = build_model(ov)
        base = mg.P["lib_base"]
        low = [p["comp"] for p in mg.parts if p["comp"] in ("lib_a", "lib_d", "riser", "tv_panel") and part_bounds(p)[4] < base - 0.05
               and min(part_bounds(p)[1] - part_bounds(p)[0], part_bounds(p)[3] - part_bounds(p)[2]) > 1.5]
        check(f"nothing comes down into the counter gap {ov or ''}", not low, set(low))
    check("more Wall D compartments than before", sum(len(c[2]) - 1 for c in d_columns(P)) > 16)
    b = comp_bounds(m, "ac")
    check("AC centred on Wall D with a ceiling gap", near((b[2] + b[3]) / 2, 72, 0.1) and near(b[0], 0) and near(b[5], 132 - P["ac_gap"]), b)
    check("shelves stay below the AC", all(c[2][-1] <= b[4] - 6 for c in d_columns(P) if min(c[1], b[3]) - max(c[0], b[2]) > 0.6))
    # ---------------------------------------------------- arms, ceiling, plain walls, finishes
    for cid in ("arm_c", "arm_l", "arm_r"):
        tall = [p for p in m.parts if p["comp"] == cid and p["t"] == "prism" and p["z1"] - p["z0"] > 10]
        b = comp_bounds(m, cid)
        check(f"{cid} is a jointed arm fixed to a wall, no vertical track", not tall and (near(b[1], 144) or near(b[2], 0)), b)
    check("ceiling is plain apart from the fan", not [p["comp"] for p in m.parts if part_bounds(p)[4] > 112 and p["layer"] in ("ceiling", "lamps") and p["comp"] != "ceiling"])
    check("no panels added to Walls B and C", not [c for c in m.components if c.startswith("acoustic")])
    box = [p["comp"] for p in m.parts if p.get("wall") == "A" and p["layer"] == "library" and part_bounds(p)[4] < 76 and part_bounds(p)[2] < 142.4 and part_bounds(p)[5] > m.P["lib_base"] + 0.1]
    check("nothing boxes in the Wall A screens", not box, set(box))
    used = {p["mat"] for p in m.parts}
    check("counter, cabinets, shelves, desk and panels have separate finishes", {"m_counter", "m_cabinet", "m_shelf", "m_shelf_back", "m_desk", "m_panel"} <= used)
    # ---------------------------------------------------- postures
    for mode in POSTURES:
        mp = build_model({"posture": mode})
        pad = comp_bounds(mp, "walkpad")
        if mode == "walk":
            seat = [part_footprint(p) for p in mp.parts if p["comp"] == "chair"]
            deck = [part_footprint(p) for p in mp.parts if p["comp"] == "walkpad"]
            check("chair clear of the deployed walking pad", not any(poly_overlap(a, c) for a in seat for c in deck))
        else:
            check(f"walking pad stored under Wall B wing ({mode})", pad[0] >= 118.9 and pad[5] <= 5.01 and pad[3] <= 83, pad)
    # ---------------------------------------------------- everything inside the room
    outside = []
    for p in m.parts:
        if p["layer"] in ("walls", "exterior", "window", "blind", "ceiling", "floor", "doors"):
            continue
        b = part_bounds(p)
        if b[0] < -0.05 or b[1] > 144.05 or b[2] < -0.05 or b[3] > 144.05 or b[4] < -0.05 or b[5] > 132.05:
            outside.append((p["comp"], tuple(round(c, 2) for c in b)))
    check("furniture inside the room envelope", not outside, outside[:6])
    # ---------------------------------------------------- clashes and options
    variants = [{}]
    for key, spec in OPTIONS.items():
        for c in spec.get("choices", [])[1:]:
            variants.append({key: c[0]})
    variants += [{"mon_pull": 10}, {"mon_pull": 10, "posture": "walk"}, {"soundbar_pos": "sofa", "sub_pos": "under", "sec_display": "none", "disp43": "off"}, {"ent_angle": 90}, {"bath_angle": 90}]
    for ov in variants:
        mv = build_model(ov)
        hit = clashes(mv)
        hit = {k: v for k, v in hit.items() if not any(c.startswith("door_") for c in k)}
        check(f"no clashes {ov or 'default'}", not hit, hit)
    r = report()
    check("no failed clearance checks", r["summary"]["fail"] == 0, [c for c in r["checks"] if c["status"] == "fail"])
    check("soundbar defaults to under the television", P["soundbar_pos"] == "tv", P["soundbar_pos"])
    for pos in ("tv", "sofa"):
        up = [c for c in report({"soundbar_pos": pos})["checks"] if c["item"] == "Up-firing path above soundbar"][0]
        check(f"upward drivers clear ({pos})", up["status"] == "ok", up["value"])
    # ---------------------------------------------------- model integrity
    mats = __import__("core.materials", fromlist=["library"]).library(P)
    check("every material defined", all(p["mat"] in mats for p in m.parts), {p["mat"] for p in m.parts} - set(mats))
    check("every part has a component", all(p["comp"] in m.components for p in m.parts), {p["comp"] for p in m.parts} - set(m.components))
    check("mesh indices valid", all(max(max(f) for f in p["f"]) < len(p["v"]) for p in m.parts if p["t"] == "mesh"))
    # ---------------------------------------------------- stand-alone phone against Apple's drawing
    phone = asset_scene.scene("cosmic_orange")
    parts = [p for p in phone["parts"] if p["layer"] == "iphone"]
    mm = 25.4
    body = parts[0]["v"]
    size = [(max(v[i] for v in body) - min(v[i] for v in body)) * mm for i in range(3)]
    check("phone body is 77.98 x 8.75 x 163.43 mm", near(size[0], 77.98, 0.05) and near(size[1], 8.75, 0.05) and near(size[2], 163.43, 0.05), size)
    proud = max(v[1] for p in parts if p["mat"] in ("ip_lensglass", "ip_pane") for v in p["v"]) * mm - 4.375
    check("lens glass stands 2.55 + 1.88 mm above the back", near(proud, 4.43, 0.03), proud)
    shelf = [r for r in iphone.shelf_rings()]
    flat = shelf[-1]
    check("camera shelf top is 2.55 mm high and as long as Apple's side view",
          all(near(q[2], 2.55, 0.001) for q in flat) and near(min(q[1] for q in flat), 5.1, 0.15) and near(max(q[1] for q in flat), 42.9, 0.25),
          (min(q[1] for q in flat), max(q[1] for q in flat)))
    foot = shelf[1]
    check("camera shelf meets the back 48 mm from the top", near(max(q[1] for q in foot), 47.97, 0.1), max(q[1] for q in foot))
    check("camera shelf clears the back window", max(q[1] for r in shelf for q in r) < min(y for _, y in iphone.WINDOW_TOP))
    check("shelf rings share one point count", len({len(r) for r in shelf}) == 1)
    centres = []
    for p in parts:
        if p["mat"] == "ip_ring":
            xs, zs = [v[0] * mm for v in p["v"]], [(v[2] - asset_scene.CZ) * mm for v in p["v"]]
            if near(max(xs) - min(xs), iphone.LENS_D, 0.1):
                centres.append((iphone.HW - (max(xs) + min(xs)) / 2, iphone.HL - (max(zs) + min(zs)) / 2))
    check("three lenses at Apple's positions", len(centres) == 3 and all(any(near(c[0], x, 0.05) and near(c[1], y, 0.05) for c in centres) for x, y in iphone.CAMERAS), centres)
    logo = [p for p in parts if p["mat"] == "ip_mark"]
    pts = [v for p in logo for v in p["v"]]
    wide, high = [(max(v[i] for v in pts) - min(v[i] for v in pts)) * mm for i in (0, 2)]
    centre = (max(v[2] for v in pts) + min(v[2] for v in pts)) / 2 - asset_scene.CZ
    check("logo is 16.32 x 20.04 mm", len(logo) == 2 and near(wide, 16.32, 0.05) and near(high, 20.04, 0.05), (len(logo), wide, high))
    check("logo sits 102.01 mm from the top", near(iphone.HL - centre * mm, 102.01, 0.05), iphone.HL - centre * mm)
    area = 0.0
    for p in logo:
        for i, j, k_ in p["f"]:
            a, b, c = (p["v"][n] for n in (i, j, k_))
            area += abs((b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])) / 2 * mm * mm
    outline = sum(abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(l, l[1:] + l[:1]))) / 2 for l in (iphone.LOGO_BODY, iphone.LOGO_LEAF))
    check("logo triangles fill its outline exactly", near(area, outline, 0.3), (area, outline))
    side = iphone.profile()
    check("smoothed side profile stays inside the body and only moves forward",
          all(-iphone.HD <= c <= iphone.HD and i >= 0 for c, i in side) and all(q[0] > p[0] for p, q in zip(side, side[1:])) and len(side) > len(iphone.EDGE), side[:3])
    faces = [p for p in parts if p["mat"].startswith("ip_face_")]
    check("lens, flash and front camera artwork is mapped", len(faces) == 5 and all(p.get("uv") for p in faces), len(faces))
    rings = iphone.shelf_rings()
    sink = min(h - iphone.body_height(x, y) for ring in rings[1:] for x, y, h in ring)
    check("camera shelf never lies on the body surface after its first ring", sink > 0.03, sink)
    check("camera shelf starts below the body surface", all(h < iphone.body_height(x, y) - 0.1 for x, y, h in rings[0]))
    glass = [p for p in parts if p["mat"] in ("ip_pane", "ip_screen_pane")]
    check("three lens covers and one screen glass are clear panes", len(glass) == 4 and all(phone["materials"][p["mat"]].get("pane") for p in glass), len(glass))
    tops = [max(v[1] for v in p["v"]) * mm - 4.375 for p in parts if p["mat"].startswith("ip_face_core_")]
    check("each front element sits below its cover glass", len(tops) == 3 and max(tops) < iphone.PLATEAU + iphone.LENS_UP - 0.2, tops)
    layers = {"iphone"} | {c["layer"] for c in phone["instances"]}
    check("every view shows existing phones", all(set(v["show"]) <= layers and v["show"] for v in phone["views"]))
    for c in phone["instances"]:
        r = c["r"]
        det = (r[0][0] * (r[1][1] * r[2][2] - r[1][2] * r[2][1]) - r[0][1] * (r[1][0] * r[2][2] - r[1][2] * r[2][0])
               + r[0][2] * (r[1][0] * r[2][1] - r[1][1] * r[2][0]))
        if not near(det, 1.0, 0.001):
            check(f"copy {c['layer']} is a pure rotation", False, det)
    low = min(sum(c["r"][2][j] * v[j] for j in range(3)) + c["t"][2] for c in phone["instances"] if c["layer"] == "flat"
              for p in parts for v in p["v"])
    check("the phone on the table rests on it without sinking", near(low, 0.0, 0.004), low)
    check("every phone material defined", all(p["mat"] in phone["materials"] for p in phone["parts"]))
    # ---------------------------------------------------- the phone on the desk
    room = build_model()
    known = library(room.P)
    held = [p for p in room.parts if p["comp"] == "phone"]
    check("detailed iPhone stands on the desk", len(held) > 100 and all(p["mat"] in known for p in held), len(held))
    body = held[0]["v"]
    pts = [v for p in held for v in p["v"]]
    lean = math.radians(16)
    upv, facev = (math.sin(lean), 0.0, math.cos(lean)), (-math.cos(lean), 0.0, math.sin(lean))
    span = lambda a: (max(sum(q[i] * a[i] for i in range(3)) for q in body) - min(sum(q[i] * a[i] for i in range(3)) for q in body)) * 25.4
    check("desk phone keeps its true size: 77.98 x 163.43 x 8.75 mm",
          near(span((0.0, 1.0, 0.0)), 77.98, 0.05) and near(span(upv), 163.43, 0.05) and near(span(facev), 8.75, 0.05),
          (span((0.0, 1.0, 0.0)), span(upv), span(facev)))
    low = min(q[2] for q in pts) - room.P["desk_h"]
    check("desk phone sits just above the stand base", 0.45 <= low < 0.7, low)
    mean = lambda ps: [sum(q[i] for p in ps for q in p["v"]) / sum(len(p["v"]) for p in ps) for i in range(3)]
    look = mean([p for p in held if p["mat"] == "scr_iphone"])
    mid = mean(held[:1])
    check("desk phone's screen faces into the room and slightly up", look[0] < mid[0] and look[2] > mid[2], [look[i] - mid[i] for i in range(3)])
    # ---------------------------------------------------- drawings
    for ov in ({}, {"soundbar_pos": "sofa", "sub_pos": "under", "sec_display": "none", "disp43": "off", "ent_hinge": "north"}):
        ctx = Ctx(ov)
        for sid, (fn, _) in SHEETS.items():
            try:
                xml.dom.minidom.parseString(fn(ctx).svg())
                check(f"drawing {sid}", True)
            except Exception as e:  # noqa: BLE001
                check(f"drawing {sid} {ov}", False, repr(e))
    check("nine required drawings", sum(1 for s in SHEETS if s.startswith("D")) == 9)
    print(f"{passed} passed, {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
