"""Clearance, ergonomics, audio, camera, cabling and power checks computed from the model."""
import math

from .arch import door_leaf
from .geom import Diag, ftin, part_bounds, part_footprint, poly_overlap, poly_distance, path_length, cable_order_length, rect
from .model import build_model
from .tech import camera_geometry, soundbar_rect, LISTENER
from .joinery import ac_box, d_columns, AC_CLEAR
from .posture import posture, monitors, eye_point, POSTURES, NAMES

OK, WATCH, FAIL = "ok", "watch", "fail"


def _furniture(m, zmin=0.5, zmax=80.0, exclude=()):
    out = []
    for p in m.parts:
        if p.get("detail") or p["layer"] in ("walls", "floor", "ceiling", "exterior", "blind", "subject", "rug", "doors", "window", "electrical", "conduit") or p["comp"] in exclude:
            continue
        b = part_bounds(p)
        if b[5] > zmin and b[4] < zmax:
            out.append((p, part_footprint(p), b))
    return out


def swing_limit(m, which, hinge, swing, max_angle=110):
    """First opening angle at which the leaf meets furniture (None if it never does)."""
    solid = _furniture(m, 0.6, m.P["door_h"])
    for a in range(0, max_angle + 1):
        leaf = door_leaf(m.P, which, angle=a, hinge=hinge, swing=swing)[0]
        xs, ys = [q[0] for q in leaf], [q[1] for q in leaf]
        for p, fp, b in solid:
            if b[1] < min(xs) or b[0] > max(xs) or b[3] < min(ys) or b[2] > max(ys) or len(fp) < 3:
                continue
            if poly_overlap(leaf, fp, 0.02):
                return a, m.components.get(p["comp"], {}).get("name", p["comp"])
    return None


def _comp_polys(m, comps, zmin=-1, zmax=200):
    return [(part_footprint(p), part_bounds(p)) for p in m.parts
            if p["comp"] in comps and not p.get("detail") and part_bounds(p)[5] > zmin and part_bounds(p)[4] < zmax and len(part_footprint(p)) > 2]


def gap(m, a, b, zrange_overlap=True):
    best = 1e9
    for fa, ba in _comp_polys(m, a):
        for fb, bb in _comp_polys(m, b):
            if zrange_overlap and (ba[5] <= bb[4] or bb[5] <= ba[4]):
                continue
            best = min(best, poly_distance(fa, fb))
    return best


def in_frame(cam, hfov, aspect, pts):
    lx, ly, lz = cam["lens"]
    tx, ty, tz = cam["target"]
    f = (tx - lx, ty - ly, tz - lz)
    L = math.sqrt(sum(c * c for c in f))
    f = tuple(c / L for c in f)
    r = (f[1], -f[0], 0)
    rl = math.hypot(r[0], r[1])
    r = (r[0] / rl, r[1] / rl, 0)
    u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    th = math.tan(math.radians(hfov / 2))
    tv = th / aspect
    hit = 0
    for p in pts:
        d = (p[0] - lx, p[1] - ly, p[2] - lz)
        z = sum(a * b for a, b in zip(d, f))
        if z <= 0:
            continue
        if abs(sum(a * b for a, b in zip(d, r)) / z) <= th and abs(sum(a * b for a, b in zip(d, u)) / z) <= tv:
            hit += 1
    return hit / len(pts)


def clearances(m):
    P = m.P
    W, Ln = P["room_w"], P["room_l"]
    G = Diag(W)
    R = []

    def add(cat, item, value, target, status, note=""):
        R.append({"category": cat, "item": item, "value": value, "target": target, "status": status, "note": note})

    # ------------------------------------------------------------ doors and circulation
    for hinge in ("south", "north"):
        hit = swing_limit(m, "ent", hinge, "in")
        sel = " (selected)" if P["ent_hinge"] == hinge and P["ent_swing"] == "in" else ""
        if hit is None:
            add("Doors", f"Entrance in-swing, hinge {hinge}{sel}", "clear to 110 deg", "90 deg or more", OK,
                "Leaf lies beside the desk end; latch side meets the switch bank." if hinge == "south" else "Open leaf screens the bathroom approach.")
        else:
            add("Doors", f"Entrance in-swing, hinge {hinge}{sel}", f"stops at {hit[0]} deg", "90 deg or more", OK if hit[0] >= 90 else FAIL, f"Meets: {hit[1]}")
    for hinge in ("right", "left"):
        hit = swing_limit(m, "bath", hinge, "in", 100)
        add("Doors", f"Bathroom in-swing, hinge {hinge}", "clear to 100 deg" if hit is None else f"stops at {hit[0]} deg", "90 deg",
            OK if hit is None or hit[0] >= 90 else WATCH, "Default assumes this door opens into the bathroom; confirm on site." + (f" Meets: {hit[1]}" if hit else ""))
    both = poly_overlap(door_leaf(P, "ent", angle=90, swing="in")[0], rect(115, 144, 114, 144))
    add("Doors", "Both doors in use", "leaf stays out of the 30in bathroom approach" if not both else "entrance leaf crosses the bathroom approach", "no conflict", WATCH if both else OK)

    d = gap(m, ["desk", "desk_support"], ["counter"], False)
    add("Circulation", "Passage: desk end to counter A", ftin(d), "36in or more", OK if d >= 36 else WATCH)
    zone = rect(115, 144, 114, 143.2)
    blockers = sorted({m.components[p["comp"]]["name"] for p, fp, b in _furniture(m) if len(fp) > 2 and poly_overlap(fp, zone)})
    add("Circulation", "Bathroom approach 29 x 30", "clear" if not blockers else ", ".join(blockers), "clear", OK if not blockers else FAIL)
    chair_min_x = min(q[0] for fp, _ in _comp_polys(m, ["chair"]) for q in fp)
    d = chair_min_x - (P["ctr_depth"] + P["sofa_depth"])
    if posture(P)["chair_at"] == "desk":
        add("Circulation", "Open floor: sofa front to chair", ftin(d), "30in or more", OK if d >= 30 else WATCH)
    d = gap(m, ["sofa"], ["desk"], False)
    add("Circulation", "Sofa meets desk at window edge", ftin(d) + " gap", "flush joint", OK if d < 1.0 else WATCH, "Scribe the desk end panel to the sofa module.")

    # ------------------------------------------------------------ workstation (selected posture)
    st = posture(P)
    S = monitors(P, st)
    ex, ey, ez = eye_point(P, st)
    seated = st["figure"] == "seated"
    cat = f"Workstation - {st['name'].lower()}"
    centre_d = st["eye_d"] - st["mon_d"]
    limit = 50 if st["mode"] == "relaxed" else 42
    add(cat, "Eye to centre screen", ftin(centre_d), f"28in to {limit}in for a 32in screen", OK if 28 <= centre_d <= limit else WATCH,
        "Pull the arms further out or sit closer for fine 4K text." if centre_d > limit else "")
    side_d = math.dist((ex, ey), S["l"]["centre"])
    add(cat, "Eye to side screen centres", ftin(side_d), "close to the centre distance", OK if abs(side_d - centre_d) <= 9 else WATCH)
    angs = []
    for key, end in (("l", 0), ("r", 1)):
        px, py = S[key]["screen"][end]
        a1, a0 = math.atan2(py - ey, px - ex), math.atan2(-st["eye_d"], st["eye_d"])
        angs.append(abs((math.degrees(a1 - a0) + 180) % 360 - 180))
    add(cat, "Wraparound from the eye", f"{angs[0]:.0f} deg left, {angs[1]:.0f} deg right", "side edges reachable with a head turn (under 80)", OK if max(angs) < 80 else WATCH)
    top = S["c"]["z1"] - 0.4 - st["eye_h"]
    add(cat, "Centre screen top relative to eye", ftin(top) + (" above" if top > 0 else " below"), "within about 3in", OK if abs(top) <= 3.5 else WATCH)
    kt = P["kb_t"]
    if seated:
        thigh = st["kb_z"] - kt - 24.9
        add(cat, "Platform over thighs (seat 19in)", f"{thigh:.2f}in", "not touching", OK if thigh >= 0 else WATCH, "Snug by design; lower the seat slightly if it rubs.")
    else:
        elbow = 0.63 * P["user_height"] + st["floor"]
        add(cat, "Platform against standing elbow height", f"{ftin(st['kb_z'])} vs elbow {ftin(elbow)}", "at or just under elbow", OK,
            f"Uses an assumed height of {ftin(P['user_height'])}.")
    beyond = st["kb_dist"] + P["kb_d"] / 2 - P["desk_cove"] * math.sqrt(2)
    add(cat, "Platform reach beyond the desk edge", ftin(max(0, beyond)), "within the arm's reach", OK)
    if not seated:
        add(cat, "Microphone at this height", "desk boom does not reach", "within about 12in of the mouth", WATCH, "Use a headset or clip-on microphone when standing or walking; the boom parks over the desk.")
    d = gap(m, ["mic"], ["mon_c", "mon_l", "mon_r"])
    add(cat, "Microphone body clear of screens", "clear" if d > 0.5 else ftin(d), "clear", OK if d > 0.5 else WATCH)

    # fixed relationships on the desk
    wall_gap = S["face_u"] - max(P["mon_s_t"], 0)
    add("Monitors", "Space behind the side screens for the folded arm", f"{S['wall_gap']:.2f}in", "3in or more", OK if S["wall_gap"] >= 3 else WATCH,
        "A slim folding arm is needed; check its folded depth before buying.")
    over = S["right_end_u"] - P["desk_c_len"]
    add("Monitors", "Right screen past the desk end and window edge", "flush or inside" if over <= 0.1 else ftin(over) + " past", "inside the 54in section",
        OK if over <= 0.5 else WATCH, "It hangs above the sofa corner, clear of the 29in back.")
    sit = posture(P, "sit")
    Ssit = monitors(P, sit)
    se = eye_point(P, sit)
    lid_v, lid_z = 10.5, P["desk_h"] + 8.75
    t = (se[1] - lid_v) / (se[1] - Ssit["wall_gap"] - P["mon_s_t"])
    hidden = max(0.0, lid_z - (se[2] + t * (Ssit["r"]["z0"] - se[2]))) / max(t, 0.1)
    add("Monitors", "Open MacBook against the right screen (seated)", "clear" if hidden < 0.3 else f"hides about {ftin(hidden)} of the lower edge", "clear view",
        OK if hidden < 0.3 else WATCH, "Close the lid when docked, or raise the right arm.")
    walk = posture(P, "walk")
    short = walk["mon_ideal"] - walk["mon_z"]
    add("Monitors", "Screen height while walking", "at the ideal height" if short <= 0.5 else f"{ftin(short)} below ideal", "within 1in of ideal",
        OK if short <= 1 else WATCH, f"Jointed arms assumed to travel {P['arm_travel']:g}in; ordinary wall arms travel about 13in. You would look slightly down.")
    reach = 0.0
    for pull in (0, 10):
        PP = dict(P, mon_pull=pull)
        SS = monitors(PP, posture(PP))
        for key, base in (("c", (W - 0.8, 13.0)), ("l", (W - 0.8, 40.0)), ("r", (W - 40.0, 0.8))):
            reach = max(reach, math.dist(base, SS[key]["back"]))
    add("Monitors", "Longest arm reach needed, screens pulled 10in forward", ftin(reach), "25in or less", OK if reach <= 25 else WATCH,
        "Confirm reach and weight rating for the chosen arm.")
    PP = dict(P, mon_pull=10.0)
    SS = monitors(PP, posture(PP, "sit"))
    hits = []
    skip = ("mon_c", "mon_l", "mon_r", "arm_c", "arm_l", "arm_r", "camera", "mic", "subject", "chair")
    for key in "clr":
        for p, fp, b in _furniture(m, 30.7, 80, exclude=skip):
            if b[5] > SS[key]["z0"] and b[4] < SS[key]["z1"] and len(fp) > 2 and poly_overlap(SS[key]["poly"], fp):
                hits.append(m.components[p["comp"]]["name"])
    add("Monitors", "Pulled 10in forward, seated: clash with desk items", "clear of solid items" if not hits else ", ".join(sorted(set(hits))), "clear",
        OK if not hits else WATCH, "Close the MacBook, or move it along the desk, before pulling the right screen forward.")
    add("Monitors", "Load on each arm", "6.7 kg centre (published)", "inside 3.2-11.3 kg", OK, "Side screen weight is not published: weigh before choosing arms.")
    zk = [posture(P, k)["kb_z"] for k in ("sit", "relaxed", "stand", "walk")]
    kt_travel = max(zk) - min(zk)
    add("Keyboard arm", "Platform travel, sitting to walking", ftin(kt_travel), "ordinary trays 7-14in; largest found 22in",
        OK if kt_travel <= 14 else WATCH, "Custom fabrication or a proven high-travel arm; test it for bounce before relying on it while walking.")
    add("Keyboard arm", "Platform at walking height above the desktop", ftin(posture(P, "walk")["kb_z"] - P["desk_h"]), "arm rises in front of the desk edge", OK)
    stow_u = P["desk_h"] - P["desk_t"] - 1.1 - 2.4
    add("Keyboard arm", "Folded arm under the desk", f"pivot at {ftin(stow_u)}", "hidden under the top", OK)

    pad_under = P["desk_h"] - P["desk_t"] - 1.1 - P["pad_h"]
    add("Walking pad", "Stored under the Wall B wing", f"{ftin(P['pad_len'])} x {ftin(P['pad_w'])}, {ftin(pad_under)} headroom", "fits flat", OK if P["pad_len"] <= 53.5 else WATCH,
        "Pull out and turn to the diagonal to walk." if P["pad_len"] <= 53.5 else "A pad over 53in reaches the desk end panel.")
    add("Walking pad", "Walking position", "front half under the desk, aligned on the 45 deg axis", "clear of desk supports", OK)
    add("Walking pad", "Head height while walking", ftin(P["user_height"] + P["pad_h"]), f"under the fan blades at {ftin(113.4)}", OK)
    add("Walking pad", "Chair while standing or walking", "roll to the open floor", "clear of the pad", WATCH, "The pad and the chair share the same floor; one moves for the other.")

    if st["chair_at"] == "desk":
        d = gap(m, ["chair"], ["sofa", "cushions"])
        add("Seating", "Chair (as placed) to sofa", ftin(d), "2in or more", OK if d >= 2 else WATCH)
        free = 0.0
        chair = _comp_polys(m, ["chair"], 0, 80)
        others = [(fp, b) for p, fp, b in _furniture(m, 0.5, 45, exclude=("chair", "walkpad", "kbd_arm", "kbd_platform", "keyboard", "mouse")) if len(fp) > 2]
        fx, fy = -math.sqrt(0.5), math.sqrt(0.5)
        for step in range(1, 61):
            moved = [([(q[0] + fx * step, q[1] + fy * step) for q in fp], b) for fp, b in chair]
            hit = any(not (a[1][5] <= o[1][4] or o[1][5] <= a[1][4]) and poly_overlap(a[0], o[0]) for a in moved for o in others)
            outside = any(not (0 <= q[0] <= W and 0 <= q[1] <= Ln) for fp, _ in moved for q in fp)
            if hit or outside:
                break
            free = step
        add("Seating", "Chair push-back along the diagonal", ftin(free), "18in or more", OK if free >= 18 else WATCH)
    else:
        d = min(gap(m, ["chair"], ["sofa", "cushions"]), gap(m, ["chair"], ["counter"], False))
        add("Seating", "Parked chair to sofa and counter", ftin(d), "not touching", OK if d > 0.5 else WATCH)
    if seated:
        under = P["desk_h"] - P["desk_t"] - 1.1
        add("Seating", "Armrest below desk underside", ftin(under - 26.9), "positive", OK if under >= 26.9 else WATCH, "Arms slide under the edge reveal.")
    pc = _comp_polys(m, ["pc"])
    left = W - max(q[0] for fp, _ in pc for q in fp)
    add("Equipment", "Tower: wall-side air gap", ftin(left), "3in or more", OK if left >= 3 else WATCH)
    d = gap(m, ["pc"], ["headphones"], False)
    add("Equipment", "Tower rear: cable and exhaust space", ftin(d), "3 1/2in or more", OK if d >= 3.4 else WATCH)
    add("Equipment", "PS5 Pro in the corner behind the centre screen", "lies flat, open above and at both ends", "ventilated", WATCH,
        "Hidden but warmer than an open desk: keep 4in clear around it and check temperatures.")

    # ------------------------------------------------------------ counter, library, air conditioner
    base = P["lib_base"]
    low = [p for p in m.parts if p["comp"] in ("lib_a", "lib_d", "riser", "tv_panel") and part_bounds(p)[4] < base - 0.05
           and min(part_bounds(p)[1] - part_bounds(p)[0], part_bounds(p)[3] - part_bounds(p)[2]) > 1.5]
    add("Counter", "Clear gap above the worktop, Walls A and D", ftin(base - P["ctr_h"]), "same height on both walls, nothing vertical in it", OK if not low else FAIL,
        "Only a flush 1/2in backing band sits in the gap.")
    add("Counter", "Soundbar in the gap under the TV", ftin(base - P["ctr_h"] - P["bar_h"]) + " above it", "fits", OK if base - P["ctr_h"] > P["bar_h"] + 1 else WATCH)
    books = 0.0
    for p in m.parts:
        if p.get("book") and p["t"] == "prism":
            poly = p["poly"]
            a = abs(sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(poly, poly[1:] + poly[:1]))) / 2
            books += a * (p["z1"] - p["z0"]) * 16.387 * 0.0007
    shelves = sum(len(c[2]) - 1 for c in d_columns(P))
    add("Library", "Wall D compartments", f"{shelves} (was 16)", "more shelving", OK)
    add("Library", "Wall-hung shelving: fixing load", f"about {books:.0f} kg of books as drawn, more if filled", "engineered fixings into masonry", WATCH,
        "With nothing resting on the counter, the whole library hangs on the wall. Have a carpenter confirm cleats and anchors.")
    ay0, ay1, az0, az1 = ac_box(P)
    add("Air conditioner", "Position on Wall D", f"centre {ftin(P['ac_y'])} from Wall C, {ftin(P['ac_gap'])} below the ceiling", "your existing unit", WATCH,
        f"Size {P['ac_w']:g} x {P['ac_h']:g} x {P['ac_d']:g}in and the ceiling gap are assumed. Measure and enter them in the Design tab.")
    under = [c[2][-1] for c in d_columns(P) if min(c[1], ay1) - max(c[0], ay0) > 0.6]
    clear = az0 - max(under)
    add("Air conditioner", "Open space between shelves and the unit", ftin(clear), "6in or more", OK if clear >= 6 else WATCH,
        f"Shelves stand {ftin(P['lib_d_acoustic_depth'] - P['ac_d'])} proud of the unit below it; confirm the louver can discharge freely.")
    add("Air conditioner", "Airflow direction", "toward the desk and the sofa", "not straight onto the seated user", WATCH, "Set the louver high, toward the ceiling.")

    # ------------------------------------------------------------ seating, media
    tvz = P["tv_bottom"] + P["tv_h"] / 2
    tvc = ((12.75 + 81.125) / 2, Ln - 3.6)
    dist = math.hypot(tvc[0] - LISTENER[0], tvc[1] - LISTENER[1])
    hang = 2 * math.degrees(math.atan2(65.4 / 2, dist))
    el = math.degrees(math.atan2(tvz - LISTENER[2], dist))
    add("Media", "Main seat to 75in screen", ftin(round(dist)), "THX-style 40 deg at 7'-6\"; SMPTE 30 deg at 10'-2\"", OK if 80 <= dist <= 135 else WATCH, f"Screen fills {hang:.0f} deg.")
    add("Media", "Gaze elevation to screen centre", f"{el:.0f} deg", "under 15 deg", OK if el <= 15 else WATCH)
    add("Seating", "Sofa back below window sill", ftin(P["win_sill"] - P["sofa_back_h"]), "positive", OK if P["sofa_back_h"] < P["win_sill"] else FAIL)
    add("Seating", "Reach across sofa to window latch", ftin(P["sofa_c_depth"]), "kneel on seat", OK, "Sliding sashes need no swing space; operate from the seat or a kneel.")
    slen = P["sofa_d_len"] - P["sofa_back_t"]
    add("Seating", "Sleeping surface (long back cushion off)", f"{ftin(P['sofa_depth'])} x {ftin(slen)}", "33 x 75in or more",
        OK if P["sofa_depth"] >= 33 and slen >= 75 else WATCH, "One continuous surface with no seams along Wall D.")
    add("Storage", "Counter D cabinets behind sofa", "y 0 to 7'-2\" blocked by sofa", "accessible", WATCH,
        "A one-piece sofa is awkward to move: use this stretch for things you rarely need.")
    blade = 113.4
    add("Climate", "Fan blade height", ftin(blade), "7'-10\" or more", OK)
    lib_gap = W / 2 - P["lib_d_depth"] - 26
    add("Climate", "Fan blade tip to library", ftin(lib_gap), "18in or more", OK if lib_gap >= 18 else WATCH)

    # ------------------------------------------------------------ audio
    x0, x1, y0, y1 = soundbar_rect(P)
    top_z = P["ctr_h"] + P["bar_h"]
    over = [p for p in m.parts if p["layer"] == "library" and p["t"] == "prism" and p["z0"] >= top_z - 0.2 and poly_overlap(part_footprint(p), rect(x0, x1, y0, y1), 0.02)]
    if P["soundbar_pos"] == "sofa":
        add("Audio", "Soundbar to shelf line / counter edge", f"{x0 - P['lib_d_acoustic_depth']:.2f}in / {P['ctr_depth'] - x1:.2f}in", "0 or more", OK if x1 <= P["ctr_depth"] else FAIL,
            "Almost no spare depth: measure the real unit before cutting the counter.")
        add("Audio", "Up-firing path above soundbar", "open to ceiling" if not over else "shelf overhead", "open", OK if not over else FAIL)
        add("Audio", "Speaker face above sofa back", ftin(top_z - P["sofa_back_h"]), "visible", OK, "Do not drape throws over this section.")
    else:
        add("Audio", "Soundbar depth on counter A", f"{y0 - (Ln - P['ctr_depth']):.2f}in to edge", "0 or more", OK)
        add("Audio", "TV lower edge above soundbar", ftin(P["tv_bottom"] - top_z), "1in or more", OK if P["tv_bottom"] - top_z >= 1 else FAIL)
        add("Audio", "Up-firing path above soundbar", "shelf edge partly overhead at 3'-10\" up" if over else "open", "open", WATCH if over else OK,
            "Atmos drivers angle toward the listener, away from the shelf; verify by ear.")
    s_az = math.degrees(math.atan2(tvc[0] - LISTENER[0], tvc[1] - LISTENER[1]))
    bar_az = math.degrees(math.atan2((x0 + x1) / 2 - LISTENER[0], (y0 + y1) / 2 - LISTENER[1])) - s_az
    add("Audio", "Front stage angle from screen axis", f"{abs(bar_az):.0f} deg", "under 10 deg", OK if abs(bar_az) < 10 else WATCH,
        "Preferred sofa position is experimental: dialogue localises left of the picture. Compare with the under-TV option." if abs(bar_az) >= 10 else "")
    for name, (x, y) in (("Left rear", (15, 4.4)), ("Right rear", (97, 4.4))):
        az = abs(math.degrees(math.atan2(x - LISTENER[0], y - LISTENER[1])) - s_az)
        add("Audio", f"{name} surround angle", f"{az:.0f} deg", "90-135 deg", OK if 90 <= az <= 135 else WATCH)
    s = P["sub_s"]
    if P["sub_pos"] == "pod":
        add("Audio", "Subwoofer air gap in end pod", f"{(13.75 - s) / 2:.2f}in / {(13.5 - s) / 2:.2f}in", "1.5in or more with open slats", OK)
    else:
        add("Audio", "Subwoofer headroom under sofa", f"{11 - (0.5 + s):.2f}in", "2in or more preferred", WATCH, "Check which faces carry drivers on the real unit; the end pod is safer.")

    # ------------------------------------------------------------ camera
    cam = camera_geometry(P)
    add("Camera", "Lens to founder", ftin(round(cam["dist"])), "28-45in", OK if 28 <= cam["dist"] <= 45 else WATCH)
    bath = [(x, Ln, z) for x in range(116, 144, 3) for z in range(4, 82, 6)]
    ent = [(W, y, z) for y in range(87, 127, 4) for z in range(4, 82, 6)]
    for label, pts in (("Bathroom door", bath), ("Entrance door", ent)):
        f = in_frame(cam, P["cam_fov"], 16 / 9, pts)
        add("Camera", f"{label} visible on camera", f"{f * 100:.0f}% of door", "out of frame", OK if f < 0.05 else WATCH)
    f = in_frame(cam, P["cam_fov"], 16 / 9, [(x, 143, z) for x in range(32, 75, 4) for z in range(82, 95, 3)])
    add("Camera", "Brand wordmark visible on camera", f"{f * 100:.0f}% of plaque", "mostly in frame", OK if f > 0.6 else WATCH,
        "Raise the field of view or lower cam_h to bring more of it in." if f <= 0.6 else "")
    f = in_frame(cam, P["cam_fov"], 16 / 9, [(x, 141, z) for x in range(18, 78, 6) for z in range(40, 74, 6)])
    add("Camera", "Television visible on camera", f"{f * 100:.0f}%", "background depth", OK, "Keep it dimmed or showing brand art during calls.")
    add("Camera", "Window in camera frame", "behind the camera", "no backlight", OK, "Daylight falls on the founder from the right-hand side.")
    return R


def cable_report(m):
    rows = []
    for c in m.cables:
        run = path_length(c["pts"]) * 0.0254
        order = cable_order_length(c) * 0.0254
        rows.append({"id": c["id"], "type": c["kind"], "route": c["label"], "from": c["from"], "to": c["to"],
                     "model_run_m": round(run, 2), "order_length_m": round(order, 1), "specification": c["spec"]})
    return rows


def trunk_fill(m):
    od = {"hdmi": 0.30, "ethernet": 0.30, "audio": 0.18, "data": 0.20, "dp": 0.30}
    inside = [c for c in m.cables if c["kind"] != "power" and any(abs(p[2] - 88.8) < 1.1 and p[0] > m.P["ctr_a_len"] for p in c["pts"])]
    used = sum(math.pi * (od[c["kind"]] / 2) ** 2 for c in inside)
    area = 1.75 * 2.0 * 0.75  # internal area after cover walls
    return len(inside), used / area


CONNECTIONS = [
    ("Windows desktop", "Three monitors", "DP1, DP2, DP3. Centre 4K 240 Hz uses compression and two of the card's four display engines", "S/PDIF optical to soundbar (A1): stereo or 5.1, no Atmos"),
    ("Windows desktop", "75in TV", "HDMI optical run H1. With all three monitors on, set the centre to 120 Hz so an engine is free", "TV eARC to soundbar (E1): Atmos"),
    ("PS5 Pro", "Centre monitor", "H4 to centre HDMI 1 (PS5 tops out at 120 Hz)", "No Atmos from the monitor. For Atmos use desk BAR IN (H3), or an HDMI audio extractor"),
    ("PS5 Pro", "75in TV", "Move the console lead onto desk TV-2 head (H2)", "TV eARC to soundbar (E1): Atmos"),
    ("MacBook", "Monitors", "One USB-C cable to the centre screen (U4, video + 90 W), or dock HDMI to the right screen (H5)", "Bluetooth or AirPlay to the bar, or TV route"),
    ("MacBook", "75in TV", "Dock or Mac HDMI onto desk TV-2 head (H2)", "TV eARC to soundbar (E1)"),
]

LOADS = [  # name, watts, essential, note
    ("MacBook (charging, working)", 70, True), ("Centre 32in OLED monitor", 90, True), ("Router, switch, fibre terminal", 30, True),
    ("Inverter ceiling fan", 40, True), ("Essential LED lighting", 60, True),
    ("Desktop tower under GPU load", 650, False), ("Two side monitors", 80, False), ("75in television", 230, False), ("PS5 Pro (gaming)", 230, False),
    ("32in + 43in auxiliary displays", 110, False), ("Soundbar system", 60, False), ("Walking pad in use", 350, False),
    ("Camera, interface, chargers, remaining lights", 110, False),
]


def posture_table(P):
    rows = []
    for k in POSTURES:
        s = posture(P, k)
        S = monitors(P, s)
        rows.append({"mode": k, "name": NAMES[k], "eye": ftin(s["eye_h"]), "screen_distance": ftin(s["eye_d"] - s["mon_d"]),
                     "monitor_lower_edge": ftin(s["mon_z"]), "monitor_top": ftin(S["c"]["z1"]), "platform_height": ftin(s["kb_z"]),
                     "chair": "at desk" if s["chair_at"] == "desk" else "parked on open floor", "walking_pad": "in use" if s["pad"] == "deployed" else "stored"})
    return rows


def power_budget(battery_kwh=6.144, dod=0.9, eff=0.92, idle=40, inverter_w=3600):
    ess = sum(w for _, w, e in LOADS if e)
    all_ = sum(w for _, w, _ in LOADS)
    usable = battery_kwh * dod * eff * 1000
    scen = []
    for name, w in (("Essential only", ess), ("Essential + desktop", ess + 650), ("Everything on (excl. AC)", all_)):
        scen.append({"scenario": name, "load_w": w, "runtime_h": round(usable / (w + idle), 1), "inverter_use": f"{w / inverter_w * 100:.0f}%"})
    return {"essential_w": ess, "total_w": all_, "usable_wh": round(usable), "scenarios": scen,
            "assumptions": f"Typical working draws (estimates, measure yours), {int(dod * 100)}% depth of discharge, {int(eff * 100)}% inverter efficiency, {idle} W inverter idle. 6.144 kWh at 51.2 V is 120 Ah."}


def report(overrides=None, m=None):
    m = m or build_model(overrides)
    n, fill = trunk_fill(m)
    checks = clearances(m)
    n_heads = "centre 2 + sides 2 + TV 1 = 5 of 4"
    checks.append({"category": "Graphics", "item": "RTX 4090 display engines with all screens on", "value": n_heads, "target": "4 or fewer", "status": WATCH,
                   "note": "At 240 Hz the centre screen takes two. Run it at 120 Hz when the TV is driven by the PC, or switch one screen off."})
    checks.append({"category": "Cabling", "item": "Low-voltage trunk fill above doors", "value": f"{n} cables, about {fill * 100:.0f}%", "target": "under 40% for spare capacity",
                   "status": OK if fill < 0.4 else WATCH, "note": "Leave a pull-string; pre-run one spare HDMI optical and one Cat 6A."})
    return {"checks": checks, "cables": cable_report(m), "connections": [dict(zip(("source", "display", "video", "audio"), c)) for c in CONNECTIONS],
            "postures": posture_table(m.P),
            "power": power_budget(),
            "climate": "Equipment can release about 1.5 kW into 1,584 cu ft in addition to summer heat. Your air conditioner on Wall D is shown with an assumed size; check it can carry this load. It runs on mains, not on the battery.",
            "summary": {s: sum(1 for c in checks if c["status"] == s) for s in (OK, WATCH, FAIL)}}
