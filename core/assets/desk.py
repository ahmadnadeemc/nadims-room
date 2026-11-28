"""Desk surface details, keyboard platform and its arm, keyboard, mouse and walking pad."""
import math

from .. import kit as k
from ..kit import F
from ..geom import Diag
from .devices import keyboard_keys

L = "platform"


def surface(m, P):
    """Stitched desk mat in front of the centre screen and brass-ringed cable grommets."""
    G = Diag(P["room_w"])
    h = P["desk_h"]
    o, r1 = G.dl(30.5, 0), G.dl(30.5, 1)
    f = F.flat(o + (h,), (r1[0] - o[0], r1[1] - o[1], 0))
    k.box(m, f, -11.5, 11.5, -7.4, 7.4, 0.0, 0.1, "mat", "desk", r=1.4, bevel=0.045)
    stitch = k.rrect(-11.15, 11.15, -7.05, 7.05, 1.15, 8)
    for i in range(len(stitch)):
        a, b = stitch[i], stitch[(i + 1) % len(stitch)]
        n = max(1, int(math.dist(a, b) / 0.34))
        for j in range(n):
            p, q = k.mix(a, b, j / n), k.mix(a, b, (j + 0.55) / n)
            k.sweep(m, [f.p(p[0], p[1], 0.104), f.p(q[0], q[1], 0.104)], 0.022, "chin", "desk", n=5)
    for u, v in ((2.2, 20.0), (22, 1.9), (2.2, 80.0)):
        c = G.uv(u, v) + (h + 0.075,)
        m.torus(c, 1.27, 0.09, (0, 0, 1), "brass", "desk", nu=40, nv=8)
        m.torus(c, 0.55, 0.05, (0, 0, 1), "rubber", "desk", nu=28, nv=6)


def platform(m, P, st):
    G = Diag(P["room_w"])
    kw, kd, kt = P["kb_w"], P["kb_d"], P["kb_t"]
    d, z = st["kb_dist"], st["kb_z"]
    o, r1 = G.dl(d, 0), G.dl(d, 1)
    f = F.flat(o + (z,), (r1[0] - o[0], r1[1] - o[1], 0))           # b runs away from the user
    m.comp("kbd_platform")
    k.box(m, f, -kw / 2, kw / 2, -kd / 2, kd / 2, -kt, 0.0, "m_desk", L, r=1.5, bevel=0.22)
    k.box(m, f, -kw / 2 + 0.5, kw / 2 - 0.5, -kd / 2 + 0.5, kd / 2 - 0.5, -kt - 0.16, -kt + 0.02, "gunmetal", L, r=1.2, bevel=0.05)
    k.box(m, f, -10.0, 5.8, -kd / 2 + 0.25, -kd / 2 + 2.6, -0.02, 0.5, "leather", L, r=1.1, bevel=0.24)
    for a in (-kw / 2 + 1.0, kw / 2 - 1.0):
        k.disc(m, f, a, kd / 2 - 1.0, 0.3, -0.01, 0.04, "brass", L)
    m.comp("keyboard")
    k.box(m, f, -9.4, 5.2, -1.8, 3.9, 0.0, 0.52, "gunmetal", L, r=0.42, bevel=0.16)
    k.box(m, f, -9.2, 5.0, -1.6, 3.7, 0.5, 0.535, "rubber", L, r=0.24, bevel=0.008)
    keyboard_keys(m, f, -9.12, 4.92, -1.53, 3.63, 0.53, 0.24, "keycap", "keys", L, gap=0.13, r=0.14)
    k.disc(m, f, -9.28, 3.78, 0.045, 0.52, 0.545, "led_green", L, bevel=0.0, lg="screen")
    k.sweep(m, k.bez(f.p(-6.0, 3.9, 0.3), f.p(-6.0, 5.6, 0.35), f.p(-10.0, 5.4, 0.12), f.p(-13.5, 6.6, 0.08), 20), 0.09, "rubber", L, n=8)
    m.comp("mouse")
    k.box(m, f, 6.7, 14.7, -4.4, 4.6, 0.0, 0.09, "pad_cloth", L, r=0.9, bevel=0.035)
    mf = f.at(10.6, 0.8, 0.09)
    rings = []
    N = 22
    for i in range(N + 1):
        t = i / N
        b = -2.35 + 4.7 * t
        end = max(0.06, 1 - (2 * t - 1) ** 2) ** 0.38
        wid = 1.34 * end * (1.0 - 0.12 * max(0, t - 0.55))
        hgt = 1.28 * max(0.07, math.sin(math.pi * min(0.97, 0.14 + 0.8 * t))) ** 0.75 * end ** 0.5
        top = [mf.p(wid * math.copysign(abs(math.cos(a)) ** 0.82, math.cos(a)), b, 0.07 + hgt * math.sin(a) ** 0.72) for a in (math.pi * j / 16 for j in range(17))]
        rings.append(top + [mf.p(-wid * 0.7, b, 0.0), mf.p(0, b, 0.0), mf.p(wid * 0.7, b, 0.0)])
    k.loft(m, rings, "plastic", L)
    wheel = F(mf.p(0, 0.95, 1.16), mf.B, mf.C, mf.A)
    k.lathe(m, wheel, [(0, -0.2), (0.28, -0.2), (0.34, -0.13), (0.34, 0.13), (0.28, 0.2), (0, 0.2)], "chrome", L, n=36, ripple=(18, 0.045))
    k.sweep(m, [mf.p(0, b, c) for b, c in ((-0.7, 1.345), (0.1, 1.33), (0.55, 1.30))], 0.04, "chin", L, n=6)
    for b in (-0.25, 0.65):
        k.box(m, F(mf.p(-1.28, b, 0.72), mf.B, mf.C, tuple(-c for c in mf.A)), -0.34, 0.34, -0.1, 0.1, -0.06, 0.055, "chin", L, r=0.09, bevel=0.03)


def platform_arm(m, P, base, elbow, head, mount, under):
    G = Diag(P["room_w"])
    o, r1 = G.dl(mount, 0), G.dl(mount, 1)
    f = F.flat(o + (under,), (r1[0] - o[0], r1[1] - o[1], 0))
    k.box(m, f, -4.0, 4.0, -4.0, 4.0, -0.5, 0.0, "gunmetal", L, r=0.7, bevel=0.14)
    for a in (-3.2, 3.2):
        for b in (-3.2, 3.2):
            k.screw(m, F(f.p(a, b, -0.5), f.A, tuple(-c for c in f.B), (0, 0, -1)), 0, 0, 0, L, r=0.26)

    def joint(p, r, half):
        jf = F(p, (1, 0, 0), (0, 1, 0), (0, 0, 1))
        k.lathe(m, jf, [(0, -half), (r * 0.85, -half), (r, -half + 0.12), (r, -0.04), (r * 0.92, 0), (r, 0.04), (r, half - 0.12), (r * 0.85, half), (0, half)], "gunmetal", L, n=28)

    joint(base, 1.0, 0.75)
    joint(elbow, 1.0, 0.85)
    k.bar(m, base, elbow, 1.5, 0.95, "plastic", L, r=0.4)
    k.bar(m, elbow, head, 1.3, 0.85, "plastic", L, r=0.36)
    for p, q in ((base, elbow), (elbow, head)):
        a, b = k.mix(p, q, 0.15), k.mix(p, q, 0.85)
        k.bar(m, (a[0], a[1], a[2] - 0.62), (b[0], b[1], b[2] - 0.62), 0.55, 0.28, "chrome", L, r=0.12)
    hf = F((head[0], head[1], head[2]), f.A, f.B, (0, 0, 1))
    k.disc(m, hf, 0, 0, 1.9, -0.12, 0.35, "plastic_soft", L, bevel=0.14, n=40)
    k.disc(m, hf, 0, 0, 1.15, 0.33, 0.72, "gunmetal", L, bevel=0.1, n=40)
    k.box(m, hf, -0.35, 0.35, -2.55, -1.75, -0.05, 0.25, "red_dot", L, r=0.2, bevel=0.07)


def walking_pad(m, P, deployed, park, deploy_at):
    G = Diag(P["room_w"])
    ln, w, h = P["pad_len"], P["pad_w"], P["pad_h"]
    LW = "walkpad"
    if deployed:
        o, r1 = G.dl(deploy_at + ln / 2, 0), G.dl(deploy_at + ln / 2, 1)
        f = F.flat(o + (0.0,), (r1[0] - o[0], r1[1] - o[1], 0))       # motor end at +b, toward the desk
        z0 = 0.0
    else:
        u0, _, v0 = park
        f = F.flat(G.uv(u0 + w / 2, v0 + ln / 2) + (0.0,), (-1, 0, 0))
        z0 = 0.35
    e = ln / 2
    k.box(m, f, -w / 2, w / 2, -e, e, z0 + 0.35, h - 0.62, "plastic", LW, r=2.0, bevel=0.5)
    for a in (-w / 2 + 1.8, w / 2 - 1.8):
        for b in (-e + 2.2, e - 2.2):
            k.disc(m, f, a, b, 0.85, z0, z0 + 0.42, "rubber", LW, bevel=0.12)
    k.box(m, f, -w / 2 + 2.55, w / 2 - 2.55, -e + 1.7, e - 5.8, h - 0.65, h - 0.4, "belt", LW, r=0.25, bevel=0.05)
    for s in (-1, 1):
        a0, a1 = sorted((s * (w / 2 - 2.35), s * (w / 2 - 0.45)))
        k.box(m, f, a0, a1, -e + 1.2, e - 5.6, h - 0.68, h - 0.22, "brushed", LW, r=0.5, bevel=0.14)
        for i in range(9):
            b = -e + 6 + i * (ln - 17) / 8
            k.box(m, f, a0 + 0.35, a1 - 0.35, b, b + 0.55, h - 0.235, h - 0.2, "rubber", LW, r=0.2, bevel=0.01)
    k.box(m, f, -w / 2 + 0.35, w / 2 - 0.35, e - 5.7, e - 0.35, h - 0.68, h - 0.06, "plastic_soft", LW, r=1.7, bevel=0.28)
    k.box(m, f, -3.3, 3.3, e - 4.3, e - 1.5, h - 0.09, h - 0.035, "plastic_gloss", LW, r=0.5, bevel=0.018)
    k.label(m, f, -2.8, 2.8, e - 4.2, e - 1.6, h - 0.03, "scr_pad", LW, lg="screen")
    k.box(m, f, -w / 2 + 0.7, w / 2 - 0.7, -e + 0.25, -e + 1.55, h - 0.68, h - 0.25, "plastic_soft", LW, r=0.6, bevel=0.16)
