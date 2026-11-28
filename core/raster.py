"""PNG and PDF output through a locally installed Chromium browser (headless, offline)."""
import os
import subprocess
import tempfile
from pathlib import Path

CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/chromium", "/usr/bin/google-chrome",
]


def browser():
    env = os.environ.get("CHROME_PATH")
    for c in ([env] if env else []) + CANDIDATES:
        if c and Path(c).exists():
            return c
    return None


def _run(args):
    exe = browser()
    if not exe:
        raise RuntimeError("No Chrome or Edge found; set CHROME_PATH")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as prof:
        subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars", f"--user-data-dir={prof}", *args],
                       check=True, timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def png(svg_path, png_path, scale=2.5):
    """A3 at 96 dpi is 1588 x 1123 css px; scale 2.5 gives about 240 dpi."""
    html = Path(png_path).with_suffix(".tmp.html")
    html.write_text("<!doctype html><meta charset='utf-8'><style>html,body{margin:0;padding:0;background:#fff}svg{display:block;width:1588px;height:1123px}</style>"
                    + Path(svg_path).read_text(encoding="utf-8"), encoding="utf-8")
    try:
        _run([f"--screenshot={Path(png_path).resolve()}", "--window-size=1588,1123", f"--force-device-scale-factor={scale}", html.resolve().as_uri()])
    finally:
        html.unlink(missing_ok=True)


def pdf(svg_paths, pdf_path):
    pages = "".join(f"<div class='p'>{Path(s).read_text(encoding='utf-8')}</div>" for s in svg_paths)
    html = Path(pdf_path).with_suffix(".tmp.html")
    html.write_text("<!doctype html><meta charset='utf-8'><style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0}"
                    ".p{width:420mm;height:296.8mm;overflow:hidden;break-after:page}.p:last-child{break-after:auto}svg{display:block}</style>" + pages, encoding="utf-8")
    try:
        _run(["--no-pdf-header-footer", f"--print-to-pdf={Path(pdf_path).resolve()}", html.resolve().as_uri()])
    finally:
        html.unlink(missing_ok=True)
