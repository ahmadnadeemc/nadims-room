"""Organic workstation desk, task chair, seated figure, L-shaped sofa and subwoofer bay."""
import math

from .assets import desk as asset_desk
from .geom import Diag, Frame, bezier
from .posture import posture, PARKED_CHAIR


def desk_curve(P, inset=0.0):
    """Desk outline in (u, v): u from Wall B, v from Wall C. Returns (full polygon, user edge only)."""
    cl, ce = P["desk_c_len"], P["desk_c_end"]
    bl, bd = P["desk_b_len"], P["desk_b_depth"]
    c, ext = P["desk_cove"], P["desk_ext_depth"]
    segs = [
        ((cl, ce), (cl - 8, ce + 0.5), (c + 6, c - 6), (c, c)),
        ((c, c), (c - 6, c + 6), (bd, 48), (bd, 58)),
        ((bd, 58), (bd, 66), (ext, bl - 18), (ext, bl - 10)),
        ((ext, bl - 10), (ext, bl - 4), (ext - 3.5, bl), (ext - 8, bl)),
    ]
    edge = []
    for i, s in enumerate(segs):
        pts = bezier(*s, n=22)
        edge += pts if i == 0 else pts[1:]
    if inset:
        edge = [(u - inset, v - inset if v > 1.5 else v) for u, v in edge]
    ct, cw = P["casing_t"], P["casing_w"]
    full = [(0, 0), (cl - inset, 0)] + edge + [(ct, bl - inset), (ct, bl - cw), (0, bl - cw)]
    return full, edge


def workstation(m):
    P = m.P
    W = P["room_w"]
    G = Diag(W)
    h, t = P["desk_h"], P["desk_t"]
    bl, cl, ce = P["desk_b_len"], P["desk_c_len"], P["desk_c_end"]

    def uvpoly(pts):
        return [G.uv(u, v) for u, v in pts]

    full, edge = desk_curve(P)
    m.comp("desk", "Sculpted L-shaped workstation", "Workstation", f"B {bl} x {P['desk_b_depth']}-{P['desk_ext_depth']} / C {cl} x {ce}+ / {h} high", "brief",
           "Cubic Bezier user edge; scribed around the entrance casing")
    m.prism(uvpoly(full), h - t, h, "m_desk", "desk", grain="diag", bevel=0.28)
    with m.detail():
        asset_desk.surface(m, P)
    reveal, _ = desk_curve(P, 0.9)
    m.prism(uvpoly(reveal), h - t - 1.1, h - t, "metal", "desk")
    # light line recessed under the user edge
    v, f = [], []
    for i, (u, w) in enumerate(edge):
        a, b = G.uv(u - 0.55, w - 0.55 if w > 1.5 else w)
        v += [(a, b, h - t - 0.03), (a, b, h - t - 0.32)]
        if i:
            n = len(v)
            f.append([n - 4, n - 2, n - 1, n - 3])
    m.mesh(v, f, "led", "desk", lg="under_desk", twoside=True, ribbon=True)

    m.comp("desk_support", "Desk end panels, wall cleats, hidden steel stiffener and cable tray", "Workstation", "27 1/2 high", "design",
           "No pedestal or middle leg, so the walking pad stores under the Wall B wing")
    zt = h - t - 1.1
    m.prism(G.uvrect(cl - 1.5, cl, 1, ce - 2.4), 0, zt, "m_desk", "desk", grain="z")
    m.prism(G.uvrect(5, 9, 5, 9), 0, zt, "metal", "desk")
    m.prism(G.uvrect(3, 21, 83.0, 84.2), 0, zt, "m_desk", "desk", grain="z")
    m.prism(G.uvrect(0, 1.4, 11, 83), zt - 1.4, zt, "metal", "desk")
    m.prism(G.uvrect(11, cl - 1.5, 0, 1.4), zt - 1.4, zt, "metal", "desk")
    m.prism(G.uvrect(23.6, 24.8, 31, 83), zt - 1.0, zt, "metal", "desk")
    m.prism(G.uvrect(0.6, 5.5, 10, 70), 21.5, 22.2, "metal", "desk")
    m.prism(G.uvrect(5.5, 50, 0.6, 5), 21.5, 22.2, "metal", "desk")
    m.prism(G.uvrect(0.2, 0.55, 2, bl - 5), h - t - 2.9, h - t - 2.55, "led", "desk", lg="desk_bias")
    m.prism(G.uvrect(2, cl - 3, 0.2, 0.55), h - t - 2.9, h - t - 2.55, "led", "desk", lg="desk_bias")
    for u, w in ((2.2, 20.0), (22, 1.9), (2.2, 80.0)):
        x, y = G.uv(u, w)
        m.cyl(x, y, 1.25, h, h + 0.06, "black", "desk", n=20)
    # lights belonging to the desk
    m.light("under_b", "under_desk", "rect", (W - 11, 48, 25.5), (0, 0, -1), 4, 44, 1.3)
    m.light("under_c", "under_desk", "rect", (W - 28, 8, 25.5), (0, 0, -1), 34, 4, 1.1)
    m.light("bias_wall_b", "desk_bias", "rect", (W - 0.9, 40, 28), (-0.3, 0, 1), 1, 66, 1.6)
    m.light("bias_wall_c", "desk_bias", "rect", (W - 26, 0.9, 28), (0, 0.3, 1), 40, 1, 1.2)


def chair_frame(P):
    st = posture(P)
    if st["chair_at"] == "parked":
        return Frame(PARKED_CHAIR[0], PARKED_CHAIR[1], -45)
    cx, cy = Diag(P["room_w"]).dl(st["chair_dist"], st["chair_side"])
    return Frame(cx, cy, -45)


def chair(m):
    P = m.P
    F = chair_frame(P)
    sh = 19.0
    m.comp("chair", "Ergonomic task chair (Aeron class)", "Seating", "27 x 28 x 47 with headrest", "design", "Adjustable in the options panel")
    L = "seating"
    for k in range(5):
        a = math.radians(36 + 72 * k)
        ca, sa = math.cos(a), math.sin(a)
        pts = [F.p(ca * s - sa * o, sa * s + ca * o) for s, o in ((0.5, -1.1), (12.6, -0.7), (12.6, 0.7), (0.5, 1.1))]
        m.prism(pts, 2.4, 3.5, "metal", L)
        x, y = F.p(ca * 12.4, sa * 12.4)
        m.cyl(x, y, 1.15, 0.35, 2.4, "black", L, n=14)
    x, y = F.p(0, 0)
    m.cyl(x, y, 1.9, 3.4, 9, "metal", L)
    m.cyl(x, y, 1.1, 9, sh - 3.8, "alu", L)
    m.prism(F.rect(-4.5, 4.5, -4, 4), sh - 3.8, sh - 2.4, "metal", L)
    m.prism(F.rect(-8.6, 9.6, -9.8, 9.8), sh - 2.4, sh, "chair_fabric", L, bevel=1.0)
    # curved backrest
    nz, nr = 12, 12
    v, f = [], []
    for side, off in ((0, 0.0), (1, 1.2)):
        for j in range(nz + 1):
            tz = j / nz
            z = sh + 3.5 + tz * 20.5
            half = 8.2 + 1.6 * math.sin(math.pi * min(1, tz * 1.15))
            lean = -9.2 - 3.0 * tz + 1.1 * math.sin(math.pi * tz)
            for i in range(nr + 1):
                s = -1 + 2 * i / nr
                v.append(F.p3(lean + 2.0 * s * s - off, half * s, z))
    row, sheet = nr + 1, (nr + 1) * (nz + 1)
    for j in range(nz):
        for i in range(nr):
            a = j * row + i
            f.append([a, a + 1, a + row + 1, a + row])
            f.append([sheet + a, sheet + a + row, sheet + a + row + 1, sheet + a + 1])
    for i in range(nr):
        for a, flip in ((i, True), (nz * row + i, False)):
            q = [a, a + 1, sheet + a + 1, sheet + a]
            f.append(q if flip else q[::-1])
    for j in range(nz):
        for a, flip in ((j * row, False), (j * row + nr, True)):
            q = [a, a + row, sheet + a + row, sheet + a]
            f.append(q if flip else q[::-1])
    m.mesh(v, f, "chair_fabric", L, smooth=True, twoside=True)
    m.tube(F.p3(-3, 0, sh - 3), F.p3(-11.2, 0, sh + 1), 1.0, "metal", L)
    m.tube(F.p3(-11.2, 0, sh + 1), F.p3(-12.9, 0, sh + 13), 0.9, "metal", L)
    for s in (-1, 1):
        m.tube(F.p3(-2.5, s * 10.4, sh - 2.6), F.p3(-3.5, s * 11.4, 25.9), 0.75, "metal", L)
        m.prism(F.rect(-6.5, 4.5, s * 11.4 - 1.4, s * 11.4 + 1.4), 25.9, 26.9, "black_matte", L, bevel=0.4)
    m.tube(F.p3(-13, 0, sh + 21), F.p3(-13.8, 0, sh + 24.5), 0.5, "metal", L)
    m.prism(F.rect(-14.9, -12.7, -5, 5), sh + 23.5, sh + 28, "chair_fabric", L, bevel=0.9)


def _ellipsoid(m, F, f, r, z, af, ar, az, mat, nu=20, nv=14):
    v = [F.p3(f, r, z - az)]
    for j in range(1, nv):
        ph = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            th = 2 * math.pi * i / nu
            v.append(F.p3(f + af * math.cos(ph) * math.cos(th), r - ar * math.cos(ph) * math.sin(th), z + az * math.sin(ph)))
    v.append(F.p3(f, r, z + az))
    top = len(v) - 1
    faces = [[0, 1 + (i + 1) % nu, 1 + i] for i in range(nu)]
    for j in range(nv - 2):
        for i in range(nu):
            a, b = 1 + j * nu + i, 1 + j * nu + (i + 1) % nu
            faces.append([a, b, b + nu, a + nu])
    base = 1 + (nv - 2) * nu
    faces += [[base + i, base + (i + 1) % nu, top] for i in range(nu)]
    m.mesh(v, faces, mat, "subject", smooth=True)


def subject(m):
    """Stylised founder used for scale, ergonomics and camera framing."""
    st = posture(m.P)
    m.comp("subject", f"Founder scale figure - {st['name'].lower()}", "Reference", f"eye height {st['eye_h']:.1f}", "design")
    if st["figure"] == "standing":
        _standing(m, st)
    else:
        _seated(m, st)


def _head(m, F, f, eye, L):
    _ellipsoid(m, F, f - 0.4, 0, eye - 0.4, 3.7, 3.05, 4.4, "skin", 56, 40)
    _ellipsoid(m, F, f - 1.05, 0, eye + 1.35, 3.85, 3.28, 3.25, "hair", 56, 40)
    _ellipsoid(m, F, f - 1.7, 0, eye - 0.1, 2.9, 3.15, 3.6, "hair", 56, 40)
    for s in (-1, 1):
        m.sphere(F.p3(f - 0.6, s * 3.05, eye - 0.5), 0.55, 0.55, 0.9, "skin", L, nu=10, nv=8)


def _seated(m, st):
    F = chair_frame(m.P)
    eye = st["eye_h"]
    k = eye - 47.5
    L = "subject"
    reach = st["chair_dist"] - st["kb_dist"] - 1.0   # hands rest on the keyboard platform
    hz = st["kb_z"] + 1.9
    _ellipsoid(m, F, -2.6, 0, 22.4, 4.8, 6.6, 3.6, "trousers")
    m.capsule(F.p3(-3.2, 0, 24), F.p3(-2.7, 0, 32 + k * 0.5), 4.7, "sweater", L, r1=5.4)
    _ellipsoid(m, F, -2.6, 0, 34.6 + k * 0.7, 4.8, 7.6, 6.6, "sweater")
    m.capsule(F.p3(-2.8, -6.0, 37.9 + k * 0.8), F.p3(-2.8, 6.0, 37.9 + k * 0.8), 2.9, "sweater", L)
    for s in (-1, 1):
        m.capsule(F.p3(-2.6, s * 1.2, 40.6 + k * 0.8), F.p3(-2.8, s * 5.6, 38.4 + k * 0.8), 2.1, "sweater", L, r1=2.6)
    m.capsule(F.p3(-1.7, 0, 40 + k * 0.8), F.p3(-1.0, 0, 43.5 + k), 2.15, "skin", L)
    _head(m, F, 0.0, eye, L)
    for s in (-1, 1):
        sh = F.p3(-2.8, s * 7.8, 37.2 + k * 0.8)
        el = F.p3(max(0.5, reach * 0.35), s * 9.6, 30.2)
        m.capsule(sh, el, 2.35, "sweater", L, r1=1.8)
        m.capsule(el, F.p3(reach - 2.2, s * 5.0, hz), 1.7, "sweater", L, r1=1.1)
        _ellipsoid(m, F, reach, s * 4.4, hz - 0.1, 1.9, 1.35, 0.6, "skin")
        hip, knee, ankle = F.p3(-2.5, s * 4.0, 21.4), F.p3(12.8, s * 5.2, 20.8), F.p3(15.0, s * 5.4, 4.2)
        m.capsule(hip, knee, 3.1, "trousers", L, r1=2.4)
        m.capsule(knee, ankle, 2.3, "trousers", L, r1=1.55)
        m.prism(F.rect(12.9, 20.5, s * 5.4 - 1.9, s * 5.4 + 1.9), 0.35, 3.3, "black_matte", L, bevel=0.9)


def _standing(m, st):
    P = m.P
    h, base = P["user_height"], st["floor"]
    body = st["eye_d"] + 2.0
    x, y = Diag(P["room_w"]).dl(body, st["chair_side"])
    F = Frame(x, y, -45)
    L = "subject"
    z = lambda k: base + k * h
    walking = st["mode"] == "walk"
    reach = body - st["kb_dist"] - 1.0
    hz = st["kb_z"] + 1.9
    for s in (-1, 1):
        stride = (7.0 if s > 0 else -6.0) if walking else 0.0
        hip, knee, ankle = F.p3(0, s * 3.8, z(.50)), F.p3(stride * 0.55 + 0.6, s * 4.2, z(.275)), F.p3(stride, s * 4.4, z(.045))
        m.capsule(hip, knee, 3.1, "trousers", L, r1=2.3)
        m.capsule(knee, ankle, 2.25, "trousers", L, r1=1.5)
        m.prism(F.rect(stride - 2.5, stride + 5.2, s * 4.4 - 1.9, s * 4.4 + 1.9), base + 0.05, base + 2.9, "black_matte", L, bevel=0.9)
    _ellipsoid(m, F, 0, 0, z(.52), 4.6, 6.4, 3.6, "trousers")
    m.capsule(F.p3(0, 0, z(.54)), F.p3(0.2, 0, z(.68)), 4.6, "sweater", L, r1=5.3)
    _ellipsoid(m, F, 0.1, 0, z(.73), 4.8, 7.7, 6.8, "sweater")
    m.capsule(F.p3(0, -6.0, z(.79)), F.p3(0, 6.0, z(.79)), 2.9, "sweater", L)
    m.capsule(F.p3(0.8, 0, z(.815)), F.p3(1.4, 0, z(.875)), 2.1, "skin", L)
    _head(m, F, 2.0, st["eye_h"], L)
    for s in (-1, 1):
        sh, el = F.p3(0, s * 7.8, z(.79)), F.p3(2.2, s * 9.4, hz + 0.6)
        m.capsule(sh, el, 2.35, "sweater", L, r1=1.8)
        m.capsule(el, F.p3(reach - 2.2, s * 5.0, hz), 1.7, "sweater", L, r1=1.1)
        _ellipsoid(m, F, reach, s * 4.4, hz - 0.1, 1.9, 1.35, 0.6, "skin")


def sofa(m):
    P = m.P
    x0 = P["ctr_depth"]
    x1 = x0 + P["sofa_depth"]
    xe = x0 + P["sofa_c_run"]
    cd = P["sofa_c_depth"]
    yl = P["sofa_d_len"]
    seat, back, bt = P["sofa_seat_h"], P["sofa_back_h"], P["sofa_back_t"]
    fz = 11.0
    L = "sofa"
    under = P["sub_pos"] == "under"
    m.comp("sofa", "Armless L-shaped sofa with one-piece Wall D sleeper", "Seating",
           f"D {yl} x {P['sofa_depth']:g} one piece / C {P['sofa_c_run']} x {cd:g} / seat {seat} / back {back}", "design",
           "One seat the full depth along Wall D; the long back cushion lifts off for sleeping")
    bx0, bx1 = 55.0, 68.0  # optional open sub bay inside the Wall C section
    plinth = [(x0 + 0.4, 0.4), (xe - 1.5, 0.4), (xe - 1.5, cd - 1.8), (x1 - 1.8, cd - 1.8), (x1 - 1.8, yl - 1.5), (x0 + 0.4, yl - 1.5)]
    if under:
        plinth[1:3] = [(bx0 - 0.4, 0.4), (bx0 - 0.4, cd - 1.8)]
        m.box(bx1 + 0.4, xe - 1.5, 0.4, cd - 1.8, 0.35, 3, "timber_dark", L)
    m.prism(plinth, 0.35, 3, "timber_dark", L)
    g = 0.14

    def pad(a, b, c, d, z0, z1, bevel=1.0, mat="sofa"):
        m.box(a + g, b - g, c + g, d - g, z0, z1, mat, L, bevel=bevel)

    pad(x0, x1, 0, yl, 3, fz, 0.6)
    if under:
        pad(x1, bx0, 0, cd, 3, fz, 0.4)
        pad(bx1, xe, 0, cd, 3, fz, 0.3)
        pad(bx0, bx1, 0, cd - 11.8, 3, fz, 0.3)
    else:
        pad(x1, xe, 0, cd, 3, fz, 0.6)
    sx0, sy0 = x0 + bt, bt
    pad(x0, x1, sy0, yl, fz, seat, 2.0)       # one continuous full-depth seat on Wall D
    pad(x1, xe, sy0, cd, fz, seat, 1.7)       # Wall C seat
    # corner block, Wall C back frame and the lift-off back cushions
    pad(x0, sx0, 0, sy0, fz, 22.5, 0.5)
    pad(sx0, xe, 0, 3, fz, 22.5, 0.5)
    pad(sx0, xe, 3, sy0, fz, seat, 0.6)
    pad(x0 + 0.6, sx0 + 0.1, 1.0, yl, seat, back, 2.4)    # one long back cushion on Wall D
    pad(sx0 + 0.1, xe, 1.0, sy0 + 0.1, seat, back, 2.4)
    m.comp("cushions", "Cognac leather lumbar cushions and wool throw", "Seating", "", "design")
    m.box(sx0 + 0.1, sx0 + 4.4, 40, 55, seat, seat + 8.2, "leather", L, bevel=1.8)
    m.box(67, 82, sy0 + 0.1, sy0 + 4.4, seat, seat + 8.2, "leather", L, bevel=1.8)
    m.box(sx0 + 0.1, sx0 + 4.4, 9, 22, seat, seat + 8.6, "bk_slate", L, bevel=1.8)
    m.box(sx0 + 6, x1 + 0.5, 68, 80, seat, seat + 0.7, "rug", L, bevel=0.3)

    # reading lamps clipped to the library uprights
    m.comp("reading", "Adjustable reading lamps (x2)", "Lighting", "", "design")
    da = P["lib_d_acoustic_depth"]
    for i, y in enumerate((8.0, 80.0)):
        m.box(da, da + 0.5, y - 0.8, y + 0.8, 55, 60, "brass", "lamps", wall="D")
        m.tube((da + 0.4, y, 58), (20.5, y + 1.5, 59.5), 0.28, "brass", "lamps", wall="D")
        m.tube((20.5, y + 1.5, 60.4), (21.6, y + 1.8, 56.8), 0.55, "metal", "lamps", r1=1.7, wall="D")
        m.sphere((21.6, y + 1.8, 56.9), 0.9, 0.9, 0.6, "led", "lamps", lg="reading", wall="D")
        m.light(f"read{i}", "reading", "spot", (21.8, y + 1.9, 56.0), (0.35, 0.25 if y < 40 else -0.25, -1), 2, 2, 9, angle=75)

    # subwoofer
    s = P["sub_s"]
    if under:
        sx, sy, sz = 56.6, cd - s - 0.3, 0.5
        m.comp("sub", "Wireless subwoofer (open bay under sofa)", "Audio", f"{s} cube", "product", "Tight: verify clearances on the real unit")
    else:
        m.comp("subpod", "Slatted subwoofer end pod / side table", "Joinery", "13 3/4 x 13 1/2 x 19", "design", "Open slats on two faces; moves on felt glides")
        px0, px1, py0, py1 = x0 + 0.25, x0 + 14.0, yl + 0.4, yl + 13.9
        m.box(px0, px1, py0, py1, 17.8, 19, "timber", L, bevel=0.2)
        m.box(px0, px1, py0, py1, 0.35, 1.3, "timber_dark", L)
        for x, y in ((px0, py0), (px0, py1 - 0.7), (px1 - 0.7, py0), (px1 - 0.7, py1 - 0.7)):
            m.box(x, x + 0.7, y, y + 0.7, 1.3, 17.8, "timber", L)
        q = 1.6
        while q < px1 - px0 - 1.4:
            m.box(px0 + q, px0 + q + 0.55, py1 - 0.45, py1, 1.3, 17.8, "timber", L, grain="z")
            q += 1.55
        q = 1.6
        while q < py1 - py0 - 1.4:
            m.box(px1 - 0.45, px1, py0 + q, py0 + q + 0.55, 1.3, 17.8, "timber", L, grain="z")
            q += 1.55
        sx, sy, sz = (px0 + px1 - s) / 2, (py0 + py1 - s) / 2, 2.0
        m.comp("sub", "Wireless subwoofer (Q990F class)", "Audio", f"{s} cube", "product", "Inside slatted end pod")
    m.box(sx, sx + s, sy, sy + s, sz, sz + s, "black_matte", "audio", bevel=1.1)
    m.cyl(sx + s / 2, sy + s / 2, s * 0.28, sz + s, sz + s + 0.04, "speaker", "audio")
    m.box(sx + 1.2, sx + s - 1.2, sy + s - 0.02, sy + s + 0.03, sz + 1.4, sz + s - 1.4, "speaker", "audio")


def build(m):
    workstation(m)
    chair(m)
    subject(m)
    sofa(m)
