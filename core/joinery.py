"""L-shaped counter, cabinetry, Wall A + Wall D libraries and their curated contents."""
import math
import random

from .assets import plant as asset_plant
from .geom import circle

BOOKS = {
    "business": ["bk_navy", "bk_cream", "bk_navy", "bk_black", "bk_ochre"],
    "tech": ["bk_black", "bk_slate", "bk_teal", "bk_black", "bk_cream"],
    "mind": ["bk_oxblood", "bk_cream", "bk_oxblood", "bk_slate", "bk_ochre"],
    "philosophy": ["bk_forest", "bk_ochre", "bk_forest", "bk_cream", "bk_oxblood"],
    "design": ["bk_cream", "bk_black", "bk_cream", "bk_slate", "bk_ochre"],
}

AC_CLEAR = 8.0  # open air between the top of the shelves and the underside of the air conditioner
DISPLAY_COL = 4


def ac_box(P):
    """(y0, y1, z0, z1) of the existing air conditioner on Wall D."""
    z1 = P["room_h"] - P["ac_gap"]
    return (P["ac_y"] - P["ac_w"] / 2, P["ac_y"] + P["ac_w"] / 2, z1 - P["ac_h"], z1)


def d_columns(P):
    """Wall D columns as (y0, y1, levels). Columns under the AC stop lower."""
    base, top = P["lib_base"], P["lib_top"]
    ay0, ay1, az0, _ = ac_box(P)
    half = lambda v: round(v * 2) / 2
    out = []
    for i, (y0, y1, fr) in enumerate(((0, 26, (0, .19, .40, .60, .80, 1)), (26, 52, (0, .215, .415, .61, .80, 1)),
                                      (52, 72, (0, .25, .50, .745, 1)), (72, 92, (0, .235, .48, .735, 1)), (92, 132, None))):
        t = min(top, az0 - AC_CLEAR) if min(y1, ay1) - max(y0, ay0) > 0.6 else top
        if fr is None:  # display column: one tall bay for the 43in screen, equal rows around it
            lo = base + 15
            hi = lo + 26.5
            rest = (t - hi) / 3
            lv = [base, lo, hi, half(hi + rest), half(hi + 2 * rest), t]
        else:
            lv = [base] + [half(base + (t - base) * f) for f in fr[1:-1]] + [t]
        out.append((y0, y1, lv))
    return out


D_CONTENT = {
    (0, 0): [("gap", 2), ("books", 0.55, "design"), ("gap", 2), ("sculpt", 1)],
    (0, 1): [("books", 0.6, "philosophy"), ("gap", 2), ("plant", 3.4)],
    (0, 2): [("frame", "quote2"), ("gap", 2.5), ("stack", 9, "mind")],
    (0, 3): [("gap", 2), ("books", 0.75, "philosophy")],
    (0, 4): [("books", 0.5, "mind"), ("gap", 2), ("poly", 1)],
    (1, 0): [("stack", 10, "design"), ("gap", 3), ("books", 0.35, "design")],
    (1, 1): [("books", 0.82, "tech")],
    (1, 2): [("ring", 1), ("gap", 1.5), ("books", 0.5, "tech")],
    (1, 3): [("books", 0.55, "mind"), ("gap", 2), ("box", 7)],
    (1, 4): [("plant", 4.0), ("gap", 2), ("books", 0.5, "business")],
    (2, 0): [("books", 0.85, "business")],
    (2, 1): [("robot", 1), ("gap", 1), ("books", 0.5, "tech")],
    (2, 2): [("books", 0.8, "tech")],
    (2, 3): [("gap", 1), ("frame", "quote4"), ("gap", 1), ("stack", 7, "business")],
    (3, 0): [("globe", 1), ("gap", 1), ("books", 0.45, "design")],
    (3, 1): [("books", 0.85, "mind")],
    (3, 2): [("books", 0.45, "philosophy"), ("gap", 1.5), ("sculpt", 1)],
    (3, 3): [("books", 0.55, "business"), ("gap", 1), ("plant", 3.0)],
    (4, 0): [("books", 0.55, "business"), ("gap", 3), ("globe", 1)],
    (4, 1): [("books", 0.6, "tech")],
    (4, 2): [("books", 0.42, "business"), ("gap", 2.5), ("frame", "quote3"), ("gap", 2), ("stack", 8, "tech")],
    (4, 3): [("books", 0.5, "design"), ("gap", 3), ("sculpt", 1), ("gap", 2), ("books", 0.2, "mind")],
    (4, 4): [("globe", 1), ("gap", 4), ("books", 0.3, "philosophy"), ("gap", 2), ("plant", 4.0)],
}
D_LIT = {(0, 1), (0, 3), (1, 2), (1, 4), (2, 1), (2, 3), (3, 0), (3, 2), (4, 0), (4, 2), (4, 4)}

A_COMPARTMENTS = [
    # name, x0, x1, z0, z1, contents, lit
    ("A-mid-1", 12, 32, 77, 99.5, [("books", 0.55, "tech"), ("gap", 1.5), ("sculpt", 1)], True),
    ("A-mid-2", 32, 74, 77, 99.5, [("brand", 1)], True),
    ("A-mid-3", 74, 101, 77, 99.5, [("plant", 4.4), ("gap", 2), ("books", 0.55, "business")], True),
    ("A-top-1", 12, 44, 99.5, 121, [("books", 0.5, "mind"), ("gap", 3), ("poly", 1), ("gap", 2)], True),
    ("A-top-2", 44, 72, 99.5, 121, [("gap", 3), ("frame", "quote1"), ("gap", 3), ("ring", 1)], True),
    ("A-top-3", 72, 101, 99.5, 121, [("gap", 2), ("stack", 9, "design"), ("gap", 3), ("books", 0.42, "philosophy")], False),
]


class Bay:
    """One shelf compartment: s runs along the wall, d from the back panel toward the room."""

    def __init__(self, wall, s0, s1, z0, z1, depth, L=144):
        self.wall, self.s0, self.s1, self.z0, self.z1, self.depth, self.L = wall, s0, s1, z0, z1, depth, L

    def xy(self, s, d):
        return (0.5 + d, s) if self.wall == "D" else (s, self.L - 0.5 - d)

    def box(self, m, s0, s1, d0, d1, z0, z1, mat, **kw):
        m.prism([self.xy(s0, d0), self.xy(s1, d0), self.xy(s1, d1), self.xy(s0, d1)], z0, z1, mat, kw.pop("layer", "decor"), wall=self.wall, **kw)

    def p3(self, s, d, z):
        x, y = self.xy(s, d)
        return (x, y, z)

    @property
    def face(self):
        return (1, 0, 0) if self.wall == "D" else (0, -1, 0)


def plant(m, bay_or_xy, s, d, z, size, rng, pot="ceramic", tall=1.0, layer="decor", wall=None):
    if bay_or_xy is None:
        cx, cy = s, d
    else:
        cx, cy = bay_or_xy.xy(s, d)
        wall = bay_or_xy.wall
    pr = size * 0.58
    m.cyl(cx, cy, pr, z, z + size * 1.05, pot, layer, n=24, wall=wall)
    m.cyl(cx, cy, pr * 0.9, z + size * 1.0, z + size * 1.07, "soil", layer, n=24, wall=wall)
    for mat in ("leaf", "leaf_light"):
        v, f = [], []
        count = int(34 * tall) if mat == "leaf" else int(22 * tall)
        for _ in range(count):
            h = rng.random()
            r = size * (0.2 + 0.75 * math.sin(math.pi * min(0.95, 0.12 + h * 0.85))) * rng.uniform(0.35, 1.0)
            a = rng.uniform(0, 2 * math.pi)
            base = (cx + r * math.cos(a) * 0.5, cy + r * math.sin(a) * 0.5, z + size * 1.05 + h * size * 1.5 * tall)
            tip = (cx + r * math.cos(a) * 1.15, cy + r * math.sin(a) * 1.15, base[2] + rng.uniform(-0.15, 0.6) * size * 0.6)
            side = (-math.sin(a) * size * 0.2, math.cos(a) * size * 0.2)
            mx, my, mz = ((base[i] + tip[i]) / 2 for i in range(3))
            n = len(v)
            v += [base, (mx + side[0], my + side[1], mz + size * 0.06), tip, (mx - side[0], my - side[1], mz + size * 0.06)]
            f.append([n, n + 1, n + 2, n + 3])
            m.tube((cx, cy, z + size), base, 0.06, "leaf", layer, n=5, wall=wall) if rng.random() < 0.25 else None
        m.mesh(v, f, mat, layer, wall=wall, twoside=True)


def fill_bay(m, bay, contents, rng):
    s = bay.s0 + 1.2
    width = bay.s1 - bay.s0 - 2.4
    end = bay.s1 - 1.2
    zb = bay.z0
    clear = bay.z1 - bay.z0 - 0.8
    D = bay.depth - 1.2
    for item in contents:
        kind = item[0]
        room = end - s
        if kind == "gap":
            s += item[1]
            continue
        if room < 3:
            break
        if kind == "books":
            stop = min(end, s + item[1] * width)
            mats = BOOKS[item[2]]
            while s < stop - 0.7:
                t = rng.uniform(0.7, 1.7)
                h = min(clear - 0.8, rng.uniform(0.62, 0.9) * min(clear, 13.5))
                bd = min(D - 0.4, rng.uniform(5.6, 7.6))
                mat = rng.choice(mats)
                bay.box(m, s, s + t - 0.06, 0.2, 0.2 + bd, zb, zb + h, mat, book=item[2])
                if rng.random() < 0.65:
                    bay.box(m, s + 0.08, s + t - 0.14, 0.2 + bd, 0.2 + bd + 0.05, zb + h * 0.68, zb + h * 0.8,
                            "brass" if mat != "bk_cream" else "bk_black", book=item[2])
                s += t
            if rng.random() < 0.6 and end - s > 4:
                # leaning book closes the run
                h = min(clear - 1, 9.0)
                pts = [bay.p3(s, d, zb) for d in (0.2, 6)] + [bay.p3(s + 0.9, d, zb) for d in (6, 0.2)]
                top = [bay.p3(s - 1.0, d, zb + h) for d in (0.2, 6)] + [bay.p3(s - 0.1, d, zb + h) for d in (6, 0.2)]
                v = pts + top
                m.mesh(v, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]],
                       rng.choice(mats), "decor", wall=bay.wall)
                s += 1.2
            s += 0.5
        elif kind == "stack":
            w = min(item[1], room)
            z = zb
            for k in range(rng.randint(3, 4)):
                t = rng.uniform(0.8, 1.35)
                if z + t > zb + clear - 1:
                    break
                j = rng.uniform(0, 0.8)
                bay.box(m, s + j, s + w - 0.8 + j, 0.5, min(D, 7.2), z, z + t - 0.05, rng.choice(BOOKS[item[2]]), book=item[2])
                z += t
            m.sphere(bay.p3(s + w / 2, 3.8, z + 1.3), 1.3, 1.3, 1.3, "brass", "decor", wall=bay.wall)
            s += w
        elif kind == "plant":
            size = min(item[1], D / 2 - 0.3, clear / 2.8, room / 2)
            plant(m, bay, s + size, D / 2, zb, size, rng)
            s += size * 2
        elif kind == "frame":
            w, h = min(9.0, room), min(11.5, clear - 1.2)
            bay.box(m, s, s + w, 2.4, 3.2, zb, zb + h, "frame")
            q = [bay.p3(s + 0.5, 3.23, zb + 0.5), bay.p3(s + w - 0.5, 3.23, zb + 0.5), bay.p3(s + w - 0.5, 3.23, zb + h - 0.5), bay.p3(s + 0.5, 3.23, zb + h - 0.5)]
            m.quad(q, item[1], "decor", wall=bay.wall)
            s += w
        elif kind == "ring":
            R = min(3.9, clear / 2 - 2, room / 2 - 0.5)
            c = bay.p3(s + R + 0.5, D / 2, zb + 1.6 + R)
            bay.box(m, s + 1, s + 2 * R, D / 2 - 1.5, D / 2 + 1.5, zb, zb + 0.9, "metal")
            m.torus(c, R, 0.55, bay.face, "alu", "decor", wall=bay.wall)
            m.torus(c, R * 0.66, 0.2, bay.face, "led_cyan", "decor", wall=bay.wall, lg="library")
            m.torus(c, R * 0.33, 0.3, bay.face, "brass", "decor", wall=bay.wall)
            for k in range(8):
                a = 2 * math.pi * k / 8
                du = (math.cos(a), math.sin(a))
                p0 = bay.p3(s + R + 0.5 + du[0] * R * 0.36, D / 2, c[2] + du[1] * R * 0.36)
                p1 = bay.p3(s + R + 0.5 + du[0] * R * 0.62, D / 2, c[2] + du[1] * R * 0.62)
                m.tube(p0, p1, 0.12, "alu", "decor", n=6, wall=bay.wall)
            s += 2 * R + 1
        elif kind == "robot":
            c = s + 2.8
            for o in (-1.0, 1.0):
                bay.box(m, c + o - 0.6, c + o + 0.6, 3.0, 4.6, zb, zb + 3.4, "alu")
                m.tube(bay.p3(c + o * 2.0, 3.8, zb + 7.6), bay.p3(c + o * 2.6, 3.8, zb + 4.2), 0.45, "alu", "decor", wall=bay.wall)
            bay.box(m, c - 1.8, c + 1.8, 2.6, 5.0, zb + 3.4, zb + 8.2, "white", bevel=0.5)
            m.sphere(bay.p3(c, 3.8, zb + 9.8), 1.5, 1.5, 1.35, "white", "decor", wall=bay.wall)
            bay.box(m, c - 0.9, c + 0.9, 5.05, 5.3, zb + 9.5, zb + 10.2, "led_cyan", lg="library")
            m.sphere(bay.p3(c, 5.05, zb + 6.2), 0.5, 0.5, 0.5, "led_cyan", "decor", wall=bay.wall, lg="library")
            s += 6.4
        elif kind == "poly":
            r = min(3.2, clear / 3, room / 2)
            c = bay.p3(s + r, D / 2, zb + 1.2 + r)
            phi = (1 + 5 ** 0.5) / 2
            raw = [(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi), (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)]
            k = r / math.sqrt(1 + phi * phi)
            v = [(c[0] + a * k, c[1] + b * k, c[2] + cc * k) for a, b, cc in raw]
            edges = []
            for i in range(12):
                for j in range(i + 1, 12):
                    if abs(sum((raw[i][t] - raw[j][t]) ** 2 for t in range(3)) - 4) < 0.01:
                        edges.append((i, j))
            for i, j in edges:
                m.tube(v[i], v[j], 0.13, "brass", "decor", n=6, wall=bay.wall)
            m.sphere(c, r * 0.28, r * 0.28, r * 0.28, "glass_smoked", "decor", wall=bay.wall)
            bay.box(m, s + r - 1.4, s + r + 1.4, D / 2 - 1.4, D / 2 + 1.4, zb, zb + 0.6, "stone")
            s += 2 * r
        elif kind == "globe":
            r = min(3.4, clear / 3, room / 2)
            c = bay.p3(s + r + 0.4, D / 2, zb + 2.0 + r)
            m.sphere(c, r, r, r, "glass_smoked", "decor", wall=bay.wall)
            m.torus(c, r + 0.4, 0.16, (0.35, 0.25, 0.9), "brass", "decor", wall=bay.wall)
            m.sphere(c, r * 0.25, r * 0.25, r * 0.25, "led", "decor", wall=bay.wall, lg="library")
            m.cyl(c[0], c[1], 1.5, zb, zb + 2.1, "brass", "decor", wall=bay.wall)
            s += 2 * r + 0.8
        elif kind == "sculpt":
            c = bay.xy(s + 2.8, D / 2)
            m.cyl(c[0], c[1], 2.2, zb, zb + 0.8, "stone", "decor", wall=bay.wall)
            n = int(min(9, (clear - 3) / 1.05))
            for k in range(n):
                a = math.radians(k * 14)
                hw, hd = 2.4 - k * 0.14, 0.9
                poly = [(c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)) for x, y in ((-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd))]
                m.prism(poly, zb + 0.8 + k * 1.05, zb + 0.8 + k * 1.05 + 0.75, "brass", "decor", wall=bay.wall)
            s += 5.6
        elif kind == "box":
            w = min(item[1], room)
            bay.box(m, s, s + w, 0.8, 6.8, zb, zb + 3.6, "leather", bevel=0.35)
            bay.box(m, s + w / 2 - 0.7, s + w / 2 + 0.7, 6.8, 6.9, zb + 1.7, zb + 2.4, "brass")
            s += w
        elif kind == "brand":
            c = (bay.s0 + bay.s1) / 2
            bay.box(m, c - 16, c + 16, 5.6, 6.2, zb + 3.6, zb + 16.8, "frame")
            for o in (-12, 12):
                bay.box(m, c + o - 0.4, c + o + 0.4, 0.0, 5.6, zb + 9.8, zb + 10.6, "metal")
            bay.box(m, c - 12, c + 12, 4.4, 5.6, zb, zb + 0.8, "metal")
            q = [bay.p3(c - 15.5, 6.22, zb + 4.1), bay.p3(c + 15.5, 6.22, zb + 4.1), bay.p3(c + 15.5, 6.22, zb + 16.3), bay.p3(c - 15.5, 6.22, zb + 16.3)]
            m.quad(q, "brand", "decor", wall=bay.wall, lg="brand")


def counter(m):
    P = m.P
    D, h, tt = P["ctr_depth"], P["ctr_h"], P["ctr_top_t"]
    La, Ld, L = P["ctr_a_len"], P["ctr_d_len"], P["room_l"]
    y0 = L - Ld

    def ell(inset, end):
        return [(0, y0), (D - inset, y0), (D - inset, L - D + inset), (La - end, L - D + inset), (La - end, L), (0, L)]

    m.comp("counter", "Continuous L-shaped timber counter", "Joinery", f"A {La} x {D} / D {Ld} x {D} x {h} high", "brief")
    m.prism(ell(0, 0), h - tt, h, "m_counter", "cabinetry", grain="auto")
    m.comp("cabinets", "Closed storage modules + ventilated AV cabinet", "Joinery", f"{D} deep", "design")
    m.prism(ell(3.0, 2.0), 0, 4, "black_matte", "cabinetry")
    m.prism(ell(0.9, 0.75), 4, h - tt, "m_cabinet_body", "cabinetry")
    m.box(La - 0.75, La, L - D + 0.15, L, 0, h - tt, "m_cabinet", "cabinetry", wall="A", grain="z")
    fz0, fz1 = 4.15, h - tt - 0.2
    # Wall D doors
    for a, b in ((y0 + 0.2, 30), (30, 58), (58, 86), (86, 107), (107, 127.8)):
        m.box(D - 0.9, D - 0.25, a + 0.08, b - 0.08, fz0, fz1, "m_cabinet", "cabinetry", wall="D", grain="z", door_front=True)
        m.box(D - 0.25, D - 0.02, a + 2, b - 2, fz1 - 1.1, fz1 - 0.75, "brass", "cabinetry", wall="D")
    # Wall A doors, slatted AV cabinet, drawers
    for a, b in ((16.2, 44), (72, La - 0.75)):
        splits = [(fz0, fz1)] if a < 40 else [(fz0, 12), (12, 20), (20, fz1)]
        for z0, z1 in splits:
            m.box(a + 0.08, b - 0.08, L - D + 0.25, L - D + 0.9, z0 + 0.05, z1 - 0.05, "m_cabinet", "cabinetry", wall="A", grain="x", door_front=True)
            m.box(a + 3, b - 3, L - D + 0.02, L - D + 0.25, z1 - 1.1, z1 - 0.75, "brass", "cabinetry", wall="A")
    for a, b in ((44, 58), (58, 72)):
        for x0, x1 in ((a + 0.08, a + 1.2), (b - 1.2, b - 0.08)):
            m.box(x0, x1, L - D + 0.25, L - D + 0.9, fz0, fz1, "m_cabinet", "cabinetry", wall="A", grain="z")
        for z in (fz0, fz1 - 1.4):
            m.box(a + 1.2, b - 1.2, L - D + 0.25, L - D + 0.9, z, z + 1.4, "m_cabinet", "cabinetry", wall="A")
        x = a + 1.7
        while x < b - 1.6:
            m.box(x, x + 0.55, L - D + 0.25, L - D + 0.8, fz0 + 1.4, fz1 - 1.4, "m_cabinet", "cabinetry", wall="A", grain="z", vent=True)
            x += 1.3
    # cable passage on the worktop behind the television
    m.box(30, 64, L - 2.8, L - 1.4, h, h + 0.08, "black", "cabinetry", wall="A")
    # toe-kick light
    m.comp("led_counter", "Toe-kick LED (counter)", "Lighting", "", "design")
    m.box(D - 3.0, D - 2.75, y0 + 1, L - D + 2.7, 3.55, 3.95, "led", "cabinetry", wall="D", lg="under_counter")
    m.box(D - 3.0, La - 3, L - D + 2.75, L - D + 3.0, 3.55, 3.95, "led", "cabinetry", wall="A", lg="under_counter")
    m.light("toe_d", "under_counter", "rect", (D - 2.2, (L - D) / 2, 3.5), (0.35, 0, -1), 1, L - D - 6, 1.6)
    m.light("toe_a", "under_counter", "rect", ((D + La) / 2, L - D + 2.2, 3.5), (0, -0.35, -1), La - D - 6, 1, 1.1)


def libraries(m):
    P = m.P
    L, top, t = P["room_l"], P["lib_top"], P["board_t"]
    zc, base = P["ctr_h"], P["lib_base"]
    h2 = t / 2
    rng = random.Random(7)

    # one flush backing band closes the clear gap on both walls; nothing projects onto the worktop
    m.comp("gap_band", "Flush backing band in the clear gap (Walls A and D)", "Joinery", f"{base - zc:g} high x 1/2", "design",
           "No uprights, doors or columns come down to the counter")
    m.box(0, 0.5, 0, L, zc, base, "m_panel", "library", wall="D")
    m.box(0.5, P["ctr_a_len"], L - 0.5, L, zc, base, "m_panel", "library", wall="A")

    # ------------------------------------------------------------ Wall D (wall-hung)
    dd, da = P["lib_d_depth"], P["lib_d_acoustic_depth"]
    cols = d_columns(P)
    depths = [da, da, da, da, dd]
    tiers = sum(len(c[2]) - 1 for c in cols)
    m.comp("lib_d", "Wall D floating library", "Joinery", f"132 + 12 corner x {da}-{dd} x {base:g} to {top:g}", "design",
           f"Wall-hung from {base:g}in; {tiers} compartments; columns under the AC stop lower")
    for i, (y0, y1, lv) in enumerate(cols):
        dp, ct = depths[i], lv[-1]
        m.box(0, 0.5, y0, y1, base, ct, "m_shelf_back", "library", wall="D", grain="z")
        m.box(0.5, dp, y0, y1, base, base + t, "m_shelf", "library", wall="D", grain="y")
        for z in lv[1:]:
            zz = ct - t if z == ct else z - h2
            m.box(0.5, dp, y0, y1, zz, zz + t, "m_shelf", "library", wall="D", grain="y")
    edges = [0, 26, 52, 72, 92, 132]
    for k, y in enumerate(edges):
        near_cols = [c for c in (k - 1, k) if 0 <= c < len(cols)]
        zt = max(cols[c][2][-1] for c in near_cols)
        dp = max(depths[c] for c in near_cols)
        a = 0 if k == 0 else y - t if k == len(edges) - 1 else y - h2
        m.box(0.5, dp, a, a + t, base, zt, "m_shelf", "library", wall="D", grain="z")
    m.comp("riser", "Corner service column (hinged timber door)", "Joinery", f"12 x 12, from {base:g}", "design",
           "Concealed vertical cable access; stops at the gap line")
    m.box(0, dd - 0.4, 132, L, base, top, "m_shelf_back", "library", wall="D", grain="z")

    for i, (y0, y1, lv) in enumerate(cols):
        for tier in range(len(lv) - 1):
            if i == DISPLAY_COL and tier == 1 and P["disp43"] == "on":
                continue
            z0 = lv[tier] + (t if tier == 0 else h2)
            z1 = lv[tier + 1] - (t if tier == len(lv) - 2 else h2)
            bay = Bay("D", y0 + h2, y1 - h2, z0, z1, depths[i], L)
            m.comp(f"bay_D{i + 1}{tier + 1}", f"Wall D compartment {i + 1}.{tier + 1}", "Library contents",
                   f"{y1 - y0} w x {lv[tier + 1] - lv[tier]:g} h", "design")
            fill_bay(m, bay, D_CONTENT.get((i, tier), [("books", 0.6, "tech")]), rng)
            if (i, tier) in D_LIT:
                dp = depths[i]
                m.box(dp - 1.5, dp - 1.0, y0 + 1.2, y1 - 1.2, z1 - 0.16, z1, "led", "library", wall="D", lg="library")
                m.light(f"libD{i}{tier}", "library", "rect", (dp - 1.6, (y0 + y1) / 2, z1 - 0.4), (-0.45, 0, -1), 0.8, y1 - y0 - 3, 0.6, detail=True)

    if P["disp43"] == "on":
        lv = cols[DISPLAY_COL][2]
        zmid = (lv[1] + lv[2]) / 2
        m.comp("disp43", "43in research display", "Displays", "38.1 x 22.3 x 1.2", "product", "Optional; remove in the options panel")
        y0, y1, z0, z1 = 92.95, 131.05, zmid - 11.15, zmid + 11.15
        m.box(1.4, 2.6, y0, y1, z0, z1, "black", "displays", wall="D", bevel=0.15)
        m.box(0.5, 1.4, 104, 120, zmid - 6, zmid + 6, "metal", "displays", wall="D")
        m.quad([(2.63, y0 + 0.3, z0 + 0.3), (2.63, y1 - 0.3, z0 + 0.3), (2.63, y1 - 0.3, z1 - 0.3), (2.63, y0 + 0.3, z1 - 0.3)],
               "scr_d43", "displays", wall="D", lg="screen", screen="d43")

    # light line washing the counter from the underside of the floating shelves
    m.comp("led_gap", "Counter wash LED under the floating shelves", "Lighting", "", "design")
    m.box(da - 1.6, da - 1.1, 1, 91, base - 0.16, base, "led", "library", wall="D", lg="under_counter")
    m.box(dd - 1.6, dd - 1.1, 93, 131, base - 0.16, base, "led", "library", wall="D", lg="under_counter")
    m.light("gap_d", "under_counter", "rect", (da - 1.5, 66, base - 0.4), (0.2, 0, -1), 1, 124, 1.2)

    # ------------------------------------------------------------ Wall A
    da_ = P["lib_a_depth"]
    up = P["lib_a_acoustic_depth"]  # shallower above the television so the soundbar's upward drivers stay clear
    yf, yu = L - da_, L - up
    m.comp("lib_a", "Wall A library and media composition", "Joinery", f"89 x {up} deep from 77 up (end uprights {da_}) x top {top}", "brief",
           "Upper shelves stop short of the soundbar footprint")

    def a_box(x0, x1, z0, z1, mat="m_shelf", y0=yf, y1=L - 0.5, **kw):
        m.box(x0, x1, y0, y1, z0, z1, mat, "library", wall="A", **kw)

    a_box(12, 101, 77, top, "m_shelf_back", y0=L - 0.5, y1=L, grain="z")
    for z in (77, 99.5):
        a_box(12, 101, z - h2, z + h2, grain="x", y0=yu)
    a_box(12, 101, top - t, top, grain="x", y0=yu)
    # side boards start at the first book shelf: nothing boxes in the screens
    a_box(12, 12 + t, 77 - h2, top, grain="z", y0=yu)
    a_box(101 - t, 101, 77 - h2, top, grain="z", y0=yu)
    for x in (32, 74):
        a_box(x - h2, x + h2, 77 + h2, 99.5 - h2, grain="z", y0=yu)
    for x in (44, 72):
        a_box(x - h2, x + h2, 99.5 + h2, top - t, grain="z", y0=yu)

    m.comp("tv_panel", "Flat media panel behind the screens", "Joinery", f"89 x {77 - base:g} x 1/2 (flutes to 1 1/2)", "design",
           "No side walls: the screens stand about 3 1/2in off the wall")
    a_box(12, 101, base, 77 - h2, "m_panel", y0=L - 1.1, y1=L - 0.5)
    x = 13.2
    while x < 80.5:
        a_box(x, x + 0.75, base + 0.1, 77 - h2 - 0.3, "graphite", y0=L - 1.4, y1=L - 1.1)
        x += 1.6

    for name, x0, x1, z0, z1, content, lit in A_COMPARTMENTS:
        bay = Bay("A", x0 + (t if x0 == 12 else h2), x1 - (t if x1 == 101 else h2), z0 + h2, z1 - (t if z1 == top else h2), up, L)
        m.comp(f"bay_{name}", f"Wall A compartment {name[2:]}", "Library contents", f"{x1 - x0} w x {z1 - z0} h", "design")
        fill_bay(m, bay, content, rng)
        if lit:
            m.box(x0 + 1.2, x1 - 1.2, yu + 1.0, yu + 1.5, bay.z1 - 0.16, bay.z1, "led", "library", wall="A", lg="library")
            m.light(name, "library", "rect", ((x0 + x1) / 2, yu + 1.6, bay.z1 - 0.4), (0, 0.45, -1), x1 - x0 - 3, 0.8, 0.8, detail=True)

    if P["sec_display"] != "none":
        m.comp("decor_a", "Counter object under auxiliary display", "Decor", "", "design")
        m.cyl(92, 134.5, 2.4, zc, zc + 1.0, "stone", "decor", wall="A")
        m.sphere((92, 134.5, zc + 3.4), 2.7, 2.7, 2.5, "ceramic", "decor", wall="A")

    # aggregated library light used by the real-time viewer
    for lid, pos, d, w, hh in (("libD_lo", (13.5, 45, 62), (-1, 0, 0), 80, 36), ("libD_hi", (13.5, 40, 100), (-1, 0, 0), 76, 24),
                               ("libD_disp", (13.5, 114, 96), (-1, 0, 0), 34, 30), ("libA", (56, L - 14, 102), (0, 1, 0), 80, 36)):
        m.light(lid, "library", "rect", pos, d, w if d[0] == 0 else 1, hh, 3.0, proxy=True, along="y" if d[0] else "x", span=w)

    m.comp("planter", "Tall planter between counter and bathroom", "Planting", "10 dia", "design")
    with m.proxy():
        plant(m, None, 106.4, 137.4, 0, 5.0, rng, pot="stone", tall=1.0, layer="planting", wall="A")
        # second storey of foliage on a slim stem
        plant_rng = random.Random(23)
        m.cyl(106.4, 137.4, 0.35, 5, 36, "timber_dark", "planting", n=8, wall="A")
        v, f = [], []
        for _ in range(90):
            a, r, z = plant_rng.uniform(0, 6.283), plant_rng.uniform(1.0, 5.0), plant_rng.uniform(22, 55)
            base = (106.4 + 0.3 * r * math.cos(a), 137.4 + 0.3 * r * math.sin(a), z)
            tip = (106.4 + r * math.cos(a), 137.4 + r * math.sin(a), z + plant_rng.uniform(-2, 3))
            s = (-math.sin(a) * 1.3, math.cos(a) * 1.3)
            n = len(v)
            v += [base, ((base[0] + tip[0]) / 2 + s[0], (base[1] + tip[1]) / 2 + s[1], (base[2] + tip[2]) / 2), tip,
                  ((base[0] + tip[0]) / 2 - s[0], (base[1] + tip[1]) / 2 - s[1], (base[2] + tip[2]) / 2)]
            f.append([n, n + 1, n + 2, n + 3])
        m.mesh(v, f, "leaf", "planting", wall="A", twoside=True)
    with m.detail():
        asset_plant.rubber_plant(m, 106.4, 137.4, (101.15, 112.2, 143.85), height=58.0, wall="A")


def build(m):
    counter(m)
    libraries(m)
