"""Headless Chromium WebGL2 (Three.js) renderer driver for EraTrace stylized 3D scenes.

Pipes real WebGL2 PNG frames straight into FFmpeg stdin with zero GPU required
(uses SwiftShader software WebGL2 inside headless Chromium). Gracefully detects
availability and never calls external APIs.
"""

from __future__ import annotations

import functools
import http.server
import io
import os
import shutil
import socketserver
import subprocess
import threading
from typing import Any, Dict, List, Optional

from PIL import Image

from .base import draw_overlay_caption, draw_overlay_card


WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")


def is_three_available() -> bool:
    three_mod = os.path.join(WEB_DIR, "node_modules", "three", "build", "three.module.js")
    if not os.path.exists(three_mod):
        return False
    try:
        import playwright  # noqa: F401
        return True
    except Exception:
        return False


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return


def _start_local_server(directory: str):
    handler = functools.partial(_QuietHandler, directory=directory)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    return httpd, port


def render_three_sequence(
    out_mp4: str,
    width: int,
    height: int,
    fps: int,
    shots: List[Dict[str, Any]],
    audio_wav: Optional[str] = None,
    crf: int = 21,
) -> Dict[str, Any]:
    """Render a full multi-shot Three.js WebGL2 film locally via headless Chrome + FFmpeg."""
    if not is_three_available():
        raise RuntimeError("Three.js/Playwright not installed for WebGL2 3D rendering.")
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required to encode 3D output.")

    from playwright.sync_api import sync_playwright

    httpd, port = _start_local_server(WEB_DIR)
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    cmd = [
        ffmpeg, "-y",
        "-f", "rawvideo", "-vcodec", "rawvideo",
        "-s", f"{width}x{height}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
    ]
    if audio_wav and os.path.exists(audio_wav):
        cmd.extend(["-i", audio_wav, "-c:a", "aac", "-b:a", "128k", "-shortest"])
    else:
        cmd.append("-an")
    cmd.extend([
        "-c:v", "libx264", "-pix_fmt", "yuv420p",
        "-preset", "veryfast", "-crf", str(crf), "-movflags", "+faststart", out_mp4,
    ])

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, shell=False)
    total_frames = 0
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
            url = f"http://127.0.0.1:{port}/scene3d.html?w={width}&h={height}"
            page.goto(url, wait_until="networkidle")
            page.wait_for_function("window.__ERATRACE_READY__ === true", timeout=20000)

            assert proc.stdin is not None
            t_global = 0.0
            for shot in shots:
                dur_s = float(shot.get("duration_s", 5.0))
                n_frames = max(1, int(round(dur_s * fps)))
                for i in range(n_frames):
                    prog = i / max(1, n_frames - 1)
                    lip_open = 0.0
                    if shot.get("lipsync") and i < len(shot["lipsync"]):
                        lip_open = float(shot["lipsync"][i].get("open", 0.0))
                    page.evaluate(
                        "s => window.setFrameState(s)",
                        {
                            "t": t_global,
                            "progress": prog,
                            "shot": shot.get("shot", "establish"),
                            "speaker": shot.get("speaker", "aarav"),
                            "lip_open": lip_open,
                        },
                    )
                    raw_png = page.screenshot(type="png")
                    img = Image.open(io.BytesIO(raw_png)).convert("RGB")
                    if shot.get("card"):
                        img = draw_overlay_card(img, shot["card"], "#f4b942")
                    if shot.get("caption"):
                        img, _ = draw_overlay_caption(img, shot["caption"], {"caption_bg": "#111622", "accent": "#f4b942"})
                    proc.stdin.write(img.tobytes())
                    t_global += 1.0 / float(fps)
                    total_frames += 1

            browser.close()
        proc.stdin.close()
        stderr = proc.stderr.read().decode(errors="ignore") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg failed (rc={rc}): {stderr[-300:]}")
    finally:
        httpd.shutdown()
        httpd.server_close()
        if proc.poll() is None:
            proc.kill()

    return {"ok": True, "video": os.path.abspath(out_mp4), "frames": total_frames, "fps": fps, "width": width, "height": height}
