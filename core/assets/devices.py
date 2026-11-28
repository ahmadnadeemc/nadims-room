"""PlayStation 5 Pro, MacBook Pro, dock and the workstation tower."""
import math

from .. import kit as k
from ..kit import F
from ..geom import Diag
from ..textures import KEY_ROWS, KEY_COLS, key_slots

L = "equipment"

WIDTHS = {"tab": 1.5, "caps": 1.75, "return": 1.8, "shift": 2.25, "": 5.0, "⌫": 1.6, "\\": 1.35, "ctrl": 1.25, "cmd": 1.3, "alt": 1.1, "esc": 1.2, "del": 1.2}


def keyboard_keys(m, f, a0, a1, b0, b1, c, height, cap, atlas, layer, gap=0.09, r=0.09, **kw):
    """A full set of keycaps with printed legends. b1 is the far (function) edge."""
    slots = key_slots()
    rows = (len(slots) + KEY_COLS - 1) // KEY_COLS
    weights = [0.62] + [1.0] * 5
    unit = (b1 - b0) / sum(weights)
    top = b1
    for ri, row in enumerate(KEY_ROWS):
        hgt = unit * weights[ri]
        total = sum(WIDTHS.get(t, 1.0) for t in row)
        x = a0
        for t in row:
            wid = (a1 - a0) * WIDTHS.get(t, 1.0) / total
            ka0, ka1, kb0, kb1 = x + gap / 2, x + wid - gap / 2, top - hgt + gap / 2, top - gap / 2
            k.box(m, f, ka0, ka1, kb0, kb1, c, c + height, cap, layer, r=r, bevel=min(0.05, height * 0.4), **kw)
            if t:
                i = slots[t]
                u0, v1 = (i % KEY_COLS) / KEY_COLS, 1 - (i // KEY_COLS) / rows
                s = min((ka1 - ka0), (kb1 - kb0)) * 0.9
                ca, cb = (ka0 + ka1) / 2, (kb0 + kb1) / 2
                uv = ((u0, v1 - 1 / rows), (u0 + 1 / KEY_COLS, v1 - 1 / rows), (u0 + 1 / KEY_COLS, v1), (u0, v1))
                k.label(m, f, ca - s / 2, ca + s / 2, cb - s / 2, cb + s / 2, c + height + 0.004, atlas, layer, uv=uv, **kw)
            x += wid
        top -= hgt


def ps5(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    o, r1 = G.dl(13.05, 0), G.dl(13.05, 1)
    f = F.flat(o + (h,), (r1[0] - o[0], r1[1] - o[1], 0))          # front of the console is at negative b
    for s in (-4.2, 4.2):
        k.box(m, f, s - 0.45, s + 0.45, -3.0, 3.0, 0.0, 0.42, "plastic", L, r=0.4, bevel=0.14)
        k.box(m, f, s - 0.3, s + 0.3, -2.7, 2.7, 0.38, 0.5, "plastic_gloss", L, r=0.25, bevel=0.03)
    core = k.rrect(-7.12, 7.12, -3.78, 3.74, 0.85, 10)
    k.slab(m, f, core, 0.95, 2.62, "plastic_gloss", L, bevel=0.16)
    plate = k.curve([(-7.58, -4.12), (-5.9, -3.9), (-2.0, -3.72), (2.0, -3.74), (5.9, -3.95), (7.52, -3.55), (7.42, -1.2), (7.3, 1.6), (7.58, 4.12),
                     (5.9, 3.92), (2.0, 3.72), (-2.0, 3.76), (-5.9, 3.96), (-7.5, 3.5), (-7.38, 1.2), (-7.32, -1.6)], 6)
    k.slab(m, f, plate, 0.42, 1.08, "ps_white", L, bevel=0.3)
    k.slab(m, f, plate, 2.52, 3.3, "ps_white", L, bevel=0.34)
    k.slab(m, f, [(a * 0.93, b * 0.9) for a, b in plate], 3.24, 3.47, "ps_white", L, bevel=0.11)
    for a in (-1.85, -0.55, 0.75):                                   # the three slanted vent fins
        fin = [(a, -3.46), (a + 0.52, -3.46), (a + 2.05, 3.46), (a + 1.53, 3.46)]
        k.slab(m, f, fin, 3.455, 3.49, "plastic_gloss", L, bevel=0.012)
        k.slab(m, f, [(a + 0.17, -3.2), (a + 0.28, -3.2), (a + 1.75, 3.2), (a + 1.64, 3.2)], 3.485, 3.51, "gunmetal", L, bevel=0.006)
    k.label(m, f, -6.35, -4.65, -2.95, -2.1, 3.474, "mark_ps", L)
    front = F.upright(f.p(0, -3.80, 1.78), tuple(-c for c in f.B))
    for a in (-1.75, -0.85):
        k.box(m, front, a - 0.24, a + 0.24, -0.11, 0.11, 0.0, 0.05, "chrome", L, r=0.1, bevel=0.015)
        k.box(m, front, a - 0.17, a + 0.17, -0.05, 0.05, 0.045, 0.058, "rubber", L, r=0.045, bevel=0.0)
    k.box(m, front, 2.3, 3.1, -0.1, 0.1, 0.0, 0.05, "chrome", L, r=0.09, bevel=0.02)
    k.label(m, front, 3.9, 5.5, -0.3, 0.3, 0.012, "mark_pro", L)
    k.box(m, front, -6.1, 6.1, 0.56, 0.63, -0.04, 0.03, "led_blue", L, r=0.03, bevel=0.0, lg="pc")
    k.box(m, front, -6.4, -2.6, -0.03, 0.03, 0.0, 0.03, "gunmetal", L, r=0.02, bevel=0.0)
    back = F.upright(f.p(0, 3.76, 1.78), f.B)
    for i in range(34):
        a = -5.6 + i * 0.34
        k.box(m, back, a, a + 0.14, -0.5, 0.5, 0.0, 0.03, "rubber", L, r=0.05, bevel=0.0)


def macbook(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    f = F.flat(G.uv(47.05, 17.35) + (h,), (-1, 0, 0))              # b runs away from the user, toward the hinge
    for a in (-5.4, 5.4):
        for b in (-3.6, 3.6):
            k.disc(m, f, a, b, 0.22, 0.0, 0.13, "rubber", L)
    k.box(m, f, -6.15, 6.15, -4.35, 4.35, 0.11, 0.6, "space", L, r=0.46, bevel=0.14)
    k.box(m, f, -5.4, 5.4, -0.42, 3.55, 0.59, 0.606, "plastic_gloss", L, r=0.16, bevel=0.004)
    keyboard_keys(m, f, -5.32, 5.32, -0.34, 3.47, 0.603, 0.028, "keycap_dark", "keys_mac", L, gap=0.1, r=0.08)
    k.box(m, f, -2.6, 2.6, -4.08, -0.68, 0.59, 0.604, "space_dark", L, r=0.2, bevel=0.003)
    for s in (-1, 1):
        a0, a1 = sorted((s * 5.52, s * 5.98))
        k.label(m, f, a0, a1, -0.3, 3.45, 0.603, "vent", L, uv=((0, 0), (0.3, 0), (0.3, 2.4), (0, 2.4)))
    k.box(m, f, -0.9, 0.9, -4.36, -4.2, 0.5, 0.603, "space_dark", L, r=0.07, bevel=0.02)
    left = F.upright(f.p(-6.15, 0, 0.36), tuple(-c for c in f.A))
    for a, wid in ((-2.6, 0.5), (-1.7, 0.36), (-1.05, 0.36)):
        k.box(m, left, a - wid / 2, a + wid / 2, -0.07, 0.07, -0.01, 0.012, "rubber", L, r=0.06, bevel=0.0)
    t = math.radians(17)
    up = tuple(math.cos(t) * (0, 0, 1)[i] + math.sin(t) * f.B[i] for i in range(3))
    face = tuple(-math.cos(t) * f.B[i] + math.sin(t) * (0, 0, 1)[i] for i in range(3))
    lid = F(f.p(0, 4.1, 0.64), f.A, up, face)
    k.box(m, lid, -6.15, 6.15, 0.02, 8.5, -0.17, 0.0, "space", L, r=0.42, bevel=0.07)
    k.box(m, lid, -6.04, 6.04, 0.12, 8.4, -0.004, 0.007, "plastic_gloss", L, r=0.34, bevel=0.002)
    k.label(m, lid, -5.9, 5.9, 0.52, 8.24, 0.012, "scr_mac", L, lg="screen", screen="mac")
    k.box(m, lid, -0.48, 0.48, 8.0, 8.27, 0.011, 0.017, "plastic_gloss", L, r=0.1, bevel=0.002)
    k.disc(m, lid, 0.0, 8.13, 0.055, 0.016, 0.022, "lens", L, bevel=0.002)
    k.label(m, lid.back(), -0.62, 0.62, 3.7, 4.94, 0.174, "mark_dot", L)
    k.sweep(m, [f.p(a, 4.18, 0.6) for a in (-4.9, -2.4, 0, 2.4, 4.9)], 0.17, "space_dark", L, n=14)
    k.sweep(m, k.bez(f.p(-6.1, 2.6, 0.36), f.p(-8.2, 2.9, 0.12), f.p(-8.6, 6.5, 0.1), f.p(-5.9, 10.4, 0.12), 24), 0.08, "plastic_soft", L, n=8)


def dock(m, P):
    G = Diag(P["room_w"])
    h = P["desk_h"]
    f = F.flat(G.uv(47.5, 4.4) + (h,), (-1, 0, 0))
    k.box(m, f, -2.85, 2.85, -1.65, 1.65, 0.0, 0.1, "rubber", L, r=0.4, bevel=0.03)
    k.box(m, f, -3.0, 3.0, -1.8, 1.8, 0.08, 1.1, "space", L, r=0.42, bevel=0.16)
    for i in range(11):
        k.box(m, f, -2.3 + i * 0.44, -2.1 + i * 0.44, -1.0, 1.0, 1.09, 1.108, "space_dark", L, r=0.07, bevel=0.0)
    front = F.upright(f.p(0, -1.8, 0.59), tuple(-c for c in f.B))
    for a, wid, hh in ((-2.1, 0.4, 0.14), (-1.45, 0.4, 0.14), (-0.55, 0.52, 0.22), (0.35, 0.52, 0.22), (1.35, 0.96, 0.08)):
        k.box(m, front, a - wid / 2, a + wid / 2, -hh / 2, hh / 2, -0.01, 0.014, "rubber", L, r=hh / 2 - 0.005, bevel=0.0)
    k.disc(m, front, 2.2, 0, 0.14, -0.01, 0.03, "chrome", L)
    k.disc(m, front, 2.2, 0, 0.08, 0.025, 0.035, "rubber", L, bevel=0.0)
    k.disc(m, front, -2.65, 0.18, 0.05, 0.0, 0.025, "led_white", L, bevel=0.004, lg="screen")


def fan(m, f, r, glow=True, blades=9, **kw):
    """Cooling fan lying in the frame's a-b plane, air along C."""
    outer = k.rrect(-r, r, -r, r, r * 0.22)
    for pts in ([(-r, -r), (-r * 0.86, -r * 0.86), (-r * 0.86, r * 0.86), (-r, r)], [(r * 0.86, -r * 0.86), (r, -r), (r, r), (r * 0.86, r * 0.86)],
                [(-r * 0.86, -r), (r * 0.86, -r), (r * 0.86, -r * 0.86), (-r * 0.86, -r * 0.86)], [(-r * 0.86, r * 0.86), (r * 0.86, r * 0.86), (r * 0.86, r), (-r * 0.86, r)]):
        k.slab(m, f, pts, -0.45, 0.45, "plastic", L, bevel=0.06, **kw)
    for a in (-r * 0.82, r * 0.82):
        for b in (-r * 0.82, r * 0.82):
            k.disc(m, f, a, b, r * 0.12, 0.4, 0.5, "rubber", L, **kw)
    del outer
    ring = [f.p(0.94 * r * math.cos(t * math.pi / 24), 0.94 * r * math.sin(t * math.pi / 24), 0.4) for t in range(49)]
    k.sweep(m, ring, r * 0.05, "led_cyan" if glow else "gunmetal", L, n=8, cap=False, **(dict(kw, lg="pc") if glow else kw))
    k.lathe(m, f, [(0, -0.3), (r * 0.32, -0.3), (r * 0.34, 0.2), (r * 0.28, 0.36), (0, 0.38)], "plastic_gloss", L, n=28, **kw)
    for i in range(blades):
        base = 2 * math.pi * i / blades
        v, faces = [], []
        for j in range(6):
            rr = r * (0.31 + 0.57 * j / 5)
            for s in range(5):
                u = s / 4
                t = base + u * 0.62 + (j / 5) * 0.34
                v.append(f.p(rr * math.cos(t), rr * math.sin(t), (u - 0.5) * 0.5 + 0.03 * math.sin(math.pi * u)))
        for j in range(5):
            for s in range(4):
                q = j * 5 + s
                faces.append([q, q + 5, q + 6, q + 1])
        m.mesh(v, faces, "plastic_soft", L, smooth=True, twoside=True, **kw)


def tower(m, P, box):
    """box: (u0, u1, v0, v1) on the Wall B wing; glass faces the room (+u) and the corner (-v)."""
    G = Diag(P["room_w"])
    h = P["desk_h"]
    u0, u1, v0, v1 = box

    def slab_uv(a0, a1, b0, b1, z0, z1, mat, bevel=0.1, r=0.15, **kw):
        fl = F((0, 0, h), (1, 0, 0), (0, 1, 0), (0, 0, 1))
        x0, x1 = G.uv(a1, 0)[0], G.uv(a0, 0)[0]
        return k.box(m, fl, x0, x1, b0, b1, z0, z1, mat, L, r=r, bevel=bevel, **kw)

    def P3(u, v, z):
        return G.uv(u, v) + (h + z,)

    for du in (u0 + 0.5, u1 - 1.7):
        for dv in (v0 + 0.8, v1 - 2.0):
            slab_uv(du, du + 1.2, dv, dv + 1.2, 0.0, 0.42, "rubber", r=0.4)
    slab_uv(u0, u1, v0, v1, 0.4, 1.75, "plastic", bevel=0.3, r=0.35)
    slab_uv(u0, u1, v0, v1, 16.85, 18.1, "plastic", bevel=0.3, r=0.35)
    slab_uv(u0 + 1.2, u1 - 1.2, v0 + 2.2, v1 - 1.4, 18.07, 18.13, "vent", bevel=0.02, r=0.8)
    slab_uv(u0, u0 + 0.45, v0, v1, 1.7, 16.9, "plastic", bevel=0.08)                 # back panel, wall side
    slab_uv(u0 + 0.4, u1, v1 - 0.45, v1, 1.7, 16.9, "plastic_soft", bevel=0.08)      # rear I/O end
    for du, dv in ((u1 - 0.42, v1 - 0.42), (u0 + 0.02, v0 + 0.02)):
        slab_uv(du, du + 0.4, dv, dv + 0.4, 1.7, 16.9, "gunmetal", bevel=0.08)
    slab_uv(u1 - 0.14, u1 - 0.04, v0 + 0.12, v1 - 0.45, 1.72, 16.88, "glass_smoked", bevel=0.01, r=0.02)
    slab_uv(u0 + 0.45, u1 - 0.18, v0 + 0.04, v0 + 0.14, 1.72, 16.88, "glass_smoked", bevel=0.01, r=0.02)
    # motherboard with covers, memory, pump and tubes
    slab_uv(u0 + 0.45, u0 + 0.62, v0 + 3.4, v1 - 0.6, 5.4, 16.0, "pcb", bevel=0.02)
    slab_uv(u0 + 0.6, u0 + 1.5, v1 - 4.0, v1 - 0.8, 11.0, 15.6, "gunmetal", bevel=0.25)
    slab_uv(u0 + 0.6, u0 + 1.1, v0 + 6.6, v1 - 5.0, 15.0, 15.7, "brushed", bevel=0.15)
    slab_uv(u0 + 0.6, u0 + 1.0, v0 + 6.0, v1 - 2.4, 5.7, 6.7, "brushed", bevel=0.12)
    for i in range(4):
        dv = v0 + 12.9 + i * 0.62
        slab_uv(u0 + 0.6, u0 + 2.0, dv, dv + 0.3, 10.0, 15.1, "brushed", bevel=0.08, r=0.05)
        slab_uv(u0 + 2.0, u0 + 2.25, dv, dv + 0.3, 10.1, 15.0, "led_cyan" if i % 2 else "led_violet", bevel=0.07, r=0.06, lg="pc")
    pf = F(P3(u0 + 0.62, v0 + 9.4, 12.4), (0, -1, 0), (0, 0, 1), (-1, 0, 0))
    k.lathe(m, pf, [(0, 0), (1.75, 0), (1.85, 0.2), (1.8, 1.45), (1.6, 1.65), (0, 1.66)], "plastic_gloss", L, n=36)
    for rr, mat in ((1.42, "led_cyan"), (0.78, "led_violet")):
        k.sweep(m, [pf.p(rr * math.cos(t * math.pi / 20), rr * math.sin(t * math.pi / 20), 1.7) for t in range(41)], 0.07, mat, L, n=8, cap=False, lg="pc")
    k.label(m, pf, -0.55, 0.55, -0.14, 0.14, 1.672, "mark_studio", L)
    for off in (-0.55, 0.55):
        k.sweep(m, k.bez(P3(u0 + 1.6, v0 + 8.4, 13.4 + off * 0.5), P3(u0 + 4.6, v0 + 4.6 + off, 12.6), P3(u0 + 5.8 + off, v0 + 4.6, 15.4), P3(u0 + 5.6 + off, v0 + 8.0, 15.5), 26), 0.36, "rubber", L, n=12)
    slab_uv(u0 + 2.0, u1 - 1.3, v0 + 2.4, v1 - 2.6, 15.45, 16.35, "vent", bevel=0.15)
    for dv in (v0 + 5.1, v0 + 10.4):
        fan(m, F(P3((u0 + u1) / 2 + 0.3, dv, 15.0), (1, 0, 0), (0, -1, 0), (0, 0, -1)), 2.45)
    # graphics card
    gu1 = u0 + 6.9
    slab_uv(u0 + 0.6, gu1, v0 + 3.1, v1 - 0.9, 7.35, 9.35, "gunmetal", bevel=0.45, r=0.4)
    slab_uv(u0 + 0.7, gu1 - 0.15, v0 + 3.4, v1 - 1.2, 9.33, 9.5, "brushed", bevel=0.05)
    for i in range(26):
        dv = v0 + 3.6 + i * 0.3
        slab_uv(u0 + 1.2, gu1 - 0.6, dv, dv + 0.08, 7.0, 7.4, "space", bevel=0.02, r=0.02)
    for dv in (v0 + 6.0, v0 + 10.4, v0 + 14.8):
        if dv < v1 - 2.5:
            fan(m, F(P3(u0 + 3.7, dv, 7.0), (1, 0, 0), (0, -1, 0), (0, 0, -1)), 1.95, glow=False, blades=11)
    side = F(P3(gu1 + 0.01, v0 + 10.4, 8.35), (0, -1, 0), (0, 0, 1), (-1, 0, 0))
    k.label(m, side, -2.2, 2.2, -0.55, 0.55, 0.012, "mark_studio", L)
    k.box(m, side, -6.2, 6.2, -0.82, -0.72, -0.02, 0.03, "led_violet", L, r=0.04, bevel=0.0, lg="pc")
    # power supply shroud, intake fans, rear exhaust, sleeved cables
    slab_uv(u0 + 0.45, u1 - 0.4, v0 + 0.4, v1 - 0.45, 1.75, 4.7, "plastic", bevel=0.3, r=0.3)
    shroud = F(P3(u1 - 0.39, v0 + 9.2, 3.2), (0, -1, 0), (0, 0, 1), (-1, 0, 0))
    k.label(m, shroud, -2.4, 2.4, -0.6, 0.6, 0.012, "mark_studio", L)
    k.label(m, shroud, 3.4, 8.2, -1.0, 1.0, 0.012, "vent", L, uv=((0, 0), (3, 0), (3, 1.3), (0, 1.3)))
    for dz in (7.4, 12.5):
        fan(m, F(P3((u0 + u1) / 2 + 0.55, v0 + 1.1, dz), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 2.45)
    fan(m, F(P3((u0 + u1) / 2, v1 - 1.1, 12.8), (1, 0, 0), (0, 0, 1), (0, -1, 0)), 2.2)
    for i in range(7):
        du = i * 0.24
        k.sweep(m, k.bez(P3(u0 + 7.5 - du, v1 - 3.6 - du, 4.6), P3(u0 + 8.2 - du, v1 - 2.8 - du, 8.2), P3(u0 + 6.4 - du, v1 - 3.0 - du, 11.3 - du), P3(gu1 - 0.6 - du, v1 - 4.4, 9.4), 20),
                0.11, "plastic_soft" if i % 2 else "led_white" if i == 3 else "rubber", L, n=7)
    # top buttons and rear connectors
    top = F(P3((u0 + u1) / 2, v0 + 1.1, 18.1), (-1, 0, 0), (0, 1, 0), (0, 0, 1))
    k.disc(m, top, -3.2, 0, 0.42, 0.0, 0.09, "chrome", L)
    k.disc(m, top, -3.2, 0, 0.26, 0.085, 0.1, "led_white", L, bevel=0.006, lg="pc")
    for a, wid in ((-1.8, 0.5), (-0.9, 0.5), (0.1, 0.36), (0.9, 0.22)):
        k.box(m, top, a - wid / 2, a + wid / 2, -0.09, 0.09, 0.0, 0.02, "rubber", L, r=0.08, bevel=0.0)
    rear = F(P3((u0 + u1) / 2, v1, 10.0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    for r_ in range(6):
        for c_ in range(2):
            k.box(m, rear, -4.2 + c_ * 0.8, -3.7 + c_ * 0.8, -1.0 + r_ * 0.62, -0.62 + r_ * 0.62, -0.01, 0.03, "chrome" if (r_ + c_) % 3 == 0 else "gunmetal", L, r=0.05, bevel=0.0)
    for r_ in range(4):
        k.box(m, rear, -2.2, 3.4, -4.6 + r_ * 0.75, -4.1 + r_ * 0.75, -0.01, 0.025, "gunmetal", L, r=0.06, bevel=0.0)
    k.label(m, rear, -2.6, 2.6, 0.5, 5.2, 0.012, "vent", L, uv=((0, 0), (3.2, 0), (3.2, 2.9), (0, 2.9)))
