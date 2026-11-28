"""Authoritative design parameters. All lengths are INCHES.

Origin = Wall C / Wall D corner on the finished floor.
+X east (toward Wall B), +Y north (toward Wall A), +Z up.

status:
  measured  existing architecture, as given for the real room (verify on site)
  brief     proposed dimension specified in the project brief
  design    proposed by this design, free to change
  product   published product size (confirm against the exact SKU)
  assumed   placeholder until measured; replace with the real figure
"""

PARAMS = {}


def _p(group, key, value, status, label):
    PARAMS[key] = {"v": value, "status": status, "label": label, "group": group}


# ---------------------------------------------------------------- architecture
_p("Room", "room_w", 144, "measured", "Internal width (Wall D to Wall B)")
_p("Room", "room_l", 144, "measured", "Internal length (Wall C to Wall A)")
_p("Room", "room_h", 132, "measured", "Ceiling height")
_p("Room", "wall_t", 6, "design", "Drawn wall thickness (outside the room)")
_p("Doors", "bath_x0", 115, "measured", "Wall A: Wall D corner to bathroom door")
_p("Doors", "bath_w", 29, "measured", "Bathroom door width")
_p("Doors", "door_h", 82, "measured", "Door height (both doors)")
_p("Doors", "ent_from_a", 17, "measured", "Wall B: Wall A corner to entrance")
_p("Doors", "ent_w", 41, "measured", "Entrance door width")
_p("Doors", "leaf_t", 1.6, "design", "Door leaf thickness")
_p("Doors", "casing_w", 2.5, "design", "Door casing face width")
_p("Doors", "casing_t", 0.75, "design", "Door casing projection")
_p("Window", "win_from_d", 18, "measured", "Wall C: Wall D corner to window")
_p("Window", "win_w", 72, "measured", "Window width")
_p("Window", "win_h", 72, "measured", "Window height")
_p("Window", "win_sill", 31, "measured", "Sill height above finished floor")

# ---------------------------------------------------------------- joinery
_p("Counter", "ctr_a_len", 101, "brief", "Wall A counter length")
_p("Counter", "ctr_d_len", 144, "brief", "Wall D counter length")
_p("Counter", "ctr_depth", 16, "brief", "Counter depth")
_p("Counter", "ctr_h", 30, "brief", "Finished worktop height")
_p("Counter", "ctr_top_t", 1.25, "design", "Worktop thickness")
_p("Library", "lib_top", 121, "brief", "Top of upper library")
_p("Library", "lib_a_depth", 12, "brief", "Wall A shelf depth")
_p("Library", "lib_d_depth", 12, "brief", "Wall D shelf depth")
_p("Library", "lib_a_acoustic_depth", 10, "design", "Wall A shelf depth above the soundbar (77in and up)")
_p("Library", "lib_d_acoustic_depth", 10, "design", "Wall D shelf depth over the soundbar bay")
_p("Library", "board_t", 0.75, "design", "Shelf board thickness")
_p("Library", "lib_base", 37, "design", "Underside of the upper joinery: clear gap above the counter")

# ---------------------------------------------------------------- existing air conditioner
_p("Air conditioner", "ac_y", 72, "measured", "AC centre along Wall D (centre of wall)")
_p("Air conditioner", "ac_w", 39, "assumed", "AC indoor unit width")
_p("Air conditioner", "ac_h", 12, "assumed", "AC indoor unit height")
_p("Air conditioner", "ac_d", 9, "assumed", "AC indoor unit depth")
_p("Air conditioner", "ac_gap", 4, "assumed", "Gap between AC top and ceiling")

# ---------------------------------------------------------------- displays
_p("Television", "tv_w", 65.75, "product", "75in TV body width (QN90F class, 1670 mm)")
_p("Television", "tv_h", 37.7, "product", "75in TV body height (957 mm)")
_p("Television", "tv_t", 1.1, "product", "75in TV panel depth (28 mm)")
_p("Television", "tv_bottom", 37, "brief", "TV lower edge above floor")

# ---------------------------------------------------------------- desk
_p("Desk", "desk_h", 30, "brief", "Desk top height")
_p("Desk", "desk_t", 1.5, "design", "Desk top thickness")
_p("Desk", "desk_b_len", 86, "brief", "Wall B wing length (from Wall C)")
_p("Desk", "desk_b_depth", 28, "brief", "Wall B standard depth")
_p("Desk", "desk_c_len", 54, "brief", "Wall C wing length (to window edge)")
_p("Desk", "desk_c_end", 23, "design", "Depth where desk meets the sofa")
_p("Desk", "desk_cove", 32.5, "design", "Cove apex offset from both walls")
_p("Desk", "desk_ext_depth", 30, "design", "Content extension depth")

# ---------------------------------------------------------------- sofa
_p("Sofa", "sofa_d_len", 86, "brief", "Wall D section length (from Wall C)")
_p("Sofa", "sofa_depth", 36, "design", "Wall D one-piece sofa depth (sleeping width)")
_p("Sofa", "sofa_c_run", 74, "brief", "Wall C run, counter face to desk")
_p("Sofa", "sofa_c_depth", 30, "design", "Wall C section depth")
_p("Sofa", "sofa_seat_h", 17.5, "brief", "Seat height")
_p("Sofa", "sofa_back_h", 29, "brief", "Back height")
_p("Sofa", "sofa_back_t", 7, "design", "Back cushion + frame depth")

# ---------------------------------------------------------------- workstation
_p("Workstation", "mon_dist", 22, "design", "Centre screen face from the B/C corner (along diagonal)")
_p("Workstation", "mon_bottom", 32.8, "design", "Monitor lower edge when seated")
_p("Workstation", "mon_pull", 0, "design", "Screens pulled towards the user (0 = pushed back)")
_p("Workstation", "arm_travel", 20, "assumed", "Vertical travel of each jointed arm")
_p("Workstation", "mon_c_w", 28.27, "product", "Centre monitor width (718 mm)")
_p("Workstation", "mon_c_h", 16.46, "product", "Centre monitor height (418 mm)")
_p("Workstation", "mon_c_t", 2.72, "product", "Centre monitor depth without stand (69 mm)")
_p("Workstation", "mon_s_w", 28.11, "product", "Side monitor width (713.9 mm)")
_p("Workstation", "mon_s_h", 16.54, "product", "Side monitor height (420.1 mm)")
_p("Workstation", "mon_s_t", 2.41, "product", "Side monitor depth without stand (61.1 mm)")
_p("Workstation", "chair_dist", 60, "design", "Chair centre from corner (along diagonal)")
_p("Workstation", "chair_side", 0, "design", "Chair sideways offset (+ toward Wall C)")
_p("Workstation", "eye_h", 47.5, "design", "Seated eye height")
_p("Workstation", "user_height", 69, "assumed", "User height, for standing and walking heights")
_p("Keyboard platform", "kb_w", 32, "brief", "Detachable keyboard and mouse platform width")
_p("Keyboard platform", "kb_d", 14, "brief", "Platform depth")
_p("Keyboard platform", "kb_t", 0.7, "design", "Platform thickness")
_p("Walking pad", "pad_len", 52, "brief", "Walking pad length (48-55)")
_p("Walking pad", "pad_w", 22, "brief", "Walking pad width (20-24)")
_p("Walking pad", "pad_h", 5, "brief", "Walking pad height (4-6)")

# ---------------------------------------------------------------- camera
_p("Camera", "cam_lift", 0, "design", "Camera raised above its seat on the centre monitor")
_p("Camera", "cam_side", 0, "design", "Camera offset along monitor top")
_p("Camera", "cam_fov", 74, "design", "Horizontal field of view (degrees)")
_p("Camera", "cam_tilt", -3, "design", "Camera tilt (degrees, negative looks down)")
_p("Camera", "key_az", 40, "design", "Key light angle off camera axis (degrees)")
_p("Camera", "key_el", 28, "design", "Key light elevation (degrees)")

# ---------------------------------------------------------------- AV (Q990F class)
_p("Audio", "bar_w", 48.5, "product", "Soundbar width (1232 mm)")
_p("Audio", "bar_h", 2.79, "product", "Soundbar height (71 mm)")
_p("Audio", "bar_d", 5.43, "product", "Soundbar depth (138 mm)")
_p("Audio", "sub_s", 9.84, "product", "Subwoofer cube side (250 mm)")
_p("Audio", "rear_w", 5.1, "product", "Rear speaker width (130 mm)")
_p("Audio", "rear_h", 7.9, "product", "Rear speaker height (200 mm)")
_p("Audio", "rear_d", 5.5, "product", "Rear speaker depth (140 mm)")

# ---------------------------------------------------------------- options
OPTIONS = {
    "posture": {"v": "sit", "label": "Workstation posture", "choices": [["sit", "Sitting"], ["relaxed", "Relaxed sitting"], ["stand", "Standing"], ["walk", "Walking"], ["lap", "Lapboard"]]},
    "soundbar_pos": {"v": "tv", "label": "Soundbar position", "choices": [["tv", "Under television"], ["sofa", "Behind sofa"]]},
    "sub_pos": {"v": "pod", "label": "Subwoofer bay", "choices": [["pod", "Slatted end pod"], ["under", "Under sofa corner"]]},
    "sec_display": {"v": "32P", "label": "Wall A auxiliary display", "choices": [["32P", "32in portrait"], ["27P", "27in portrait (existing)"], ["none", "None (plain panel)"]]},
    "disp43": {"v": "on", "label": "Wall D 43in display", "choices": [["on", "Fitted"], ["off", "Shelving instead"]]},
    "ent_hinge": {"v": "south", "label": "Entrance hinge", "choices": [["south", "Desk side"], ["north", "Wall A side"]]},
    "ent_swing": {"v": "in", "label": "Entrance swing", "choices": [["in", "Into room"], ["out", "Out of room"]]},
    "ent_angle": {"v": 0, "label": "Entrance open angle", "range": [0, 110, 5]},
    "bath_hinge": {"v": "right", "label": "Bathroom hinge", "choices": [["right", "Corner side"], ["left", "Counter side"]]},
    "bath_swing": {"v": "out", "label": "Bathroom swing", "choices": [["out", "Into bathroom"], ["in", "Into room"]]},
    "bath_angle": {"v": 0, "label": "Bathroom open angle", "range": [0, 100, 5]},
    "finish": {"v": "walnut", "label": "Timber finish", "choices": [["walnut", "Dark walnut"], ["smoked", "Smoked oak"], ["oak", "Natural oak"]]},
    "upholstery": {"v": "charcoal", "label": "Sofa upholstery", "choices": [["charcoal", "Charcoal bouclé"], ["oat", "Oat bouclé"], ["forest", "Deep forest"], ["cognac", "Cognac leather"]]},
    "brand": {"v": "FOUNDER STUDIO", "label": "Brand wordmark", "text": True},
}

# numeric parameters exposed as sliders in the viewer: key -> (min, max, step)
SLIDERS = {
    "tv_bottom": (37, 40, 0.5),
    "lib_base": (34, 44, 0.5),
    "sofa_depth": (30, 38, 0.5),
    "sofa_c_depth": (26, 32, 0.5),
    "ac_y": (45, 99, 0.5),
    "ac_w": (30, 46, 0.5),
    "ac_h": (10, 15, 0.25),
    "ac_d": (7, 11, 0.25),
    "ac_gap": (1, 8, 0.25),
    "chair_dist": (55, 70, 0.5),
    "chair_side": (-8, 8, 0.5),
    "mon_dist": (21, 27, 0.25),
    "mon_bottom": (31.5, 37, 0.1),
    "mon_pull": (0, 10, 0.5),
    "arm_travel": (13, 24, 0.5),
    "user_height": (60, 78, 0.5),
    "pad_len": (48, 55, 0.5),
    "pad_w": (20, 24, 0.5),
    "pad_h": (4, 6, 0.25),
    "desk_cove": (29.5, 35, 0.5),
    "cam_side": (-8, 8, 0.5),
    "cam_lift": (0, 6, 0.2),
    "cam_fov": (45, 95, 1),
    "cam_tilt": (-15, 8, 0.5),
    "eye_h": (43, 51, 0.5),
    "key_az": (10, 75, 1),
    "key_el": (10, 55, 1),
}

def resolve(overrides=None):
    """Return a flat {key: value} dict with validated overrides applied."""
    o = overrides or {}
    out = {k: d["v"] for k, d in PARAMS.items()}
    out.update({k: d["v"] for k, d in OPTIONS.items()})
    for k, v in o.items():
        if k in OPTIONS:
            spec = OPTIONS[k]
            if "choices" in spec:
                if v in [c[0] for c in spec["choices"]]:
                    out[k] = v
            elif "range" in spec:
                lo, hi, _ = spec["range"]
                out[k] = min(hi, max(lo, float(v)))
            else:
                out[k] = str(v)[:24]
        elif k in SLIDERS:
            lo, hi, _ = SLIDERS[k]
            out[k] = min(hi, max(lo, float(v)))
    return out
