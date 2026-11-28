"""Shape toolkit for detailed objects: rounded slabs, lathed forms, lofts, swept paths and decals.

Everything becomes an indexed mesh on the Model. Vertices are shared where a surface should look
smooth and split where an edge should stay crisp, so the viewer and Blender shade alike.
"""
import math

from .geom import _sub, _norm, _cr

SHARP = math.radians(38)


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def mul(a, k):
    return (a[0] * k, a[1] * k, a[2] * k)


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))


class F:
    """Local frame: world = o + a*A + b*B + c*C (right handed, inches)."""

    def __init__(self, o, A, B, C=None):
        self.o = tuple(o)
        self.A, self.B = _norm(A), _norm(B)
        self.C = _norm(C) if C else _norm(_cr(self.A, self.B))

    @classmethod
    def flat(cls, o, right):
        """Lying on a surface: a to the right, b away from the user, c up."""
        r = _norm((right[0], right[1], 0))
        return cls(o, r, (-r[1], r[0], 0), (0, 0, 1))

    @classmethod
    def upright(cls, o, normal):
        """Facing the viewer: a to the viewer's right, b up, c out of the face."""
        n = _norm((normal[0], normal[1], 0))
        return cls(o, (-n[1], n[0], 0), (0, 0, 1), n)

    def p(self, a, b, c=0.0):
        return tuple(self.o[i] + a * self.A[i] + b * self.B[i] + c * self.C[i] for i in range(3))

    def at(self, a=0.0, b=0.0, c=0.0):
        return F(self.p(a, b, c), self.A, self.B, self.C)

    def back(self):
        """The same plate seen from behind."""
        return F(self.o, mul(self.A, -1), self.B, mul(self.C, -1))

    def turn(self, deg):
        """Rotate about C."""
        t = math.radians(deg)
        A = add(mul(self.A, math.cos(t)), mul(self.B, math.sin(t)))
        B = add(mul(self.A, -math.sin(t)), mul(self.B, math.cos(t)))
        return F(self.o, A, B, self.C)

    def tip(self, deg):
        """Rotate about A (positive lifts B toward C)."""
        t = math.radians(deg)
        B = add(mul(self.B, math.cos(t)), mul(self.C, math.sin(t)))
        C = add(mul(self.B, -math.sin(t)), mul(self.C, math.cos(t)))
        return F(self.o, self.A, B, C)

    def roll(self, deg):
        """Rotate about B."""
        t = math.radians(deg)
        A = add(mul(self.A, math.cos(t)), mul(self.C, math.sin(t)))
        C = add(mul(self.A, -math.sin(t)), mul(self.C, math.cos(t)))
        return F(self.o, A, self.B, C)

    def axis(self, which):
        """A frame whose C axis is this frame's A or B, for lathed parts lying sideways."""
        if which == "a":
            return F(self.o, self.B, self.C, self.A)
        return F(self.o, self.C, self.A, self.B)


def along(p0, p1):
    """Frame at p0 whose C axis points to p1."""
    C = _norm(_sub(p1, p0))
    A = _norm(_cr((0, 0, 1) if abs(C[2]) < 0.95 else (1, 0, 0), C))
    return F(p0, A, _cr(C, A), C)


# -------------------------------------------------------------------- outlines (counter-clockwise in a, b)
def rrect(a0, a1, b0, b1, r=0.1, n=5):
    r = max(0.001, min(r, (a1 - a0) / 2 - 0.001, (b1 - b0) / 2 - 0.001))
    out = []
    for cx, cy, s in ((a1 - r, b0 + r, -90), (a1 - r, b1 - r, 0), (a0 + r, b1 - r, 90), (a0 + r, b0 + r, 180)):
        for i in range(n + 1):
            t = math.radians(s + 90 * i / n)
            out.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return out


def oval(ra, rb=None, ca=0.0, cb=0.0, n=32):
    rb = ra if rb is None else rb
    return [(ca + ra * math.cos(2 * math.pi * i / n), cb + rb * math.sin(2 * math.pi * i / n)) for i in range(n)]


def curve(points, n=6):
    """Closed Catmull-Rom outline through control points."""
    out = []
    m = len(points)
    for i in range(m):
        p0, p1, p2, p3 = (points[(i + k - 1) % m] for k in range(4))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * p1[k] + (p2[k] - p0[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t
                                    + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * t ** 3) for k in range(2)))
    return out


def _area(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def _inset(poly, e):
    n = len(poly)
    out = []
    for i in range(n):
        p0, p1, p2 = poly[i - 1], poly[i], poly[(i + 1) % n]
        ns = []
        for a, b in ((p0, p1), (p1, p2)):
            dx, dy = b[0] - a[0], b[1] - a[1]
            L = math.hypot(dx, dy) or 1
            ns.append((-dy / L, dx / L))
        k = 1 + ns[0][0] * ns[1][0] + ns[0][1] * ns[1][1]
        k = max(k, 0.35)
        out.append((p1[0] + e * (ns[0][0] + ns[1][0]) / k, p1[1] + e * (ns[0][1] + ns[1][1]) / k))
    return out


def triangulate(poly):
    """Ear clipping for a simple counter-clockwise polygon; returns index triples."""
    idx = list(range(len(poly)))
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    guard = 0
    while len(idx) > 3 and guard < 4000:
        guard += 1
        for k in range(len(idx)):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i0], poly[i1], poly[i2]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(cross(a, b, poly[j]) >= 0 and cross(b, c, poly[j]) >= 0 and cross(c, a, poly[j]) >= 0
                   for j in idx if j not in (i0, i1, i2) and math.dist(poly[j], a) > 1e-6 and math.dist(poly[j], c) > 1e-6):
                continue
            tris.append([i0, i1, i2])
            idx.pop(k)
            break
        else:
            idx.pop(0)  # degenerate remainder
    if len(idx) == 3:
        tris.append(idx)
    return tris


# -------------------------------------------------------------------- solids
def slab(m, f, poly, c0, c1, mat, layer, bevel=0.05, **kw):
    """Outline in (a, b) extruded from c0 to c1 with eased edges."""
    poly = list(poly)
    if _area(poly) < 0:
        poly.reverse()
    clean = [poly[i] for i in range(len(poly)) if math.dist(poly[i], poly[i - 1]) > 1e-5]
    poly = clean
    n = len(poly)
    e = max(0.0, min(bevel, (c1 - c0) * 0.49))
    inner = _inset(poly, e) if e > 0.004 else poly
    sharp = []
    for i in range(n):
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        t0 = math.atan2(b[1] - a[1], b[0] - a[0])
        t1 = math.atan2(c[1] - b[1], c[0] - b[0])
        sharp.append(abs((t1 - t0 + math.pi) % (2 * math.pi) - math.pi) > SHARP)
    rings = [(inner, c0), (poly, c0 + e), (poly, c1 - e), (inner, c1)] if e > 0.004 else [(poly, c0), (poly, c1)]
    v, faces, ids = [], [], []
    for pts, c in rings:
        row = []
        for i in range(n):
            v.append(f.p(pts[i][0], pts[i][1], c))
            first = len(v) - 1
            if sharp[i]:
                v.append(v[first])
            row.append((first, len(v) - 1))
        ids.append(row)
    for k in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append([ids[k][i][1], ids[k][j][0], ids[k + 1][j][0], ids[k + 1][i][1]])
    tris = triangulate(inner)
    for pts_c, flip in ((c0, True), (c1, False)):
        base = len(v)
        v += [f.p(a, b, pts_c) for a, b in inner]
        faces += [[base + i for i in (t[::-1] if flip else t)] for t in tris]
    return m.mesh(v, faces, mat, layer, smooth=True, **kw)


def box(m, f, a0, a1, b0, b1, c0, c1, mat, layer, r=0.08, bevel=0.04, **kw):
    return slab(m, f, rrect(a0, a1, b0, b1, r), c0, c1, mat, layer, bevel=bevel, **kw)


def disc(m, f, a, b, r, c0, c1, mat, layer, bevel=0.03, n=28, **kw):
    return slab(m, f, oval(r, r, a, b, n), c0, c1, mat, layer, bevel=bevel, **kw)


def lathe(m, f, profile, mat, layer, n=32, ripple=None, **kw):
    """Profile [(radius, c), ...] revolved about the frame's C axis. ripple = (count, depth)."""
    v, faces, rows = [], [], []

    def ring(r, c):
        row = []
        for j in range(n):
            t = 2 * math.pi * j / n
            rr = r * (1 + (ripple[1] * math.cos(ripple[0] * t) if ripple and r > 0.01 else 0))
            v.append(f.p(rr * math.cos(t), rr * math.sin(t), c))
            row.append(len(v) - 1)
        return row

    prev_dir = None
    last = None
    for k in range(len(profile) - 1):
        (r0, c0), (r1, c1) = profile[k], profile[k + 1]
        d = math.atan2(c1 - c0, r1 - r0)
        if last is None or prev_dir is None or abs((d - prev_dir + math.pi) % (2 * math.pi) - math.pi) > SHARP:
            last = ring(r0, c0)
        nxt = ring(r1, c1)
        for j in range(n):
            q = (j + 1) % n
            faces.append([last[j], last[q], nxt[q], nxt[j]])
        last, prev_dir = nxt, d
    return m.mesh(v, faces, mat, layer, smooth=True, **kw)


def loft(m, rings, mat, layer, cap0=True, cap1=True, **kw):
    """Skin a list of rings (3D points, equal counts, counter-clockwise seen from the far end)."""
    n = len(rings[0])
    v = [p for r in rings for p in r]
    faces = []
    for k in range(len(rings) - 1):
        for j in range(n):
            q = (j + 1) % n
            faces.append([k * n + j, k * n + q, (k + 1) * n + q, (k + 1) * n + j])
    if cap0:
        base = len(v)
        v += rings[0]
        faces.append([base + j for j in range(n)][::-1])
    if cap1:
        base = len(v)
        v += rings[-1]
        faces.append([base + j for j in range(n)])
    return m.mesh(v, faces, mat, layer, smooth=True, **kw)


def bez(p0, p1, p2, p3, n=20):
    out = []
    for i in range(n + 1):
        t = i / n
        k = ((1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3)
        out.append(tuple(k[0] * p0[d] + k[1] * p1[d] + k[2] * p2[d] + k[3] * p3[d] for d in range(3)))
    return out


def sweep(m, path, radius, mat, layer, n=10, flat=1.0, cap=True, up=None, **kw):
    """Round (or flattened) section swept along a path. radius: number or function of 0..1."""
    r_at = radius if callable(radius) else (lambda t: radius)
    rings, prev = [], None
    N = len(path)
    for i, p in enumerate(path):
        d = _norm(_sub(path[min(i + 1, N - 1)], path[max(i - 1, 0)]))
        if prev is None:
            ref = up or ((0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0))
            a = _norm(_cr(ref, d))
        else:
            dot = sum(prev[k] * d[k] for k in range(3))
            a = _norm(tuple(prev[k] - d[k] * dot for k in range(3)))
        b = _cr(d, a)
        prev = a
        r = r_at(i / (N - 1))
        rings.append([tuple(p[k] + r * math.cos(2 * math.pi * j / n) * a[k] + r * flat * math.sin(2 * math.pi * j / n) * b[k] for k in range(3)) for j in range(n)])
    return loft(m, rings, mat, layer, cap0=cap, cap1=cap, **kw)


def bar(m, p0, p1, w, h, mat, layer, r=0.15, **kw):
    """Rounded rectangular bar between two points; h is the vertical size."""
    f = along(p0, p1)
    return slab(m, F(p0, f.A, f.B, f.C), rrect(-w / 2, w / 2, -h / 2, h / 2, r), 0, math.dist(p0, p1), mat, layer, bevel=min(0.12, r), **kw)


def label(m, f, a0, a1, b0, b1, c, mat, layer, uv=((0, 0), (1, 0), (1, 1), (0, 1)), **kw):
    """Textured rectangle facing +C."""
    return m.mesh([f.p(a0, b0, c), f.p(a1, b0, c), f.p(a1, b1, c), f.p(a0, b1, c)], [[0, 1, 2, 3]], mat, layer, uv=[[list(q) for q in uv]], **kw)


def screw(m, f, a, b, c, layer, r=0.14, mat="chrome", **kw):
    disc(m, f, a, b, r, c, c + 0.05, mat, layer, bevel=0.025, n=16, **kw)
    box(m, f, a - r * 0.7, a + r * 0.7, b - r * 0.16, b + r * 0.16, c + 0.045, c + 0.056, "rubber", layer, r=0.01, bevel=0.0, **kw)
