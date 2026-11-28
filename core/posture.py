"""Workstation postures and the geometry that moves with them.

The desk stays put. What moves: three monitors on wall arms, the keyboard platform, the chair
and the walking pad. Heights for standing and walking come from the user's height.
"""
import math

from .geom import Diag, S2

POSTURES = ["sit", "relaxed", "stand", "walk", "lap"]
NAMES = {"sit": "Sitting", "relaxed": "Relaxed sitting", "stand": "Standing", "walk": "Walking", "lap": "Lapboard"}
PARKED_CHAIR = (68.0, 98.0)          # plan position when the chair is rolled out of the way
PAD_PARK = (0.6, 22.6, 29.0)         # u0, u1, v0 of the walking pad stored under the Wall B wing
PC_BOX = (3.05, 14.25, 59.8, 78.1)    # tower on the Wall B wing: u0, u1, v0, v1
PAD_DEPLOY = 20.0                    # distance of the deployed pad's front end from the corner


def posture(P, mode=None):
    mode = mode or P["posture"]
    h = P["user_height"]
    stand_eye, elbow = 0.936 * h, 0.63 * h
    sc_h = max(P["mon_c_h"], P["mon_s_h"])
    s = dict(mode=mode, name=NAMES[mode], chair_dist=P["chair_dist"], chair_side=P["chair_side"], chair_at="desk",
             eye_h=P["eye_h"], mon_d=P["mon_dist"], mon_z=P["mon_bottom"], kb_state="deployed", pad="parked", figure="seated", floor=0.0)
    if mode == "sit":
        s.update(eye_d=P["chair_dist"] - 1.4, kb_dist=P["chair_dist"] - 12.0, kb_z=25.9)
    elif mode == "relaxed":
        c = P["chair_dist"] + 12
        s.update(chair_dist=c, eye_h=P["eye_h"] - 2.0, eye_d=c - 0.4, mon_d=P["mon_dist"] + 3.0,
                 mon_z=max(31.5, P["mon_bottom"] - 1.0), kb_dist=c - 12.0, kb_z=26.4)
    elif mode == "stand":
        s.update(chair_at="parked", figure="standing", eye_h=stand_eye, eye_d=58.0, mon_z=stand_eye - sc_h + 1.5,
                 kb_dist=47.0, kb_z=elbow - 1.0)
    elif mode == "walk":
        eye = stand_eye + P["pad_h"]
        s.update(chair_at="parked", figure="standing", floor=P["pad_h"], eye_h=eye, eye_d=57.0, mon_z=eye - sc_h + 1.5,
                 kb_dist=46.0, kb_z=elbow + P["pad_h"] - 1.0, pad="deployed")
    else:  # lapboard: platform detached and resting on the chair armrests, arm folded away
        c = P["chair_dist"] + 8
        s.update(chair_dist=c, eye_h=P["eye_h"] - 1.0, eye_d=c - 0.9, kb_state="detached", kb_dist=c - 7.0, kb_z=27.7)
    # screens move out on their arms; the arms alone set how high they can go
    lowest = max(31.5, P["mon_bottom"] - 1.0)
    s["mon_ideal"] = s["mon_z"]
    s["mon_z"] = min(s["mon_z"], lowest + P["arm_travel"])
    s["mon_d"] += P["mon_pull"]
    return s


def monitors(P, st=None):
    """The three screens as plan polygons with their facing normals (room coordinates).

    Pushed back, the side screens lie flat to Walls B and C. As the screens are pulled forward
    the side screens turn further in around the user.
    """
    st = st or posture(P)
    G = Diag(P["room_w"])
    d, z = st["mon_d"], st["mon_z"]
    wc, hc, tc = P["mon_c_w"], P["mon_c_h"], P["mon_c_t"]
    ws, hs, ts = P["mon_s_w"], P["mon_s_h"], P["mon_s_t"]
    zs = z + (hc - hs) / 2
    beta = math.radians(45 + 0.9 * P["mon_pull"])
    gap = 0.4
    origin = G.dl(0, 0)

    def vec(dd, dl):
        x, y = G.dl(dd, dl)
        return (x - origin[0], y - origin[1])

    def mid(a, b):
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)

    centre = dict(id="mon_c", name="MSI MPG 321URX QD-OLED (centre)", w=wc, h=hc, t=tc, z0=z, z1=z + hc,
                  poly=G.rect(d - tc, d, -wc / 2, wc / 2), normal=vec(1, 0),
                  screen=[G.dl(d + 0.04, -wc / 2), G.dl(d + 0.04, wc / 2)], centre=G.dl(d, 0), back=G.dl(d - tc, 0))
    out = {"c": centre}
    for key, sign, label in (("l", -1, "left, Wall B side"), ("r", 1, "right, Wall C side")):
        t = (math.sin(beta), sign * math.cos(beta))            # along the panel, away from the centre screen
        n = (math.cos(beta), -sign * math.sin(beta))           # out of the screen, towards the user
        a = (d + t[0] * gap, sign * wc / 2 + t[1] * gap)
        b = (a[0] + t[0] * ws, a[1] + t[1] * ws)
        ab = (a[0] - n[0] * ts, a[1] - n[1] * ts)
        bb = (b[0] - n[0] * ts, b[1] - n[1] * ts)
        front = lambda p: G.dl(p[0] + n[0] * 0.04, p[1] + n[1] * 0.04)
        screen = [front(b), front(a)] if sign < 0 else [front(a), front(b)]  # viewer's left to right
        out[key] = dict(id=f"mon_{key}", name=f"MSI MAG 325QF E18V ({label})", w=ws, h=hs, t=ts, z0=zs, z1=zs + hs,
                        poly=[G.dl(*a), G.dl(*b), G.dl(*bb), G.dl(*ab)], normal=vec(*n), screen=screen,
                        centre=mid(G.dl(*a), G.dl(*b)), back=mid(G.dl(*ab), G.dl(*bb)))
    W = P["room_w"]
    left, right = out["l"]["poly"], out["r"]["poly"]
    out["wall_gap"] = min(min(W - x for x, _ in left), min(y for _, y in right))
    out["face_u"] = W - out["l"]["centre"][0]
    out["side_start"] = min(y for _, y in left)
    out["side_end"] = max(y for _, y in left)
    out["right_end_u"] = max(W - x for x, _ in right)
    return out


def eye_point(P, st=None):
    st = st or posture(P)
    x, y = Diag(P["room_w"]).dl(st["eye_d"], st["chair_side"])
    return (x, y, st["eye_h"])


def pad_polygon(P, state):
    G = Diag(P["room_w"])
    ln, w = P["pad_len"], P["pad_w"]
    if state == "parked":
        u0, _, v0 = PAD_PARK
        return G.uvrect(u0, u0 + w, v0, v0 + ln)
    return G.rect(PAD_DEPLOY, PAD_DEPLOY + ln, -w / 2, w / 2)


def platform_polygon(P, dist):
    G = Diag(P["room_w"])
    return G.rect(dist - P["kb_d"] / 2, dist + P["kb_d"] / 2, -P["kb_w"] / 2, P["kb_w"] / 2)


def distance(a, b):
    return math.dist(a, b)
