"""Unified EraTrace Adapter Layer for isolated permissive MIT upstream rendering engines.

Serves each upstream engine from its own root (`engines_upstream/<engine>/`),
remaps `/node_modules/three/` to EraTrace's local MIT Three.js installation,
stubs missing optional `fonts.css` cleanly, and blocks all outbound internet requests
so every render stays 100% strict-free, local, and reproducible.
"""

from __future__ import annotations

import http.server
import io
import json
import os
import shutil
import socketserver
import subprocess
import threading
import time
from typing import Any, Dict, Optional

from PIL import Image

from .qa import extract_contact_sheet, probe_media
from .unified_catalog import OUT_PATH as UNIFIED_CATALOG_PATH

THREE_LOCAL_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "web", "node_modules"))


def _make_upstream_handler(engine_root: str):
    class _UpstreamHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=engine_root, **kwargs)

        def log_message(self, fmt, *args):
            return

        def translate_path(self, path: str) -> str:
            clean = path.split("?", 1)[0].split("#", 1)[0]
            if clean.startswith("/node_modules/"):
                rel = clean[len("/node_modules/"):]
                cand = os.path.normpath(os.path.join(THREE_LOCAL_DIR, rel))
                if cand.startswith(THREE_LOCAL_DIR) and os.path.exists(cand):
                    return cand
            return super().translate_path(path)

        def do_GET(self):
            clean = self.path.split("?", 1)[0]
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


def render_upstream_html_demo(
    entry_id: str,
    out_mp4: str,
    *,
    width: int = 1280,
    height: int = 720,
    fps: int = 12,
    duration_s: float = 6.0,
    crf: int = 24,
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    contact_sheet_jpg: Optional[str] = None,
    audio_wav: Optional[str] = None,
) -> Dict[str, Any]:
    """Capture an upstream sample for internal diagnostics only, not a new original film."""

    entry = find_catalog_entry(entry_id)
    if not entry:
        return {"ok": False, "error": f"Unknown catalog entry: {entry_id}"}
    if entry.get("status") == "excluded_trademark":
        return {"ok": False, "error": "Excluded upstream entry"}
    from playwright.sync_api import sync_playwright
    ep = entry.get("entry_path", "")
    if not ep or not ep.endswith(".html") or not os.path.exists(ep):
        return {"ok": False, "error": f"Entry '{entry_id}' does not expose a standalone HTML stage ({ep})."}

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"ok": False, "error": "ffmpeg is required."}

    # Determine the isolated engine root (engines_upstream/<engine>/)
    parts = ep.replace("\\", "/").split("/")
    if len(parts) < 3 or parts[0] != "engines_upstream":
        return {"ok": False, "error": f"Upstream adapter refuses path outside engines_upstream/: {ep}"}
    engine_root = os.path.abspath(os.path.join(parts[0], parts[1]))
    rel_to_root = os.path.relpath(os.path.abspath(ep), engine_root).replace("\\", "/")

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
            page.route("**/*", lambda route: route.continue_() if route.request.url.startswith((f"http://127.0.0.1:{port}", "data:", "blob:")) else route.abort())
            qs = "?capture=1&hud=0" if entry["source_engine"] == "explainer-video" else ""
            url = f"http://127.0.0.1:{port}/{rel_to_root}{qs}"
            page.goto(url, wait_until="domcontentloaded", timeout=25000)
            try:
                page.wait_for_function("window.READY === true || window.__STAGE_READY__ === true", timeout=8000)
            except Exception as exc:
                raise RuntimeError("Upstream diagnostic did not expose a ready hook") from exc

            assert proc.stdin is not None
            for i in range(n_frames):
                t = i / float(fps)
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
                png = page.screenshot(type="png", timeout=25000)
                img = Image.open(io.BytesIO(png)).convert("RGB")
                if thumb_png and not thumb_saved and i == int(n_frames * 0.45):
                    os.makedirs(os.path.dirname(os.path.abspath(thumb_png)), exist_ok=True)
                    img.resize((640, int(640 * height / width)), Image.Resampling.LANCZOS).save(thumb_png)
                    thumb_saved = True
                proc.stdin.write(img.tobytes())
                page.wait_for_timeout(max(12, int(1000 / max(fps, 1)) // 3))
            browser.close()

        proc.stdin.close()
        err = proc.stderr.read().decode(errors="ignore") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            return {"ok": False, "error": f"FFmpeg failed: {err[-300:]}"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}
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
    }
