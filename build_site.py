"""Build the web copy of the viewer: plain files that need no Python server (used for GitHub Pages).

    python build_site.py [--out site]

The local viewer rebuilds the model for any change. The web copy only has what is built here: every
workstation posture with the screens pushed back or pulled forward, the drawings and schedules of the
default design, and smaller copies of the renders in out/renders.
"""
import argparse
import json
import shutil
import sys
import tempfile
from pathlib import Path

from PIL import Image

from core import schedules
from core.analysis import report
from core.drawings import SHEETS, draw
from core.model import model_json

ROOT = Path(__file__).resolve().parent
PULLS = (0, 8)  # the two screen-position buttons in the Views tab
APP_TAG = '<script type="module" src="app.js"></script>'
MARKER = ".nojekyll"  # tells GitHub Pages to serve files as they are, and marks a folder as built here


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def compact(data):
    return json.dumps(data, separators=(",", ":"))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=str(ROOT / "site"))
    out = Path(ap.parse_args().out).resolve()
    if out.exists():
        if any(out.iterdir()) and not (out / MARKER).is_file():
            sys.exit(f"{out} is not empty and was not built by this script; choose another folder.")
        shutil.rmtree(out)

    shutil.copytree(ROOT / "web", out, ignore=shutil.ignore_patterns("model.json", "shots.js", "__pycache__"))
    write(out / MARKER, "")

    base = model_json({})
    default = {"posture": base["params"]["posture"], "pull": base["params"]["mon_pull"]}
    if default["pull"] not in PULLS:
        sys.exit(f"The default screen position {default['pull']} has no button; update PULLS.")
    for posture, _ in base["options"]["posture"]["choices"]:
        for pull in PULLS:
            o = {"posture": posture, "mon_pull": pull}
            write(out / "api" / "model" / f"{posture}_{pull}.json", compact(model_json(o)))
            write(out / "api" / "analysis" / f"{posture}_{pull}.json", compact(report(o)))
            print("model", posture, pull, flush=True)

    for sid in SHEETS:
        write(out / "api" / "drawing" / f"{sid}.svg", draw(sid, {}))
    with tempfile.TemporaryDirectory() as tmp:
        schedules.write_all(tmp, {})
        shutil.copytree(tmp, out / "api" / "schedules")

    renders = []
    (out / "renders").mkdir()
    for src in sorted((ROOT / "out" / "renders").glob("*.png")):
        picture = Image.open(src).convert("RGB")
        picture.thumbnail((1920, 1920), Image.LANCZOS)
        name = f"{src.stem}.jpg"
        picture.save(out / "renders" / name, quality=88, optimize=True)
        renders.append(name)

    page = (out / "index.html").read_text(encoding="utf-8")
    if APP_TAG not in page:
        sys.exit("index.html no longer has the expected app.js tag; update APP_TAG.")
    flag = f"<script>window.STUDIO_SITE = {compact(dict(default, renders=renders))};</script>\n"
    write(out / "index.html", page.replace(APP_TAG, flag + APP_TAG))

    files = [f for f in out.rglob("*") if f.is_file()]
    print(f"{out}: {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
