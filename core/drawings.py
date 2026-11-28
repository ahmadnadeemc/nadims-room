"""Architectural drawing set, projected from the authoritative model.

D01-D09 are the nine required drawings; T01, T02 and L01 are supporting sheets.
"""
import math

from .arch import door_leaf
from .furniture import desk_curve
from .geom import Diag, ftin, mm, hull, part_bounds, part_footprint, slice_poly, cable_order_length, rect
from .materials import library
from .model import build_model
from .sheet import Sheet, L, INK, BLUE, GREY, CABLE, NOTES_X
from .tech import camera_geometry, soundbar_rect, LISTENER
from .joinery import d_columns, A_COMPARTMENTS, ac_box
from .posture import posture, monitors, eye_point, pad_polygon, platform_polygon, NAMES

WORK = {"desk", "desk_support", "mon_c", "mon_l", "mon_r", "arm_c", "arm_l", "arm_r", "camera", "kbd_platform", "kbd_arm", "keyboard", "mouse",
        "walkpad", "pc", "ps5", "controllers", "macbook", "dock", "interface", "notebook", "charger", "headphones", "mic", "patch"}

class Ctx:
    def __init__(self, overrides=None):
        self.overrides = dict(overrides or {})
        self.m = build_model(overrides)
        self.P = self.m.P
        self.M = library(self.P)
        self.clip_id = 0

    def color(self, part):
        return self.M[part["mat"]]["draw"]


class View:
    def __init__(self, sheet, scale, px, py, h0=0.0, v0=0.0, flip=True):
        """paper = (px + (h-h0)*s, py - (v-v0)*s): v grows upward on the sheet."""
        self.sh, self.s, self.px, self.py, self.h0, self.v0 = sheet, 25.4 / scale, px, py, h0, v0

    def pt(self, h, v):
        return (self.px + (h - self.h0) * self.s, self.py - (v - self.v0) * self.s)

    def poly(self, pts, **kw):
        self.sh.poly([self.pt(*p) for p in pts], **kw)

    def rect(self, h0, h1, v0, v1, **kw):
        self.poly([(h0, v0), (h1, v0), (h1, v1), (h0, v1)], **kw)

    def line(self, a, b, **kw):
        self.sh.line(*self.pt(*a), *self.pt(*b), **kw)

    def text(self, h, v, s, size=2.2, anchor="middle", dy=0, **kw):
        x, y = self.pt(h, v)
        self.sh.text(x, y + dy, s, size, anchor, **kw)

    def dim(self, a, b, offset, status="design", value=None, **kw):
        if value is None:
            value = math.dist(a, b)
        self.sh.dim(self.pt(*a), self.pt(*b), offset, status, L(value) if isinstance(value, (int, float)) else value, **kw)

    def chain(self, stops, at, offset, status, vertical=False, **kw):
        """Run of dimensions along stops; status may be one value or one per segment."""
        sts = status if isinstance(status, list) else [status] * (len(stops) - 1)
        for (a, b), st in zip(zip(stops, stops[1:]), sts):
            p, q = ((at, a), (at, b)) if vertical else ((a, at), (b, at))
            self.dim(p, q, offset, st, abs(b - a), **kw)

    def note(self, num, anchor, at):
        self.sh.bubble(*self.pt(*at), num, leader=self.pt(*anchor))

    def clip(self, ctx, h0, h1, v0, v1):
        ctx.clip_id += 1
        cid = f"clip{self.sh.number}{ctx.clip_id}"
        x0, y1 = self.pt(h0, v0)
        x1, y0 = self.pt(h1, v1)
        self.sh.o.append(f'<clipPath id="{cid}"><rect x="{x0:.2f}" y="{y0:.2f}" width="{x1 - x0:.2f}" height="{y1 - y0:.2f}"/></clipPath><g clip-path="url(#{cid})">')

    def unclip(self):
        self.sh.o.append("</g>")

    def scalebar(self, x, y, feet=4):
        ft = 12 * self.s
        for i in range(feet):
            self.sh.poly([(x + i * ft, y), (x + (i + 1) * ft, y), (x + (i + 1) * ft, y + 1.6), (x + i * ft, y + 1.6)],
                         fill=INK if i % 2 == 0 else "#ffffff", w=0.18)
        for i in range(feet + 1):
            self.sh.text(x + i * ft, y + 4.6, f"{i}'", 2.0, "middle")


def north(sh, x, y):
    sh.circle(x, y, 6, w=0.25)
    sh.poly([(x, y - 5.4), (x + 2.6, y + 3.6), (x, y + 1.6)], fill=INK)
    sh.poly([(x, y - 5.4), (x - 2.6, y + 3.6), (x, y + 1.6)], w=0.2)
    sh.text(x, y - 7.4, "A (N)", 2.4, "middle", weight=700)


# ==================================================================== plan projection
def plan_parts(ctx, v, faded=False, show_fan=False):
    parts = []
    for p in ctx.m.parts:
        ly, cid = p["layer"], p["comp"] or ""
        if p.get("detail"):
            continue
        b = part_bounds(p)
        if ly in ("ceiling", "exterior", "blind", "subject", "fan", "library", "conduit", "electrical", "doors"):
            if not (ly == "doors" and cid == "casing" and b[4] < 48):
                continue
        if ly == "walls":
            if not (b[4] < 48 < b[5]):
                continue
        elif b[4] > 80:
            continue
        if cid.startswith("bay_") or (ly == "cabinetry" and cid == "led_counter"):
            continue
        parts.append((b[5] if ly != "walls" else -100, p))
    for _, p in sorted(parts, key=lambda t: (t[0], t[1]["i"])):
        wall = p["layer"] == "walls"
        fill = "#55524e" if wall else ctx.color(p)
        stroke, op = INK, 1
        if faded and not wall:
            op, stroke = 0.28, GREY
        if p["t"] == "mesh" and (p["mat"].startswith("leaf") or p.get("ribbon")):
            for f in p["f"]:
                v.poly([(p["v"][i][0], p["v"][i][1]) for i in f], fill=fill, stroke=stroke, w=0.05, op=op)
        else:
            if p["mat"] in ("glass", "glass_smoked"):
                op = min(op, 0.6)
            v.poly(part_footprint(p), fill=fill, stroke=stroke, w=0.25 if wall else 0.11, op=op)


def door_symbols(ctx, v, which=("ent", "bath")):
    P = ctx.P
    for key in which:
        if key == "bath" and P["bath_swing"] == "out":
            leaf, *_ = door_leaf(P, key, angle=0)
            v.poly(leaf, fill="#ffffff", stroke=INK, w=0.22)
            continue
        leaf, H, d, n, ln = door_leaf(P, key, angle=90)
        v.poly(leaf, fill="#ffffff", stroke=INK, w=0.22)
        pts = [H]
        for i in range(0, 19):
            a = i * 5
            _, h2, d2, _, _ = door_leaf(P, key, angle=a)
            pts.append((h2[0] + d2[0] * ln, h2[1] + d2[1] * ln))
        v.poly(pts[1:], fill="none", stroke=INK, w=0.16, dash="1.4 1", close=False)


def library_outline(ctx, v):
    P = ctx.P
    da, dd = P["lib_d_acoustic_depth"], P["lib_d_depth"]
    L_ = P["room_l"]
    yf = L_ - P["lib_a_acoustic_depth"]
    v.poly([(0, 0), (da, 0), (da, 90), (dd, 90), (dd, yf), (101, yf), (101, L_), (0, L_)], fill="none", stroke="#6b4a2f", w=0.28, dash="2.4 1.1")


def fan_outline(ctx, v):
    W = ctx.P["room_w"]
    x, y = v.pt(W / 2, W / 2)
    v.sh.circle(x, y, 26 * v.s, stroke=GREY, w=0.18, dash="3 1.4")
    v.text(W / 2, W / 2, "52in fan above", 2.0, fill=GREY, halo=True)


def cables_plan(ctx, v, kinds=None, ids=None, width=0.55):
    for c in ctx.m.cables:
        if (kinds and c["kind"] not in kinds) or (ids and c["id"] not in ids):
            continue
        col, dash = CABLE[c["kind"]]
        v.poly([(q[0], q[1]) for q in c["pts"]], fill="none", stroke=col, w=width, dash=dash, close=False, op=0.92)


def workstation_overlay(ctx, v, labels=False):
    """Items hidden under the desk, shown dashed."""
    P = ctx.P
    st = posture(P)
    v.poly(platform_polygon(P, st["kb_dist"]), fill="none", stroke="#1257a8", w=0.35, dash="1.8 0.9")
    v.poly(pad_polygon(P, st["pad"]), fill="none", stroke="#2f6b3a", w=0.35, dash="3 1.2")
    other = "deployed" if st["pad"] == "parked" else "parked"
    v.poly(pad_polygon(P, other), fill="none", stroke="#2f6b3a", w=0.2, dash="0.7 0.9")


def ac_outline(ctx, v):
    y0, y1, _, _ = ac_box(ctx.P)
    v.rect(0, ctx.P["ac_d"], y0, y1, fill="none", stroke="#c0392b", w=0.4, dash="2 0.9")


def tag(v, x, y, s, size=2.1, **kw):
    v.text(x, y, s, size, weight=600, halo=True, **kw)


# ==================================================================== D01
def d01(ctx):
    P = ctx.P
    sh = Sheet("D01", "Complete room overhead plan", "Furniture, equipment, audio, primary cable route and clearances", "1 : 18", brand=P["brand"])
    v = View(sh, 18, 62, 240, 0, 0)
    W, Ln = P["room_w"], P["room_l"]
    st = posture(P)
    v.rect(0, W, 0, Ln, fill="#f6f2ea", stroke="none")
    plan_parts(ctx, v)
    door_symbols(ctx, v)
    library_outline(ctx, v)
    fan_outline(ctx, v)
    workstation_overlay(ctx, v)
    ac_outline(ctx, v)
    cables_plan(ctx, v, ids=["H1", "E1", "E2"], width=0.65)
    G = Diag(W)
    mlp = (LISTENER[0], LISTENER[1])
    tvc = (46.9, Ln - 3.6)
    v.line(mlp, tvc, stroke="#a0338a", w=0.2, dash="3 1")
    x, y = v.pt(*mlp)
    sh.circle(x, y, 1.5, "#a0338a", "#ffffff", 0.3)
    tag(v, (mlp[0] + tvc[0]) / 2 - 4, (mlp[1] + tvc[1]) / 2 - 6, f"viewing {ftin(math.dist(mlp, tvc))}", fill="#a0338a")
    for lab, x_, y_ in (("A", 72, 147), ("C", 9, -3), ("D", -3, 108), ("B", 147, 40)):
        px, py = v.pt(x_, y_)
        sh.circle(px, py, 3.4, "#ffffff", INK, 0.45)
        sh.text(px, py + 1.3, lab, 3.6, "middle", weight=700)
    v.chain([0, 101, 115, 144], Ln + 6, 4.5, ["design", "design", "measured"])
    v.dim((0, Ln + 6), (W, Ln + 6), 10.5, "measured")
    v.chain([0, 18, 90, 144], -6, -4.5, "measured")
    v.dim((0, -6), (W, -6), -10.5, "measured")
    for a, b, stt in ((144, 127, "measured"), (127, 86, "measured"), (86, 0, "design")):
        v.dim((W + 6, a), (W + 6, b), 5.5, stt)
    for a, b in ((0, 86), (86, 144)):
        v.dim((-6, a), (-6, b), 5.5, "design", side=1)
    v.dim((-6, 0), (-6, 144), 11.5, "measured")
    front = P["ctr_depth"] + P["sofa_depth"]
    if st["chair_at"] == "desk":
        chair_l = min(q[0] for p in ctx.m.parts if p["comp"] == "chair" for q in part_footprint(p))
        v.dim((front, 66), (chair_l, 66), 0.01, ext=False)
    v.dim((95, 86), (95, 128), 0.01, ext=False)
    v.dim((16, 80), (front, 80), 0.01, ext=False)
    v.dim((0, 100), (16, 100), 0.01, ext=False)
    tag(v, 28, 62, "SOFA (one piece)", rot=-90)
    tag(v, 71, 6.5, "SOFA (C)")
    tag(v, 30, 135, "COUNTER A")
    tag(v, 7.5, 113, "COUNTER D", rot=-90)
    tag(v, 47, 147.5, "75in TV", 1.9)
    tag(v, 129.5, 139, "BATH DOOR", 1.9)
    tag(v, 132, 108, "ENTRANCE", 2.0)
    S = monitors(P, st)
    pad = pad_polygon(P, st["pad"])
    pc_ = (sum(p[0] for p in pad) / 4, sum(p[1] for p in pad) / 4)
    bar = soundbar_rect(P)
    ay0, ay1, _, _ = ac_box(P)
    kb = G.dl(st["kb_dist"], -9)
    items = [
        (1, S["c"]["centre"], (108, 16), "Three 32in monitors on wall arms: OLED centre on the 45 deg axis, side screens along Walls B and C."),
        (2, (135, 66), (120, 70), "Desktop tower, glass side to room."),
        (3, tuple(G.dl(13, 0)), (122, 2) if False else (126, -2) if False else (116, 8), "PS5 Pro flat in the corner behind the centre screen."),
        (4, (97, 17), (82, 34), "MacBook + dock on the Wall C wing."),
        (5, tuple(G.dl(st["chair_dist"], st["chair_side"])) if st["chair_at"] == "desk" else (68, 98), (80, 62), "Task chair (adjustable)."),
        (6, tuple(kb), (92, 76), "Keyboard platform under the desk (blue dashed), shown in the selected posture."),
        (7, pc_, (106, 80), "Walking pad (green dashed: current; dotted: other position)."),
        (8, ((bar[0] + bar[1]) / 2, (bar[2] + bar[3]) / 2), (34, 47) if P["soundbar_pos"] == "sofa" else (34, 120),
         "Atmos soundbar: " + ("behind sofa on counter D." if P["soundbar_pos"] == "sofa" else "on counter A under the television.")),
        (9, (23, 93) if P["sub_pos"] == "pod" else (60, 25), (40, 98) if P["sub_pos"] == "pod" else (62, 44), "Subwoofer: " + ("slatted end pod." if P["sub_pos"] == "pod" else "open bay under sofa.")),
        (10, (15, 4.4), (31, 18), "Left rear surround."),
        (11, (97, 4.4), (80, 18), "Right rear surround (above the raised monitor)."),
        (12, (142.5, 100), (128, 96), "TV HDMI runs above both doors."),
        (13, (4, (ay0 + ay1) / 2), (31, (ay0 + ay1) / 2 + 6), "Existing AC, high on Wall D (red dashed; size assumed)."),
    ]
    sh.heading("Keynotes")
    for n, anchor, at, text in items:
        v.note(n, anchor, at)
        sh.keynote(n, text)
    sh.dim_legend()
    sh.heading("Line types")
    for label, col, dash in (("Upper library above", "#6b4a2f", "2.4 1.1"), ("HDMI route", *CABLE["hdmi"]), ("Main seat to television", "#a0338a", "3 1")):
        sh.line(NOTES_X, sh.notes_y - 0.8, NOTES_X + 10, sh.notes_y - 0.8, col, 0.6, dash)
        sh.text(NOTES_X + 13, sh.notes_y, label, 2.3)
        sh.notes_y += 4.2
    sh.para(f"Posture shown: {st['name'].lower()}. All postures are compared on W01.", 2.2)
    north(sh, 292, 24)
    v.scalebar(11, 258)
    return sh


# ==================================================================== elevations
def elevation(ctx, wall, sh, v):
    P = ctx.P
    W, Ln, H = P["room_w"], P["room_l"], P["room_h"]
    hmap = {"A": lambda x, y: x, "B": lambda x, y: Ln - y, "C": lambda x, y: W - x, "D": lambda x, y: y}[wall]
    # nearest-to-viewer coordinate; larger key = farther away = drawn first
    far = {"A": lambda b: b[2], "B": lambda b: b[0], "C": lambda b: -b[3], "D": lambda b: -b[1]}[wall]
    v.rect(0, 144, 0, H, fill="#f3f0e9", stroke=INK, w=0.35)
    chosen, ghosts = [], []
    for p in ctx.m.parts:
        ly, cid, pw = p["layer"], p["comp"] or "", p.get("wall")
        if p.get("detail"):
            continue
        if ly in ("walls", "ceiling", "exterior", "blind", "subject", "floor", "fan", "rug") or p.get("door") or ly == "blind":
            continue
        b = part_bounds(p)
        take = ghost = False
        if cid in ("counter", "cabinets", "led_counter") and not pw:
            # L-shaped pieces sort by the face seen on this elevation; the carcass sits just behind its door fronts
            inset = 1.0 if cid == "cabinets" else 0.0
            b = (b[0], P["ctr_depth"] - inset, Ln - P["ctr_depth"] + inset, b[3], b[4], b[5])
        if wall == "A":
            take = (pw == "A" or cid in ("counter", "cabinets")) and b[3] > 100
        elif wall == "B":
            take = (pw == "B" or cid in WORK or cid == "key")
            ghost = cid == "chair"
        elif wall == "C":
            take = (pw == "C" or cid in WORK or cid == "fill" or (ly == "sofa" and b[2] < 29)) and b[2] < 41
            ghost = cid == "chair"
        else:
            take = (pw == "D" or cid in ("counter", "cabinets", "led_counter", "rears") or (ly in ("sofa", "audio", "lamps") and b[1] <= 53.5)) and b[0] < 53
            if cid == "rears" and b[0] > 40:
                take = False
            ghost = ly == "sofa" and b[1] > 53.5
        if ghost:
            ghosts.append(p)
        elif take:
            if cid != "rim":
                chosen.append((far(b), -(b[5] - b[4]) * 0.001, p["i"], p))

    # doors (drawn closed)
    if wall in "AB":
        h0 = P["bath_x0"] if wall == "A" else P["ent_from_a"]
        w_ = P["bath_w"] if wall == "A" else P["ent_w"]
        cw = P["casing_w"]
        left = h0 - cw
        right = h0 + w_ + (0 if wall == "A" else cw)
        v.rect(left, right, 0, P["door_h"] + cw, fill="#9a9da2", w=0.2)
        v.rect(h0, h0 + w_, 0, P["door_h"], fill=ctx.M["timber_dark"]["draw"], w=0.28)
        for z0, z1 in ((8, 38), (46, 76)):
            v.rect(h0 + 4, h0 + w_ - 4, z0, z1, fill="none", w=0.12)
        hinge_y = P["ent_hinge"]
        handle_right = (wall == "A" and P["bath_hinge"] == "left") or (wall == "B" and hinge_y == "north")
        hx = h0 + w_ - 6 if handle_right else h0 + 2
        v.rect(hx, hx + 4, 39.5, 40.5, fill="#c6a773", w=0.1)
        v.text(h0 + w_ / 2, 62, ("Bathroom door" if wall == "A" else "Entrance door"), 2.4, weight=600, halo=True)
        v.text(h0 + w_ / 2, 57, f"{ftin(w_)} x {ftin(P['door_h'])}", 2.1, halo=True)

    for _, _, _, p in sorted(chosen, key=lambda t: (-t[0], t[1], t[2])):
        fill = ctx.color(p)
        op = 1
        if p["layer"] == "sofa" and wall == "D" and p["comp"] in ("sofa", "cushions"):
            op = 0.7
        if p["mat"] in ("glass", "glass_smoked"):
            op = 0.55
        if p["t"] == "prism":
            hs = [hmap(x, y) for x, y in p["poly"]]
            v.rect(min(hs), max(hs), p["z0"], p["z1"], fill=fill, w=0.11, op=op)
        elif p["mat"].startswith("leaf") or p.get("ribbon"):
            for f in p["f"]:
                v.poly([(hmap(p["v"][i][0], p["v"][i][1]), p["v"][i][2]) for i in f], fill=fill, w=0.05, op=op)
        else:
            pts = hull([(hmap(q[0], q[1]), q[2]) for q in p["v"]])
            if len(pts) > 2:
                v.poly(pts, fill=fill, w=0.09, op=op)
    for p in ghosts:
        if p["t"] == "prism":
            hs = [hmap(x, y) for x, y in p["poly"]]
            v.rect(min(hs), max(hs), p["z0"], p["z1"], fill="none", stroke=GREY, w=0.13, dash="1.2 0.8")
        else:
            pts = hull([(hmap(q[0], q[1]), q[2]) for q in p["v"]])
            if len(pts) > 2:
                v.poly(pts, fill="none", stroke=GREY, w=0.13, dash="1.2 0.8")
    v.line((-4, 0), (148, 0), w=0.6)


def hatch(v, h0, h1, z0, z1, step=3.2):
    v.rect(h0, h1, z0, z1, fill="#d9d4ca", stroke=INK, w=0.3)
    k = z0 - (h1 - h0)
    while k < z1:
        a_h, a_z = h0, k
        if a_z < z0:
            a_h, a_z = h0 + (z0 - k), z0
        b_h, b_z = h1, k + (h1 - h0)
        if b_z > z1:
            b_h, b_z = h1 - (b_z - z1), z1
        if b_h > a_h:
            v.line((a_h, a_z), (b_h, b_z), w=0.09)
        k += step


def elev_cables(ctx, v, wall):
    P = ctx.P
    W, Ln = P["room_w"], P["room_l"]
    hmap = {"A": lambda q: q[0], "B": lambda q: Ln - q[1], "C": lambda q: W - q[0], "D": lambda q: q[1]}[wall]
    near = {"A": lambda q: q[1] > Ln - 5, "B": lambda q: q[0] > W - 6 and q[0] <= W, "C": lambda q: q[1] < 5 and q[1] >= 0, "D": lambda q: q[0] < 5}[wall]
    for c in ctx.m.cables:
        col, dash = CABLE[c["kind"]]
        for a, b in zip(c["pts"], c["pts"][1:]):
            if near(a) and near(b):
                v.line((hmap(a), a[2]), (hmap(b), b[2]), stroke=col, w=0.28, dash=dash, op=0.85)


def elev_outlets(ctx, v, wall, labels=True):
    P = ctx.P
    W, Ln = P["room_w"], P["room_l"]
    face = {"A": "-y", "B": "-x", "C": "+y", "D": "+x"}[wall]
    hmap = {"A": lambda q: q[0], "B": lambda q: Ln - q[1], "C": lambda q: W - q[0], "D": lambda q: q[1]}[wall]
    seen = []
    for o in ctx.m.outlets:
        if o["face"] != face or o["id"] == "D-AV3":
            continue
        q = o["pos"]
        h, z = hmap(q), q[2]
        col = CABLE["power"][0] if o["kind"] == "power" else CABLE["ethernet"][0] if o["kind"] == "ethernet" else CABLE["hdmi"][0]
        v.rect(h - 1.5, h + 1.5, z - 1.5, z + 1.5, fill="#ffffff", stroke=col, w=0.35)
        v.line((h - 0.7, z), (h + 0.7, z), stroke=col, w=0.35)
        if labels:
            stagger = 3.6 if any(abs(h - a) < 8 and abs(z - b) < 4 for a, b in seen) and len(seen) % 2 else -4.2
            v.text(h, z + stagger, o["id"], 1.55, fill=col, halo=True)
        seen.append((h, z))


def d02(ctx):
    P = ctx.P
    sh = Sheet("D02", "Wall A front elevation", "North wall: media composition, library, bathroom door", "1 : 16", brand=P["brand"])
    v = View(sh, 16, 40, 246)
    elevation(ctx, "A", sh, v)
    hatch(v, 0, P["lib_d_depth"], P["lib_base"], P["lib_top"])
    hatch(v, 0, P["ctr_depth"], 0, P["ctr_h"] - 0.0)
    hatch(v, 142.25, 144, 85, 89.8, 1.4)
    tb, th, tw = P["tv_bottom"], P["tv_h"], P["tv_w"]
    cx = (12.75 + 81.125) / 2
    t0, t1 = cx - tw / 2, cx + tw / 2
    v.chain([0, 101, 115, 144], 0, -6, ["design", "design", "measured"])
    v.dim((0, 0), (144, 0), -13, "measured")
    v.dim((t0, tb), (t1, tb), 3.2, "design", tw)
    base = P["lib_base"]
    v.chain([0, 30, base, tb + th, 77, 99.5, 121, 132], 0, 7, "design", vertical=True)
    v.text(52, (30 + base) / 2 + 2.6, f"clear gap {ftin(base - 30)} - same on Wall D", 1.9, fill=BLUE, halo=True) if P["soundbar_pos"] != "tv" else None
    v.dim((0, 0), (0, 132), 15, "measured")
    v.chain([0, 82], 144, -5.5, "measured", vertical=True)
    v.chain([82, 132], 144, -5.5, "design", vertical=True)
    v.chain([12, 44, 72, 101], 132, 4.2, "design")
    for _, x0, x1, z0, z1, _, _ in A_COMPARTMENTS:
        v.text((x0 + x1) / 2, z1, f"{x1 - x0:g} x {z1 - z0:g}", 1.75, dy=4.1, fill=BLUE, halo=True, italic=True)
    v.text((12.75 + 81.125) / 2, 90.5, P["brand"], 3.6, fill="#2b2418", weight=700, spacing=0.6) if False else None
    v.text(53, 87.6, P["brand"], 2.7, fill="#2b2418", weight=700, spacing=0.5)
    if P["sec_display"] != "none":
        w_ = 16.5 if P["sec_display"] == "32P" else 14.25
        h_ = 28.3 if P["sec_display"] == "32P" else 24.3
        sx = (81.875 + 100.25) / 2
        v.dim((sx - w_ / 2, 55.4 - h_ / 2), (sx + w_ / 2, 55.4 - h_ / 2), -3.2, "design", w_)
    for n, anchor, at, text in (
        (1, (30, 66), (20, 66), f"75in Mini-LED TV, lower edge {ftin(tb)} (adjustable 33-38in), VESA 400 x 400 on a low-profile mount."),
        (2, (91, 60), (108, 70), "Auxiliary portrait panel on its own arm; swap size or remove in the options panel."),
        (3, (60, 18), (60, 10), "Slatted ventilated AV cabinet: router, switch, fibre terminal, cable drop."),
        (4, (53, 90), (66, 93), "Backlit wordmark in the central compartment: sits behind the founder on camera."),
        (5, (108, 45), (108, 60) if False else (110, 33), "Tall planter in the 14in separation to the door."),
        (6, (130, 87), (136, 100), "Two segregated trunks above the doors: low voltage over power."),
        (7, (6, 108), (22, 128), "Hatched: Wall D joinery seen in profile."),
        (9, (77, (30 + P["lib_base"]) / 2), (80, 19), f"Clear {ftin(P['lib_base'] - 30)} gap above the worktop: no upright, door or column comes down into it."),
    ) + (((8, (30, P["ctr_h"] + 1.4), (22, 22), "Atmos soundbar on the worktop, below the television."),) if P["soundbar_pos"] == "tv" else ()):
        v.note(n, anchor, at)
        if n == 1:
            sh.heading("Keynotes")
        sh.keynote(n, text)
    sh.dim_legend()
    sh.para(f"TV top {ftin(tb + th)}. Blue figures in the library: width x height in inches, board centre to centre. Cable routes and outlets are on T01.")
    sh.text(v.pt(0, 0)[0], 266, "Wall D", 2.4, fill=GREY)
    sh.text(v.pt(144, 0)[0], 266, "Wall B", 2.4, "end", GREY)
    return sh


def d04(ctx):
    P = ctx.P
    sh = Sheet("D04", "Wall B front elevation", "East wall: entrance, workstation, equipment, lighting and connections", "1 : 16", brand=P["brand"])
    v = View(sh, 16, 40, 246)
    elevation(ctx, "B", sh, v)
    elev_cables(ctx, v, "B")
    elev_outlets(ctx, v, "B")
    st = posture(P)
    S = monitors(P, st)
    v.chain([0, 17, 58, 144], 0, -6, "measured")
    v.dim((0, 0), (144, 0), -13, "measured")
    v.chain([0, 82], 0, 7, "measured", vertical=True)
    v.chain([82, 132], 0, 7, "design", vertical=True)
    h = P["desk_h"]
    v.chain([0, h, S["l"]["z0"], S["l"]["z1"]], 144, -5.5, "design", vertical=True)
    v.dim((144, 0), (144, camera_geometry(P)["lens"][2]), -14, "design")
    v.dim((144, 0), (144, 132), -22.5, "measured")
    h_of = lambda vv: 144 - vv
    v.dim((h_of(S["side_end"]), S["l"]["z1"]), (h_of(S["side_start"]), S["l"]["z1"]), 3.5, "design", P["mon_s_w"])
    v.dim((h_of(75.0), h + 18.1), (h_of(56.7), h + 18.1), 3.5, "design", 18.3)
    for n, anchor, at, text in (
        (1, (h_of(44), S["l"]["z0"] + 12), (h_of(34), 84), "Left monitor (MAG 325QF), pushed back flat to Wall B on its jointed wall arm."),
        (2, (h_of(70), 40), (h_of(76), 62), "Desktop tower past the left monitor, rear toward the content end."),
        (3, (h_of(9), 44), (h_of(6), 66), "Centre OLED seen at 45 deg; camera on top."),
        (4, (h_of(38), 66), (h_of(22), 100), "Key light panel above the tallest monitor position."),
        (5, (h_of(70), 76), (h_of(68), 112), "Plain wall."),
        (6, (11, 47), (8, 105), "Switches and room distribution board on the latch side of the door."),
        (7, (30, 88.8), (40, 101), "Segregated data (upper) and power (lower) trunking."),
        (8, (h_of(60), 3), (h_of(64), 17), "Walking pad stored flat under the wing; no pedestal or middle leg." if st["pad"] == "parked" else "Walking pad in the walking position."),
        (9, (h_of(34), st["kb_z"]), (h_of(20), 14), "Keyboard platform and arm under the top (platform end-on)."),
    ):
        v.note(n, anchor, at)
        if n == 1:
            sh.heading("Keynotes")
        sh.keynote(n, text)
    sh.heading("Outlet tags")
    sh.para("P-E essential (battery-backed). P-N normal. D-ETH network. D-AV HDMI plates. D-ENT service entry.")
    sh.dim_legend()
    sh.para(f"Posture shown: {st['name'].lower()}. Chair dashed.", 2.2)
    sh.text(v.pt(0, 0)[0], 266, "Wall A", 2.4, fill=GREY)
    sh.text(v.pt(144, 0)[0], 266, "Wall C", 2.4, "end", GREY)
    return sh


def d06(ctx):
    P = ctx.P
    sh = Sheet("D06", "Wall C front elevation", "South wall: window, sofa, desk wing, monitor corner and Wall D counter return", "1 : 16", brand=P["brand"])
    v = View(sh, 16, 40, 246)
    elevation(ctx, "C", sh, v)
    hatch(v, 144 - P["ctr_depth"], 144, 0, P["ctr_h"])
    hatch(v, 144 - P["lib_d_acoustic_depth"], 144, P["lib_base"], P["lib_top"])
    sill, head = P["win_sill"], P["win_sill"] + P["win_h"]
    v.chain([0, 54, 126, 144], 0, -6, "measured")
    v.chain([0, 54, 128, 144], 0, -13, ["design", "design", "design"])
    v.chain([0, sill, head, 132], 0, 7, ["measured", "measured", "design"], vertical=True)
    v.dim((0, 0), (0, 132), 15, "measured")
    v.dim((54, head), (126, head), 4, "measured")
    v.chain([0, P["sofa_seat_h"], P["sofa_back_h"]], 126, -4.5, "design", vertical=True)
    v.chain([0, P["ctr_h"]], 144, -5.5, "design", vertical=True)
    x, y = v.pt(90, sill)
    sh.text(x, y - 2.2, f"sill {ftin(sill)}  /  sofa back {ftin(P['sofa_back_h'])}  =  {ftin(sill - P['sofa_back_h'])} below sill", 2.2, "middle", BLUE, 600, halo=True)
    for n, anchor, at, text in (
        (1, (90, 80), (90, 92), "Two-sash sliding window with recessed blackout blind; no swing clearance needed."),
        (2, (38, 40), (30, 70), "Right monitor pushed back along Wall C on its jointed arm; centre OLED beyond."),
        (3, (100, 22), (100, 52), "Wall C sofa section: primary cinema seat facing the television."),
        (4, (133, 58), (117, 66), "Left rear surround between library and window."),
        (5, (47, 79), (60, 100), "Right rear surround raised above the walking-height monitor line."),
        (6, (137, 70), (117, 122) if False else (118, 112), "Wall D counter and library return (hatched)."),
        (7, (16, 96), (14, 116), "Fill light on its wall arm."),
    ):
        v.note(n, anchor, at)
        if n == 1:
            sh.heading("Keynotes")
        sh.keynote(n, text)
    sh.dim_legend()
    sh.para("Section cut taken 41in out from Wall C: equipment further along Wall B is omitted; the chair is dashed.")
    sh.text(v.pt(0, 0)[0], 266, "Wall B", 2.4, fill=GREY)
    sh.text(v.pt(144, 0)[0], 266, "Wall D", 2.4, "end", GREY)
    return sh


def d08(ctx):
    P = ctx.P
    sh = Sheet("D08", "Wall D front elevation", "West wall: floating library, clear counter, storage, one-piece sofa and AC", "1 : 16", brand=P["brand"])
    v = View(sh, 16, 40, 246)
    elevation(ctx, "D", sh, v)
    hatch(v, 144 - P["lib_a_depth"], 144, P["lib_base"], P["lib_top"])
    cols = d_columns(P)
    base = P["lib_base"]
    ay0, ay1, az0, az1 = ac_box(P)
    v.chain([c[0] for c in cols] + [cols[-1][1], 144], 132, 4.2, "design")
    v.chain([0, P["sofa_d_len"], 144], 0, -6, "design")
    v.dim((0, 0), (144, 0), -13, "measured")
    v.chain([0, 30] + cols[0][2] + [132], 0, 7, "design", vertical=True)
    v.dim((0, 0), (0, 132), 15, "measured")
    v.chain([0, P["sofa_seat_h"], P["sofa_back_h"], 30, base, round(az0, 2), round(az1, 2), 132], 144, -5.5, "design", vertical=True)
    for i, (y0, y1, lv) in enumerate(cols):
        for t in range(len(lv) - 1):
            v.text((y0 + y1) / 2, lv[t + 1], f"{y1 - y0:g} x {lv[t + 1] - lv[t]:g}", 1.7, dy=3.9, fill=BLUE, halo=True, italic=True)
    v.dim((ay0, az0), (ay1, az0), 0.01, "design", P["ac_w"], ext=False)
    for n, anchor, at, text in (
        (1, (110, 33.5), (126, 22), f"Clear {ftin(base - 30)} gap above one unbroken worktop; shelving hangs from the wall."),
        (2, (112, (cols[4][2][1] + cols[4][2][2]) / 2), (127, 90), "43in research display (optional)." if P["disp43"] == "on" else "Display bay fitted as shelving."),
        (3, (137, 100), (137, 112), "Hatched: Wall A library in profile; the corner column behind stops at the gap line."),
        (4, ((ay0 + ay1) / 2, (az0 + az1) / 2), (ay1 + 12, 127), "Your AC at the centre of the wall (size assumed). Shelves below stop short so it can blow freely."),
        (5, (93, 10), (104, 8), "Subwoofer end pod with open slats." if P["sub_pos"] == "pod" else "Subwoofer under the Wall C seat."),
        (6, (60, 15), (70, 5), "One-piece sofa seat and back cushion along the full run."),
        (7, (22, 57), (13, 64), "Adjustable reading lamps."),
    ):
        v.note(n, anchor, at)
        if n == 1:
            sh.heading("Keynotes")
        sh.keynote(n, text)
    sh.heading("Compartment key")
    total = sum(len(c[2]) - 1 for c in cols)
    sh.para(f"{total} compartments (previously 16). Blue figures: width x height in inches, board centre to centre. AC and display columns are narrower or wider than the original 23-36 range by design.")
    sh.dim_legend()
    sh.text(v.pt(0, 0)[0], 266, "Wall C", 2.4, fill=GREY)
    sh.text(v.pt(144, 0)[0], 266, "Wall A", 2.4, "end", GREY)
    return sh


# ==================================================================== vertical sections
def section_mark(v, a, b, letter):
    v.line(a, b, stroke="#b3261e", w=0.35, dash="5 1.2 1 1.2")
    for p in (a, b):
        x, y = v.pt(*p)
        v.sh.circle(x, y, 2.4, "#ffffff", "#b3261e", 0.4)
        v.sh.text(x, y + 0.9, letter, 2.6, "middle", "#b3261e", 700)


def section(ctx, v, axis, c, hrange, zmax=132):
    """Cut through the model at x=c (axis 0, horizontal = y) or y=c (axis 1, horizontal = x)."""
    h0, h1 = hrange
    v.rect(h0, h1, 0, zmax, fill="#fbfaf7", stroke="none")
    items = []
    for p in ctx.m.parts:
        if p.get("detail") or p["layer"] in ("exterior", "blind", "subject", "fan", "floor"):
            continue
        if p["t"] == "prism":
            for a, b in slice_poly([tuple(q) for q in p["poly"]], axis, c):
                if b > h0 and a < h1 and p["z0"] < zmax:
                    items.append((p["z0"], p["i"], p, [(max(a, h0), p["z0"]), (min(b, h1), p["z0"]), (min(b, h1), min(p["z1"], zmax)), (max(a, h0), min(p["z1"], zmax))]))
        else:
            near = [(q[1 - axis], q[2]) for q in p["v"] if abs(q[axis] - c) < 2.5]
            if len(near) > 3 and not p.get("twoside"):
                pts = hull(near)
                if len(pts) > 2 and all(h0 <= q[0] <= h1 and q[1] <= zmax for q in pts):
                    items.append((min(q[1] for q in pts), p["i"], p, pts))
    for _, _, p, pts in sorted(items, key=lambda t: (t[0], t[1])):
        v.poly(pts, fill="#55524e" if p["layer"] == "walls" else ctx.color(p), w=0.16, op=0.6 if p["mat"].startswith("glass") else 1)
    v.line((h0, 0), (h1, 0), w=0.6)


def diag_section(ctx, v, mode, labels=True):
    """Section on the 45 degree axis, projected from the model in one posture."""
    model = ctx.m if mode == posture(ctx.P)["mode"] else build_model(dict(ctx.overrides, posture=mode))
    P = model.P
    st = posture(P)
    W = P["room_w"]
    d_of = lambda x, y: ((W - x) + y) * math.sqrt(0.5)
    v.line((-3, 0), (92, 0), w=0.55)
    v.rect(-3, 0, 0, 84, fill="#55524e")
    v.rect(0, P["desk_cove"] * math.sqrt(2), P["desk_h"] - P["desk_t"], P["desk_h"], fill=ctx.M["timber"]["draw"])
    v.line((0.7, 31), (0.7, 84), stroke="#55524e", w=0.8)
    order = ["walkpad", "chair", "arm_c", "kbd_arm", "mon_c", "camera", "kbd_platform", "keyboard", "subject"]
    for cid in order:
        if cid == "walkpad" and st["pad"] != "deployed":
            continue
        if cid == "chair" and st["chair_at"] != "desk":
            continue
        for p in model.parts:
            if p["comp"] != cid or p.get("detail"):
                continue
            col = "#9fb3c8" if cid == "subject" else "#2f3033" if cid == "mon_c" else ctx.M[p["mat"]]["draw"]
            if p["t"] == "prism":
                ds = [d_of(*q) for q in p["poly"]]
                v.rect(max(0, min(ds)), max(ds), p["z0"], p["z1"], fill=col, w=0.09)
            else:
                pts = hull([(d_of(q[0], q[1]), q[2]) for q in p["v"]])
                if len(pts) > 2:
                    v.poly(pts, fill=col, w=0.05 if cid == "subject" else 0.09)
    S = monitors(P, st)
    mid = (S["c"]["z0"] + S["c"]["z1"]) / 2
    v.line((0.7, mid - 1), (st["mon_d"] - P["mon_c_t"], mid), stroke="#222", w=0.7)
    eye = (st["eye_d"], st["eye_h"])
    v.line(eye, (st["mon_d"], S["c"]["z1"] - 0.4), stroke="#a0338a", w=0.18, dash="1.6 0.8")
    v.line(eye, (st["mon_d"], S["c"]["z0"] + 0.75), stroke="#a0338a", w=0.18, dash="1.6 0.8")
    if labels:
        v.dim((st["mon_d"], 80), (st["eye_d"], 80), 0.01, "design", st["eye_d"] - st["mon_d"], ext=False)
        v.chain([0, round(st["kb_z"], 2)], 80, -2.5, "design", vertical=True)
        v.chain([0, round(st["eye_h"], 2)], 88, -2.5, "design", vertical=True)
        v.dim((0, S["c"]["z0"]), (0, 0), 6.5, "design", S["c"]["z0"])
    return st


def d03(ctx):
    P = ctx.P
    sh = Sheet("D03", "Wall A overhead detail", "Counter, mounting, bathroom approach and the junction with Wall D", "1 : 14, section 1 : 30", brand=P["brand"])
    v = View(sh, 14, 22, 140, -6, 94)
    v.rect(-6, 150, 94, 150, fill="#f6f2ea", stroke="none")
    v.clip(ctx, -6, 150, 94, 150)
    plan_parts(ctx, v)
    door_symbols(ctx, v)
    library_outline(ctx, v)
    cables_plan(ctx, v, ids=["H1", "E1", "E2", "N2"], width=0.45)
    v.rect(115, 144, 114, 144, fill="none", stroke="#c0392b", w=0.35, dash="2 1.2")
    v.unclip()
    tag(v, 129.5, 117, "29 x 30 bathroom approach", 2.0, fill="#c0392b")
    tag(v, 4, 100, "WALL D", 2.2, rot=-90)
    v.chain([0, 12, 101, 115, 144], 150, 4.5, ["design", "design", "design", "measured"])
    tw = P["tv_w"]
    cx = (12.75 + 81.125) / 2
    v.dim((cx - tw / 2, 136), (cx + tw / 2, 136), 0.01, "design", tw, ext=False)
    v.chain([128, 144], 101, -3.5, "design", vertical=True)
    v.chain([144 - P["lib_a_acoustic_depth"], 144], 12, 0.01, "design", vertical=True, ext=False)
    v.dim((60, 140.4), (60, 144), 0.01, "design", 3.6, ext=False)
    v.dim((16, 108), (101, 108), 0.01, "design", 85, ext=False)
    v.dim((115, 96), (144, 96), 0.01, "measured", 29, ext=False)
    for n, anchor, at in ((1, (47, 141), (40, 122)), (2, (91, 142), (86, 121)), (3, (8, 136), (24, 120)), (4, (106.4, 137.4), (106, 120)), (5, (58, 128.8), (66, 100)), (6, (47, 142.7), (28, 103))):
        v.note(n, anchor, at)
    section_mark(v, (47, 98), (47, 147), "A")
    # section through the television
    s = View(sh, 30, 62, 262, 96, 0)
    section(ctx, s, 0, 47.0, (96, 150))
    s.chain([128, 144], 0, -4, "design")
    s.chain([144 - P["lib_a_acoustic_depth"], 144], 121, 4, "design")
    s.chain([0, P["ctr_h"], P["tv_bottom"], P["tv_bottom"] + P["tv_h"], P["lib_top"], 132], 96, 6, "design", vertical=True)
    sh.text(135, 196, "SECTION A-A", 3.2, weight=700)
    sh.text(135, 202, "Through the television at x = 3'-11\", looking west", 2.5, fill=GREY)
    # eye line
    s.line((96, LISTENER[2]), (116, LISTENER[2]), stroke="#a0338a", w=0.25, dash="2 1")
    s.text(106, LISTENER[2], "seated eye 40in", 1.8, dy=-1, fill="#a0338a")
    sh.heading("Keynotes")
    for n, t in ((1, f"TV face {ftin(144 - 140.4)} off the wall including mount; lower edge {ftin(P['tv_bottom'])}."),
                 (2, "Auxiliary display on its own arm, independent of the television."),
                 (3, "Continuous corner: the worktop runs through unbroken; the column above starts at the gap line."),
                 (4, "Planter keeps clear of the casing. Counter end to door casing: 11 1/2in."),
                 (5, f"Shelves from 77in up are {P['lib_a_acoustic_depth']}in deep, {P['ctr_depth'] - P['lib_a_acoustic_depth']}in behind the counter front, clear of the soundbar's upward drivers."),
                 (6, "Fluted media panel with the cable passage in the worktop behind the TV.")):
        sh.keynote(n, t)
    sh.heading("Approach and clearance")
    ent = P["ent_hinge"]
    sh.para(f"Entrance leaf (hinged {ent}, opening {P['ent_swing']}) is shown at 90 deg. Counter A ends at x = 101; the leaf reaches x = {144 - P['ent_w']:g}.")
    sh.para("Open floor between counter A and the desk end: 42in.")
    sh.dim_legend()
    north(sh, 292, 170)
    return sh


def d05(ctx):
    P = ctx.P
    sh = Sheet("D05", "Wall B overhead detail", "Organic desk geometry, equipment, chair and entrance clearance", "1 : 15", brand=P["brand"])
    v = View(sh, 15, 34, 255, 78, -6)
    v.rect(78, 150, -6, 134, fill="#f6f2ea", stroke="none")
    v.clip(ctx, 78, 150, -6, 134)
    plan_parts(ctx, v)
    door_symbols(ctx, v, ("ent",))
    v.unclip()
    W = P["room_w"]
    G = Diag(W)
    full, edge = desk_curve(P)
    # control polygon of the user edge
    cl, ce, bl, bd = P["desk_c_len"], P["desk_c_end"], P["desk_b_len"], P["desk_b_depth"]
    c, ext = P["desk_cove"], P["desk_ext_depth"]
    segs = [((cl, ce), (cl - 8, ce + .5), (c + 6, c - 6), (c, c)), ((c, c), (c - 6, c + 6), (bd, 48), (bd, 58)),
            ((bd, 58), (bd, 66), (ext, bl - 18), (ext, bl - 10)), ((ext, bl - 10), (ext, bl - 4), (ext - 3.5, bl), (ext - 8, bl))]
    v.poly([G.uv(u, w) for u, w in edge], fill="none", stroke="#b3261e", w=0.5, close=False)
    for s in segs:
        for a, b in ((s[0], s[1]), (s[3], s[2])):
            v.line(G.uv(*a), G.uv(*b), stroke="#b3261e", w=0.15, dash="0.8 0.6")
            sh.circle(*v.pt(*G.uv(*b)), 0.55, "#ffffff", "#b3261e", 0.2)
        sh.circle(*v.pt(*G.uv(*s[0])), 0.8, "#b3261e", "none", 0)
    # station depths along Wall B
    from .geom import slice_poly as sp
    poly = [G.uv(u, w) for u, w in full]
    for y in (48, 62, 75):
        hit = sp(poly, 1, y)
        if hit:
            x0 = hit[-1][0]
            v.dim((x0, y), (W, y), 0.01, "design", W - x0, ext=False)
    hit = sp(poly, 0, W - 47)
    if hit:
        v.dim((W - 47, 0), (W - 47, hit[0][1]), 0.01, "design", hit[0][1], ext=False)
    st = posture(P)
    a = G.dl(0, 0)
    v.line(a, G.dl(76, 0), stroke="#555", w=0.15, dash="4 1 1 1")
    v.dim(a, G.dl(st["mon_d"], 0), 0.01, "design", st["mon_d"], ext=False)
    v.dim(G.dl(st["mon_d"], 0), G.dl(st["eye_d"], 0), 0.01, "design", st["eye_d"] - st["mon_d"], ext=False)
    workstation_overlay(ctx, v)
    v.dim((W + 6, 127), (W + 6, 86), 5, "measured")
    v.dim((W + 6, 86), (W + 6, 0), 5, "design")
    v.dim((90, -6), (W, -6), -4.5, "design", 54)
    for n, anchor, at in ((1, G.uv(c, c), (86, 57)), (2, G.dl(st["mon_d"] - 1, -9), (100, 74)), (3, G.uv(9, 66), (108, 66)),
                          (4, G.uv(10, 12), (102, 4)), (5, G.uv(19, 74), (102, 92)), (6, G.dl(st["kb_dist"], 12), (84, 28)),
                          (7, (112, 112), (94, 108)), (8, G.uv(47, 17), (84, 10))):
        v.note(n, anchor, at)
    sh.heading("Keynotes")
    for n, t in ((1, f"Cove apex {ftin(c)} from both walls = {ftin(c * math.sqrt(2))} deep on the diagonal."),
                 (2, "Three screens on jointed wall arms: pull forward or push back; the top stays clear."),
                 (3, "Tower 11 1/4 x 18 1/4 beyond the left monitor."),
                 (4, "PS5 Pro lies flat in the corner behind the centre screen."),
                 (5, "Content end: notebook, interface, headphones, controllers, mic arm."),
                 (6, f"Keyboard platform {P['kb_w']:g} x {P['kb_d']:g} (blue dashed) on its under-desk arm."),
                 (7, "Entrance swing: nothing on the desk projects past y = 7'-2\"."),
                 (8, "MacBook + dock on the Wall C wing.")):
        sh.keynote(n, t)
    sh.heading("Desk Bezier points (u, v in)")
    sh.para("u is measured from Wall B, v from Wall C.", 2.2)
    for i, s in enumerate(segs):
        sh.para(f"S{i + 1}: " + "  ".join(f"({p[0]:g}, {p[1]:g})" for p in s), 2.2)
    sh.dim_legend()
    s = View(sh, 18, 180, 255, 0, 0)
    sh.text(178, 112, "SECTION on the 45 deg axis, sitting", 2.6, weight=700)
    diag_section(ctx, s, "sit")
    north(sh, 292, 50)
    return sh


def d07(ctx):
    P = ctx.P
    sh = Sheet("D07", "Wall C overhead detail", "Window, sofa, curved workstation and the continuous arrangement", "1 : 14   section 1 : 20", brand=P["brand"])
    v = View(sh, 14, 22, 150, -6, -6)
    v.rect(-6, 150, -6, 68, fill="#f6f2ea", stroke="none")
    v.clip(ctx, -6, 150, -6, 68)
    plan_parts(ctx, v)
    library_outline(ctx, v)
    workstation_overlay(ctx, v)
    v.unclip()
    v.chain([0, 18, 90, 144], -6, -4.5, "measured")
    v.chain([0, 16, 90, 144], -6, -11, "design")
    cd = P["sofa_c_depth"]
    v.chain([0, cd], 66, 0.01, "design", vertical=True, ext=False)
    v.chain([0, P["desk_c_end"]], 92.5, 0.01, "design", vertical=True, ext=False)
    front = P["ctr_depth"] + P["sofa_depth"]
    v.dim((0, 54), (front, 54), 0.01, "design", front, ext=False)
    sub = min(q[0] for p in ctx.m.parts if p["comp"] == "chair" for q in part_footprint(p))
    v.dim((front, 44), (sub, 44), 0.01, "design", ext=False) if front + 6 < sub else None
    section_mark(v, (57, -8), (57, 50), "C")
    for n, anchor, at in ((1, (36, -3), (31, 12)), (2, (68, 18), (66, 36)), (3, (111.5, 32.5), (120, 48)), (4, (97, 13), (82, 17)),
                          (5, (90, 28), (79, 42)), (6, (15, 4.4), (26, 22)), (7, (96, 40), (76, 54))):
        v.note(n, anchor, at)
    s = View(sh, 28, 70, 262, -8, 0)
    section(ctx, s, 0, 57.0, (-8, 46), zmax=108)
    s.chain([0, cd], 0, -3.2, "design")
    s.chain([0, P["sofa_seat_h"], P["sofa_back_h"], P["win_sill"], P["win_sill"] + P["win_h"]], -8, 5, ["design", "design", "measured", "measured"], vertical=True)
    sh.text(135, 200, "SECTION C-C", 3.2, weight=700)
    sh.text(135, 206, "Through the window and sofa at x = 4'-9\", looking west", 2.5, fill=GREY)
    s.line((15, LISTENER[2]), (46, LISTENER[2]), stroke="#a0338a", w=0.25, dash="2 1")
    s.text(36, LISTENER[2], "ear height 40in", 1.9, dy=-1.2, fill="#a0338a")
    sh.heading("Keynotes")
    for n, t in ((1, "Window 6'-0\" wide. Sofa back stays 2in below the sill, so sashes and daylight are unobstructed."),
                 (2, f"Wall C section: {ftin(P['sofa_c_run'])} from the counter face to the desk, {ftin(cd)} deep."),
                 (3, "Cove of the desk faces diagonally into the room; platform shown dashed."),
                 (4, "MacBook and dock under the right monitor."),
                 (5, "Sofa terminates where the desk end panel begins, at the window edge."),
                 (6, "Left rear surround in the 6in strip between library and window."),
                 (7, "Task chair beside the sofa corner: keep the gap shown in the clearance report when rearranging.")):
        sh.keynote(n, t)
    sh.dim_legend()
    north(sh, 292, 185)
    return sh


def d09(ctx):
    P = ctx.P
    sh = Sheet("D09", "Wall D overhead detail", "Counter, one-piece sofa, acoustic equipment, AC and the corner with Wall A", "1 : 17", brand=P["brand"])
    v = View(sh, 17, 40, 258, -6, -6)
    v.rect(-6, 62, -6, 150, fill="#f6f2ea", stroke="none")
    v.clip(ctx, -6, 62, -6, 150)
    plan_parts(ctx, v)
    library_outline(ctx, v)
    ac_outline(ctx, v)
    cables_plan(ctx, v, ids=["E1" if P["soundbar_pos"] == "sofa" else "E2"], width=0.45)
    v.unclip()
    yl = P["sofa_d_len"]
    front = P["ctr_depth"] + P["sofa_depth"]
    v.chain([0, yl, 144], -6, 6, "design", vertical=True)
    v.dim((-6, 0), (-6, 144), 13, "measured")
    v.chain([0, 16, front], 150, 4.5, "design")
    v.dim((0, 150), (front, 150), 10.5, "design")
    v.dim((57, P["sofa_back_t"]), (57, yl), 0.01, "design", yl - P["sofa_back_t"], ext=False)
    x0, x1, y0, y1 = soundbar_rect(P)
    ay0, ay1, az0, az1 = ac_box(P)
    for n, anchor, at in ((1, (13, 30), (56, 28)), (2, (23, 93) if P["sub_pos"] == "pod" else (60, 28), (54, 96)), (3, (34, 52), (55, 64)),
                          (4, (6, 136), (30, 138)), (5, (8, 114), (30, 118)), (6, (4, (ay0 + ay1) / 2 + 8), (30, 76))):
        v.note(n, anchor, at)
    section_mark(v, (-3, 66), (60, 66), "D")
    s = View(sh, 17, 186, 258, -6, 0)
    section(ctx, s, 1, 66.0, (-6, 62))
    s.chain([0, 16, front], 0, -4, "design")
    col = [c for c in d_columns(P) if c[0] <= 66 < c[1]][0]
    s.chain([0, P["sofa_seat_h"], P["sofa_back_h"], P["ctr_h"]] + col[2] + [round(az0, 2), round(az1, 2), 132], 62, -6, "design", vertical=True)
    sh.text(186, 24, "SECTION D-D", 3.2, weight=700)
    sh.text(186, 30, "Through the sofa, shelving and AC at y = 5'-6\", looking north", 2.5, fill=GREY)
    sh.heading("Keynotes")
    for n, t in ((1, "Worktop runs unbroken behind the sofa; the flush backing band fills the gap." ),
                 (2, f"Subwoofer {ftin(P['sub_s'])} cube " + ("in a slatted end pod." if P["sub_pos"] == "pod" else "under the Wall C seat (tight).")),
                 (3, f"One-piece sofa {ftin(P['sofa_depth'])} deep: {ftin(front)} from the wall."),
                 (4, "Corner with Wall A: service column starts at the gap line."),
                 (5, "North cabinet doors remain directly accessible; the pod slides aside."),
                 (6, f"AC above, {ftin(P['ac_gap'])} below the ceiling (red dashed).")):
        sh.keynote(n, t)
    sh.heading("Sofa as a bed")
    sh.para(f"Lift off the long back cushion: {P['sofa_depth']:g} x {yl - P['sofa_back_t']:g} in of seamless sleeping surface, level with the seat.")
    sh.dim_legend()
    north(sh, 162, 244)
    return sh


# ==================================================================== supporting sheets
def t01(ctx):
    P = ctx.P
    sh = Sheet("T01", "Power, data and AV services plan", "Cable routes, outlets and circuits (conceptual, for a licensed electrician)", "1 : 18", brand=P["brand"])
    v = View(sh, 18, 40, 240, 0, 0)
    v.rect(0, 144, 0, 144, fill="#ffffff", stroke="none")
    plan_parts(ctx, v, faded=True)
    door_symbols(ctx, v)
    cables_plan(ctx, v, width=0.42)
    used = []
    for o in ctx.m.outlets:
        x, y = v.pt(o["pos"][0], o["pos"][1])
        while any(abs(x - a) < 6 and abs(y - b) < 2.4 for a, b in used):
            y += 2.5
        used.append((x, y))
        col = CABLE["power"][0] if o["kind"] == "power" else CABLE["ethernet"][0] if o["kind"] in ("ethernet", "entry") else CABLE["hdmi"][0]
        sh.circle(o["pos"][0] * 0 + v.pt(o["pos"][0], o["pos"][1])[0], v.pt(o["pos"][0], o["pos"][1])[1], 0.85, "#fff", col, 0.35)
        out = {"-x": (1.6, 0, "start"), "+x": (-1.6, 0, "end"), "-y": (0, -2.2, "middle"), "+y": (0, 3.6, "middle")}[o["face"]]
        sh.text(x + out[0], y + out[1] + 0.7, o["id"], 1.55, out[2], col, 600, halo=True)
    sh.heading("Cable schedule (route + 10% + 20in loop)")
    for c in ctx.m.cables:
        if c["kind"] == "power":
            continue
        col, dash = CABLE[c["kind"]]
        y = sh.notes_y - 0.8
        sh.line(NOTES_X, y, NOTES_X + 7, y, col, 0.55, dash)
        sh.text(NOTES_X + 9, sh.notes_y, c["id"], 2.1, weight=700)
        sh.text(NOTES_X + 17, sh.notes_y, c["label"], 2.05)
        sh.text(412, sh.notes_y, f"{cable_order_length(c) * 0.0254:.1f} m", 2.05, "end")
        sh.notes_y += 3.45
    sh.heading("Power")
    sh.para("Red: essential (E) and normal (N) circuits from the room distribution board beside the entrance. Inverter and LiFePO4 battery sit outside the room.")
    sh.para("Data and power run in separate trunk compartments; cross only at right angles.")
    north(sh, 292, 24)
    return sh


def t02(ctx):
    P = ctx.P
    sh = Sheet("T02", "Dolby Atmos layout and coverage", "Speaker positions, angles from the main seat, both soundbar options", "1 : 18", brand=P["brand"])
    v = View(sh, 18, 55, 240, 0, 0)
    v.rect(0, 144, 0, 144, fill="#ffffff", stroke="none")
    plan_parts(ctx, v, faded=True)
    mlp = (LISTENER[0], LISTENER[1])
    tvc = (46.94, 140.4)
    alt = dict(P, soundbar_pos="tv" if P["soundbar_pos"] == "sofa" else "sofa")
    rows = []
    items = [("Screen centre", tvc, "#444444", False)]
    for opt, PP in ((P["soundbar_pos"], P), (alt["soundbar_pos"], alt)):
        x0, x1, y0, y1 = soundbar_rect(PP)
        sel = PP is P
        v.rect(x0, x1, y0, y1, fill="#222" if sel else "none", stroke="#222", w=0.4, dash="" if sel else "1.5 1")
        items.append((f"Soundbar {'behind sofa' if opt == 'sofa' else 'under TV'}{' (selected)' if sel else ''}", ((x0 + x1) / 2, (y0 + y1) / 2), "#0f8f9c" if sel else "#8a8a8a", True))
    items += [("Left rear", (15, 4.4), "#8b3fd1", True), ("Right rear", (97, 4.4), "#8b3fd1", True)]
    sub = (23.1, 93) if P["sub_pos"] == "pod" else (61.5, 25)
    items.append(("Subwoofer", sub, "#b3261e", False))
    screen_az = math.degrees(math.atan2(tvc[0] - mlp[0], tvc[1] - mlp[1]))
    for name, (x, y), col, wedge in items:
        dx, dy = x - mlp[0], y - mlp[1]
        dist = math.hypot(dx, dy)
        az = math.degrees(math.atan2(dx, dy)) - screen_az
        if wedge:
            a = math.atan2(mlp[1] - y, mlp[0] - x)
            r = dist * 1.05
            pts = [(x, y)] + [(x + r * math.cos(a + math.radians(k)), y + r * math.sin(a + math.radians(k))) for k in range(-16, 17, 4)]
            if not name.startswith("Soundbar") or "selected" in name:
                v.poly(pts, fill=col, stroke="none", op=0.09)
        v.line(mlp, (x, y), stroke=col, w=0.35, dash="2.5 1")
        tag(v, mlp[0] + dx * 0.62, mlp[1] + dy * 0.62, f"{abs(az):.0f}° {'L' if az < -0.5 else 'R' if az > 0.5 else ''}", 2.2, fill=col)
        rows.append((name, abs(az), "left" if az < -0.5 else "right" if az > 0.5 else "centre", dist))
    x, y = v.pt(*mlp)
    sh.circle(x, y, 2.2, "#a0338a", "#fff", 0.4)
    tag(v, mlp[0], mlp[1] - 8, "main seat", fill="#a0338a")
    sh.heading("From the main seat (0 deg = screen axis)")
    for name, az, side, dist in rows:
        sh.para(f"{name}: {az:.0f} deg {side}, {ftin(round(dist))}", 2.3)
    sh.heading("Reading the layout")
    rear = {n: az for n, az, _, _ in rows}
    sh.para(f"Rear speakers sit {rear['Left rear']:.0f} and {rear['Right rear']:.0f} degrees off the screen axis. The right one is mounted high to clear the monitor at walking height.")
    sh.para("Behind-sofa bar: the front stage sits well left of the picture, so dialogue pulls away from the screen. Good for music and ambient listening.")
    sh.para("Under-TV bar: front stage on the screen axis. Use this for films and games; the sofa position stays available as the experimental layout.")
    sh.para("Wedges show nominal orientation only; they are not a simulated sound field. Run SpaceFit calibration after any move.")
    north(sh, 292, 24)
    return sh


def l01(ctx):
    P = ctx.P
    sh = Sheet("L01", "Lighting plan", "Joinery, desk and camera lighting; plain ceiling", "1 : 18", brand=P["brand"])
    v = View(sh, 18, 55, 240, 0, 0)
    v.rect(0, 144, 0, 144, fill="#fbfaf7", stroke=INK, w=0.5)
    plan_parts(ctx, v, faded=True)
    library_outline(ctx, v)
    colors = {"library": "#b5651d", "under_counter": "#8c564b", "under_desk": "#9467bd", "desk_bias": "#6a51a3",
              "bias": "#3b6fb6", "bias_tv": "#2a9d8f", "key": "#e63946", "fill": "#f4845f", "reading": "#2b9348"}
    names = {"library": "Library shelf LED", "under_counter": "Toe-kick LED", "under_desk": "Under desk",
             "desk_bias": "Desk wall wash", "bias": "Monitor bias", "bias_tv": "TV bias", "key": "Camera key", "fill": "Camera fill", "rim": "Camera rim", "reading": "Reading lamps"}
    for lt in ctx.m.lights:
        g = lt["group"]
        if g not in colors or lt.get("proxy"):
            continue
        x, y, _ = lt["pos"]
        col = colors[g]
        if g in ("down", "rim", "reading"):
            px, py = v.pt(x, y)
            sh.circle(px, py, 2.0, "none", col, 0.45)
            sh.line(px - 2.8, py, px + 2.8, py, col, 0.25)
            sh.line(px, py - 2.8, px, py + 2.8, col, 0.25)
        elif g in ("key", "fill"):
            px, py = v.pt(x, y)
            sh.circle(px, py, 2.0, col, "#fff", 0.3)
            f = camera_geometry(P)["face"]
            v.line((x, y), (f[0], f[1]), stroke=col, w=0.35, dash="2 1")
        else:
            d = lt["dir"]
            long_y = lt["h"] > lt["w"]
            if lt.get("detail") and lt["id"].startswith("libD"):
                long_y = True
            ln = max(lt["w"], lt["h"]) / 2
            a = (x, y - ln) if long_y else (x - ln, y)
            b = (x, y + ln) if long_y else (x + ln, y)
            v.line(a, b, stroke=col, w=0.8, op=0.8)
    fan_outline(ctx, v)
    sh.heading("Control groups")
    for g, col in colors.items():
        sh.line(NOTES_X, sh.notes_y - 0.9, NOTES_X + 8, sh.notes_y - 0.9, col, 1.0)
        sh.text(NOTES_X + 11, sh.notes_y, names[g], 2.3)
        sh.notes_y += 3.9
    sh.heading("Specification intent")
    sh.para("Tunable white 2200-6500 K, CRI 95+ (R9 above 50) for cove, shelves and camera lights. Dim all groups without visible flicker; check on camera at your frame rate.")
    sh.para("The ceiling is plain, with the fan. Ceiling lighting is not designed yet: the renders use a soft stand-in with no fitting.")
    north(sh, 292, 24)
    return sh


def w01(ctx):
    P = ctx.P
    sh = Sheet("W01", "Workstation postures", "One stationary desk; monitors, platform, chair and walking pad move around it", "1 : 28", brand=P["brand"])
    for i, mode in enumerate(("sit", "relaxed", "stand", "walk", "lap")):
        px, py = 20 + (i % 3) * 99, 132 if i < 3 else 258
        v = View(sh, 28, px, py, 0, 0)
        st = diag_section(ctx, v, mode)
        sh.text(px - 4, py - 84 * v.s - 6, st["name"].upper(), 3.0, weight=700, spacing=0.4)
    v = View(sh, 34, 20 + 2 * 99, 258, 78, -2)
    sh.text(20 + 2 * 99 - 4, 258 - 84 * (25.4 / 28) - 6, "PLAN OF POSITIONS", 3.0, weight=700, spacing=0.4)
    G = Diag(P["room_w"])
    full, _ = desk_curve(P)
    v.poly([G.uv(u, w) for u, w in full], fill=ctx.M["timber"]["draw"], w=0.15, op=0.75)
    S = monitors(P, posture(P, "sit"))
    for k in "clr":
        v.poly(S[k]["poly"], fill="#2f3033", w=0.1)
    for mode, col in (("sit", "#1257a8"), ("relaxed", "#c0392b"), ("stand", "#7b2cbf")):
        v.poly(platform_polygon(P, posture(P, mode)["kb_dist"]), fill="none", stroke=col, w=0.35, dash="1.6 0.8")
    v.poly(pad_polygon(P, "parked"), fill="none", stroke="#2f6b3a", w=0.45, dash="3 1.2")
    v.poly(pad_polygon(P, "deployed"), fill="none", stroke="#2f6b3a", w=0.45)
    sh.heading("Heights and distances")
    for mode in ("sit", "relaxed", "stand", "walk", "lap"):
        s = posture(P, mode)
        sh.para(f"{s['name']}: eye {ftin(s['eye_h'])}, screens from {ftin(s['mon_z'])}, platform {ftin(s['kb_z'])}, screen {ftin(s['eye_d'] - s['mon_d'])} away.", 2.2)
    sh.heading("What this needs")
    walk = posture(P, "walk")
    short = walk["mon_ideal"] - walk["mon_z"]
    sh.para(f"Jointed wall arms with {P['arm_travel']:g}in of height travel. While walking the screens sit {ftin(short)} below the ideal height.", 2.2)
    zk = [posture(P, k)["kb_z"] for k in ("sit", "relaxed", "stand", "walk")]
    sh.para(f"The platform travels {ftin(max(zk) - min(zk))} and ends {ftin(max(zk) - 30)} above the desktop. This is a custom arm; test stability before walking with it.", 2.2)
    sh.para("Chair rolls to the open floor for standing and walking. The pad stores under the Wall B wing.", 2.2)
    sh.para(f"Standing and walking heights assume a user {ftin(P['user_height'])} tall.", 2.2)
    sh.heading("Plan key")
    sh.para("Platform dashed: blue sitting, red relaxed, purple standing. Walking pad green: dashed stored, solid walking.", 2.2)
    sh.dim_legend()
    return sh


SHEETS = {"D01": (d01, "complete_overhead_plan"), "D02": (d02, "wall_a_elevation"), "D03": (d03, "wall_a_overhead_detail"),
          "D04": (d04, "wall_b_elevation"), "D05": (d05, "wall_b_overhead_detail"), "D06": (d06, "wall_c_elevation"),
          "D07": (d07, "wall_c_overhead_detail"), "D08": (d08, "wall_d_elevation"), "D09": (d09, "wall_d_overhead_detail"),
          "T01": (t01, "services_plan"), "T02": (t02, "audio_layout"), "L01": (l01, "lighting_plan"), "W01": (w01, "workstation_postures")}


def draw(sheet_id, overrides=None, ctx=None):
    ctx = ctx or Ctx(overrides)
    return SHEETS[sheet_id][0](ctx).svg()
