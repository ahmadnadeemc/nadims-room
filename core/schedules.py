"""CSV schedules and the written clearance report."""
import csv
from pathlib import Path

from .analysis import report, LOADS
from .geom import ftin, mm, part_bounds
from .model import build_model
from .params import PARAMS, OPTIONS
from .scenes import PRESETS, GROUPS

FURNITURE = {"Architecture", "Doors", "Window", "Joinery", "Seating", "Workstation", "Acoustics", "Furnishing", "Planting", "Decor"}
EQUIPMENT = {"Equipment", "Displays", "Audio", "Technology", "Content", "Accessories", "Climate", "Lighting", "Electrical", "Cable infrastructure", "Fitness"}


def _write(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def component_rows(m, categories):
    bounds = {}
    for p in m.parts:
        b = part_bounds(p)
        o = bounds.get(p["comp"])
        bounds[p["comp"]] = b if o is None else (min(o[0], b[0]), max(o[1], b[1]), min(o[2], b[2]), max(o[3], b[3]), min(o[4], b[4]), max(o[5], b[5]))
    rows = []
    for cid, c in m.components.items():
        if c["category"] not in categories or cid not in bounds or cid.startswith("out_"):
            continue
        b = bounds[cid]
        dx, dy, dz = b[1] - b[0], b[3] - b[2], b[5] - b[4]
        rows.append({"ref": cid, "category": c["category"], "item": c["name"], "stated_size_in": c["size"] or "",
                     "envelope_x_in": round(dx, 2), "envelope_y_in": round(dy, 2), "envelope_z_in": round(dz, 2),
                     "envelope_mm": f"{mm(dx)} x {mm(dy)} x {mm(dz)}", "from_wall_D_in": round(b[0], 2), "from_wall_C_in": round(b[2], 2),
                     "bottom_height_in": round(b[4], 2), "status": c["status"], "notes": c["notes"]})
    return sorted(rows, key=lambda r: (r["category"], r["item"]))


def dimension_rows(P):
    return [{"group": d["group"], "parameter": k, "description": d["label"], "inches": P[k], "feet_inches": ftin(P[k]) if "degrees" not in d["label"] else "",
             "millimetres": mm(P[k]) if "degrees" not in d["label"] else "", "status": d["status"]} for k, d in PARAMS.items()]


def report_markdown(r, P):
    icon = {"ok": "OK", "watch": "WATCH", "fail": "FAIL"}
    out = ["# Clearance, ergonomics and systems report", "",
           f"Generated from the model. {r['summary']['ok']} pass, {r['summary']['watch']} to watch, {r['summary']['fail']} fail.", "",
           "Selected options: " + ", ".join(f"{k} = {P[k]}" for k in OPTIONS), ""]
    cat = None
    for c in r["checks"]:
        if c["category"] != cat:
            cat = c["category"]
            out += ["", f"## {cat}", "", "| Result | Check | Value | Target | Note |", "|---|---|---|---|---|"]
        out.append(f"| {icon[c['status']]} | {c['item']} | {c['value']} | {c['target']} | {c['note']} |")
    out += ["", "## Workstation postures", "", "| Posture | Eye height | Screen distance | Screen lower edge | Platform | Chair | Walking pad |", "|---|---|---|---|---|---|---|"]
    out += [f"| {p['name']} | {p['eye']} | {p['screen_distance']} | {p['monitor_lower_edge']} | {p['platform_height']} | {p['chair']} | {p['walking_pad']} |" for p in r["postures"]]
    out += ["", "## Source to display connections", "", "| Source | Display | Video | Audio to Atmos system |", "|---|---|---|---|"]
    out += [f"| {c['source']} | {c['display']} | {c['video']} | {c['audio']} |" for c in r["connections"]]
    p = r["power"]
    out += ["", "## Battery backup (6.144 kWh LiFePO4, 3.6 kW hybrid inverter)", "", "| Scenario | Load | Estimated runtime | Inverter use |", "|---|---|---|---|"]
    out += [f"| {s['scenario']} | {s['load_w']} W | {s['runtime_h']} h | {s['inverter_use']} |" for s in p["scenarios"]]
    out += ["", p["assumptions"], "", "## Climate", "", r["climate"], ""]
    return "\n".join(out)


def write_all(out, overrides=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    m = build_model(overrides)
    r = report(m=m)
    _write(out / "dimension_schedule.csv", dimension_rows(m.P))
    _write(out / "furniture_schedule.csv", component_rows(m, FURNITURE))
    _write(out / "equipment_schedule.csv", component_rows(m, EQUIPMENT))
    _write(out / "cable_schedule.csv", r["cables"])
    _write(out / "posture_schedule.csv", r["postures"])
    _write(out / "outlet_schedule.csv", [{"id": o["id"], "type": o["kind"], "x_in": o["pos"][0], "y_in": o["pos"][1], "height_in": o["pos"][2],
                                         "circuit": o["circuit"], "serves": o["serves"]} for o in m.outlets])
    rows = []
    for pid, pr in PRESETS.items():
        row = {"scene": pr["name"], "exposure_ev": pr["exposure"], "blind_closed": f"{int(pr['blind'] * 100)}%"}
        for g in GROUPS:
            level, col = pr["groups"][g]
            row[g] = "off" if level == 0 else f"{int(level * 100)}% {col}{'K' if not isinstance(col, str) else ''}"
        rows.append(row)
    _write(out / "lighting_scenes.csv", rows)
    _write(out / "power_budget.csv", [{"load": n, "watts_estimate": w, "circuit": "essential (battery)" if e else "normal"} for n, w, e in LOADS])
    (out / "clearance_report.md").write_text(report_markdown(r, m.P), encoding="utf-8")
    return r
