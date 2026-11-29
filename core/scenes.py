"""Lighting presets and named camera views shared by the viewer and the renderer.

Each group entry is (intensity multiplier, colour temperature in K or "#rrggbb").
"""
from .tech import camera_geometry, LISTENER
from .geom import Diag
from .posture import posture

GROUPS = ["daylight", "sun", "cove", "down", "library", "under_counter", "under_desk", "desk_bias", "bias", "bias_tv",
          "key", "fill", "rim", "reading", "pc", "band", "screen", "brand"]


def _preset(name, note, exposure, sky, blind, tv, **g):
    groups = {k: [0.0, 3000] for k in GROUPS}
    groups.update({"pc": [0.6, "#4fd8ff"], "screen": [1.0, 6500], "brand": [0.6, 4000]})
    for k, v in g.items():
        groups[k] = list(v)
    return {"name": name, "note": note, "exposure": exposure, "sky": sky, "blind": blind, "tv": tv, "groups": groups}


PRESETS = {
    "day": _preset("Daytime productivity", "Window as the main source, neutral 4500 K support", -0.1, ["#cfe3f7", 3.2], 0.0, "scr_tv",
                   daylight=(1.0, 6200), sun=(1.0, 5400), cove=(0.25, 4500), down=(0.35, 4500), library=(0.35, 3200), key=(0.15, 5000), band=(0.2, 6000), screen=(1.0, 6500)),
    "deepwork": _preset("Evening deep work", "Low glare: bias light, warm shelves, dim room light", 0.8, ["#1b2745", 0.35], 0.35, "scr_tv",
                        daylight=(0.05, 9000), cove=(0.6, 2700), down=(0.18, 2700), library=(0.75, 2700), under_counter=(0.5, 2700), under_desk=(0.5, 2700),
                        desk_bias=(0.9, 3000), bias=(0.8, 3400), bias_tv=(0.35, 3000), key=(0.12, 3500), pc=(0.7, "#4fd8ff"), band=(0.25, "#8fb4ff"), screen=(0.85, 6000)),
    "meeting": _preset("Professional client meeting", "Even, warm-neutral light with soft key and fill", 0.35, ["#a8bdd6", 1.1], 0.25, "scr_tv",
                       daylight=(0.35, 5600), cove=(0.9, 3500), down=(0.9, 3500), library=(0.85, 3000), under_counter=(0.4, 3000), under_desk=(0.2, 3000),
                       bias_tv=(0.4, 3500), key=(0.65, 4300), fill=(0.6, 4300), rim=(0.35, 4000), band=(0.2, 5000), screen=(0.85, 6500), brand=(0.8, 4000)),
    "recording": _preset("Cinematic content recording", "Blind down; key / fill 3:1, warm rim, practicals in background", 0.75, ["#101827", 0.15], 1.0, "scr_tv",
                         cove=(0.3, 2700), library=(1.15, 2600), under_counter=(0.5, 2400), key=(1.0, 4300), fill=(0.35, 4300), rim=(0.9, 3400),
                         bias_tv=(0.7, 2500), desk_bias=(0.35, 2600), screen=(0.55, 5500), brand=(0.9, 3500), pc=(0.3, "#4fd8ff")),
    "gaming": _preset("Gaming", "Cool-to-magenta accents, bias behind both displays", 1.0, ["#101b3c", 0.25], 1.0, "scr_tv_game",
                      cove=(0.55, "#3a4cff"), library=(0.55, "#8a45ff"), under_counter=(0.9, "#18c8ff"), under_desk=(1.0, "#c13bff"), desk_bias=(1.2, "#2fb7ff"),
                      bias=(1.0, "#b03cff"), bias_tv=(1.2, "#3a6bff"), pc=(1.3, "#35e2ff"), band=(0.8, "#35a9ff"), key=(0.08, 4000), screen=(1.15, 7000)),
    "movie": _preset("Movie viewing", "Blind down, bias light only, no reflections on the screen", 1.15, ["#070b14", 0.05], 1.0, "scr_tv_movie",
                     cove=(0.07, 2200), library=(0.18, 2200), under_counter=(0.18, 2200), under_desk=(0.12, 2200), bias_tv=(0.8, 2700), pc=(0.12, "#2a6a80"),
                     screen=(1.0, 6000), brand=(0.1, 2500)),
    "reading": _preset("Reading", "Task light over the sofa, soft ceiling fill", 0.75, ["#30405f", 0.4], 0.5, "scr_tv",
                       cove=(0.75, 3000), down=(0.35, 3000), library=(0.8, 2700), reading=(1.3, 3200), under_counter=(0.25, 2700), screen=(0.25, 5000), brand=(0.35, 3000)),
    "relax": _preset("Relaxation", "Very warm indirect light only", 0.8, ["#2a2038", 0.2], 0.65, "scr_tv_movie",
                     cove=(0.5, 2200), library=(0.55, 2200), under_counter=(0.7, 2200), under_desk=(0.55, 2200), desk_bias=(0.35, 2200), reading=(0.2, 2200),
                     bias_tv=(0.3, 2200), pc=(0.15, "#ff9a4a"), screen=(0.3, 4500), brand=(0.25, 2400)),
}


def views(P):
    W, L = P["room_w"], P["room_l"]
    cam = camera_geometry(P)
    eye = P["eye_h"]
    face = cam["face"]
    V = []

    def v(vid, name, pos, target, hfov, preset, hide=(), aperture=0, ortho=None, aspect=1.5, ev=0.0):
        V.append({"id": vid, "name": name, "pos": [round(c, 2) for c in pos], "target": [round(c, 2) for c in target], "hfov": hfov,
                  "preset": preset, "hide": list(hide), "aperture": aperture, "ortho": ortho, "aspect": aspect, "ev": ev})

    v("01_isometric", "Full room isometric cutaway", (400, -240, 348), (68, 76, 52), 30, "meeting",
      ["wall:B", "wall:C", "layer:ceiling", "layer:exterior", "layer:blind", "layer:window", "layer:subject", "layer:fan", "layer:lamps"], ortho=270, aspect=1.2, ev=0.3)
    v("02_entrance", "View from the room entrance", (142.0, 112, 63), (46, 40, 36), 94, "meeting", ["door:ent", "layer:subject"])
    v("03_chair", "View from the workstation chair", (face[0] - 6.0, face[1] + 6.0, eye + 7.0), (W - 20, 20, eye - 17), 94, "deepwork", ["layer:subject"])
    v("04_founder_camera", "Founder camera (what a client sees)", cam["lens"], cam["target"], P["cam_fov"], "recording",
      ["part:campart"], aperture=2.0, aspect=16 / 9, ev=0.3)
    v("05_sofa", "View from the main sofa seat", (LISTENER[0], LISTENER[1] - 3.5, LISTENER[2] + 3), (50, L, 50), 80, "reading", ["layer:subject"], ev=1.2)
    v("06_cinema", "Cinema atmosphere", (80, 20, 60), (30, 128, 44), 82, "movie", ["layer:subject"], ev=0.2)
    v("07_gaming", "Gaming atmosphere", (54, 112, 66), (122, 24, 36), 76, "gaming", ["layer:subject"])
    v("08_daytime", "Daytime architectural atmosphere", (134, 135, 90), (46, 32, 30), 88, "day", ["door:ent", "layer:subject"])
    v("09_evening", "Evening executive atmosphere", (136, 42, 68), (22, 112, 46), 84, "meeting", ["layer:subject"])
    v("10_workstation", "Detailed workstation", (68, 68, 68), (126, 22, 36), 70, "deepwork", ["layer:subject", "layer:seating"], aperture=2.8, ev=0.25)
    v("11_library", "Detailed library", (96, 52, 64), (18, 120, 66), 70, "meeting", ["layer:subject"], ev=-0.15)
    # close-ups for judging object detail
    G = Diag(W)

    def at(d, l, z):
        return G.dl(d, l) + (z,)

    def wing(u, vv, z):
        return G.uv(u, vv) + (z,)

    clear = ["layer:subject", "layer:seating"]
    v("14_screens", "Close-up: MSI screens and desk", at(62, 8, 55), at(20, -1, 36.5), 62, "meeting", clear, ev=0.35)
    v("15_arms", "Close-up: screen backs and arms", (176, -34, 66), at(25, 0, 40), 46, "meeting", clear + ["wall:B", "wall:C", "layer:exterior", "layer:window", "layer:blind", "layer:lamps"], ev=0.6)
    screens = [f"comp:{c}" for c in ("mon_c", "mon_l", "mon_r", "arm_c", "arm_l", "arm_r", "camera", "mon_glow")]
    v("16_ps5", "Close-up: PlayStation 5 Pro (screens hidden)", at(36, 5, 45), at(13, 0, 31.5), 34, "meeting", clear + screens + ["comp:mic"], ev=0.5)
    v("17_macbook", "Close-up: MacBook and dock", wing(54, 34, 46), wing(46, 14, 32.5), 46, "meeting", clear, ev=0.35)
    v("18_pc", "Close-up: workstation tower", wing(40, 48, 52), wing(9, 69, 39), 46, "meeting", clear + ["comp:mic"], ev=0.35)
    v("19_desk_end", "Close-up: controllers, interface and headphones", wing(46, 66, 49), wing(17, 78, 33), 44, "meeting", clear + ["comp:mic"], ev=0.35)
    v("20_keyboard", "Close-up: keyboard, mouse and desk mat", at(66, -3, 48), at(46, 0, 28), 56, "meeting", clear, ev=0.35)
    v("21_plant", "Close-up: floor plant", (121, 94, 53), (106.2, 137, 30.5), 50, "day", ["layer:subject", "door:ent"], aspect=0.8, ev=0.3)
    v("22_phone", "Close-up: iPhone on its stand", wing(36, 45, 42), wing(18.6, 53.6, 33.4), 30, "meeting", clear + ["comp:mic"], ev=0.35)
    mode = posture(P)["mode"]
    if mode == "stand":
        v("12_standing", "Standing at the workstation", (56, 28, 69), (116, 42, 46), 80, "meeting", [], ev=0.15)
    if mode == "walk":
        v("13_walking", "Walking at the workstation", (52, 22, 73), (116, 44, 41), 82, "day", [], ev=0.15)
    return V
