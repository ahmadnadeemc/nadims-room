"""Desk items: controllers, audio interface, notebook, phone charger, headphones, microphone, camera."""
import math

from .. import kit as k
from . import iphone
from ..kit import F
from ..geom import Diag

L = "equipment"


def _pad(m, f):
    """A DualSense-style controller lying in the frame's a-b plane, face toward +c."""
    body = k.curve([(0, -0.55), (0.95, -0.72), (1.55, -1.28), (2.05, -2.0), (2.62, -2.1), (3.05, -1.68), (3.13, -0.5), (2.9, 0.9), (2.55, 1.66), (1.9, 1.95),
                    (1.0, 1.8), (0, 1.83), (-1.0, 1.8), (-1.9, 1.95), (-2.55, 1.66), (-2.9, 0.9), (-3.13, -0.5), (-3.05, -1.68), (-2.62, -2.1), (-2.05, -2.0),
                    (-1.55, -1.28), (-0.95, -0.72)], 5)
    k.slab(m, f, body, 0.0, 1.02, "ps_white", L, bevel=0.46)
    mid = k.curve([(-1.3, 0.38), (0, 0.45), (1.3, 0.38), (1.62, -0.45), (1.3, -0.86), (0.6, -0.68), (0, -0.6), (-0.6, -0.68), (-1.3, -0.86), (-1.62, -0.45)], 5)
    k.slab(m, f, mid, 0.9, 1.08, "plastic_gloss", L, bevel=0.08)
    k.box(m, f, -1.24, 1.24, 0.5, 1.8, 0.96, 1.07, "plastic_gloss", L, r=0.26, bevel=0.03)
    k.box(m, f, -1.13, 1.13, 0.58, 1.74, 1.04, 1.17, "ps_white", L, r=0.2, bevel=0.06)
    for s in (-1, 1):
        k.box(m, f, s * 1.19 - 0.03, s * 1.19 + 0.03, 0.72, 1.62, 1.05, 1.095, "led_blue", L, r=0.02, bevel=0.0, lg="pc")
        k.disc(m, f, s * 1.02, -0.2, 0.5, 1.0, 1.12, "gunmetal", L, bevel=0.04)
        k.lathe(m, f.at(s * 1.02, -0.2, 1.1), [(0.24, 0), (0.18, 0.2), (0.2, 0.26), (0.43, 0.3), (0.44, 0.41), (0.36, 0.45), (0.3, 0.4), (0, 0.37)], "rubber", L, n=28)
        k.box(m, f.turn(-s * 20).at(s * 1.38, 1.15, 0), -0.07, 0.07, -0.2, 0.2, 0.96, 1.07, "chin", L, r=0.06, bevel=0.025)
        k.box(m, f, s * 2.25 - 0.55, s * 2.25 + 0.55, 1.55, 2.14, -0.12, 0.42, "plastic_soft", L, r=0.28, bevel=0.16)
    for i in range(4):
        d = f.at(-2.12, 0.72, 0).turn(90 * i)
        k.slab(m, d, [(0.12, 0.0), (0.27, -0.16), (0.55, -0.16), (0.55, 0.16), (0.27, 0.16)], 0.98, 1.1, "chin", L, bevel=0.035)
    for da, db in ((0.42, 0), (-0.42, 0), (0, 0.42), (0, -0.42)):
        k.disc(m, f, 2.12 + da, 0.72 + db, 0.2, 0.98, 1.12, "chin", L, bevel=0.05)
        k.disc(m, f, 2.12 + da, 0.72 + db, 0.075, 1.11, 1.128, "plastic_soft", L, bevel=0.0, n=3 if db > 0 else 4 if da < 0 else 20)
    k.disc(m, f, 0, -0.18, 0.15, 1.06, 1.12, "chrome", L, bevel=0.025)
    for i in range(5):
        k.disc(m, f, -0.28 + i * 0.14, 0.2, 0.032, 1.075, 1.09, "led_white", L, bevel=0.0, n=8, lg="screen")


def controllers(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    base = F.flat(G.uv(21.0, 77.7) + (h,), (1, 0, 0))              # seen from the lower-v side
    k.box(m, base, -3.2, 3.2, -1.5, 1.6, 0.0, 0.85, "plastic", L, r=0.8, bevel=0.3)
    k.box(m, base, -2.2, 2.2, -1.52, -1.44, 0.34, 0.46, "led_blue", L, r=0.03, bevel=0.0, lg="pc")
    for s in (-0.8, 0.8):
        k.box(m, base, s - 0.4, s + 0.4, -0.4, 0.5, 0.82, 1.05, "plastic_gloss", L, r=0.25, bevel=0.08)
    stand = F(G.uv(21.0, 77.45) + (h + 3.05,), (1, 0, 0), (0, math.sin(math.radians(14)), math.cos(math.radians(14))), (0, -math.cos(math.radians(14)), math.sin(math.radians(14))))
    _pad(m, stand)
    lying = F.flat(G.uv(20.6, 73.4) + (h + 0.14,), (1, 0, 0)).turn(-14)
    _pad(m, lying)


def interface(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    f = F.flat(G.uv(19.1, 82.2) + (h,), (0, -1, 0))                 # front panel faces the room (+u)
    for a in (-1.7, 1.7):
        for b in (-3.0, 3.0):
            k.disc(m, f, a, b, 0.3, 0.0, 0.14, "rubber", L)
    k.box(m, f, -2.2, 2.2, -3.55, 3.55, 0.12, 1.86, "gunmetal", L, r=0.42, bevel=0.18)
    k.label(m, f, -1.88, 1.88, -2.2, 0.15, 1.866, "mark_ifc", L)
    for i in range(7):
        k.box(m, f, -1.8, 1.8, 0.8 + i * 0.34, 0.94 + i * 0.34, 1.85, 1.872, "rubber", L, r=0.06, bevel=0.0)
    front = F.upright(f.p(0, -3.55, 1.0), tuple(-c for c in f.B))
    for i, a in enumerate((-1.45, -0.35, 0.95)):
        r = 0.42 if i < 2 else 0.58
        k.disc(m, front, a, 0, r + 0.07, -0.01, 0.05, "rubber", L)
        k.lathe(m, front.at(a, 0, 0.03), [(r, 0), (r, 0.5), (r * 0.9, 0.58), (0, 0.6)], "space" if i == 2 else "plastic", L, n=40, ripple=(20, 0.035))
        k.box(m, front.at(a, 0, 0.62).turn(35 - i * 40), -0.035, 0.035, r * 0.35, r * 0.82, 0.0, 0.025, "led_white", L, r=0.02, bevel=0.0, lg="screen")
    k.disc(m, front, 1.9, -0.3, 0.2, -0.01, 0.06, "chrome", L)
    k.disc(m, front, 1.9, -0.3, 0.12, 0.05, 0.068, "rubber", L, bevel=0.0)
    k.disc(m, front, 1.9, 0.35, 0.08, 0.0, 0.04, "led_cyan", L, bevel=0.01, lg="screen")


def notebook(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    f = F.flat(G.uv(20.25, 65.5) + (h,), (0, -1, 0))
    k.box(m, f, -5.45, 5.45, -4.2, 4.2, 0.0, 0.1, "leather", L, r=0.4, bevel=0.04)
    k.box(m, f, -5.3, 5.3, -4.05, 4.08, 0.09, 0.4, "page", L, r=0.3, bevel=0.03)
    k.box(m, f, -5.45, 5.45, -4.2, 4.2, 0.39, 0.49, "leather", L, r=0.4, bevel=0.045)
    k.box(m, f, -5.47, -4.95, -4.2, 4.2, 0.02, 0.47, "leather", L, r=0.2, bevel=0.2)
    k.box(m, f, 3.5, 3.95, -4.26, 4.26, -0.0, 0.52, "rubber", L, r=0.05, bevel=0.05)
    k.sweep(m, k.bez(f.p(-1.0, -4.15, 0.24), f.p(-1.0, -4.9, 0.2), f.p(-1.5, -5.0, 0.04), f.p(-2.1, -5.2, 0.03), 10), 0.11, "bud", L, n=6, flat=0.25)
    a, b = G.uv(25.6, 61.5) + (h + 0.22,), G.uv(25.6, 67.0) + (h + 0.22,)
    pf = k.along(a, b)
    ln = math.dist(a, b)
    k.lathe(m, pf, [(0, 0), (0.04, 0.02), (0.1, 0.35), (0.19, 0.75), (0.2, 0.85)], "chrome", L, n=20)
    k.lathe(m, pf, [(0.2, 0.85), (0.215, 0.9), (0.21, 3.1), (0.225, 3.12), (0.225, 3.28), (0.21, 3.3), (0.21, ln - 0.15), (0.14, ln), (0, ln + 0.02)], "brass", L, n=24)
    k.sweep(m, [pf.p(0, 0.2, ln - 0.25), pf.p(0, 0.31, ln - 0.5), pf.p(0, 0.29, ln - 2.1), pf.p(0, 0.23, ln - 2.35)], 0.05, "chrome", L, n=8, flat=1.8)


def charger(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    f = F.flat(G.uv(19.75, 53.5) + (h,), (0, -1, 0))                # front toward the room (+u)
    k.box(m, f, -1.85, 1.85, -2.6, 2.6, 0.0, 0.45, "space", L, r=1.7, bevel=0.16)
    k.disc(m, f, 0.9, -1.45, 0.75, 0.43, 0.49, "plastic_gloss", L, n=36)
    lean = math.radians(16)
    face = tuple(-math.cos(lean) * f.B[i] + math.sin(lean) * (0, 0, 1)[i] for i in range(3))
    up = tuple(math.sin(lean) * f.B[i] + math.cos(lean) * (0, 0, 1)[i] for i in range(3))
    ph = F(f.p(0, 0.35, 0.62), f.A, up, face)               # bottom edge of the phone, centred on the stand
    magnet = 3.22                                           # MagSafe centre above the bottom edge (81.7 mm, as drawn)
    back = -0.345                                           # the phone's back rests on the magnetic puck here
    k.sweep(m, k.bez(f.p(0, 0.7, 0.4), f.p(0, 1.3, 0.8), f.p(0, 2.1, 2.0), ph.p(0, magnet - 0.35, back - 0.27), 12), 0.35, "space", L, n=12, flat=0.6)
    k.disc(m, F(ph.p(0, magnet, back - 0.1), f.A, up, face), 0, 0, 1.1, -0.2, 0.1, "chin", L, bevel=0.08, n=36)
    m.comp("phone", "iPhone 17 Pro Max on its magnetic stand", "Equipment", "3 1/16 x 6 7/16 x 3/8", "product",
           "Built from Apple's dimensional drawing; also viewable alone at /asset.html")
    half = iphone.DEPTH / 2 * iphone.MM
    iphone.place(m, ph.p(0, iphone.HL * iphone.MM, back + half), up, face, L)


def headphones(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    x, y = G.uv(9.0, 83.8)
    f = F.upright((x, y, h), (0, -1, 0))                            # b up, a along the wing
    base = F((x, y, h), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    k.lathe(m, base, [(0, 0), (1.9, 0), (2.05, 0.1), (2.0, 0.3), (1.4, 0.42), (0.45, 0.5), (0.32, 0.8), (0.3, 9.4), (0.42, 9.55), (0, 9.62)], "gunmetal", L, n=40)
    k.box(m, f, -1.2, 1.2, 9.55, 10.0, -0.75, 0.75, "leather", L, r=0.2, bevel=0.2)

    def arc(r, rise, t0=0.0, t1=1.0, n=30):
        return [f.p(-r * math.cos(math.pi * t), 6.7 + rise * math.sin(math.pi * t) ** 0.9, 0) for t in (t0 + (t1 - t0) * i / n for i in range(n + 1))]

    k.sweep(m, arc(3.2, 3.95), 0.17, "brushed", L, n=12, flat=3.4, up=(0, 1, 0))
    k.sweep(m, arc(3.2, 3.62, 0.18, 0.82), 0.27, "leather", L, n=14, flat=2.4, up=(0, 1, 0))
    for s in (-1, 1):
        k.bar(m, f.p(s * 3.2, 6.9, 0), f.p(s * 3.28, 5.7, 0), 0.28, 0.7, "gunmetal", L, r=0.12)
        cup = F(f.p(s * 2.55, 5.0, 0), (0, 1, 0), (0, 0, 1), (s, 0, 0))
        k.slab(m, cup, k.oval(1.3, 1.72, n=44), 0.45, 1.25, "plastic", L, bevel=0.36)
        k.slab(m, cup, k.oval(0.88, 1.22, n=40), 1.23, 1.33, "brushed", L, bevel=0.04)
        k.slab(m, cup, k.oval(0.2, 0.2, n=20), 1.31, 1.37, "chrome", L, bevel=0.02)
        ring = [cup.p(0.98 * math.cos(t * math.pi / 20), 1.36 * math.sin(t * math.pi / 20), 0.28) for t in range(41)]
        k.sweep(m, ring, 0.36, "leather", L, n=12, cap=False, up=cup.C)
        k.slab(m, cup, k.oval(0.78, 1.15, n=36), 0.3, 0.47, "foam", L, bevel=0.04)
    k.sweep(m, k.bez(f.p(-3.0, 3.3, 0), f.p(-3.4, 0.5, -0.4), f.p(-1.0, 0.2, -1.3), f.p(0.9, 0.12, -1.7), 22), 0.07, "rubber", L, n=7)


def microphone(m, P, clamp, elbow, head, tip):
    """clamp, elbow, head, tip: 3D points of the boom."""
    h = P["desk_h"]
    cf = F((clamp[0], clamp[1], h), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    k.box(m, cf, -1.1, 1.1, -0.9, 0.9, 0.0, 0.5, "plastic", L, r=0.3, bevel=0.12)
    k.box(m, cf, -0.8, 0.8, 0.45, 0.95, -2.2, 0.1, "plastic", L, r=0.2, bevel=0.1)
    k.box(m, cf, -0.8, 0.8, -0.7, 0.8, -2.5, -2.1, "plastic", L, r=0.2, bevel=0.1)
    k.lathe(m, cf, [(0, -3.3), (0.45, -3.3), (0.45, -2.95), (0.16, -2.9), (0.16, -1.55), (0.42, -1.5), (0, -1.4)], "chrome", L, n=18)
    k.lathe(m, cf, [(0, 0.45), (0.5, 0.45), (0.5, 1.55), (0.38, 1.75), (0, 1.76)], "gunmetal", L, n=24)

    def segment(p, q):
        fr = k.along(p, q)
        ln = math.dist(p, q)
        for s in (-0.34, 0.34):
            k.sweep(m, [fr.p(s, 0, 0.1), fr.p(s, 0, ln - 0.1)], 0.14, "plastic", L, n=10)
        a0, a1, turns = ln * 0.14, ln * 0.62, 26
        coil = [fr.p(0.13 * math.cos(t), -0.34 + 0.13 * math.sin(t), a0 + (a1 - a0) * t / (turns * 2 * math.pi)) for t in (turns * 2 * math.pi * i / (turns * 8) for i in range(turns * 8 + 1))]
        k.sweep(m, coil, 0.028, "chrome", L, n=5)
        for at in (0.1, ln - 0.1):
            k.box(m, fr.at(0, 0, at), -0.52, 0.52, -0.3, 0.3, -0.18, 0.18, "gunmetal", L, r=0.14, bevel=0.06)

    segment(clamp[:2] + (h + 1.5,), elbow)
    segment(elbow, head)
    for p in (elbow, head):
        jf = k.along(p, (p[0] - (head[1] - elbow[1]), p[1] + (head[0] - elbow[0]), p[2]))
        k.lathe(m, jf, [(0, -0.75), (0.34, -0.75), (0.44, -0.6), (0.44, -0.5), (0.2, -0.46), (0.2, 0.46), (0.5, 0.5), (0.52, 0.75), (0, 0.8)], "plastic_soft", L, n=24, ripple=(14, 0.04))
    d = tuple(tip[i] - head[i] for i in range(3))
    ln = math.sqrt(sum(c * c for c in d)) or 1
    u = tuple(c / ln for c in d)
    start = tuple(head[i] + u[i] * 0.35 - (0, 0, 1)[i] * 0.45 for i in range(3))
    mf = k.along(start, tuple(start[i] + u[i] for i in range(3)))
    k.lathe(m, mf, [(0, -0.3), (0.85, -0.28), (1.08, 0.0), (1.12, 2.55), (1.22, 2.62), (1.22, 2.9), (1.1, 2.96)], "plastic", L, n=36)
    k.lathe(m, mf, [(1.1, 2.96), (1.34, 3.2), (1.4, 3.7), (1.38, 4.9), (1.16, 5.45), (0.65, 5.75), (0, 5.82)], "foam", L, n=36)
    k.sweep(m, [mf.p(1.26 * math.cos(t * math.pi / 18), 1.26 * math.sin(t * math.pi / 18), 2.76) for t in range(37)], 0.05, "chrome", L, n=6, cap=False)
    k.label(m, F(mf.p(0, 0, 1.4), mf.A, mf.C, tuple(-c for c in mf.B)), -0.7, 0.7, -0.18, 0.18, 1.135, "mark_studio", L)
    side = (-(u[1]), u[0], 0)
    for s in (-1, 1):
        k.sweep(m, [tuple(head[i] + side[i] * s * 0.1 for i in range(3)), tuple(start[i] + u[i] * 1.2 + side[i] * s * 1.3 for i in range(3))], 0.13, "gunmetal", L, n=8)
        k.disc(m, k.along(tuple(start[i] + u[i] * 1.2 + side[i] * s * 1.12 for i in range(3)), tuple(start[i] + u[i] * 1.2 + side[i] * s * 2.2 for i in range(3))), 0, 0, 0.3, 0, 0.32, "chrome", L)
    k.sweep(m, k.bez(start, tuple(start[i] - u[i] * 2.4 - (0, 0, 2.2)[i] for i in range(3)), (elbow[0], elbow[1], elbow[2] - 3.0), (clamp[0], clamp[1], h + 0.6), 40), 0.1, "rubber", L, n=7)


def camera(m, P, centre, normal, lz, top):
    f = F.upright(centre + (lz,), (normal[0], normal[1], 0))
    kw = {"campart": True}
    k.box(m, f, -1.75, 1.75, -0.68, 0.74, -0.95, 0.52, "plastic", L, r=0.62, bevel=0.3, **kw)
    k.box(m, f, -1.55, 1.55, -0.52, 0.58, 0.5, 0.56, "plastic_gloss", L, r=0.5, bevel=0.02, **kw)
    k.lathe(m, f.at(0, 0.02, 0.54), [(0.55, 0), (0.55, 0.2), (0.48, 0.27), (0.42, 0.2), (0.4, 0.16)], "gunmetal", L, n=40, **kw)
    k.lathe(m, f.at(0, 0.02, 0.62), [(0.4, 0.08), (0.28, 0.17), (0.12, 0.215), (0, 0.22)], "lens", L, n=40, **kw)
    k.disc(m, f, 1.1, 0.02, 0.07, 0.55, 0.585, "led_white", L, bevel=0.008, lg="screen", **kw)
    for a in (-1.2, -1.0):
        k.disc(m, f, a, 0.02, 0.05, 0.55, 0.566, "rubber", L, bevel=0.0, **kw)
    drop = (lz - 0.68) - top
    if drop > -0.05:
        k.box(m, f, -0.6, 0.6, -0.68 - drop, -0.6, -0.75, -0.05, "gunmetal", L, r=0.15, bevel=0.06, **kw)
        k.box(m, f, -0.75, 0.75, -0.68 - drop - 0.7, -0.68 - drop + 0.02, -0.07, 0.1, "plastic_soft", L, r=0.2, bevel=0.05, **kw)
