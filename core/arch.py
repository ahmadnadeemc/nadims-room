"""Shell of the room: walls, floor, ceiling, doors, window, ceiling features, wall linings."""
import math

from .geom import rect
from .joinery import ac_box


def door_leaf(P, which, angle=None, hinge=None, swing=None):
    """Plan polygon of a door leaf plus (hinge point, leaf direction, thickness normal)."""
    t = P["leaf_t"]
    if which == "ent":
        hinge = hinge or P["ent_hinge"]
        swing = swing or P["ent_swing"]
        a = math.radians(P["ent_angle"] if angle is None else angle)
        W, T = P["room_w"], P["wall_t"]
        y0 = P["room_l"] - P["ent_from_a"] - P["ent_w"]
        yh = y0 if hinge == "south" else y0 + P["ent_w"]
        s = 1 if hinge == "south" else -1
        if swing == "in":
            H, d, n = (W, yh), (-math.sin(a), s * math.cos(a)), (math.cos(a), s * math.sin(a))
        else:
            H, d, n = (W + T, yh), (math.sin(a), s * math.cos(a)), (-math.cos(a), s * math.sin(a))
        L = P["ent_w"]
    else:
        hinge = hinge or P["bath_hinge"]
        swing = swing or P["bath_swing"]
        a = math.radians(P["bath_angle"] if angle is None else angle)
        L, T = P["bath_w"], P["wall_t"]
        xh = P["bath_x0"] + L if hinge == "right" else P["bath_x0"]
        s = -1 if hinge == "right" else 1
        if swing == "out":
            H, d, n = (xh, P["room_l"] + T), (s * math.cos(a), math.sin(a)), (-s * math.sin(a), -math.cos(a))
            n = (s * math.sin(a), -math.cos(a))
        else:
            H, d, n = (xh, P["room_l"]), (s * math.cos(a), -math.sin(a)), (s * math.sin(a), math.cos(a))
    poly = [H, (H[0] + d[0] * L, H[1] + d[1] * L), (H[0] + d[0] * L + n[0] * t, H[1] + d[1] * L + n[1] * t), (H[0] + n[0] * t, H[1] + n[1] * t)]
    return poly, H, d, n, L


def build(m):
    P = m.P
    W, L, H, T = P["room_w"], P["room_l"], P["room_h"], P["wall_t"]
    DH = P["door_h"]
    bx0, bx1 = P["bath_x0"], P["bath_x0"] + P["bath_w"]
    ey1 = L - P["ent_from_a"]
    ey0 = ey1 - P["ent_w"]
    wx0, wx1 = P["win_from_d"], P["win_from_d"] + P["win_w"]
    sill, head = P["win_sill"], P["win_sill"] + P["win_h"]

    m.comp("floor", "Floor - wide-plank engineered timber", "Architecture", f"{W} x {L}", "measured")
    m.box(0, W, 0, L, -1, 0, "floor", "floor")
    m.comp("ceiling", "Ceiling", "Architecture", f"height {H}", "measured")
    m.box(0, W, 0, L, H, H + 1, "ceiling", "ceiling")

    def wall(wid, x0, x1, y0, y1, z0, z1):
        m.box(x0, x1, y0, y1, z0, z1, "wall", "walls", wall=wid)

    m.comp("wall_a", "Wall A (north)", "Architecture", f"{W} x {H}", "measured")
    wall("A", -T, bx0, L, L + T, 0, H)
    wall("A", bx0, bx1, L, L + T, DH, H)
    wall("A", bx1, W + T, L, L + T, 0, H)
    m.comp("wall_b", "Wall B (east)", "Architecture", f"{L} x {H}", "measured")
    wall("B", W, W + T, -T, ey0, 0, H)
    wall("B", W, W + T, ey0, ey1, DH, H)
    wall("B", W, W + T, ey1, L, 0, H)
    m.comp("wall_c", "Wall C (south)", "Architecture", f"{W} x {H}", "measured")
    wall("C", -T, wx0, -T, 0, 0, H)
    wall("C", wx0, wx1, -T, 0, 0, sill)
    wall("C", wx0, wx1, -T, 0, head, H)
    wall("C", wx1, W, -T, 0, 0, H)
    m.comp("wall_d", "Wall D (west)", "Architecture", f"{L} x {H}", "measured")
    wall("D", -T, 0, 0, L, 0, H)

    # -------------------------------------------------------------- doors
    cw, ct = P["casing_w"], P["casing_t"]
    for key, label, width in (("ent", "Entrance door", P["ent_w"]), ("bath", "Bathroom door", P["bath_w"])):
        m.comp(f"door_{key}", label, "Doors", f"{width} x {DH}", "measured")
        poly, Hp, d, n, Ln = door_leaf(P, key)
        wid = "B" if key == "ent" else "A"
        m.prism(poly, 0.35, DH - 0.15, "timber_dark", "doors", wall=wid, door=key)
        # lever handle on both faces
        for side in (-1.1, P["leaf_t"] + 0.3):
            q = [(Hp[0] + d[0] * s + n[0] * o, Hp[1] + d[1] * s + n[1] * o)
                 for s, o in ((Ln - 7.5, side), (Ln - 2.5, side), (Ln - 2.5, side + 0.8), (Ln - 7.5, side + 0.8))]
            m.prism(q, 39.5, 40.4, "brass", "doors", wall=wid, door=key)
    m.comp("casing", "Door casings", "Doors", f"{cw} wide", "design")
    for y0, y1 in ((ey0 - cw, ey0), (ey1, ey1 + cw)):
        m.box(W - ct, W, y0, y1, 0, DH + cw, "graphite", "doors", wall="B")
    m.box(W - ct, W, ey0, ey1, DH, DH + cw, "graphite", "doors", wall="B")
    m.box(bx0 - cw, bx0, L - ct, L, 0, DH + cw, "graphite", "doors", wall="A")
    m.box(bx0, bx1, L - ct, L, DH, DH + cw, "graphite", "doors", wall="A")

    # -------------------------------------------------------------- window
    m.comp("window", "Sliding window (two sashes)", "Window", f"{P['win_w']} x {P['win_h']}, sill {sill}", "measured")
    mid = (wx0 + wx1) / 2
    for x0, x1, z0, z1 in ((wx0, wx1, sill, sill + 2), (wx0, wx1, head - 2, head), (wx0, wx0 + 2, sill + 2, head - 2),
                           (wx1 - 2, wx1, sill + 2, head - 2)):
        m.box(x0, x1, -4.6, -2.4, z0, z1, "metal", "window", wall="C")
    m.box(mid - 1.2, mid + 0.4, -4.4, -3.4, sill + 2, head - 2, "metal", "window", wall="C")
    m.box(mid - 0.4, mid + 1.2, -3.3, -2.5, sill + 2, head - 2, "metal", "window", wall="C")
    m.box(wx0 + 2, mid - 1.2, -4.0, -3.8, sill + 2, head - 2, "glass", "window", wall="C")
    m.box(mid + 1.2, wx1 - 2, -3.0, -2.8, sill + 2, head - 2, "glass", "window", wall="C")
    m.box(wx0 - 0.5, wx1 + 0.5, -T, 0.6, sill - 0.9, sill, "stone", "window", wall="C")
    m.comp("blind", "Recessed blackout roller blind", "Window", f"{P['win_w']} wide", "design")
    m.box(wx0 + 0.3, wx1 - 0.3, -2.3, -0.2, head - 2.6, head, "graphite", "window", wall="C")
    m.box(wx0 + 0.6, wx1 - 0.6, -1.4, -1.25, sill + 0.1, head - 2.6, "blind", "blind", wall="C", blind=True)
    m.comp("exterior", "Sky backdrop", "Exterior")
    m.quad([(150, -42, -20), (-40, -42, -20), (-40, -42, 170), (150, -42, 170)], "sky", "exterior")

    # the ceiling is plain, with the fan only. A soft placeholder stands in for room light until
    # the lighting is designed; it has no fitting in the model.
    m.comp("room_light", "General room light (placeholder, no fitting)", "Lighting", "", "assumed", "To be designed")
    for i, x in enumerate((30, 114)):
        m.light(f"room{i + 1}", "cove", "rect", (x, 72, H - 0.6), (0, 0, -1), 26, 70, 34)

    m.comp("fan", "Inverter ceiling fan, 52in sweep", "Climate", "blade plane 9'-5\"", "design", "Essential (backup) circuit")
    cx, cy = W / 2, L / 2
    m.cyl(cx, cy, 3, H - 1.6, H, "metal", "fan")
    m.cyl(cx, cy, 0.6, 117, H - 1.6, "metal", "fan", n=12)
    m.cyl(cx, cy, 5.6, 112.4, 117, "graphite", "fan", n=32)
    for k in range(3):
        a = math.radians(95 + 120 * k)
        f, r = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        poly = [(cx + f[0] * s + r[0] * o, cy + f[1] * s + r[1] * o) for s, o in ((5, -1.6), (14, -2.9), (25.4, -2.4), (26, 0.4), (24, 2.4), (12, 2.3), (5, 1.4))]
        m.prism(poly, 113.4, 113.9, "timber_dark", "fan")

    # -------------------------------------------------------------- linings, rug, wall hardware
    ay0, ay1, az0, az1 = ac_box(P)
    m.comp("ac","Existing split AC indoor unit (centre of Wall D)", "Climate", f"{P['ac_w']:g} w x {P['ac_h']:g} h x {P['ac_d']:g} d, {P['ac_gap']:g} below ceiling", "assumed",
           "Position from the owner; size and ceiling gap are placeholders until measured")
    d = P["ac_d"]
    m.box(0, d, ay0, ay1, az0, az1, "white", "climate", wall="D", bevel=1.6)
    m.box(d, d + 0.1, ay0 + 2, ay1 - 2, az0 + 0.9, az0 + 2.1, "black_matte", "climate", wall="D")
    m.box(d, d + 0.08, ay1 - 7, ay1 - 4, az0 + 4, az0 + 4.7, "led_cool", "climate", wall="D", lg="screen")

    m.comp("rug", "Low-pile wool rug", "Furnishing", "30 x 58", "design")
    m.box(55, 85, 60, 118, 0, 0.35, "rug", "rug")

    m.comp("switches", "Switch bank at latch side", "Electrical", "4 x 4 1/2", "design")
    m.box(W - 0.35, W, ey1 + 4, ey1 + 8, 45, 49.5, "metal", "electrical", wall="B")
    for k in range(3):
        m.box(W - 0.5, W - 0.35, ey1 + 4.5 + k * 1.15, ey1 + 5.3 + k * 1.15, 45.8, 48.7, "brass", "electrical", wall="B")
    m.comp("db", "Room distribution board (essential + normal circuits)", "Electrical", "10 x 14", "design", "Fed from inverter / utility area")
    m.box(W - 0.9, W, ey1 + 5, ey1 + 15, 58, 72, "graphite", "electrical", wall="B")
    m.box(W - 1.0, W - 0.9, ey1 + 6, ey1 + 14, 69, 70.2, "led_cyan", "electrical", wall="B", lg="screen")
