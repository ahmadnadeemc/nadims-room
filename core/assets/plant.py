"""A rubber plant in a fluted ceramic pot on a walnut stand."""
import math
import random

from .. import kit as k
from ..kit import F
from ..geom import _norm, _cr

L = "planting"


def _leaf(m, base, direction, length, mat, rng, droop, **kw):
    """One broad leaf with a folded midrib, drooping tip and slightly wavy edge."""
    d = _norm(direction)
    side = _norm(_cr(d, (0, 0, 1)))
    up = _norm(_cr(side, d))
    roll = rng.uniform(-0.35, 0.35)
    side, up = (tuple(side[i] * math.cos(roll) + up[i] * math.sin(roll) for i in range(3)),
                tuple(up[i] * math.cos(roll) - side[i] * math.sin(roll) for i in range(3)))
    half = length * rng.uniform(0.25, 0.29)
    phase = rng.uniform(0, 6.28)
    NT, NS = 18, 8
    top, under = [], []
    for it in range(NT + 1):
        t = it / NT
        w = half * max(0.0, math.sin(math.pi * min(1.0, t ** 0.78))) ** 0.72
        if it == 0:
            w = 0.12
        centre = tuple(base[i] + d[i] * length * t - (0, 0, 1)[i] * droop * length * t * t for i in range(3))
        for j in range(NS + 1):
            s = -1 + 2 * j / NS
            lift = 0.24 * abs(s) ** 1.5 * w + 0.045 * math.sin(11 * t + phase) * s * s * w
            p = tuple(centre[i] + side[i] * s * w + up[i] * lift for i in range(3))
            top.append(p)
            under.append(tuple(p[i] - up[i] * 0.025 for i in range(3)))
    faces, uv = [], []
    for it in range(NT):
        for j in range(NS):
            a = it * (NS + 1) + j
            quad = [a, a + 1, a + NS + 2, a + NS + 1]
            faces.append(quad)
            uv.append([[j / NS, it / NT], [(j + 1) / NS, it / NT], [(j + 1) / NS, (it + 1) / NT], [j / NS, (it + 1) / NT]])
    m.mesh(top, faces, mat, L, smooth=True, uv=uv, twoside=True, **kw)
    m.mesh(under, [f[::-1] for f in faces], "leaf_under", L, smooth=True, uv=[q[::-1] for q in uv], twoside=True, **kw)


def rubber_plant(m, cx, cy, bounds, height=58.0, seed=7, **kw):
    """bounds: (x0, x1, y1) the foliage must stay inside."""
    rng = random.Random(seed)
    x0, x1, y1 = bounds
    base = F((cx, cy, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for j in range(3):
        a = math.radians(90 + 120 * j)
        foot = (cx + 4.4 * math.cos(a), cy + 4.4 * math.sin(a), 0.0)
        topp = (cx + 3.2 * math.cos(a), cy + 3.2 * math.sin(a), 6.9)
        k.sweep(m, [k.mix(foot, topp, i / 8) for i in range(9)], lambda t: 0.28 + 0.3 * t, "timber_dark", L, n=14, **kw)
        k.sweep(m, [(cx, cy, 6.15), (cx + 3.4 * math.cos(a), cy + 3.4 * math.sin(a), 6.15)], 0.34, "timber_dark", L, n=12, **kw)
        k.disc(m, base, foot[0] - cx, foot[1] - cy, 0.3, 0.0, 0.12, "brass", L, **kw)
    k.lathe(m, base, [(0, 6.45), (3.0, 6.45), (3.65, 6.8), (4.35, 9.0), (4.72, 12.4), (4.85, 15.6), (4.88, 16.2), (4.72, 16.45), (4.45, 16.38),
                      (4.34, 15.9), (4.26, 14.9), (0, 14.8)], "pot_clay", L, n=144, ripple=(36, 0.016), **kw)
    k.lathe(m, base, [(0, 15.25), (2.4, 15.35), (4.0, 15.15), (4.3, 15.0)], "soil_rich", L, n=48, **kw)
    for _ in range(150):
        r, a = 3.95 * math.sqrt(rng.random()), rng.uniform(0, 6.283)
        s = rng.uniform(0.12, 0.34)
        m.sphere((cx + r * math.cos(a), cy + r * math.sin(a), 15.28 + 0.08 * (1 - r / 4)), s, s * rng.uniform(0.7, 1.2), s * 0.55,
                 "pebble" if rng.random() < 0.3 else "soil_rich", L, nu=7, nv=5, **kw)

    stems = [((-0.7, 0.4), (0.4, -0.5), height - 2.0), ((0.9, -0.5), (1.3, -1.7), height * 0.76), ((0.1, 0.9), (-1.5, -0.2), height * 0.57)]
    for si, ((ox, oy), (lx, ly), top) in enumerate(stems):
        p0 = (cx + ox, cy + oy, 15.0)
        p3 = (cx + ox + lx, cy + oy + ly, top)
        path = k.bez(p0, (p0[0] + 0.2, p0[1] - 0.1, 15 + (top - 15) * 0.4), (p3[0] - lx * 0.3, p3[1] - ly * 0.2, 15 + (top - 15) * 0.7), p3, 30)
        k.sweep(m, path, lambda t: 0.5 - 0.36 * t - 0.04 * si, "bark", L, n=10, **kw)
        z, az = 21.0 + si * 1.3, rng.uniform(0, 6.283)
        while z < top - 0.6:
            t = (z - 15.0) / (top - 15.0)
            at = path[min(len(path) - 1, int(t * (len(path) - 1)))]
            young = z > top - 7
            length = rng.uniform(6.2, 8.4) * (0.62 if young else 1.0)
            elev = rng.uniform(0.75, 1.15) if young else rng.uniform(0.15, 0.62)
            droop = rng.uniform(0.05, 0.14) if young else rng.uniform(0.16, 0.34)
            direction = (math.cos(az), math.sin(az), elev)
            stalk = tuple(at[i] + _norm(direction)[i] * 0.9 for i in range(3))
            for attempt in range(16):
                d = _norm(direction)
                tip = tuple(stalk[i] + d[i] * length for i in range(3))
                if x0 + 0.8 <= tip[0] <= x1 - 0.8 and tip[1] <= y1 - 0.5:
                    break
                dx, dy = direction[0] * 0.6, direction[1] - 0.28
                n = math.hypot(dx, dy) or 1
                direction = (dx / n, dy / n, direction[2] + 0.07)
                length *= 0.96
            stalk = tuple(at[i] + _norm(direction)[i] * 0.9 for i in range(3))
            k.sweep(m, [at, k.mix(at, stalk, 0.55), stalk], 0.11, "stem", L, n=7, **kw)
            _clamped(m, stalk, direction, length, "leaf_mid" if young or rng.random() < 0.2 else "leaf_deep", rng, droop, bounds, **kw)
            az += math.radians(137.5) + rng.uniform(-0.2, 0.2)
            z += rng.uniform(1.15, 1.75)
        k.lathe(m, k.along(path[-1], (path[-1][0] + lx * 0.04, path[-1][1] + ly * 0.04, path[-1][2] + 1)),
                [(0.15, 0), (0.3, 0.5), (0.24, 1.4), (0.09, 2.2), (0, 2.6)], "bud", L, n=14, **kw)


def _clamped(m, base, direction, length, mat, rng, droop, bounds, **kw):
    """Place a leaf, then press any stray vertices back inside the allowed space."""
    x0, x1, y1 = bounds
    first = len(m.parts)
    _leaf(m, base, direction, length, mat, rng, droop, **kw)
    for part in m.parts[first:]:
        part["v"] = [[min(x1, max(x0, p[0])), min(y1, p[1]), p[2]] for p in part["v"]]
