"""Displays, computers, accessories, audio system and camera lighting."""
import math

from .assets import desk as asset_desk, devices as asset_devices, extras as asset_extras, monitors as asset_monitors
from .geom import Diag, Frame
from .posture import posture, monitors, PAD_PARK, PAD_DEPLOY, PC_BOX, POSTURES

RAD = math.radians


def camera_geometry(P):
    """Lens position on the centre monitor, the founder's face and the look target."""
    G = Diag(P["room_w"])
    st = posture(P)
    c = monitors(P, st)["c"]
    side = P["cam_side"]
    lx, ly = G.dl(st["mon_d"] + 0.7, side)
    fx, fy = G.dl(st["eye_d"] - 1.0, st["chair_side"])
    lens = (lx, ly, c["z1"] + 1.15 + P["cam_lift"])
    face = (fx, fy, st["eye_h"])
    dx, dy = face[0] - lens[0], face[1] - lens[1]
    dist = math.hypot(dx, dy)
    # look along the lens-to-face axis and on into the room, tilted by cam_tilt
    k = 3.2
    target = (lens[0] + dx * k, lens[1] + dy * k, lens[2] + dist * k * math.tan(math.radians(P["cam_tilt"])))
    return {"lens": lens, "face": face, "target": target, "dist": math.sqrt(dist ** 2 + (lens[2] - face[2]) ** 2)}


def wall_arm(m, mon, wall, at, mount_z):
    """Wall plate and a two-link jointed arm: reaches out, folds back, swivels, tilts, rises and falls."""
    P = m.P
    W = P["room_w"]
    cid = f"arm_{mon['id'][-1]}"
    m.comp(cid, f"Jointed wall arm - {mon['name'].split('(')[1].rstrip(')')}", "Workstation", f"wall plate on {wall} at {mount_z:g} high", "design",
           "Two links: pull the screen forward or push it back, swivel, tilt and adjust height")
    bx, by = mon["back"]
    zc = (mon["z0"] + mon["z1"]) / 2
    nx, ny = mon["normal"]
    if wall == "Wall B":
        with m.proxy():
            m.box(W - 0.8, W, at - 1.8, at + 1.8, mount_z - 4, mount_z + 4, "metal", "arms", wall="B")
        base = (W - 1.1, at)
    else:
        x = W - at
        with m.proxy():
            m.box(x - 1.8, x + 1.8, 0, 0.8, mount_z - 4, mount_z + 4, "metal", "arms", wall="C")
        base = (x, 1.1)
    end = (bx - nx * 0.5, by - ny * 0.5)
    dx, dy = end[0] - base[0], end[1] - base[1]
    D = math.hypot(dx, dy) or 0.1
    link = max(11.0, D / 2 + 0.5)
    h = math.sqrt(link ** 2 - (D / 2) ** 2)
    px, py = -dy / D, dx / D
    options = [((base[0] + end[0]) / 2 + s * px * h, (base[1] + end[1]) / 2 + s * py * h) for s in (1, -1)]
    inside = [o for o in options if o[0] <= W - 1.1 and o[1] >= 1.1] or options
    elbow2d = min(inside, key=lambda o: math.hypot(W - o[0], o[1]))  # tuck the elbow towards the corner
    a = (base[0], base[1], mount_z)
    e = (min(W - 1.1, elbow2d[0]), max(1.1, elbow2d[1]), (mount_z + zc) / 2)
    b = (end[0], end[1], zc)
    with m.proxy():
        m.tube(a, e, 0.75, "metal", "arms")
        m.tube(e, b, 0.65, "metal", "arms")
        m.tube(b, (bx - nx * 0.02, by - ny * 0.02, zc), 1.5, "black", "arms", n=14)
    with m.detail():
        asset_monitors.arm(m, mon, wall, at, mount_z, e, b)


def monitor_set(m):
    P = m.P
    st = posture(P)
    mm_ = monitors(P, st)
    for key, tex in (("c", "scr_m1"), ("l", "scr_m2"), ("r", "scr_m3")):
        mon = mm_[key]
        m.comp(mon["id"], mon["name"], "Equipment", f"{mon['w']:g} w x {mon['h']:g} h x {mon['t']:g} d", "product",
               "4K 240 Hz QD-OLED" if key == "c" else "QHD 180 Hz")
        with m.proxy():
            m.prism(mon["poly"], mon["z0"], mon["z1"], "black", "equipment", monitor=key)
        (ax, ay), (bx, by) = mon["screen"]
        ux, uy = (bx - ax), (by - ay)
        ln = math.hypot(ux, uy)
        ux, uy = ux / ln, uy / ln
        side, zb, zt = 0.42, mon["z0"] + (0.75 if key == "c" else 0.9), mon["z1"] - 0.4
        a = (ax + ux * side, ay + uy * side)
        b = (bx - ux * side, by - uy * side)
        with m.proxy():
            m.quad([(a[0], a[1], zb), (b[0], b[1], zb), (b[0], b[1], zt), (a[0], a[1], zt)], tex, "equipment", lg="screen", screen=tex)
        with m.detail():
            asset_monitors.monitor(m, mon, key, tex)
    centres = [posture(P, k)["mon_z"] + P["mon_c_h"] / 2 for k in POSTURES]
    mount = round((min(centres) + max(centres)) / 2)
    wall_arm(m, mm_["c"], "Wall B", 13.0, mount)
    wall_arm(m, mm_["l"], "Wall B", 40.0, mount)
    wall_arm(m, mm_["r"], "Wall C", 40.0, mount)
    c = mm_["c"]
    bx, by = c["back"]
    m.light("bias_mon", "bias", "rect", (bx + 0.6, by - 0.6, (c["z0"] + c["z1"]) / 2), (1, -1, 0), 20, 9, 4)
    m.comp("mon_glow", "Monitor bias light strips", "Lighting", "", "design")
    G = Diag(P["room_w"])
    with m.proxy():
        m.prism(G.rect(st["mon_d"] - P["mon_c_t"] - 0.12, st["mon_d"] - P["mon_c_t"] - 0.02, -11, 11), c["z0"] + 1.2, c["z0"] + 1.7, "led_blue", "equipment", lg="desk_bias")
    with m.detail():
        m.prism(G.rect(st["mon_d"] - 1.56, st["mon_d"] - 1.47, -8.4, 8.4), c["z0"] + 0.55, c["z0"] + 0.85, "led_blue", "equipment", lg="desk_bias")


def keyboard_platform(m):
    P = m.P
    st = posture(P)
    G = Diag(P["room_w"])
    kw, kd, kt = P["kb_w"], P["kb_d"], P["kb_t"]
    d, z = st["kb_dist"], st["kb_z"]
    L = "platform"
    detached = st["kb_state"] == "detached"
    m.comp("kbd_platform", "Detachable keyboard and mouse platform (doubles as lapboard)", "Workstation", f"{kw:g} x {kd:g} x {kt:g}", "brief",
           "Resting across the chair armrests" if detached else "Clipped to the under-desk arm")
    with m.proxy():
        m.prism(G.rect(d - kd / 2, d + kd / 2, -kw / 2, kw / 2), z - kt, z, "m_desk", L, grain="diag")
        m.prism(G.rect(d + kd / 2 - 1.6, d + kd / 2 - 0.1, -kw / 2 + 1, kw / 2 - 1), z, z + 0.22, "leather", L, bevel=0.1)
        m.comp("keyboard", "Wireless low-profile keyboard", "Accessories", "14 1/2 x 5 1/2", "design")
        m.prism(G.rect(d - 3.9, d + 1.8, -9.4, 5.2), z, z + 0.55, "metal", L, bevel=0.2)
        for r_ in range(5):
            for c in range(13):
                if r_ == 4 and 3 < c < 9:
                    continue
                a, b = d - 3.55 + r_ * 1.03, -9.05 + c * 1.07
                m.prism(G.rect(a, a + 0.86, b, b + 0.9), z + 0.55, z + 0.78, "black_matte", L)
        m.prism(G.rect(d + 0.57, d + 1.43, -5.8, 0.6), z + 0.55, z + 0.78, "black_matte", L)
        m.comp("mouse", "Wireless mouse", "Accessories", "4 3/4 x 2 3/4", "design")
        m.prism([G.dl(d - 0.8 + 2.35 * math.cos(2 * math.pi * i / 24), 10.6 + 1.35 * math.sin(2 * math.pi * i / 24)) for i in range(24)],
                z, z + 1.2, "black", L, bevel=0.5)

        m.comp("kbd_arm", "Under-desk articulated platform arm (custom, sit to stand)", "Workstation", "two links + quick-release head", "design",
               "Required travel exceeds ordinary keyboard trays; needs fabrication or a proven high-travel arm")
        under = P["desk_h"] - P["desk_t"] - 1.1
        mount = 33.0
        m.prism(G.rect(mount - 4, mount + 4, -4, 4), under - 0.5, under, "metal", L)
        base = G.dl(mount, 0) + (under - 1.0,)
        if detached:
            # folded flat under the top
            el = G.dl(mount + 9, 0) + (under - 1.6,)
            head = G.dl(mount + 1, 0) + (under - 2.4,)
        elif z > P["desk_h"]:
            el = G.dl(max(50.0, d + 3), -3) + (under - 3.0,)
            head = G.dl(d, 0) + (z - kt - 0.9,)
        else:
            el = G.dl((mount + d) / 2, -6) + (z - kt - 1.0,)
            head = G.dl(d, 0) + (z - kt - 0.9,)
        m.tube(base, el, 0.8, "metal", L)
        m.tube(el, head, 0.72, "metal", L)
        m.sphere(el, 1.05, 1.05, 1.05, "black", L, nu=12, nv=8)
        m.tube((head[0], head[1], head[2] - 0.1), (head[0], head[1], head[2] + 0.7), 1.9, "black", L, n=16)
    with m.detail():
        asset_desk.platform(m, P, st)
        m.comp("kbd_arm")
        asset_desk.platform_arm(m, P, base, el, head, mount, under)


def walking_pad(m):
    P = m.P
    st = posture(P)
    G = Diag(P["room_w"])
    ln, w, h = P["pad_len"], P["pad_w"], P["pad_h"]
    L = "walkpad"
    m.comp("walkpad", "Compact walking pad", "Fitness", f"{ln:g} x {w:g} x {h:g}", "brief",
           "Walking position" if st["pad"] == "deployed" else "Stored flat under the Wall B wing of the desk")
    if st["pad"] == "deployed":
        d0 = PAD_DEPLOY
        rect_ = lambda a, b, c, e: G.rect(d0 + a, d0 + b, c, e)
    else:
        u0, _, v0 = PAD_PARK
        rect_ = lambda a, b, c, e: G.uvrect(u0 + c + w / 2, u0 + e + w / 2, v0 + a, v0 + b)
    with m.proxy():
        m.prism(rect_(0, ln, -w / 2, w / 2), 0.35 if st["pad"] == "parked" else 0.0, h - 0.5, "black_matte", L, bevel=0.5)
        m.prism(rect_(5.5, ln - 1.5, -w / 2 + 2.6, w / 2 - 2.6), h - 0.5, h - 0.15, "black", L)
        m.prism(rect_(0.4, 5.2, -w / 2 + 0.4, w / 2 - 0.4), h - 0.5, h - 0.05, "metal", L, bevel=0.2)
        for s in (-1, 1):
            a, b = sorted((s * (w / 2 - 2.3), s * (w / 2 - 0.5)))
            m.prism(rect_(5.5, ln - 1.0, a, b), h - 0.5, h - 0.1, "metal", L)
        m.prism(rect_(1.6, 4.0, -3, 3), h - 0.05, h, "led_cyan", L, lg="screen")
    with m.detail():
        asset_desk.walking_pad(m, P, st["pad"] == "deployed", PAD_PARK, PAD_DEPLOY)


def workstation_gear(m):
    P = m.P
    W, h = P["room_w"], P["desk_h"]
    G = Diag(W)
    st = posture(P)
    L = "equipment"
    monitor_set(m)
    keyboard_platform(m)
    walking_pad(m)

    cam = camera_geometry(P)
    c = monitors(P, st)["c"]
    side = P["cam_side"]
    d0 = st["mon_d"]
    lx, ly, lz = cam["lens"]
    m.comp("camera", "Conference camera on the centre monitor", "Equipment", "3 1/2 x 1 1/2 x 1 3/4", "design", f"Lens height {lz:.1f} in this posture")
    with m.proxy():
        m.prism(G.rect(d0 - 1.4, d0 + 0.5, side - 1.8, side + 1.8), lz - 0.8, lz + 0.85, "black_matte", L, bevel=0.3, campart=True)
        ex, ey = G.dl(d0 + 0.62, side)
        sx, sy = G.dl(d0 + 0.3, side)
        m.tube((sx, sy, lz), (ex, ey, lz), 0.5, "glass_smoked", L, campart=True)
        if lz - 0.8 > c["z1"] + 0.1:
            m.prism(G.rect(d0 - 0.9, d0 - 0.2, side - 0.4, side + 0.4), c["z1"], lz - 0.8, "metal", L, campart=True)
    with m.detail():
        asset_extras.camera(m, P, G.dl(d0 - 0.45, side), c["normal"], lz, c["z1"])

    def uvbox(u0, u1, v0, v1, za, zb, mat, **kw):
        return m.prism(G.uvrect(u0, u1, v0, v1), za, zb, mat, kw.pop("layer", L), **kw)

    with m.proxy():
        # ---------------------------------------------------------- tower PC
        m.comp("pc", "Windows workstation tower (RTX 4090 class)", "Equipment", "11 1/4 w x 18 1/4 d x 18 h", "product",
               "On the Wall B wing beyond the left monitor; glass side to the room, rear I/O toward the content end")
        u0, u1, v0, v1 = PC_BOX
        zb, zt = h + 0.4, h + 18.1
        for du in (u0 + 0.5, u1 - 1.7):
            for dv in (v0 + 0.8, v1 - 2.0):
                uvbox(du, du + 1.2, dv, dv + 1.2, h, zb, "black")
        uvbox(u0, u1, v0, v1, zb, zb + 1.5, "black", bevel=0.25)
        uvbox(u0, u1, v0, v1, zt - 1.3, zt, "black", bevel=0.25)
        uvbox(u0, u0 + 0.5, v0, v1, zb + 1.5, zt - 1.3, "black")
        uvbox(u0, u1, v1 - 0.5, v1, zb + 1.5, zt - 1.3, "black_matte")
        uvbox(u1 - 0.15, u1, v0 + 0.5, v1 - 0.5, zb + 1.5, zt - 1.3, "glass_smoked")
        uvbox(u0 + 0.5, u1 - 0.15, v0, v0 + 0.15, zb + 1.5, zt - 1.3, "glass_smoked")
        uvbox(u1 - 0.5, u1, v0, v0 + 0.5, zb + 1.5, zt - 1.3, "alu")
        uvbox(u0 + 0.5, u0 + 0.9, v0 + 2, v1 - 1, zb + 2.5, zt - 2.5, "black_matte")
        uvbox(u0 + 0.9, u1 - 3.2, v0 + 2.5, v1 - 0.6, h + 7.2, h + 9.4, "metal", bevel=0.3)
        uvbox(u1 - 3.2, u1 - 3.0, v0 + 3, v1 - 3, h + 8.6, h + 9.0, "led_cyan", lg="pc")
        x, y = G.uv(u0 + 3.2, v0 + 9)
        m.cyl(x, y, 2.1, h + 11.3, h + 15.3, "metal", L)
        m.torus((x, y, h + 15.4), 1.4, 0.18, (0, 0, 1), "led_cyan", L, lg="pc")
        for k in range(4):
            uvbox(u0 + 0.9, u0 + 2.1, v0 + 13 + k * 0.75, v0 + 13.4 + k * 0.75, h + 11, h + 15.8, "black")
            uvbox(u0 + 2.1, u0 + 2.2, v0 + 13 + k * 0.75, v0 + 13.4 + k * 0.75, h + 11, h + 15.8, "led_cyan", lg="pc")
        for k in range(3):
            x, y = G.uv(u0 + 6.0, v0 + 3.2 + k * 5.6)
            m.torus((x, y, zb + 1.75), 2.1, 0.2, (0, 0, 1), "led_cyan", L, lg="pc")
            m.cyl(x, y, 0.8, zb + 1.5, zb + 2.0, "metal", L)
        for k in range(5):
            uvbox(u0 + 2 + k * 1.5, u0 + 2.9 + k * 1.5, v1, v1 + 0.06, h + 12, h + 12.6, "alu")
        x, y = G.uv(8.5, v0 + 8.3)
        m.light("pc_int", "pc", "point", (x, y, h + 12), (0, 0, -1), 2, 2, 0.5, color="#4fd8ff")

        # ---------------------------------------------------------- PS5 Pro: flat in the dead corner behind the centre screen
        m.comp("ps5", "PlayStation 5 Pro (flat, in the corner behind the centre screen)", "Equipment", "15 1/4 w x 8 1/2 d x 3 1/2 h", "product", "388 x 89 x 216 mm")
        for dd0, dd1, za, zb_, mat in ((8.9, 17.2, h + 0.35, h + 1.15, "ps_white"), (9.2, 16.9, h + 1.15, h + 2.75, "black"), (8.9, 17.2, h + 2.75, h + 3.55, "ps_white")):
            m.prism(G.rect(dd0, dd1, -7.6, 7.6), za, zb_, mat, L, bevel=0.25)
        m.prism(G.rect(10.5, 15.5, -7.0, -6.0), h, h + 0.35, "black", L)
        m.prism(G.rect(10.5, 15.5, 6.0, 7.0), h, h + 0.35, "black", L)
        m.prism(G.rect(17.2, 17.28, -5.5, 5.5), h + 1.85, h + 2.05, "led_blue", L, lg="pc")

        # ---------------------------------------------------------- MacBook + dock on the Wall C wing
        m.comp("macbook", "MacBook Pro 14in (docked)", "Equipment", "12 1/4 x 8 3/4", "product")
        mu0, mu1, mv0, mv1 = 40.9, 53.2, 13.0, 21.7
        uvbox(mu0, mu1, mv0, mv1, h, h + 0.62, "alu", bevel=0.25)
        uvbox(mu0 + 0.8, mu1 - 0.8, mv0 + 0.7, mv0 + 5.0, h + 0.62, h + 0.65, "black_matte")
        uvbox(mu0 + 3.8, mu1 - 3.8, mv0 + 5.6, mv1 - 0.4, h + 0.62, h + 0.635, "metal")
        tilt = RAD(17)
        lh, lt = 8.5, 0.22
        hv, hz = mv0 + 0.25, h + 0.62

        def lid(u, s, off):
            vv = hv - s * math.sin(tilt) + off * math.cos(tilt)
            zz = hz + s * math.cos(tilt) + off * math.sin(tilt)
            x_, y_ = G.uv(u, vv)
            return (x_, y_, zz)

        pts = [lid(mu0, 0, -lt), lid(mu1, 0, -lt), lid(mu1, 0, 0), lid(mu0, 0, 0), lid(mu0, lh, -lt), lid(mu1, lh, -lt), lid(mu1, lh, 0), lid(mu0, lh, 0)]
        m.mesh(pts, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], "alu", L, twoside=True)
        m.quad([lid(mu0 + 0.25, 0.35, 0.02), lid(mu1 - 0.25, 0.35, 0.02), lid(mu1 - 0.25, lh - 0.25, 0.02), lid(mu0 + 0.25, lh - 0.25, 0.02)],
               "scr_mac", L, lg="screen", screen="mac")
        m.comp("dock", "Thunderbolt dock", "Accessories", "6 x 3 3/4", "design")
        uvbox(44.5, 50.5, 2.6, 6.2, h, h + 1.1, "metal", bevel=0.25)
        uvbox(45.0, 45.5, 6.2, 6.26, h + 0.35, h + 0.65, "led_cool", lg="screen")
    with m.detail():
        for cid, build in (("pc", lambda: asset_devices.tower(m, P, PC_BOX)), ("ps5", lambda: asset_devices.ps5(m, P)),
                           ("macbook", lambda: asset_devices.macbook(m, P)), ("dock", lambda: asset_devices.dock(m, P))):
            m.comp(cid)
            build()

    with m.proxy():
        # ---------------------------------------------------------- content creation end
        m.comp("controllers", "Two controllers on charging dock", "Accessories", "10 x 4", "design")
        uvbox(16.0, 26.0, 75.8, 79.4, h, h + 1.2, "black", bevel=0.3)
        for u in (16.4, 21.4):
            uvbox(u, u + 4.2, 76.6, 78.6, h + 2.3, h + 5.2, "ps_white", bevel=0.9)
            uvbox(u + 0.1, u + 1.4, 76.5, 78.7, h + 1.1, h + 3.2, "ps_white", bevel=0.5)
            uvbox(u + 2.8, u + 4.1, 76.5, 78.7, h + 1.1, h + 3.2, "ps_white", bevel=0.5)
            uvbox(u + 1.1, u + 3.1, 78.55, 78.7, h + 3.4, h + 4.8, "black")
        m.comp("interface", "Audio interface", "Content", "4 3/4 x 7 1/4 x 2", "design")
        uvbox(15.5, 22.7, 80.0, 84.4, h, h + 1.9, "metal", bevel=0.25)
        for k in range(3):
            x, y = G.uv(22.75, 80.8 + k * 1.4)
            m.tube((x, y, h + 1.0), (x - 0.5, y, h + 1.0), 0.45, "alu", L)
        uvbox(17.0, 20.8, 80.8, 83.4, h + 1.9, h + 1.95, "led_cyan", lg="screen")
        m.comp("notebook", "Leather notebook and pen", "Accessories", "8 1/2 x 11", "design")
        uvbox(16.0, 24.5, 60.0, 71.0, h, h + 0.5, "leather", bevel=0.15)
        a, b = G.uv(25.6, 61.5), G.uv(25.6, 67.0)
        m.tube((a[0], a[1], h + 0.22), (b[0], b[1], h + 0.22), 0.2, "brass", L)
        m.comp("charger", "Charging station and phone stand", "Accessories", "5 1/2 x 4", "design")
        uvbox(17.0, 22.5, 51.5, 55.5, h, h + 0.45, "alu", bevel=0.2)
        uvbox(17.9, 18.7, 51.95, 55.05, h + 0.55, h + 6.8, "black", bevel=0.1)
        m.comp("headphones", "Studio headphones on stand", "Content", "7 x 10", "design")
        x, y = G.uv(9.0, 83.8)
        m.cyl(x, y, 2.0, h, h + 0.5, "metal", L)
        m.tube((x, y, h + 0.5), (x, y, h + 10), 0.3, "metal", L)
        prev = None
        for i in range(13):
            a_ = math.pi * i / 12
            p = (x + 3.2 * math.cos(a_), y, h + 6.8 + 3.8 * math.sin(a_))
            if prev:
                m.tube(prev, p, 0.34, "black_matte", L, n=8)
            prev = p
        for s in (-1, 1):
            m.tube((x + s * 2.4, y, h + 6.2), (x + s * 4.1, y, h + 6.2), 1.55, "black_matte", L)
        m.comp("mic", "Broadcast microphone on arm (raises with the posture)", "Content", "reach 38", "design")
        eye = st["eye_h"]
        fu = (st["eye_d"] + st["chair_side"]) * math.sqrt(0.5)
        fv = (st["eye_d"] - st["chair_side"]) * math.sqrt(0.5)
        clamp = G.uv(12.5, 84.2)
        if st["figure"] == "standing":   # a desk boom cannot reach standing height: parked, use a headset
            elbow, head, tip = G.uv(19, 79), G.uv(24, 70), G.uv(24.6, 66.4)
            ez, hz_ = 45.0, 39.0
        else:
            elbow = G.uv(24, 73)
            head = G.uv(fu - 9, fv + 10)
            tip = G.uv(fu - 6.4, fv + 7.2)
            ez, hz_ = eye - 3.0, eye - 7.5
        m.cyl(clamp[0], clamp[1], 0.9, h - 1.5, h + 2, "black", L)
        m.tube((clamp[0], clamp[1], h + 1.5), (elbow[0], elbow[1], ez), 0.45, "black_matte", L)
        m.tube((elbow[0], elbow[1], ez), (head[0], head[1], hz_), 0.42, "black_matte", L)
        m.sphere((elbow[0], elbow[1], ez), 0.75, 0.75, 0.75, "metal", L)
        m.capsule((head[0], head[1], hz_ - 0.2), (tip[0], tip[1], hz_ - 1.3), 1.25, "black", L)
        m.sphere((tip[0], tip[1], hz_ - 1.3), 1.45, 1.45, 1.45, "speaker", L)
    with m.detail():
        for cid, build in (("controllers", asset_extras.controllers), ("interface", asset_extras.interface), ("notebook", asset_extras.notebook),
                           ("charger", asset_extras.charger), ("headphones", asset_extras.headphones)):
            m.comp(cid)
            build(m, P)
        m.comp("mic")
        asset_extras.microphone(m, P, (clamp[0], clamp[1], h + 1.5), (elbow[0], elbow[1], ez), (head[0], head[1], hz_), (tip[0], tip[1], hz_ - 1.3))


def camera_lighting(m):
    P = m.P
    W = P["room_w"]
    cam = camera_geometry(P)
    fx, fy, fz = cam["face"]
    base = math.atan2(cam["lens"][1] - fy, cam["lens"][0] - fx)

    def panel(lid, group, az, el, reach, w, hh, power, label, size):
        a = base + RAD(az)
        dx, dy = math.cos(a), math.sin(a)
        t = reach
        if dx > 1e-3:
            t = min(t, (W - 6.5 - fx) / dx)
        if dy < -1e-3:
            t = min(t, (5.5 - fy) / dy)
        z = min(P["lib_top"] - 4, max(fz + t * math.tan(RAD(el)), monitors(P)["c"]["z1"] + hh / 2 + 3.5))
        pos = (fx + dx * t, fy + dy * t, z)
        d = (fx - pos[0], fy - pos[1], fz - pos[2])
        L_ = math.sqrt(sum(c * c for c in d))
        n = tuple(c / L_ for c in d)
        side = (-dy, dx, 0)
        up = (n[1] * side[2] - n[2] * side[1], n[2] * side[0] - n[0] * side[2], n[0] * side[1] - n[1] * side[0])
        ul = math.sqrt(sum(c * c for c in up))
        up = tuple(c / ul for c in up)
        if up[2] < 0:
            up = tuple(-c for c in up)

        def pt(a_, b_, c_):
            return tuple(pos[i] + side[i] * a_ + up[i] * b_ + n[i] * c_ for i in range(3))

        m.comp(lid, label, "Lighting", size, "design", f"{az:+.0f} deg from camera axis, {el:.0f} deg elevation")
        corners = [(-w / 2, -hh / 2), (w / 2, -hh / 2), (w / 2, hh / 2), (-w / 2, hh / 2)]
        v = [pt(a_, b_, -0.9) for a_, b_ in corners] + [pt(a_, b_, 0) for a_, b_ in corners]
        m.mesh(v, [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], "black_matte", "lamps", twoside=True)
        m.quad([pt(-w / 2 + 0.4, -hh / 2 + 0.4, 0.05), pt(w / 2 - 0.4, -hh / 2 + 0.4, 0.05), pt(w / 2 - 0.4, hh / 2 - 0.4, 0.05), pt(-w / 2 + 0.4, hh / 2 - 0.4, 0.05)],
               "led", "lamps", lg=group)
        anchor = (W - 0.2, pos[1], pos[2] - 3) if pos[0] > W - 20 and pos[1] > 12 else (pos[0], 0.2, pos[2] - 3)
        m.tube(pt(0, 0, -0.9), anchor, 0.4, "metal", "lamps")
        m.light(lid, group, "rect", pt(0, 0, 0.3), n, w, hh, power)

    panel("key", "key", P["key_az"], P["key_el"], 38, 11, 8, 9, "Key light panel on wall arm", "11 x 8")
    panel("fill", "fill", -28, 18, 38, 9, 7, 3.2, "Fill light panel on wall arm", "9 x 7")

def media(m):
    P = m.P
    W, L = P["room_w"], P["room_l"]
    h = P["ctr_h"]
    tw, th, tt, tb = P["tv_w"], P["tv_h"], P["tv_t"], P["tv_bottom"]
    cx = (12.75 + 81.125) / 2
    y1 = L - 2.5
    y0 = y1 - tt
    m.comp("tv", "75in Mini-LED 4K television", "Displays", f"{tw} w x {th} h x {tt} d", "product", f"VESA 400 x 400; lower edge {tb}")
    m.box(cx - tw / 2, cx + tw / 2, y0, y1, tb, tb + th, "black", "displays", wall="A", bevel=0.12)
    m.box(cx - 9, cx + 9, y1, L - 1.4, tb + th / 2 - 9, tb + th / 2 + 9, "metal", "displays", wall="A")
    b = 0.35
    m.quad([(cx - tw / 2 + b, y0 - 0.03, tb + b + 0.2), (cx + tw / 2 - b, y0 - 0.03, tb + b + 0.2), (cx + tw / 2 - b, y0 - 0.03, tb + th - b), (cx - tw / 2 + b, y0 - 0.03, tb + th - b)],
           "scr_tv", "displays", wall="A", lg="screen", screen="tv")
    for x0_, x1_, z0_, z1_ in ((cx - 30, cx + 30, tb + th - 1.4, tb + th - 1.0), (cx - 30, cx + 30, tb + 1.0, tb + 1.4)):
        m.box(x0_, x1_, y1 + 0.05, y1 + 0.25, z0_, z1_, "led", "displays", wall="A", lg="bias_tv")
    m.light("tv_bias_top", "bias_tv", "rect", (cx, y1 + 0.5, tb + th - 1), (0, 0.4, 1), 58, 1, 2.2)
    m.light("tv_bias_low", "bias_tv", "rect", (cx, y1 + 0.5, tb + 0.8), (0, 0.4, -1), 58, 1, 1.4)
    m.light("tv_glow", "screen", "rect", (cx, y0 - 0.4, tb + th / 2), (0, -1, 0), tw - 2, th - 2, 5.0, color="#8fb4ff", glow=True)

    sec = P["sec_display"]
    if sec != "none":
        w_, h_ = (16.5, 28.3) if sec == "32P" else (14.25, 24.3)
        zc_ = 55.4
        sx = (81.875 + 100.25) / 2
        m.comp("aux", f"{'32in' if sec == '32P' else '27in'} portrait technology panel", "Displays", f"{w_} w x {h_} h", "product", "Interchangeable on VESA arm")
        m.box(sx - w_ / 2, sx + w_ / 2, L - 2.6, L - 1.45, zc_ - h_ / 2, zc_ + h_ / 2, "black", "displays", wall="A", bevel=0.12)
        m.box(sx - 4, sx + 4, L - 1.45, L - 1.1, zc_ - 4, zc_ + 4, "metal", "displays", wall="A")
        m.quad([(sx - w_ / 2 + 0.3, L - 2.63, zc_ - h_ / 2 + 0.3), (sx + w_ / 2 - 0.3, L - 2.63, zc_ - h_ / 2 + 0.3), (sx + w_ / 2 - 0.3, L - 2.63, zc_ + h_ / 2 - 0.3), (sx - w_ / 2 + 0.3, L - 2.63, zc_ + h_ / 2 - 0.3)],
               "scr_aux", "displays", wall="A", lg="screen", screen="aux")


def soundbar_rect(P):
    w, d = P["bar_w"], P["bar_d"]
    if P["soundbar_pos"] == "sofa":
        x0 = P["lib_d_acoustic_depth"] + 0.4
        return (x0, x0 + d, 43 - w / 2, 43 + w / 2)
    cx = (12.75 + 81.125) / 2
    y0 = P["room_l"] - P["ctr_depth"] + 0.4
    return (cx - w / 2, cx + w / 2, y0, y0 + d)


LISTENER = (62.0, 15.0, 40.0)


def audio(m):
    P = m.P
    h = P["ctr_h"]
    x0, x1, y0, y1 = soundbar_rect(P)
    bh = P["bar_h"]
    along_y = P["soundbar_pos"] == "sofa"
    wall = "D" if along_y else "A"
    m.comp("soundbar", "Dolby Atmos main soundbar (Q990F class)", "Audio", f"{P['bar_w']} w x {bh} h x {P['bar_d']} d", "product",
           "Behind-sofa position" if along_y else "Under-television position")
    m.box(x0, x1, y0, y1, h + 0.15, h + bh, "black_matte", "audio", wall=wall, bevel=0.5)
    if along_y:
        m.box(x1 - 0.02, x1 + 0.04, y0 + 0.8, y1 - 0.8, h + 0.45, h + bh - 0.4, "speaker", "audio", wall=wall)
        spots = [((x0 + x1) / 2, y0 + 4), ((x0 + x1) / 2, y1 - 4), ((x0 + x1) / 2, (y0 + y1) / 2)]
    else:
        m.box(x0 + 0.8, x1 - 0.8, y0 - 0.04, y0 + 0.02, h + 0.45, h + bh - 0.4, "speaker", "audio", wall=wall)
        spots = [(x0 + 4, (y0 + y1) / 2), (x1 - 4, (y0 + y1) / 2), ((x0 + x1) / 2, (y0 + y1) / 2)]
    for x, y in spots:
        m.cyl(x, y, 1.7, h + bh, h + bh + 0.03, "speaker", "audio", wall=wall)
    m.box(x1 + 0.02 if along_y else (x0 + x1) / 2 - 1, x1 + 0.08 if along_y else (x0 + x1) / 2 + 1,
          (y0 + y1) / 2 - 1 if along_y else y0 - 0.08, (y0 + y1) / 2 + 1 if along_y else y0 - 0.02, h + 0.2, h + 0.35, "led_cool", "audio", lg="screen", wall=wall)

    rw, rh, rd = P["rear_w"], P["rear_h"], P["rear_d"]
    m.comp("rears", "Wireless rear surround speakers (pair)", "Audio", f"{rw} w x {rh} h x {rd} d each", "product", "Wireless audio; each needs mains power")
    for i, (cx, z) in enumerate(((15.0, 54.0), (97.0, 76.0))):
        cy = 4.4
        ang = math.degrees(math.atan2(LISTENER[1] - cy, LISTENER[0] - cx))
        F = Frame(cx, cy, ang)
        m.prism(F.rect(-rd / 2, rd / 2, -rw / 2, rw / 2), z, z + rh, "black_matte", "audio", bevel=0.8, wall="C")
        m.prism(F.rect(rd / 2, rd / 2 + 0.06, -rw / 2 + 0.6, rw / 2 - 0.6), z + 0.7, z + rh - 0.7, "speaker", "audio", wall="C")
        m.box(cx - 1, cx + 1, 0, 1.5, z + 1, z + 3.5, "metal", "audio", wall="C")

    m.comp("router", "Router, network switch and fibre terminal", "Technology", "20 x 10", "design", "Essential (backup) circuit, ventilated cabinet")
    m.box(46, 56, P["room_l"] - 11, P["room_l"] - 3, 12.2, 14.2, "black_matte", "equipment", wall="A")
    m.box(59, 68, P["room_l"] - 10, P["room_l"] - 4, 12.2, 15.2, "black_matte", "equipment", wall="A")
    for x in (47, 49, 51, 60.5, 62.5):
        m.box(x, x + 0.5, P["room_l"] - 11.05, P["room_l"] - 11, 12.8, 13.2, "led_cool", "equipment", wall="A", lg="screen")
    m.box(44.6, 71.4, P["room_l"] - 13, P["room_l"] - 1, 11.5, 12.2, "metal", "cabinetry", wall="A")

    # daylight
    m.comp("daylight", "Window daylight", "Lighting")
    m.light("sky_portal", "daylight", "rect", (54, -3.0, 67), (0, 1, -0.12), 68, 66, 55)
    m.light("sun", "sun", "sun", (20, -80, 150), (0.32, 0.72, -0.62), 1, 1, 1.0)


def build(m):
    workstation_gear(m)
    media(m)
    audio(m)
    camera_lighting(m)
