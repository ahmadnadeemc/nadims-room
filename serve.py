"""Local viewer server. Every response is generated from the parametric model.

    python serve.py [--port 8820]      then open http://127.0.0.1:8820
"""
import argparse
import io
import json
import mimetypes
import os
import tempfile
import traceback
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from core import schedules, textures
from core.analysis import report
from core.drawings import SHEETS, draw
from core.model import model_json

ROOT = Path(__file__).resolve().parent
WEB, OUT = ROOT / "web", ROOT / "out"
mimetypes.add_type("text/javascript", ".js")
mimetypes.add_type("model/gltf-binary", ".glb")


def overrides(query):
    try:
        o = json.loads(query.get("o", ["{}"])[0])
        return o if isinstance(o, dict) else {}
    except json.JSONDecodeError:
        return {}


@lru_cache(maxsize=32)
def cached(kind, key):
    o = json.loads(key)
    if kind == "model":
        return json.dumps(model_json(o), separators=(",", ":")).encode()
    if kind == "analysis":
        return json.dumps(report(o)).encode()
    return draw(kind, o).encode()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        if args and str(args[1])[:1] in "45":
            super().log_message(fmt, *args)

    def send(self, body, ctype, code=200, name=None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if name:
            self.send_header("Content-Disposition", f'attachment; filename="{name}"')
        self.end_headers()
        self.wfile.write(body)

    def static(self, base, rel):
        path = (base / rel).resolve()
        if not path.is_relative_to(base.resolve()) or not path.is_file():
            return self.send(b"not found", "text/plain", 404)
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        return self.send(path.read_bytes(), ctype)

    def do_GET(self):
        url = urlparse(self.path)
        route, query = unquote(url.path), parse_qs(url.query)
        key = json.dumps(overrides(query), sort_keys=True)
        try:
            if route == "/api/model":
                return self.send(cached("model", key), "application/json")
            if route == "/api/analysis":
                return self.send(cached("analysis", key), "application/json")
            if route.startswith("/api/drawing/"):
                sid = route.rsplit("/", 1)[1].split(".")[0]
                if sid not in SHEETS:
                    return self.send(b"unknown sheet", "text/plain", 404)
                name = f"{sid}_{SHEETS[sid][1]}.svg" if "dl" in query else None
                return self.send(cached(sid, key), "image/svg+xml", name=name)
            if route.startswith("/api/schedules/"):
                name = Path(route).name
                with tempfile.TemporaryDirectory() as tmp:
                    schedules.write_all(tmp, overrides(query))
                    f = Path(tmp) / name
                    if not f.is_file():
                        return self.send(b"unknown schedule", "text/plain", 404)
                    return self.send(f.read_bytes(), "text/csv" if f.suffix == ".csv" else "text/markdown", name=name)
            if route == "/api/brand.png":
                buf = io.BytesIO()
                textures.make_brand(query.get("text", ["FOUNDER STUDIO"])[0][:24]).save(buf, "PNG")
                return self.send(buf.getvalue(), "image/png")
            if route == "/api/renders":
                files = sorted(f.name for f in (OUT / "renders").glob("*.png")) if (OUT / "renders").is_dir() else []
                return self.send(json.dumps(files).encode(), "application/json")
            if route.startswith("/out/"):
                return self.static(OUT, route[5:])
            return self.static(WEB, route.lstrip("/") or "index.html")
        except (BrokenPipeError, ConnectionAbortedError):
            return None
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            return self.send(b"server error - see the terminal", "text/plain", 500)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8820)))
    a = ap.parse_args()
    if not (WEB / "tex" / "walnut.png").exists():
        textures.generate()
    print(f"Founder Studio viewer: http://127.0.0.1:{a.port}", flush=True)
    ThreadingHTTPServer(("127.0.0.1", a.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
