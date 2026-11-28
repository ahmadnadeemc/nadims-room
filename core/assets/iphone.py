"""iPhone 17 Pro Max, built from the figures on Apple's published dimensional drawing (millimetres).

Drawing positions are measured from the top-left corner of the face shown. Here the phone's own frame
has a to the right, b up and c out of the screen, with the origin at the centre of the body.
The Apple logo is not reproduced; a plain ring marks its drawn position.
"""
import math

from .. import kit as k
from ..kit import F

MM = 1 / 25.4
L = "iphone"

# ------------------------------------------------------------------ drawing figures (mm)
WIDTH, LENGTH, DEPTH = 77.98, 163.43, 8.75
HW, HL, HD = WIDTH / 2, LENGTH / 2, DEPTH / 2
GLASS = (75.58, 161.03)
ACTIVE = (72.86, 158.31)
ISLAND = (20.76, 6.07, 7.91)                      # width, height, centre from top
CORNER = [(0, 19.43), (0.04, 13.90), (0.92, 8.46), (3.80, 3.80), (8.46, 0.92), (13.90, 0.04), (19.43, 0)]   # (from side, from top)
EDGE = [(-4.375, 3.79), (-4.35, 2.35), (-4.01, 0.97), (-2.86, 0.17), (-1.44, 0.0), (0.0, 0.0),
        (1.50, 0.01), (2.99, 0.15), (4.24, 0.90), (4.29, 1.20), (4.375, 2.61)]                               # (depth, inset)
BUTTONS_LEFT = [("Action button", 34.28, 6.90), ("Volume up", 48.43, 11.20), ("Volume down", 62.63, 11.20)]
SIM_TRAY = (127.60, 16.10, 2.56)
SIDE_BUTTON = (55.53, 17.70)
CAMERA_CONTROL = (111.82, 17.10, 3.13)
BUTTON_W, PROUD = 2.66, 0.45
PLATEAU, LENS_UP, LENS_D = 2.55, 1.88, 16.20
CAMERAS = [(14.37, 14.37), (32.36, 23.99), (14.37, 33.61)]    # on the back, from its top-left
FLASH = (64.16, 13.82, 6.80)
REAR_MIC = (64.16, 23.99, 1.15)
LIDAR = (64.16, 34.16, 6.65)
MARK = (39.10, 102.01)
USB = (9.00, 3.12)
PORTS = [15.41, 17.65, 19.91, 22.16, 24.42, 26.67, 51.30, 53.56, 55.81, 58.07, 60.32, 62.57]
SCREWS = [32.06, 45.91]

FINISHES = {
    "cosmic_orange": {"name": "Cosmic Orange", "ip_frame": "#c65a22", "ip_back": "#d96d33", "ip_ring": "#d4733c", "ip_mark": "#e9955f"},
    "deep_blue": {"name": "Deep Blue", "ip_frame": "#283250", "ip_back": "#35405f", "ip_ring": "#3a4668", "ip_mark": "#6d7aa0"},
    "silver": {"name": "Silver", "ip_frame": "#cfd2d6", "ip_back": "#e6e7e9", "ip_ring": "#d5d8dc", "ip_mark": "#b9bdc3"},
}


class Frame(F):
    """A kit frame whose coordinates are millimetres."""

    def p(self, a, b, c=0.0):
        return F.p(self, a * MM, b * MM, c * MM)

    def sub(self, o, A, B, C):
        return Frame(self.p(*o), A, B, C)

    def at(self, a=0.0, b=0.0, c=0.0):
        return Frame(self.p(a, b, c), self.A, self.B, self.C)

    def back(self):
        return Frame(self.o, tuple(-v for v in self.A), self.B, tuple(-v for v in self.C))


def _spline(points, n=6):
    out = []
    pts = [(2 * points[0][0] - points[1][0], 2 * points[0][1] - points[1][1])] + points + [(2 * points[-1][0] - points[-2][0], 2 * points[-1][1] - points[-2][1])]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1:i + 3]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[d] + (p2[d] - p0[d]) * t + (2 * p0[d] - 5 * p1[d] + 4 * p2[d] - p3[d]) * t * t
                                    + (3 * p1[d] - p0[d] - 3 * p2[d] + p3[d]) * t ** 3) for d in range(2)))
    out.append(points[-1])
    return out


def outline():
    """Body silhouette, counter-clockwise, with Apple's corner curve."""
    quad = _spline([(HW - dx, HL - dy) for dx, dy in CORNER])                # side -> top, top right
    pts = [(x, -y) for x, y in reversed(quad)]                               # bottom right
    pts += quad
    pts += [(-x, y) for x, y in reversed(quad)]
    pts += [(-x, -y) for x, y in quad]
    clean = []
    for q in pts:
        q = (max(-HW, min(HW, q[0])), max(-HL, min(HL, q[1])))   # the curve must not bulge past the body
        if not clean or math.dist(q, clean[-1]) > 0.05:
            clean.append(q)
    return clean


def _screen(m, f, inset, c, mat, **kw):
    poly = k._inset(outline(), inset)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    v = [f.p(a, b, c) for a, b in poly]
    tris = k.triangulate(poly)
    uv = [[[(poly[i][0] - min(xs)) / (max(xs) - min(xs)), (poly[i][1] - min(ys)) / (max(ys) - min(ys))] for i in t] for t in tris]
    m.mesh(v, tris, mat, L if "layer" not in kw else kw.pop("layer"), uv=uv, **kw)


def _pill(length, width, ca=0.0, cb=0.0):
    return k.rrect(ca - length / 2, ca + length / 2, cb - width / 2, cb + width / 2, width / 2, 10)


def build(m, origin, facing=(0, -1, 0), layer=L):
    """origin: centre of the body in inches; facing: direction the screen looks."""
    global L
    L = layer
    n = facing
    f = Frame(origin, (-n[1], n[0], 0), (0, 0, 1), (n[0], n[1], 0))
    A, B, C = f.A, f.B, f.C
    neg = lambda v: tuple(-x for x in v)
    base = outline()
    # ------------------------------------------------ aluminium unibody
    rings = [[f.p(a, b, c) for a, b in (k._inset(base, inset) if inset > 0.005 else base)] for c, inset in EDGE]
    k.loft(m, rings, "ip_frame", L)
    # ------------------------------------------------ front glass, display, island, earpiece
    glass_inset = (WIDTH - GLASS[0]) / 2
    k.slab(m, f, k._inset(base, glass_inset), 4.20, 4.43, "ip_glass", L, bevel=0.12)
    _screen(m, f, (WIDTH - ACTIVE[0]) / 2, 4.46, "scr_iphone", lg="screen", screen="iphone", layer=L)
    iy = HL - ISLAND[2]
    k.slab(m, f, _pill(ISLAND[0], ISLAND[1], 0, iy), 4.40, 4.51, "ip_hole", L, bevel=0.01)
    k.disc(m, f, 6.2, iy, 1.85, 4.45, 4.55, "ip_lensglass", L, bevel=0.01)
    k.disc(m, f, 6.2, iy, 1.05, 4.50, 4.59, "lens", L, bevel=0.006)
    k.disc(m, f, 6.55, iy + 0.35, 0.22, 4.55, 4.63, "ip_ring_dark", L, bevel=0.0)
    k.disc(m, f, -6.4, iy, 0.75, 4.45, 4.55, "ip_lensglass", L, bevel=0.006)
    k.slab(m, f, _pill(27.38, 0.62, 0, HL - 1.55), 4.30, 4.45, "ip_hole", L, bevel=0.02)
    # ------------------------------------------------ side controls
    left = lambda y: f.sub((-HW, HL - y, 0), C, B, neg(A))       # a: depth, b: along the phone, c: outwards
    right = lambda y: f.sub((HW, HL - y, 0), B, C, A)            # a: along the phone, b: depth, c: outwards
    for _, y, ln in BUTTONS_LEFT:
        s = left(y)
        k.slab(m, s, _pill(BUTTON_W + 0.5, ln + 0.5)[:] if False else k.rrect(-(BUTTON_W + 0.5) / 2, (BUTTON_W + 0.5) / 2, -(ln + 0.5) / 2, (ln + 0.5) / 2, (BUTTON_W + 0.5) / 2, 10), -0.5, 0.015, "ip_hole", L, bevel=0.004)
        k.slab(m, s, k.rrect(-BUTTON_W / 2, BUTTON_W / 2, -ln / 2, ln / 2, BUTTON_W / 2, 10), -0.3, PROUD, "ip_ring", L, bevel=0.24)
    s = left(SIM_TRAY[0])
    ln, wd = SIM_TRAY[1], SIM_TRAY[2]
    k.slab(m, s, k.rrect(-(wd + 0.22) / 2, (wd + 0.22) / 2, -(ln + 0.22) / 2, (ln + 0.22) / 2, wd / 2, 10), -0.4, 0.012, "ip_hole", L, bevel=0.004)
    k.slab(m, s, k.rrect(-wd / 2, wd / 2, -ln / 2, ln / 2, wd / 2 - 0.05, 10), -0.3, 0.06, "ip_frame", L, bevel=0.03)
    k.disc(m, s, 0, ln / 2 - 1.6, 0.45, 0.0, 0.03, "ip_hole", L, bevel=0.004)
    s = right(SIDE_BUTTON[0])
    ln = SIDE_BUTTON[1]
    k.slab(m, s, _pill(ln + 0.5, BUTTON_W + 0.5), -0.5, 0.015, "ip_hole", L, bevel=0.004)
    k.slab(m, s, _pill(ln, BUTTON_W), -0.3, PROUD, "ip_ring", L, bevel=0.24)
    s = right(CAMERA_CONTROL[0])
    ln, wd = CAMERA_CONTROL[1], CAMERA_CONTROL[2]
    k.slab(m, s, _pill(ln + 0.45, wd + 0.45), -0.5, 0.02, "ip_ring_dark", L, bevel=0.006)
    k.slab(m, s, _pill(ln, wd), -0.3, 0.07, "ip_ring", L, bevel=0.05)
    # antenna breaks in the aluminium
    for y in (17.7, 146.0):
        for s_, flip in ((right(y), False), (left(y), True)):
            pts = k.rrect(-2.35, 2.35, -0.5, 0.5, 0.1) if flip else k.rrect(-0.5, 0.5, -2.35, 2.35, 0.1)
            k.slab(m, s_, pts, -0.2, 0.012, "ip_antenna", L, bevel=0.002)
    # ------------------------------------------------ bottom edge
    bottom = f.sub((0, -HL, 0), A, C, neg(B))
    k.slab(m, bottom, _pill(USB[0] + 0.5, USB[1] + 0.5), -0.6, 0.012, "ip_steel", L, bevel=0.004)
    k.slab(m, bottom, _pill(USB[0], USB[1]), -0.5, 0.045, "ip_hole", L, bevel=0.006)
    k.slab(m, bottom, _pill(6.6, 0.7), -0.2, 0.075, "ip_ring_dark", L, bevel=0.01)
    for i in range(9):
        k.box(m, bottom, -2.45 + i * 0.58, -2.15 + i * 0.58, -0.22, 0.22, 0.07, 0.1, "ip_steel", L, r=0.05, bevel=0.0)
    for x in PORTS:
        k.disc(m, bottom, x - HW, 0, 0.765, -0.4, 0.02, "ip_hole", L, bevel=0.004, n=24)
    for x in SCREWS:
        k.disc(m, bottom, x - HW, 0, 0.75, -0.2, 0.025, "ip_steel", L, bevel=0.01, n=24)
        star = [(x - HW + (0.46 if i % 2 == 0 else 0.27) * math.cos(math.pi * i / 5), (0.46 if i % 2 == 0 else 0.27) * math.sin(math.pi * i / 5)) for i in range(10)]
        k.slab(m, bottom, star, 0.02, 0.06, "ip_hole", L, bevel=0.0)
    # ------------------------------------------------ back: glass window, plain mark, camera plateau
    b = f.back()

    def pos(x, y):
        return x - HW, HL - y

    def rr(x0, x1, y0, y1, r):
        return k.rrect(x0 - HW, x1 - HW, HL - y1, HL - y0, r, 12)

    k.slab(m, b, rr(4.0, 73.98, 49.5, 156.9, 11.7), 4.20, 4.45, "ip_back", L, bevel=0.07)
    mx, my = pos(*MARK)
    k.disc(m, b, mx, my, 8.2, 4.35, 4.51, "ip_mark", L, bevel=0.01, n=64)
    k.disc(m, b, mx, my, 6.5, 4.40, 4.57, "ip_back", L, bevel=0.01, n=64)
    steps = [(4.15, 0.45, 0.7, 48.0, 15.6), (4.75, 1.25, 1.5, 46.9, 14.9), (5.55, 2.15, 2.4, 45.9, 14.0),
             (6.30, 3.05, 3.3, 45.0, 13.2), (6.75, 3.85, 4.1, 44.2, 12.5), (HD + PLATEAU, 4.7, 4.95, 43.35, 11.7)]
    k.loft(m, [[b.p(a, bb, c) for a, bb in rr(x0, WIDTH - x0, y0, y1, r)] for c, x0, y0, y1, r in steps], "ip_frame", L)
    top = HD + PLATEAU
    k.slab(m, b, rr(5.6, WIDTH - 5.6, 5.8, 42.5, 11.0), top - 0.05, top + 0.05, "ip_back", L, bevel=0.03)
    top += 0.05
    for x, y in CAMERAS:
        a, bb = pos(x, y)
        r = LENS_D / 2
        lens = b.at(a, bb, 0)
        k.lathe(m, lens, [(r + 0.55, top - 0.08), (r + 0.1, top + 0.14), (r, top + 0.22), (r, top + 1.36), (r - 0.35, top + 1.72),
                          (r - 0.9, top + LENS_UP - 0.05), (r - 1.3, top + 1.80), (r - 1.45, top + 1.58)], "ip_ring", L, n=72)
        g = top + 1.64
        k.disc(m, b, a, bb, r - 1.42, g - 0.3, g, "ip_lensglass", L, bevel=0.08, n=72)
        for rad, mat, h in ((5.55, "ip_ring_dark", 0.012), (5.05, "ip_lensglass", 0.022), (3.55, "ip_ring_dark", 0.032), (3.1, "ip_hole", 0.042),
                            (2.25, "lens", 0.052), (1.15, "ip_lensglass", 0.062)):
            k.disc(m, b, a, bb, rad, g, g + h, mat, L, bevel=0.0, n=64)
        k.disc(m, b, a - 0.9, bb + 0.95, 0.34, g + 0.062, g + 0.07, "lens", L, bevel=0.0, n=16)
    a, bb = pos(FLASH[0], FLASH[1])
    k.disc(m, b, a, bb, FLASH[2] / 2 + 0.28, top - 0.05, top + 0.1, "ip_ring", L, bevel=0.06, n=56)
    k.disc(m, b, a, bb, FLASH[2] / 2, top + 0.05, top + 0.2, "ip_flash", L, bevel=0.08, n=56)
    for dx, dy in ((-0.9, 0.9), (0.9, 0.9), (-0.9, -0.9), (0.9, -0.9)):
        k.box(m, b, a + dx - 0.55, a + dx + 0.55, bb + dy - 0.55, bb + dy + 0.55, top + 0.2, top + 0.215, "ip_led", L, r=0.2, bevel=0.0)
    a, bb = pos(REAR_MIC[0], REAR_MIC[1])
    k.disc(m, b, a, bb, REAR_MIC[2] / 2, top - 0.2, top + 0.015, "ip_hole", L, bevel=0.0, n=24)
    a, bb = pos(LIDAR[0], LIDAR[1])
    k.disc(m, b, a, bb, LIDAR[2] / 2 + 0.22, top - 0.05, top + 0.08, "ip_ring_dark", L, bevel=0.05, n=56)
    k.disc(m, b, a, bb, LIDAR[2] / 2, top + 0.03, top + 0.13, "ip_glass", L, bevel=0.05, n=56)
    k.disc(m, b, a - 0.8, bb, 0.85, top + 0.13, top + 0.14, "ip_lensglass", L, bevel=0.0, n=32)
    k.disc(m, b, a + 1.1, bb + 0.2, 0.45, top + 0.13, top + 0.14, "ip_ring_dark", L, bevel=0.0, n=24)
    L = "iphone"
