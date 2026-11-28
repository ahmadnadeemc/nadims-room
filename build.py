"""Regenerate every deliverable from the parametric model.

    python build.py                      textures, model, drawings (SVG, PNG, PDF), schedules
    python build.py --export             ... plus GLB / OBJ / BLEND files (no rendering)
    python build.py --package            ... plus a zip to upload to a GPU machine
    python build.py --render             render on a GPU (refuses to use the CPU)
    python build.py --render --device cpu --views 04   render on the CPU on purpose
    python build.py --set soundbar_pos=tv --set tv_bottom=35
"""
import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from core import raster, schedules, textures
from core.drawings import SHEETS, Ctx
from core.model import model_json

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"


def find_blender():
    env = os.environ.get("BLENDER_PATH")
    if env and Path(env).exists():
        return env
    found = shutil.which("blender")
    if found:
        return found
    hits = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"))
    hits += glob.glob("/Applications/Blender.app/Contents/MacOS/Blender")
    return hits[-1] if hits else None


def make_package(overrides):
    """Everything a GPU machine needs to render: script, model states and textures."""
    models = OUT / "models"
    for mode in ("stand", "walk"):
        (models / f"model_{mode}.json").write_text(json.dumps(model_json(dict(overrides, posture=mode)), separators=(",", ":")), encoding="utf-8")
    path = OUT / "cloud_package.zip"
    files = [ROOT / "blender" / "render.py", ROOT / "cloud" / "run_on_gpu.sh", models / "model.json", models / "model_stand.json", models / "model_walk.json"]
    files += sorted((ROOT / "web" / "tex").glob("*.png")) + sorted(models.glob("asset_*.json"))
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            z.write(f, f.relative_to(ROOT).as_posix())
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--export", action="store_true", help="3D files only, no rendering")
    ap.add_argument("--package", action="store_true", help="zip for a GPU machine")
    ap.add_argument("--device", choices=["gpu", "cpu"], default="gpu")
    ap.add_argument("--no-drawings", action="store_true")
    ap.add_argument("--views", default="all")
    ap.add_argument("--width", type=int, default=2200)
    ap.add_argument("--samples", type=int, default=144)
    ap.add_argument("--threads", type=int, default=max(1, (os.cpu_count() or 2) // 2), help="render threads (default: half the CPU)")
    a = ap.parse_args()
    overrides = dict(s.split("=", 1) for s in a.set)

    data = model_json(overrides)
    textures.generate(data["params"]["brand"])
    (OUT / "models").mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, separators=(",", ":"))
    (OUT / "models" / "model.json").write_text(text, encoding="utf-8")
    (ROOT / "web" / "model.json").write_text(text, encoding="utf-8")
    print(f"model: {len(data['parts'])} parts")

    if not a.no_drawings:
        svg_dir, png_dir = OUT / "drawings" / "svg", OUT / "drawings" / "png"
        svg_dir.mkdir(parents=True, exist_ok=True)
        png_dir.mkdir(parents=True, exist_ok=True)
        ctx = Ctx(overrides)
        svgs = []
        for sid, (fn, slug) in SHEETS.items():
            path = svg_dir / f"{sid}_{slug}.svg"
            path.write_text(fn(ctx).svg(), encoding="utf-8")
            svgs.append(path)
        try:
            for path in svgs:
                raster.png(path, png_dir / (path.stem + ".png"))
            raster.pdf(svgs, OUT / "drawings" / "founder_studio_drawing_set.pdf")
            print(f"drawings: {len(svgs)} sheets (SVG, PNG, PDF)")
        except Exception as e:  # noqa: BLE001
            print(f"drawings: SVG written; PNG/PDF skipped ({e})")

    r = schedules.write_all(OUT / "schedules", overrides)
    print(f"schedules written; checks {r['summary']}")

    if a.package:
        print(f"cloud package: {make_package(overrides)}")

    if a.export:
        exe = find_blender()
        if not exe:
            sys.exit("Blender not found; set BLENDER_PATH")
        subprocess.run([exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(ROOT / "blender" / "render.py"), "--",
                        "--views", "none", "--export"], check=True, stdout=subprocess.DEVNULL)
        print("3D files exported (nothing rendered)")

    if a.render:
        exe = find_blender()
        if not exe:
            sys.exit("Blender not found; set BLENDER_PATH")
        base = [exe, "-b", "--factory-startup", "--python-exit-code", "1", "--python", str(ROOT / "blender" / "render.py"), "--",
                "--width", str(a.width), "--samples", str(a.samples), "--threads", str(a.threads), "--device", a.device]
        runs = [(OUT / "models" / "model.json", a.views, a.views == "all")]
        # standing and walking are separate model states, each with its own view
        for mode, view in (("stand", "12"), ("walk", "13")):
            if a.views == "all" or view in a.views.split(","):
                path = OUT / "models" / f"model_{mode}.json"
                path.write_text(json.dumps(model_json(dict(overrides, posture=mode)), separators=(",", ":")), encoding="utf-8")
                runs.append((path, view, False))
        for path, views, export in runs:
            cmd = base + ["--model", str(path), "--views", views] + (["--export"] if export else [])
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
            for line in proc.stdout:
                if line.startswith(("RENDERED", "EXPORTED", "DONE", "DEVICE", "NO GPU", "Traceback", "  File")) or "Error" in line:
                    print(line.rstrip(), flush=True)
            if proc.wait():
                sys.exit("Blender failed")


if __name__ == "__main__":
    main()
