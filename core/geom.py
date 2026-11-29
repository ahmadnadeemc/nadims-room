"""Geometry kernel: every object is a vertical prism or an indexed mesh (inches)."""
import math
from contextlib import contextmanager

S2 = math.sqrt(0.5)


def rnd(p, digits=3):
    return [round(float(c), digits) for c in p]


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def area2(poly):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def ccw(poly):
    return list(poly) if area2(list(poly)) > 0 else list(poly)[::-1]


def circle(cx, cy, rad, n=24, ry=None):
    ry = rad if ry is None else ry
    return [(cx + rad * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]


def bezier(p0, p1, p2, p3, n=24):
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t ** 2, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def hull(points):
    """2D convex hull (monotone chain)."""
    pts = sorted(set((round(x, 4), round(y, 4)) for x, y in points))
    if len(pts) <= 2:
        return pts

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]

    return half(pts) + half(pts[::-1])


def point_in(p, poly):
    x, y = p
    inside = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) / (y2 - y1) * (x2 - x1):
            inside = not inside
    return inside


def seg_dist(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def _cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def seg_cross(a, b, c, d, eps=1e-6):
    d1, d2, d3, d4 = _cross(c, d, a), _cross(c, d, b), _cross(a, b, c), _cross(a, b, d)
    return d1 * d2 < -eps and d3 * d4 < -eps


def poly_overlap(A, B, shrink=0.05):
    """True if two polygons overlap by more than a hairline."""
    def shrunk(P):
        cx = sum(p[0] for p in P) / len(P)
        cy = sum(p[1] for p in P) / len(P)
        out = []
        for x, y in P:
            d = math.hypot(x - cx, y - cy) or 1
            k = max(0, d - shrink) / d
            out.append((cx + (x - cx) * k, cy + (y - cy) * k))
        return out

    A, B = shrunk(list(A)), shrunk(list(B))
    for a, b in zip(A, A[1:] + A[:1]):
        for c, d in zip(B, B[1:] + B[:1]):
            if seg_cross(a, b, c, d):
                return True
    return point_in(A[0], B) or point_in(B[0], A)


def poly_distance(A, B):
    """Minimum plan distance between two polygons (0 if overlapping)."""
    A, B = list(A), list(B)
    if poly_overlap(A, B):
        return 0.0
    best = 1e9
    for p in A:
        for a, b in zip(B, B[1:] + B[:1]):
            best = min(best, seg_dist(p, a, b))
    for p in B:
        for a, b in zip(A, A[1:] + A[:1]):
            best = min(best, seg_dist(p, a, b))
    return best


def ftin(v, den=8):
    """65.75 -> 5'-5 3/4\" """
    sign = "-" if v < 0 else ""
    n = int(round(abs(v) * den))
    ft, n = divmod(n, 12 * den)
    inch, frac = divmod(n, den)
    f = ""
    if frac:
        g = math.gcd(frac, den)
        f = f" {frac // g}/{den // g}"
    if ft:
        return f"{sign}{ft}'-{inch}{f}\""
    return f"{sign}{inch}{f}\""


def mm(v):
    return int(round(v * 25.4))


class Diag:
    """Workstation frame at the B/C corner.

    u = distance from Wall B, v = distance from Wall C,
    d = distance from the corner along the 45 degree axis, l = sideways (+ toward Wall C wing).
    """

    def __init__(self, W):
        self.W = W

    def uv(self, u, v):
        return (self.W - u, v)

    def dl(self, d, l):
        return self.uv((d + l) * S2, (d - l) * S2)

    def rect(self, d0, d1, l0, l1):
        return [self.dl(d0, l0), self.dl(d1, l0), self.dl(d1, l1), self.dl(d0, l1)]

    def uvrect(self, u0, u1, v0, v1):
        return rect(self.W - u1, self.W - u0, v0, v1)


class Frame:
    """Plan frame with a facing direction; f = forward, r = right."""

    def __init__(self, ox, oy, ang_deg):
        a = math.radians(ang_deg)
        self.o = (ox, oy)
        self.f = (math.cos(a), math.sin(a))
        self.r = (math.sin(a), -math.cos(a))

    def p(self, f, r):
        return (self.o[0] + f * self.f[0] + r * self.r[0], self.o[1] + f * self.f[1] + r * self.r[1])

    def p3(self, f, r, z):
        x, y = self.p(f, r)
        return (x, y, z)

    def rect(self, f0, f1, r0, r1):
        return [self.p(f0, r0), self.p(f1, r0), self.p(f1, r1), self.p(f0, r1)]


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _norm(a):
    L = math.sqrt(sum(c * c for c in a)) or 1
    return (a[0] / L, a[1] / L, a[2] / L)


def _cr(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Model:
    digits = 3                                    # decimals kept in mesh coordinates (inches); small objects need more

    def __init__(self, P):
        self.P = P
        self.parts = []
        self.lights = []
        self.cables = []
        self.outlets = []
        self.components = {}
        self.cur = None
        self.flags = {}

    # ------------------------------------------------------------ registry
    def comp(self, cid, name=None, category="", size=None, status="design", notes=""):
        self.cur = cid
        if name is not None:
            self.components[cid] = {"name": name, "category": category, "size": size, "status": status, "notes": notes}
        return cid

    def _add(self, part, mat, layer, kw):
        part.update({"i": len(self.parts), "comp": self.cur, "mat": mat, "layer": layer})
        part.update({k: v for k, v in kw.items() if v is not None})
        part.update(self.flags)
        self.parts.append(part)
        return part

    @contextmanager
    def proxy(self):
        """Simplified solids kept for drawings and clearance checks; never shown or rendered."""
        old, self.flags = self.flags, {"proxy": True}
        try:
            yield
        finally:
            self.flags = old

    @contextmanager
    def detail(self):
        """Fine geometry for the viewer and renderer; ignored by drawings and clearance checks."""
        old, self.flags = self.flags, {"detail": True}
        try:
            yield
        finally:
            self.flags = old

    # ------------------------------------------------------------ solids
    def prism(self, poly, z0, z1, mat, layer, bevel=None, grain=None, **kw):
        return self._add({"t": "prism", "poly": [rnd(p) for p in ccw(poly)], "z0": round(z0, 3), "z1": round(z1, 3)},
                         mat, layer, dict(kw, bevel=bevel, grain=grain))

    def box(self, x0, x1, y0, y1, z0, z1, mat, layer, **kw):
        return self.prism(rect(x0, x1, y0, y1), z0, z1, mat, layer, **kw)

    def cyl(self, cx, cy, rad, z0, z1, mat, layer, n=24, ry=None, **kw):
        return self.prism(circle(cx, cy, rad, n, ry), z0, z1, mat, layer, **kw)

    def mesh(self, v, f, mat, layer, smooth=False, uv=None, **kw):
        return self._add({"t": "mesh", "v": [rnd(p, self.digits) for p in v], "f": [list(face) for face in f]},
                         mat, layer, dict(kw, smooth=smooth or None, uv=uv))

    def quad(self, pts, mat, layer, uv=((0, 0), (1, 0), (1, 1), (0, 1)), **kw):
        """pts: bottom-left, bottom-right, top-right, top-left as seen by the viewer."""
        return self.mesh(pts, [[0, 1, 2, 3]], mat, layer, uv=[list(map(list, uv))], **kw)

    def tube(self, p0, p1, rad, mat, layer, n=10, r1=None, **kw):
        r1 = rad if r1 is None else r1
        d = _norm(_sub(p1, p0))
        a = _norm(_cr(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)))
        b = _cr(d, a)
        v = []
        for p, r in ((p0, rad), (p1, r1)):
            for i in range(n):
                t = 2 * math.pi * i / n
                v.append(tuple(p[k] + r * (math.cos(t) * a[k] + math.sin(t) * b[k]) for k in range(3)))
        f = [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)]
        f.append(list(range(n))[::-1])
        f.append(list(range(n, 2 * n)))
        return self.mesh(v, f, mat, layer, smooth=True, **kw)

    def sphere(self, c, rx, ry, rz, mat, layer, nu=18, nv=12, **kw):
        v = [(c[0], c[1], c[2] - rz)]
        for j in range(1, nv):
            ph = -math.pi / 2 + math.pi * j / nv
            for i in range(nu):
                th = 2 * math.pi * i / nu
                v.append((c[0] + rx * math.cos(ph) * math.cos(th), c[1] + ry * math.cos(ph) * math.sin(th), c[2] + rz * math.sin(ph)))
        v.append((c[0], c[1], c[2] + rz))
        top = len(v) - 1
        f = [[0, 1 + (i + 1) % nu, 1 + i] for i in range(nu)]
        for j in range(nv - 2):
            for i in range(nu):
                a = 1 + j * nu + i
                b = 1 + j * nu + (i + 1) % nu
                f.append([a, b, b + nu, a + nu])
        base = 1 + (nv - 2) * nu
        f += [[base + i, base + (i + 1) % nu, top] for i in range(nu)]
        return self.mesh(v, f, mat, layer, smooth=True, **kw)

    def capsule(self, p0, p1, rad, mat, layer, r1=None, **kw):
        r1 = rad if r1 is None else r1
        self.tube(p0, p1, rad, mat, layer, n=14, r1=r1, **kw)
        self.sphere(p0, rad, rad, rad, mat, layer, nu=14, nv=8, **kw)
        self.sphere(p1, r1, r1, r1, mat, layer, nu=14, nv=8, **kw)

    def torus(self, c, R, r, axis, mat, layer, nu=48, nv=10, **kw):
        axis = _norm(axis)
        a = _norm(_cr(axis, (0, 0, 1) if abs(axis[2]) < 0.9 else (1, 0, 0)))
        b = _cr(axis, a)
        v, f = [], []
        for i in range(nu):
            t = 2 * math.pi * i / nu
            rad = tuple(math.cos(t) * a[k] + math.sin(t) * b[k] for k in range(3))
            for j in range(nv):
                s = 2 * math.pi * j / nv
                v.append(tuple(c[k] + (R + r * math.cos(s)) * rad[k] + r * math.sin(s) * axis[k] for k in range(3)))
        for i in range(nu):
            for j in range(nv):
                p, q = i * nv, ((i + 1) % nu) * nv
                f.append([p + j, q + j, q + (j + 1) % nv, p + (j + 1) % nv])
        return self.mesh(v, f, mat, layer, smooth=True, **kw)

    # ------------------------------------------------------------ services
    def light(self, lid, group, kind, pos, direction=(0, 0, -1), w=1, h=1, power=1.0, **kw):
        d = _norm(direction)
        self.lights.append(dict(id=lid, group=group, type=kind, pos=rnd(pos), dir=rnd(d), w=w, h=h, power=power, **kw))

    def cable(self, cid, kind, label, pts, spec="", frm="", to="", when=None):
        self.cables.append({"id": cid, "kind": kind, "label": label, "pts": [rnd(p) for p in pts], "spec": spec, "from": frm, "to": to})

    def outlet(self, oid, kind, pos, face, circuit="", serves=""):
        """face: wall normal into the room, one of '+x','-x','+y','-y'."""
        self.outlets.append({"id": oid, "kind": kind, "pos": rnd(pos), "face": face, "circuit": circuit, "serves": serves})


def part_footprint(p):
    if p["t"] == "prism":
        return [tuple(q) for q in p["poly"]]
    return hull([(v[0], v[1]) for v in p["v"]])


def part_bounds(p):
    if p["t"] == "prism":
        xs = [q[0] for q in p["poly"]]
        ys = [q[1] for q in p["poly"]]
        return (min(xs), max(xs), min(ys), max(ys), p["z0"], p["z1"])
    xs, ys, zs = zip(*p["v"])
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def path_length(pts):
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def cable_order_length(c):
    """Routed length plus 10% and a 20in service loop."""
    return path_length(c["pts"]) * 1.1 + 20


def slice_poly(poly, axis, c):
    """Intervals where a plan polygon crosses the line x=c (axis 0) or y=c (axis 1)."""
    hits = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        p, q = a[axis], b[axis]
        if (p <= c < q) or (q <= c < p):
            t = (c - p) / (q - p)
            hits.append(a[1 - axis] + t * (b[1 - axis] - a[1 - axis]))
    hits.sort()
    return list(zip(hits[::2], hits[1::2]))
