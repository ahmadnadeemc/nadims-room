"""iPhone 17 Pro Max, built from Apple's published dimensional drawing (millimetres).

Drawing positions are measured from the top-left corner of the face shown. Here the phone's own frame
has a to the right, b up and c out of the screen, with the origin at the centre of the body. The camera
shelf, back window and lens rings follow outlines and levels read from the drawing's views; surface
treatment was matched by eye to product photographs, which are not stored here.
The logo outline is traced from the same drawing, at the user's request, for this private visualisation.
It is Apple's trademark: review that before publishing, selling or advertising with this model.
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
FRONT_CAMERA = 7.45                               # right of centre, in the island
RECEIVER = (27.38,)                               # earpiece slot length (28.85 across its outer edge)
USB = (9.00, 3.12)
PORTS = [15.41, 17.65, 19.91, 22.16, 24.42, 26.67, 51.30, 53.56, 55.81, 58.07, 60.32, 62.57]
SCREWS = [32.06, 45.91]
ANTENNA = [(15.43, 16.93), (146.50, 148.00)]      # bands across the frame, from the top

# camera shelf: outline of its foot (height 0) and of its shoulder (0.75), left half, from the top-left of the back
SHELF_TOP = [(3.98, 14.64), (4.32, 11.97), (5.26, 9.45), (6.82, 7.27), (8.86, 5.61), (11.32, 4.53), (13.98, 4.07), (16.69, 3.99), (19.39, 3.99)]
SHELF_FOOT = [(0.72, 28.56), (0.72, 30.48), (0.73, 32.39), (0.79, 34.31), (0.94, 36.22), (1.28, 38.11), (1.85, 39.94), (2.68, 41.66),
              (3.75, 43.25), (5.24, 44.76), (6.97, 45.99), (8.88, 46.90), (10.92, 47.51), (13.02, 47.82), (15.14, 47.94), (19.39, 47.97)]
SHELF_SHOULDER = [(3.94, 28.56), (3.95, 31.72), (4.02, 33.30), (4.18, 34.87), (4.50, 36.42), (5.02, 37.91), (5.76, 39.30), (6.70, 40.57),
                  (7.94, 41.73), (9.36, 42.67), (10.93, 43.34), (12.58, 43.76), (14.27, 43.95), (15.98, 44.01), (19.39, 44.02)]
# one ring per level: inset and height along the top and sides, then position (0 foot, 1 shoulder, 2 upper wall) and height at the bottom
SHELF_LEVELS = [(0.72, -0.75, -0.30, -0.060), (1.50, -0.16, 0.00, 0.010), (2.00, 0.015, 0.43, 0.030), (2.50, 0.11, 0.60, 0.095),
                (3.00, 0.26, 0.74, 0.20), (3.50, 0.49, 0.88, 0.43), (3.96, 0.75, 1.00, 0.75), (4.35, 1.15, 1.40, 1.15),
                (4.85, 1.95, 2.00, 1.95), (4.90, 2.34, 2.07, 2.34), (5.02, 2.55, 2.20, 2.55)]     # a crisp top edge
# the shelf crosses the body surface between its first two rings, steeply enough to leave a clean line
SHELF_LIFT = (-0.15, 0.035, 0.050, 0.060)
# the three lenses in CAMERAS order: front element radius (main, telephoto, ultra wide)
OPTICS = ((3.05, "a"), (3.55, "b"), (2.50, "c"))
# back window outline, left half
WINDOW_TOP = [(19.39, 48.82), (16.00, 48.82), (12.61, 48.93), (9.31, 49.66), (6.48, 51.49), (4.65, 54.32), (3.92, 57.62), (3.81, 61.01), (3.80, 64.40)]
WINDOW_BOTTOM = [(3.80, 143.98), (3.81, 146.56), (3.83, 149.30), (4.07, 151.92), (4.64, 154.05), (5.73, 156.03), (7.34, 157.63),
                 (9.31, 158.73), (11.45, 159.30), (14.07, 159.53), (19.39, 159.56)]

# the mark on the back: body and leaf outlines, from the top-left of the back (16.32 x 20.04)
LOGO_BODY = [
    (42.44, 111.98), (43.03, 111.97), (43.46, 111.86), (43.85, 111.69), (44.19, 111.46), (44.54, 111.16), (44.83, 110.86), (45.13, 110.51),
    (45.39, 110.17), (45.65, 109.80), (46.13, 109.06), (46.55, 108.30), (46.91, 107.49), (47.21, 106.68), (46.94, 106.55), (46.67, 106.40),
    (46.42, 106.24), (46.17, 106.06), (45.72, 105.65), (45.34, 105.18), (45.17, 104.92), (45.02, 104.66), (44.89, 104.39), (44.78, 104.10),
    (44.69, 103.81), (44.61, 103.52), (44.56, 103.22), (44.53, 102.92), (44.52, 102.61), (44.53, 102.31), (44.57, 102.01), (44.62, 101.71),
    (44.79, 101.12), (45.04, 100.57), (45.36, 100.05), (45.75, 99.58), (45.96, 99.37), (46.19, 99.17), (46.43, 98.99), (46.69, 98.82), (46.31, 98.34),
    (45.88, 97.92), (45.40, 97.56), (44.86, 97.27), (44.30, 97.05), (43.72, 96.90), (43.11, 96.82), (42.51, 96.82), (42.21, 96.85), (41.91, 96.90),
    (41.62, 96.97), (41.32, 97.05), (41.05, 97.14), (40.75, 97.25), (40.62, 97.30), (40.47, 97.36), (40.27, 97.44), (40.18, 97.48), (39.86, 97.60),
    (39.61, 97.68), (39.45, 97.72), (39.31, 97.74), (39.16, 97.74), (39.01, 97.74), (38.87, 97.71), (38.72, 97.67), (38.58, 97.63), (38.43, 97.57),
    (38.31, 97.53), (38.14, 97.46), (37.96, 97.39), (37.86, 97.35), (37.55, 97.23), (37.28, 97.13), (36.99, 97.05), (36.71, 96.98), (36.40, 96.92),
    (36.11, 96.89), (35.81, 96.88), (35.50, 96.89), (34.91, 96.98), (34.33, 97.16), (33.78, 97.41), (33.26, 97.72), (32.79, 98.10), (32.36, 98.53),
    (31.99, 99.00), (31.67, 99.52), (31.41, 100.06), (31.21, 100.64), (31.06, 101.21), (30.96, 101.82), (30.92, 102.22), (30.90, 102.63),
    (30.92, 103.42), (31.00, 104.24), (31.22, 105.42), (31.57, 106.60), (32.02, 107.72), (32.58, 108.80), (32.90, 109.32), (33.24, 109.82),
    (33.61, 110.33), (33.99, 110.78), (34.45, 111.25), (34.88, 111.60), (35.14, 111.76), (35.41, 111.88), (35.70, 111.97), (36.00, 112.01),
    (36.29, 112.01), (36.60, 111.97), (36.87, 111.90), (37.17, 111.81), (37.29, 111.76), (37.44, 111.70), (37.51, 111.67), (37.62, 111.63),
    (37.73, 111.58), (37.81, 111.55), (38.07, 111.44), (38.32, 111.36), (38.91, 111.23), (39.51, 111.19), (39.82, 111.21), (40.12, 111.25),
    (40.41, 111.32), (40.70, 111.41), (40.83, 111.46), (40.97, 111.51), (41.08, 111.56), (41.27, 111.64), (41.43, 111.71), (41.56, 111.76),
    (41.70, 111.81), (41.84, 111.86),
]
LOGO_LEAF = [
    (39.01, 96.19), (39.03, 96.60), (39.45, 96.60), (39.88, 96.54), (40.08, 96.48), (40.29, 96.41), (40.49, 96.33), (40.68, 96.24), (40.87, 96.13),
    (41.06, 96.02), (41.23, 95.90), (41.40, 95.77), (41.72, 95.48), (42.01, 95.17), (42.27, 94.83), (42.49, 94.46), (42.69, 94.08), (42.84, 93.68),
    (42.91, 93.47), (42.96, 93.26), (43.00, 93.05), (43.04, 92.84), (43.07, 92.40), (43.04, 91.98), (42.63, 92.03), (42.21, 92.13), (42.01, 92.20),
    (41.81, 92.27), (41.62, 92.36), (41.43, 92.45), (41.07, 92.67), (40.72, 92.91), (40.40, 93.19), (40.11, 93.49), (39.84, 93.82), (39.61, 94.17),
    (39.41, 94.55), (39.24, 94.94), (39.18, 95.14), (39.12, 95.34), (39.07, 95.55), (39.04, 95.76),
]

_SHARED = ("ip_frame", "ip_back", "ip_ring", "ip_mark", "ip_button", "ip_chamfer", "ip_sapphire", "ip_gap", "ip_seam", "ip_antenna", "ip_pocket",
           "ip_mark_edge")


def _finish(name, *colours):
    return dict(zip(_SHARED, colours), name=name)


FINISHES = {
    "cosmic_orange": _finish("Cosmic Orange", "#e8743a", "#f6955a", "#ea7a40", "#e27c46", "#e6723a", "#ffac7e", "#ef7a52", "#5e2c14",
                             "#d27640", "#e17c48", "#d66a33", "#f59c68"),
    "deep_blue": _finish("Deep Blue", "#39466a", "#2f3a58", "#3d4a70", "#404d74", "#37446a", "#6b7aa8", "#3d4d7c", "#121829",
                         "#252e47", "#46547a", "#303c5e", "#7888b8"),
    "silver": _finish("Silver", "#cbd0d6", "#e3e6ea", "#d2d6dc", "#a2a7af", "#c8cdd3", "#f4f7fa", "#ced5de", "#64686f",
                      "#a8aeb6", "#adb3bb", "#b8bec6", "#d4d8de"),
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


def _resample(points, n):
    """n points spaced evenly along a polyline."""
    d = [0.0]
    for a, b in zip(points, points[1:]):
        d.append(d[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n):
        t = d[-1] * i / (n - 1)
        while j < len(points) - 2 and d[j + 1] < t:
            j += 1
        u = (t - d[j]) / ((d[j + 1] - d[j]) or 1)
        out.append(tuple(points[j][c] + (points[j + 1][c] - points[j][c]) * u for c in (0, 1)))
    return out


def _normals(points, turn):
    """Unit normals of a polyline; turn is +1 or -1 and picks the side."""
    out = []
    for i in range(len(points)):
        a, b = points[max(0, i - 1)], points[min(len(points) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy) or 1
        out.append((-dy / n * turn, dx / n * turn))
    return out


def _mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def profile():
    """The side profile with its curves filled in, so highlights run smoothly down the frame."""
    pts = _spline(EDGE[:5], 5) + [EDGE[5]] + _spline(EDGE[6:9], 5) + EDGE[9:]
    out = []
    for c, inset in pts:
        c, inset = max(-HD, min(HD, c)), max(0.0, inset)
        if not out or c > out[-1][0] + 0.004:
            out.append((c, inset))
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


def _with_breaks(poly, heights):
    """Add vertices where the side walls cross the given heights, so that bands have straight ends."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        out.append(p)
        hits = []
        for h in heights:
            if (p[1] - h) * (q[1] - h) < 0 and abs(p[0]) > HW - 8:
                t = (h - p[1]) / (q[1] - p[1])
                hit = (p[0] + (q[0] - p[0]) * t, h)
                if math.dist(hit, p) > 0.06 and math.dist(hit, q) > 0.06:
                    hits.append((t, hit))
        out += [h for _, h in sorted(hits)]
    return out


def _skin(m, rings, pick, layer):
    """Join rings of equal length, splitting the faces into one mesh per material chosen by pick(ring, segment)."""
    n = len(rings[0])
    groups = {}
    for r in range(len(rings) - 1):
        for j in range(n):
            q = (j + 1) % n
            groups.setdefault(pick(r, j), []).append(((r, j), (r, q), (r + 1, q), (r + 1, j)))
    for mat, quads in sorted(groups.items(), key=lambda g: -len(g[1])):
        ids, v, faces = {}, [], []
        for quad in quads:
            face = []
            for key in quad:
                if key not in ids:
                    ids[key] = len(v)
                    v.append(rings[key[0]][key[1]])
                face.append(ids[key])
            faces.append(face)
        m.mesh(v, faces, mat, layer, smooth=True)


def _in_band(x_abs, from_top):
    return x_abs > HW - 9 and any(lo < from_top < hi for lo, hi in ANTENNA)


_BACK = None


def body_height(x, y):
    """Height of the body's own back surface above the back plane, at (x from left, y from top)."""
    global _BACK
    if _BACK is None:
        side = sorted((inset, -c - HD) for c, inset in profile() if c <= EDGE[4][0] + 1e-9)
        edge = outline()
        _BACK = side, list(zip(edge, edge[1:] + edge[:1]))
    side, segments = _BACK
    px, py = x - HW, HL - y
    best = 1e9
    for (ax, ay), (bx, by) in segments:
        dx, dy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / ((dx * dx + dy * dy) or 1)))
        best = min(best, math.hypot(px - ax - dx * t, py - ay - dy * t))
    for (d0, h0), (d1, h1) in zip(side, side[1:]):
        if best <= d1:
            return h0 + (h1 - h0) * max(0.0, (best - d0) / ((d1 - d0) or 1))
    return 0.0


def shelf_rings():
    """The camera shelf as rings of (x from left, y from top, height above the back)."""
    top = _resample(_spline(SHELF_TOP, 6), 44)
    top_n = _normals(top, 1)
    top_n[0], top_n[-1] = (1.0, 0.0), (0.0, 1.0)
    foot = _resample(_spline(SHELF_FOOT, 6), 72)
    shoulder = _resample(_spline(SHELF_SHOULDER, 6), 72)
    sh_n = _normals(shoulder, -1)
    sh_n[0], sh_n[-1] = (1.0, 0.0), (0.0, -1.0)
    rings = []
    for level, (d, h_side, w, h_bottom) in enumerate(SHELF_LEVELS):
        crown = [(p[0] + n[0] * (d - 3.98), p[1] + n[1] * (d - 3.98), h_side) for p, n in zip(reversed(top), reversed(top_n))]
        left = [(HW + (crown[0][0] - HW) * i / 6, d, h_side) for i in range(6)] + crown
        left += [(d, y, h_side) for y in (15.43, 16.93, 19.44, 24.0)]
        for i, (f, s, n) in enumerate(zip(foot, shoulder, sh_n)):
            side = (s[0] + n[0] * (d - 3.96), s[1] + n[1] * (d - 3.96))
            if w < 0:
                low = (f[0] - n[0] * -w, f[1] - n[1] * -w)
            elif w <= 1:
                low = _mix(f, s, w)
            else:                                                   # upper wall: offset inward from the shoulder
                low = (s[0] + n[0] * (w - 1) * 0.89, s[1] + n[1] * (w - 1) * 0.89)
            t = min(1.0, i / (len(foot) - 1) / 0.75)
            t = t * t * (3 - 2 * t)
            p = _mix(side, low, t)
            left.append((p[0], p[1], h_side + (h_bottom - h_side) * t))
        end = left[-1]
        left += [(end[0] + (HW - end[0]) * i / 6, end[1], end[2]) for i in range(1, 7)]
        lift = SHELF_LIFT[min(level, len(SHELF_LIFT) - 1)]
        left = [(x, y, body_height(x, y) + lift if level == 0 else max(h, body_height(x, y) + lift)) for x, y, h in left]
        rings.append(left + [(WIDTH - x, y, h) for x, y, h in reversed(left[1:-1])])
    return rings


def _plate(m, f, poly, c, mat):
    """One flat face facing out of the frame (poly counter-clockwise in a, b)."""
    m.mesh([f.p(a, b, c) for a, b in poly], [list(range(len(poly)))], mat, L, twoside=True)


def _shape(m, f, poly, c, mat):
    """A flat face of any outline, cut into triangles so that hollows stay hollow."""
    if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) < 0:
        poly = poly[::-1]
    m.mesh([f.p(a, b, c) for a, b in poly], [list(t) for t in k.triangulate(poly)], mat, L, twoside=True)


def _dot(m, f, a, b, r, c, mat, n=64):
    _plate(m, f, k.oval(r, r, a, b, n), c, mat)


def _ring(m, f, a, b, r0, r1, c, mat, n=96):
    """A flat annulus facing out of the frame."""
    v = [f.p(a + r * math.cos(2 * math.pi * j / n), b + r * math.sin(2 * math.pi * j / n), c) for r in (r0, r1) for j in range(n)]
    m.mesh(v, [[j, n + j, n + (j + 1) % n, (j + 1) % n] for j in range(n)], mat, L, twoside=True)


def _face(m, f, a, b, heights, mat, n=96):
    """A disc wearing its own picture. heights: [(radius, c), ...] from the centre outwards."""
    size = heights[-1][0]
    local = [[(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), c) for j in range(n)] for r, c in heights]
    v = [f.p(a + x, b + y, c) for row in local for x, y, c in row]
    uv_of = [[0.5 + x / (2 * size), 0.5 + y / (2 * size)] for row in local for x, y, c in row]
    faces = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(len(heights) - 1) for j in range(n)]
    m.mesh(v, faces, mat, L, smooth=True, uv=[[uv_of[i] for i in face] for face in faces])


def _screen(m, f, inset, c, mat, **kw):
    poly = k._inset(outline(), inset)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    v = [f.p(a, b, c) for a, b in poly]
    tris = k.triangulate(poly)
    uv = [[[(poly[i][0] - min(xs)) / (max(xs) - min(xs)), (poly[i][1] - min(ys)) / (max(ys) - min(ys))] for i in t] for t in tris]
    m.mesh(v, tris, mat, L if "layer" not in kw else kw.pop("layer"), uv=uv, **kw)


def _pill(length, width, ca=0.0, cb=0.0):
    return k.rrect(ca - length / 2, ca + length / 2, cb - width / 2, cb + width / 2, width / 2, 10)


def _button(m, s, shape):
    """A raised button in its countersunk pocket: pocket, shadow gap, polished edge, satin face. shape(extra) -> outline."""
    k.slab(m, s, shape(0.95), -0.5, 0.006, "ip_pocket", L, bevel=0.003)
    k.slab(m, s, shape(0.30), -0.5, 0.016, "ip_gap", L, bevel=0.004)
    k.slab(m, s, shape(0.0), -0.3, PROUD - 0.045, "ip_chamfer", L, bevel=0.2)
    k.slab(m, s, shape(-0.40), PROUD - 0.12, PROUD, "ip_button", L, bevel=0.04)


def place(m, centre, up, face, layer):
    """Put the phone anywhere: centre of its body in inches, top pointing along up, screen looking along face."""
    start, digits = len(m.parts), m.digits
    m.digits = 6
    try:
        build(m, (0.0, 0.0, 0.0), layer=layer)
    finally:
        m.digits = digits
    right = (up[1] * face[2] - up[2] * face[1], up[2] * face[0] - up[0] * face[2], up[0] * face[1] - up[1] * face[0])
    for part in m.parts[start:]:                       # built upright facing -y: x across, y backwards, z up
        part["v"] = [[round(centre[i] + right[i] * x - face[i] * y + up[i] * z, 5) for i in range(3)] for x, y, z in part["v"]]


def build(m, origin, facing=(0, -1, 0), layer=L):
    """origin: centre of the body in inches; facing: direction the screen looks."""
    global L
    L = layer
    n = facing
    f = Frame(origin, (-n[1], n[0], 0), (0, 0, 1), (n[0], n[1], 0))
    A, B, C = f.A, f.B, f.C
    neg = lambda v: tuple(-x for x in v)
    base = outline()
    # ------------------------------------------------ aluminium unibody with its antenna bands
    banded = _with_breaks(base, [HL - y for band in ANTENNA for y in band])
    rings = [[f.p(a, b, c) for a, b in (k._inset(banded, inset) if inset > 0.005 else banded)] for c, inset in profile()]

    def body_mat(r, j):
        p, q = banded[j], banded[(j + 1) % len(banded)]
        return "ip_antenna" if _in_band(abs(p[0] + q[0]) / 2, HL - (p[1] + q[1]) / 2) else "ip_frame"

    _skin(m, rings, body_mat, L)
    m.mesh(rings[0], [list(range(len(banded)))[::-1]], "ip_frame", L)
    m.mesh(rings[-1], [list(range(len(banded)))], "ip_frame", L)
    # ------------------------------------------------ front glass, display, island, earpiece
    glass_inset = (WIDTH - GLASS[0]) / 2 - 0.06      # a hair past the frame ring, so the two never share an edge
    k.slab(m, f, k._inset(base, glass_inset), 4.20, 4.43, "ip_glass", L, bevel=0.12)
    _screen(m, f, (WIDTH - ACTIVE[0]) / 2, 4.46, "scr_iphone", lg="screen", screen="iphone", layer=L)
    _shape(m, f, k._inset(outline(), (WIDTH - ACTIVE[0]) / 2), 4.466, "ip_screen_pane")   # anti-reflective glass over it
    iy = HL - ISLAND[2]
    k.slab(m, f, _pill(ISLAND[0], ISLAND[1], 0, iy), 4.40, 4.51, "ip_island", L, bevel=0.01)
    # front camera and sensors under the island's glass: faint housings, then the coated lens
    fx = FRONT_CAMERA
    _plate(m, f, _pill(12.4, 4.9, -3.45, iy), 4.525, "ip_sensor_rim")
    _plate(m, f, _pill(11.7, 4.2, -3.45, iy), 4.545, "ip_sensor")
    _dot(m, f, fx, iy, 2.55, 4.525, "ip_sensor_rim", 72)
    _dot(m, f, fx, iy, 2.20, 4.545, "ip_sensor", 72)
    _face(m, f, fx, iy, [(0.001, 4.600), (0.55, 4.592), (0.90, 4.572), (1.75, 4.570)], "ip_face_selfie", 64)
    # earpiece slot in the seam between the glass and the top of the frame (0.70 to 1.25 mm down)
    low, high, half = HL - 1.25, HL - 0.70, RECEIVER[0] / 2           # tapered ends, as drawn
    k.slab(m, f, [(-half + 0.9, low), (half - 0.9, low), (half + 0.72, high), (-half - 0.72, high)], 4.00, 4.445, "ip_hole", L, bevel=0.02)
    for i in range(-30, 31):
        _dot(m, f, i * 0.43, HL - 0.975, 0.12, 4.460, "ip_ear_mesh", 8)
    # ------------------------------------------------ side controls
    left = lambda y: f.sub((-HW, HL - y, 0), C, B, neg(A))       # a: depth, b: along the phone, c: outwards
    right = lambda y: f.sub((HW, HL - y, 0), B, C, A)            # a: along the phone, b: depth, c: outwards
    for _, y, ln in BUTTONS_LEFT:
        _button(m, left(y), lambda e, ln=ln: k.rrect(-(BUTTON_W + e) / 2, (BUTTON_W + e) / 2, -(ln + e) / 2, (ln + e) / 2, (BUTTON_W + e) / 2, 14))
    s = left(SIM_TRAY[0])
    ln, wd = SIM_TRAY[1], SIM_TRAY[2]
    k.slab(m, s, k.rrect(-(wd + 0.18) / 2, (wd + 0.18) / 2, -(ln + 0.18) / 2, (ln + 0.18) / 2, wd / 2, 14), -0.4, 0.012, "ip_gap", L, bevel=0.004)
    k.slab(m, s, k.rrect(-wd / 2, wd / 2, -ln / 2, ln / 2, wd / 2 - 0.05, 14), -0.3, 0.045, "ip_frame", L, bevel=0.02)
    k.disc(m, s, 0, ln / 2 - 1.6, 0.45, 0.0, 0.055, "ip_hole", L, bevel=0.004)
    ln = SIDE_BUTTON[1]
    _button(m, right(SIDE_BUTTON[0]), lambda e: _pill(ln + e, BUTTON_W + e))
    s = right(CAMERA_CONTROL[0])
    ln, wd = CAMERA_CONTROL[1], CAMERA_CONTROL[2]
    k.slab(m, s, _pill(ln + 1.15, wd + 1.15), -0.5, 0.008, "ip_chamfer", L, bevel=0.003)
    k.slab(m, s, _pill(ln + 0.34, wd + 0.30), -0.4, 0.016, "ip_gap", L, bevel=0.003)
    k.slab(m, s, _pill(ln, wd), -0.3, 0.032, "ip_sapphire", L, bevel=0.012)
    # ------------------------------------------------ bottom edge
    bottom = f.sub((0, -HL, 0), A, C, neg(B))
    k.slab(m, bottom, _pill(USB[0] + 0.62, USB[1] + 0.62), -0.6, 0.014, "ip_chamfer", L, bevel=0.004)
    k.slab(m, bottom, _pill(USB[0], USB[1]), -0.5, 0.030, "ip_steel_dim", L, bevel=0.008)
    k.slab(m, bottom, _pill(USB[0] - 0.55, USB[1] - 0.55), -0.4, 0.048, "ip_hole", L, bevel=0.006)
    k.slab(m, bottom, _pill(6.7, 0.78), -0.2, 0.072, "ip_tongue", L, bevel=0.012)
    for i in range(12):
        k.box(m, bottom, -2.86 + i * 0.49, -2.58 + i * 0.49, -0.25, 0.02, 0.065, 0.090, "ip_steel", L, r=0.04, bevel=0.0)
    for x in PORTS:
        _ring(m, bottom, x - HW, 0, 0.74, 0.90, 0.008, "ip_pocket", 32)
        k.disc(m, bottom, x - HW, 0, 0.765, -0.4, 0.016, "ip_hole", L, bevel=0.004, n=28)
        _dot(m, bottom, x - HW, 0, 0.52, 0.024, "ip_mesh", 20)
    for x in SCREWS:
        k.disc(m, bottom, x - HW, 0, 0.75, -0.2, 0.022, "ip_screw", L, bevel=0.01, n=28)
        star = [(x - HW + (0.46 if i % 2 == 0 else 0.27) * math.cos(math.pi * i / 5), (0.46 if i % 2 == 0 else 0.27) * math.sin(math.pi * i / 5)) for i in range(10)]
        k.slab(m, bottom, star, 0.0, 0.034, "ip_hole", L, bevel=0.0)
    # ------------------------------------------------ back: glass window and plain mark
    b = f.back()

    def pos(x, y):
        return x - HW, HL - y

    half = _spline(WINDOW_TOP, 4) + _spline(WINDOW_BOTTOM, 4)
    window = [pos(x, y) for x, y in half] + [pos(WIDTH - x, y) for x, y in reversed(half)]
    _plate(m, b, k._inset(window, -0.2), 4.405, "ip_seam")
    _plate(m, b, window, 4.440, "ip_back")
    for loop in (LOGO_BODY, LOGO_LEAF):
        poly = [pos(x, y) for x, y in loop]
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) < 0:
            poly = poly[::-1]
        _shape(m, b, poly, 4.475, "ip_mark")
        inner, n = k._inset(poly, 0.13), len(poly)
        rim = [b.p(x, y, 4.492) for x, y in poly] + [b.p(x, y, 4.492) for x, y in inner]
        m.mesh(rim, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)], "ip_mark_edge", L, twoside=True)
    # ------------------------------------------------ camera shelf, rising smoothly out of the back
    shelf = shelf_rings()
    pts = [[b.p(*pos(x, y), HD + h) for x, y, h in ring] for ring in shelf]

    def shelf_mat(r, j):
        p, q = shelf[r][j], shelf[r][(j + 1) % len(shelf[r])]
        x, y = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        return "ip_antenna" if r < 9 and _in_band(abs(x - HW), y) else "ip_frame"

    _skin(m, pts, shelf_mat, L)
    m.mesh(pts[-1], [list(range(len(pts[-1])))], "ip_frame", L)
    # ------------------------------------------------ lenses
    top = HD + PLATEAU
    for (x, y), (core, kind) in zip(CAMERAS, OPTICS):
        a, bb = pos(x, y)
        r = LENS_D / 2
        lens = b.at(a, bb, 0)

        def turn(points, mat, n=96):
            k.lathe(m, lens, [(rad, top + h) for rad, h in points], mat, L, n=n)

        # the metal collar: satin side, polished shoulder, satin top, then a dark gap down to the glass
        turn([(r - 0.12, -0.05), (r - 0.12, 0.0), (r, 0.20), (r, 1.06), (r - 0.05, 1.33), (r - 0.16, 1.52)], "ip_ring")
        turn([(r - 0.16, 1.52), (r - 0.27, 1.63), (r - 0.46, 1.71)], "ip_chamfer")
        turn([(r - 0.46, 1.71), (r - 0.62, 1.73), (r - 1.04, 1.73), (r - 1.10, 1.70)], "ip_ring")
        turn([(r - 1.10, 1.70), (r - 1.14, 1.20)], "ip_gap")
        # black border of the cover glass, and the clear pane inside it
        turn([(6.94, 1.50), (6.92, 1.75), (6.86, 1.83), (6.74, 1.87), (6.50, LENS_UP)], "ip_lensglass")
        turn([(6.50, LENS_UP), (0.001, LENS_UP)], "ip_pane")
        # inside, from the glass down: trim ring, two stepped baffles with metal rings, domed front element
        turn([(6.62, 1.80), (6.62, 0.30)], "ip_cavity")
        _dot(m, b, a, bb, 6.62, top + 0.30, "ip_cavity", 96)
        _ring(m, b, a, bb, 5.55, 6.62, top + 1.46, "ip_trim")
        turn([(5.55, 1.46), (5.36, 1.39), (4.62, 0.98)], "ip_baffle")
        _ring(m, b, a, bb, 4.40, 4.62, top + 0.98, "ip_barrel")
        turn([(4.40, 0.98), (core + 0.34, 0.66)], "ip_baffle")
        _ring(m, b, a, bb, core + 0.10, core + 0.34, top + 0.66, "ip_barrel")
        reach, rise = core + 0.10, core * 0.22
        dome = [(max(0.001, reach * i / 18), top + 0.66 + rise * math.cos(math.pi / 2 * i / 18) ** 1.6) for i in range(19)]
        _face(m, b, a, bb, dome, f"ip_face_core_{kind}")
    # ------------------------------------------------ flash, microphone, depth sensor
    a, bb = pos(FLASH[0], FLASH[1])                    # flush with the shelf, as Apple's section shows
    k.disc(m, b, a, bb, 3.45, top - 0.05, top + 0.006, "ip_chamfer", L, bevel=0.002, n=72)
    k.disc(m, b, a, bb, 3.22, top - 0.05, top + 0.012, "ip_flash_rim", L, bevel=0.003, n=72)
    _face(m, b, a, bb, [(0.001, top + 0.026), (1.5, top + 0.025), (2.98, top + 0.022)], "ip_face_flash", 72)
    a, bb = pos(REAR_MIC[0], REAR_MIC[1])
    k.disc(m, b, a, bb, REAR_MIC[2] / 2 + 0.12, top - 0.2, top + 0.008, "ip_gap", L, bevel=0.0, n=32)
    k.disc(m, b, a, bb, REAR_MIC[2] / 2, top - 0.2, top + 0.018, "ip_hole", L, bevel=0.0, n=32)
    a, bb = pos(LIDAR[0], LIDAR[1])                    # plain black glass in a hairline seat
    k.disc(m, b, a, bb, 3.45, top - 0.05, top + 0.006, "ip_gap", L, bevel=0.0, n=72)
    k.disc(m, b, a, bb, LIDAR[2] / 2 - 0.05, top - 0.05, top + 0.016, "ip_lidar", L, bevel=0.006, n=72)
    L = "iphone"
