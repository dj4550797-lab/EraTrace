"""Unified EraTrace Adapter Layer for isolated permissive MIT upstream rendering engines.

Serves each upstream engine from its own root (`engines_upstream/<engine>/`),
remaps `/node_modules/three/` to isolated `three@0.170.0` (MIT, falling back to
`eratrace/web/node_modules`), gracefully falls back when optional `.ttf`/`.woff2`
font binaries are absent, blocks outbound network requests (strict-free local),
and captures crisp deterministic frames via `window.READY` / `await window.render(t)`
(`lemo-opuscar`) or `?capture=1&hud=0` (`explainer-video`).
"""

from __future__ import annotations

import base64
import http.server
import io
import json
import os
import shutil
import socketserver
import subprocess
import threading
import time
from typing import Any, Dict, List, Optional

import numpy as np
from PIL import Image

from .engines.upstream_locator import resolve_repo_root, resolve_upstream_dir, runtime_paths
from .qa import extract_contact_sheet, probe_media
from .unified_catalog import OUT_PATH as UNIFIED_CATALOG_PATH

_REPO_ROOT = str(resolve_repo_root())
THREE_170_DIR = str(runtime_paths()["runtime_nm"])
THREE_LOCAL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "web", "node_modules"))

# Graceful init script so omitted optional font files fall back cleanly to host system fonts
_FONT_FALLBACK_JS = r"""
(() => {
  if (typeof FontFace !== 'undefined') {
    const _origLoad = FontFace.prototype.load;
    FontFace.prototype.load = function() {
      return _origLoad.apply(this, arguments).catch(() => this);
    };
  }
  if (document.fonts && typeof document.fonts.load === 'function') {
    const _origFontsLoad = document.fonts.load.bind(document.fonts);
    document.fonts.load = (...args) => _origFontsLoad(...args).catch(() => []);
  }
})();
"""


def _resolve_node_module(rel: str) -> Optional[str]:
    for base in (THREE_170_DIR, THREE_LOCAL_DIR):
        if os.path.isdir(base):
            cand = os.path.normpath(os.path.join(base, rel))
            if cand.startswith(base) and os.path.exists(cand):
                return cand
    return None


def _make_upstream_handler(engine_root: str):
    class _UpstreamHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=engine_root, **kwargs)

        def log_message(self, fmt, *args):
            return

        def translate_path(self, path: str) -> str:
            clean = path.split("?", 1)[0].split("#", 1)[0]
            if clean.startswith("/node_modules/"):
                hit = _resolve_node_module(clean[len("/node_modules/"):])
                if hit:
                    return hit
            return super().translate_path(path)

        def do_GET(self):
            clean = self.path.split("?", 1)[0]
            if clean.endswith("favicon.ico"):
                self.send_response(204)
                self.end_headers()
                return
            if clean.endswith("fonts.css") and not os.path.exists(self.translate_path(self.path)):
                body = b"/* EraTrace local font fallback */\n"
                self.send_response(200)
                self.send_header("Content-Type", "text/css")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            super().do_GET()

    return _UpstreamHandler


def _start_local_server(engine_root: str):
    handler = _make_upstream_handler(engine_root)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def find_catalog_entry(entry_id: str) -> Optional[Dict[str, Any]]:
    path = os.path.join(os.path.dirname(os.path.dirname(__file__)), UNIFIED_CATALOG_PATH)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        entries = json.load(fh).get("entries", [])
    for e in entries:
        if e["id"] == entry_id:
            return e
    matches = [e for e in entries if e["slug"] == entry_id]
    return matches[0] if len(matches) == 1 else None


def _grab_frame_rgb(page, width: int, height: int) -> Image.Image:
    """Capture frame via fast deadlock-free offscreen canvas JPEG transfer, falling back to screenshot()."""
    try:
        data_url = page.evaluate(
            """([tw, th]) => {
              const canvases = [...document.querySelectorAll('canvas')];
              if (!canvases.length) return null;
              const best = canvases.sort((a,b) => (b.width*b.height) - (a.width*a.height))[0];
              try {
                if (best.width !== tw || best.height !== th) {
                  let tmp = window.__ERATRACE_CAP__;
                  if (!tmp || tmp.width !== tw || tmp.height !== th) {
                    tmp = document.createElement('canvas');
                    tmp.width = tw; tmp.height = th;
                    window.__ERATRACE_CAP__ = tmp;
                  }
                  const ctx = tmp.getContext('2d');
                  ctx.drawImage(best, 0, 0, tw, th);
                  return tmp.toDataURL('image/jpeg', 0.93);
                }
                return best.toDataURL('image/jpeg', 0.93);
              } catch (e) { return null; }
            }""",
            [width, height],
        )
        if data_url and "," in data_url:
            raw = base64.b64decode(data_url.split(",", 1)[1])
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.size != (width, height):
                im = im.resize((width, height), Image.Resampling.LANCZOS)
            return im
    except Exception:
        pass
    png = page.screenshot(type="png", timeout=18000)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if im.size != (width, height):
        im = im.resize((width, height), Image.Resampling.LANCZOS)
    return im


def render_upstream_html_demo(
    entry_id: str,
    out_mp4: str,
    *,
    width: int = 1280,
    height: int = 720,
    fps: int = 12,
    duration_s: float = 6.0,
    start_t: float = 0.0,
    crf: int = 24,
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    contact_sheet_jpg: Optional[str] = None,
    audio_wav: Optional[str] = None,
    use_dom_screenshot: bool = False,
) -> Dict[str, Any]:
    """Capture an isolated MIT upstream HTML/Canvas/WebGL stage (diagnostic/audit only, not an original Flixora film)."""

    entry = find_catalog_entry(entry_id)
    if not entry:
        return {"ok": False, "error": f"Unknown catalog entry: {entry_id}"}
    if entry.get("status") == "excluded_trademark":
        return {"ok": False, "error": "Excluded upstream entry"}
    from playwright.sync_api import sync_playwright
    ep = entry.get("entry_path", "")
    parts = ep.replace("\\", "/").split("/")
    if len(parts) < 3 or parts[0] != "engines_upstream":
        return {"ok": False, "error": f"Upstream adapter refuses path outside engines_upstream/: {ep}"}
    up_dir = str(resolve_upstream_dir())
    engine_root = os.path.abspath(os.path.join(up_dir, parts[1]))
    abs_ep = os.path.abspath(os.path.join(up_dir, *parts[1:]))
    if not ep.endswith(".html") or not os.path.exists(abs_ep):
        return {"ok": False, "error": f"Entry '{entry_id}' does not expose a standalone HTML stage ({abs_ep})."}

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"ok": False, "error": "ffmpeg is required."}

    rel_to_root = os.path.relpath(abs_ep, engine_root).replace("\\", "/")

    t0 = time.time()
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        ffmpeg, "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{width}x{height}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
    ]
    if audio_wav and os.path.exists(audio_wav):
        cmd.extend(["-i", audio_wav, "-c:a", "aac", "-b:a", "128k", "-shortest"])
    else:
        cmd.append("-an")
    cmd.extend([
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", str(crf),
        "-movflags", "+faststart", out_mp4,
    ])

    httpd, port = _start_local_server(engine_root)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, shell=False)
    n_frames = max(2, int(round(duration_s * fps)))
    thumb_saved = False
    errs: List[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-unsafe-swiftshader",
                    "--ignore-gpu-blocklist",
                    "--no-sandbox",
                ],
            )
            page = browser.new_page(viewport={"width": width, "height": height})
            page.add_init_script(_FONT_FALLBACK_JS)
            page.on("pageerror", lambda e: errs.append(str(e)[:120]))
            page.route("**/*", lambda route: route.continue_() if route.request.url.startswith((f"http://127.0.0.1:{port}", "data:", "blob:")) else route.abort())
            qs = "?capture=1&hud=0" if entry["source_engine"] == "explainer-video" else ""
            url = f"http://127.0.0.1:{port}/{rel_to_root}{qs}"
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
            try:
                page.wait_for_function("window.READY === true || window.__STAGE_READY__ === true", timeout=25000)
            except Exception as exc:
                raise RuntimeError("Upstream diagnostic did not expose a ready hook") from exc

            assert proc.stdin is not None
            for i in range(n_frames):
                t = start_t + i / float(fps)
                try:
                    page.evaluate(
                        """async (tSec) => {
                          if (typeof window.render === 'function') await window.render(tSec);
                          else if (typeof window.seek === 'function') window.seek(tSec);
                          else if (typeof window.renderFrame === 'function') window.renderFrame(tSec, tSec / 10, Math.round(tSec * 24));
                          else if (typeof window.setTime === 'function') window.setTime(tSec);
                          else if (typeof window.draw === 'function') window.draw(tSec);
                          else throw Error('No deterministic render hook');
                        }""",
                        t,
                    )
                except Exception as exc:
                    raise RuntimeError(f"Upstream diagnostic seek failed: {exc}") from exc
                if use_dom_screenshot:
                    png = page.screenshot(type="png", timeout=25000)
                    img = Image.open(io.BytesIO(png)).convert("RGB")
                    if img.size != (width, height):
                        img = img.resize((width, height), Image.Resampling.LANCZOS)
                else:
                    img = _grab_frame_rgb(page, width, height)
                if thumb_png and not thumb_saved and i == int(n_frames * 0.45):
                    os.makedirs(os.path.dirname(os.path.abspath(thumb_png)), exist_ok=True)
                    img.resize((640, int(640 * height / width)), Image.Resampling.LANCZOS).save(thumb_png)
                    thumb_saved = True
                proc.stdin.write(img.tobytes())
            browser.close()

        proc.stdin.close()
        err = proc.stderr.read().decode(errors="ignore") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            return {"ok": False, "error": f"FFmpeg failed: {err[-300:]}", "page_errors": errs[:4]}
    except Exception as exc:
        return {"ok": False, "error": str(exc), "page_errors": errs[:4]}
    finally:
        httpd.shutdown()
        httpd.server_close()
        if proc.poll() is None:
            proc.kill()

    if gif_path:
        os.makedirs(os.path.dirname(os.path.abspath(gif_path)), exist_ok=True)
        subprocess.run(
            [
                ffmpeg, "-y", "-i", out_mp4,
                "-vf", "fps=6,scale=420:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse",
                "-loop", "0", gif_path,
            ],
            capture_output=True, shell=False,
        )

    sheet = extract_contact_sheet(out_mp4, contact_sheet_jpg, num_frames=8) if contact_sheet_jpg else None
    media = probe_media(out_mp4)
    return {
        "ok": bool(media.get("ok") and (not sheet or sheet.get("ok"))),
        "entry_id": entry["id"],
        "diagnostic_only": True,
        "source_engine": entry["source_engine"],
        "license": entry["license"],
        "video": out_mp4,
        "thumb": thumb_png,
        "gif": gif_path,
        "contact_sheet": sheet,
        "media": media,
        "elapsed_s": round(time.time() - t0, 2),
        "page_errors": errs[:4],
    }
