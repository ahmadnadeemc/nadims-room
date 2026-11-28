"""MSI monitors and jointed wall arms. Shapes follow MSI's product photos of the two models."""
import math

from .. import kit as k
from ..kit import F

L = "equipment"


def monitor(m, mon, key, tex):
    w, h = mon["w"], mon["h"]
    oled = key == "c"                       # MPG 321URX in the centre, MAG 325QF at the sides
    nx, ny = mon["normal"]
    cx, cy = mon["centre"]
    f = F.upright((cx, cy, (mon["z0"] + mon["z1"]) / 2), (nx, ny, 0))
    kw = {"monitor": key}
    # ------------------------------------------------ thin panel, black glass border, picture, chin
    k.box(m, f, -w / 2, w / 2, -h / 2, h / 2, -0.34, 0.0, "plastic", L, r=0.14, bevel=0.07, **kw)
    chin = 0.62 if oled else 0.74
    k.box(m, f, -w / 2 + 0.07, w / 2 - 0.07, -h / 2 + chin, h / 2 - 0.07, -0.01, 0.006, "plastic_gloss", L, r=0.05, bevel=0.003, **kw)
    k.label(m, f, -w / 2 + 0.3, w / 2 - 0.3, -h / 2 + chin + 0.08, h / 2 - 0.3, 0.012, tex, L, lg="screen", screen=tex, **kw)
    k.box(m, f, -w / 2 + 0.02, w / 2 - 0.02, -h / 2, -h / 2 + chin - 0.04, -0.02, 0.07, "chin" if oled else "plastic_soft", L, r=0.07, bevel=0.035, **kw)
    k.label(m, f, -0.72, 0.72, -h / 2 + 0.06, -h / 2 + chin - 0.1, 0.074, "mark_msi_chin" if oled else "mark_msi", L, **kw)
    k.box(m, f, -0.09, 0.09, -h / 2 - 0.04, -h / 2 + 0.01, -0.14, -0.04, "led_white", L, r=0.02, lg="screen", **kw)
    knob = F(f.p(w / 2 - 3.1, -h / 2, -0.2), f.A, f.C, (0, 0, -1))
    k.lathe(m, knob, [(0.13, 0), (0.13, 0.18), (0.22, 0.2), (0.2, 0.34), (0.0, 0.36)], "plastic_soft", L, n=20, **kw)

    b = f.back()                             # a to the right as seen from behind, c outward from the back

    def px(pts):
        return [(x * w, y * h) for x, y in pts]

    def plate(pts, c0, c1, mat, bevel=0.12):
        k.slab(m, b, px(pts), c0, c1, mat, L, bevel=bevel, **kw)

    def patch(x0, x1, y0, y1, c, mat, **extra):
        k.label(m, b, x0 * w, x1 * w, y0 * h, y1 * h, c, mat, L, **dict(kw, **extra))

    plate([(-0.497, -0.497), (0.497, -0.497), (0.497, 0.497), (-0.497, 0.497)], 0.30, 0.36, "plastic_soft", 0.02)
    if oled:
        plate([(-0.335, -0.496), (0.335, -0.496), (0.346, -0.335), (0.33, 0.229), (-0.33, 0.229), (-0.346, -0.305)], 0.34, 1.45, "plastic", 0.34)
        for s in (1, -1):
            plate([(s * 0.322, 0.178), (s * 0.145, 0.178), (s * 0.097, -0.30), (s * 0.292, -0.335)], 1.43, 1.49, "brushed", 0.02)
            plate([(s * 0.318, 0.188), (s * 0.14, 0.188), (s * 0.14, 0.222), (s * 0.318, 0.222)], 1.43, 1.50, "vent", 0.008)
            plate([(s * 0.352, -0.49), (s * 0.49, -0.49), (s * 0.49, -0.35), (s * 0.352, -0.35)], 0.34, 0.5, "plastic_soft", 0.07)
        plate([(-0.095, -0.31), (0.095, -0.31), (0.128, 0.165), (-0.128, 0.165)], 1.42, 1.47, "plastic_gloss", 0.03)
        patch(-0.13, 0.13, 0.170, 0.226, 1.505, "rgb_strip", lg="screen")
        patch(-0.285, -0.155, -0.045, 0.045, 1.495, "mark_mpg")
        for i in range(7):
            x = -0.2 + i * 0.066
            plate([(x, -0.484), (x + 0.036, -0.484), (x + 0.036, -0.462), (x, -0.462)], 1.43, 1.455, "chrome" if i % 3 else "rubber", 0.003)
    else:
        plate([(-0.29, -0.285), (0.294, -0.285), (0.41, 0.224), (-0.39, 0.42), (-0.40, 0.05)], 0.34, 1.0, "plastic", 0.42)
        plate([(0.06, 0.497), (0.49, 0.497), (0.49, 0.31), (0.41, 0.226), (0.2, 0.275)], 0.34, 0.66, "brushed", 0.1)
        plate([(0.20, -0.283), (0.292, -0.283), (0.41, 0.222), (0.32, 0.245)], 0.9, 1.14, "plastic_gloss", 0.14)
        plate([(-0.36, -0.497), (0.36, -0.497), (0.292, -0.285), (-0.29, -0.285)], 0.34, 1.28, "plastic_soft", 0.3)
        a0, a1 = b.p(-0.37 * w, 0.382 * h, 1.0), b.p(0.2 * w, 0.255 * h, 1.0)
        k.sweep(m, [k.mix(a0, a1, i / 8) for i in range(9)], 0.13, "rubber", L, n=8, flat=0.5, **kw)
        for i in range(5):
            x, y = -0.27 + i * 0.095, 0.358 - i * 0.0213
            k.disc(m, b, x * w, y * h, 0.07, 1.06, 1.1, "chrome", L, **kw)
        k.slab(m, b, k.curve([(-0.40 * w, 0.20 * h), (-0.36 * w, 0.215 * h), (-0.32 * w, 0.20 * h), (-0.325 * w, 0.10 * h), (-0.36 * w, 0.045 * h), (-0.395 * w, 0.10 * h)]),
               0.34, 0.42, "gunmetal", L, bevel=0.03, **kw)
        patch(-0.392, -0.328, 0.075, 0.185, 0.426, "mark_mag")
        k.disc(m, b, -0.445 * w, -0.38 * h, 0.36, 0.34, 0.45, "plastic_gloss", L, **kw)
        k.lathe(m, b.at(-0.445 * w, -0.38 * h, 0.45), [(0.17, 0), (0.17, 0.16), (0.23, 0.19), (0.2, 0.3), (0.0, 0.32)], "red_dot", L, n=20, **kw)
        for i in range(6):
            x = -0.16 + i * 0.055
            plate([(x, -0.484), (x + 0.03, -0.484), (x + 0.03, -0.464), (x, -0.464)], 1.26, 1.285, "chrome" if i % 2 else "rubber", 0.003)
    return f


def arm(m, mon, wall, at, mount_z, elbow, end):
    """Wall plate, two gas-spring links with round joints, tilt head, VESA plate and clipped cable."""
    P = m.P
    W = P["room_w"]
    AL = "arms"
    wl = wall.split()[1]
    if wl == "B":
        wf = F.upright((W, at, mount_z), (-1, 0, 0))
        base = (W - 1.1, at, mount_z)
    else:
        wf = F.upright((W - at, 0, mount_z), (0, 1, 0))
        base = (W - at, 1.1, mount_z)
    k.box(m, wf, -1.8, 1.8, -4.0, 4.0, 0.0, 0.32, "gunmetal", AL, r=0.55, bevel=0.09, wall=wl)
    k.box(m, wf, -0.95, 0.95, -2.2, 2.2, 0.28, 0.72, "plastic", AL, r=0.4, bevel=0.14, wall=wl)
    for sa in (-1.25, 1.25):
        for sb in (-3.35, 3.35):
            k.screw(m, wf, sa, sb, 0.32, AL, r=0.2, wall=wl)

    def joint(p, r, half, cap=True):
        jf = F(p, (1, 0, 0), (0, 1, 0), (0, 0, 1))
        k.lathe(m, jf, [(0, -half), (r * 0.86, -half), (r, -half + 0.14), (r, -0.05), (r * 0.93, 0.0), (r, 0.05), (r, half - 0.14), (r * 0.86, half), (0, half)], "gunmetal", AL, n=28)
        if cap:
            for s in (1, -1):
                k.disc(m, jf if s > 0 else F(p, (1, 0, 0), (0, -1, 0), (0, 0, -1)), 0, 0, r * 0.55, half, half + 0.1, "chrome", AL, bevel=0.04)
                k.disc(m, jf if s > 0 else F(p, (1, 0, 0), (0, -1, 0), (0, 0, -1)), 0, 0, r * 0.22, half + 0.09, half + 0.12, "rubber", AL, bevel=0.008, n=6)

    a, e, b = base, elbow, end
    joint(a, 0.92, 1.25)
    joint(e, 0.95, 1.3)
    k.bar(m, a, e, 1.05, 1.35, "gunmetal", AL, r=0.45)
    lo = lambda p, dz: (p[0], p[1], p[2] + dz)
    k.bar(m, lo(k.mix(a, e, 0.12), -0.82), lo(k.mix(a, e, 0.88), -0.82), 0.62, 0.34, "plastic", AL, r=0.14)
    k.bar(m, e, b, 1.2, 1.75, "plastic", AL, r=0.55)
    k.bar(m, lo(k.mix(e, b, 0.14), 0.9), lo(k.mix(e, b, 0.86), 0.9), 0.7, 0.16, "gunmetal", AL, r=0.07)
    joint(b, 0.72, 0.95, cap=False)

    nx, ny = mon["normal"]
    cx, cy = mon["centre"]
    zc = (mon["z0"] + mon["z1"]) / 2
    mf = F.upright((cx, cy, zc), (nx, ny, 0)).back()
    depth = 1.52 if mon["id"] == "mon_c" else 1.02
    k.box(m, mf, -2.35, 2.35, -2.35, 2.35, depth, depth + 0.28, "gunmetal", AL, r=0.5, bevel=0.08)
    for sa in (-1.97, 1.97):
        for sb in (-1.97, 1.97):
            k.screw(m, mf, sa, sb, depth + 0.28, AL, r=0.17)
    k.box(m, mf, -0.9, 0.9, -1.15, 1.15, depth + 0.26, depth + 0.6, "plastic", AL, r=0.35, bevel=0.1)
    k.sweep(m, [mf.p(0, 0, depth + 0.5), k.mix(mf.p(0, 0, depth + 0.5), b, 0.55), b], 0.5, "plastic", AL, n=16)
    knob = mf.at(0, -0.2, depth + 0.55)
    side = F(knob.p(1.0, 0, 0), mf.B, mf.C, mf.A)
    k.lathe(m, side, [(0, -0.2), (0.42, -0.2), (0.46, 0.0), (0.46, 0.35), (0.4, 0.4), (0, 0.4)], "rubber", AL, n=24, ripple=(18, 0.05))

    # one tidy cable: monitor ports, along the underside of the arm, into the wall plate
    start = mf.p(1.6, -mon["h"] / 2 + 0.7, depth - 0.1)
    pts = [start, mf.p(1.3, -4.6, depth + 0.9), lo(b, -1.3), lo(k.mix(e, b, 0.5), -1.25), lo(e, -1.65), lo(k.mix(a, e, 0.5), -1.2), lo(a, -1.55), wf.p(0.0, -3.0, 0.45)]
    path = []
    for i in range(len(pts) - 1):
        p0, p3 = pts[i], pts[i + 1]
        prev = pts[i - 1] if i else p0
        nxt = pts[i + 2] if i + 2 < len(pts) else p3
        c1 = tuple(p0[d] + (p3[d] - prev[d]) / 6 for d in range(3))
        c2 = tuple(p3[d] - (nxt[d] - p0[d]) / 6 for d in range(3))
        seg = k.bez(p0, c1, c2, p3, 9)
        path += seg if i == 0 else seg[1:]
    path = [(min(W - 0.2, p[0]), max(0.2, p[1]), p[2]) for p in path]
    k.sweep(m, path, 0.13, "rubber", AL, n=8)
