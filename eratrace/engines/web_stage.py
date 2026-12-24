"""Headless Chromium multi-style showcase stage driver (WebGL2 Three.js + Canvas2D + Shaders).

Renders real 10–15s MP4 demos, animated WebP/GIF previews, thumbnails, contact sheets,
and measured performance JSON directly from editable local HTML stage files!
"""

from __future__ import annotations

import functools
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

from ..qa import extract_contact_sheet, probe_media

WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "web")


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return


def _start_server(directory: str):
    handler = functools.partial(_QuietHandler, directory=directory)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, port


def render_web_stage(
    html_file: str,
    style_id: str,
    out_mp4: str,
    *,
    width: int = 960,
    height: int = 540,
    fps: int = 12,
    duration_s: float = 10.0,
    audio_wav: Optional[str] = None,
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    contact_sheet_jpg: Optional[str] = None,
    crf: int = 22,
    fx_preset: Optional[str] = None,
    extra_params: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Render one complete real MP4 style demo from a local WebGL2/Canvas2D HTML stage."""
    from playwright.sync_api import sync_playwright

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is required.")

    t0 = time.time()
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    raw_mp4 = out_mp4 + ".raw.mp4" if fx_preset else out_mp4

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
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", str(crf),
        "-movflags", "+faststart", raw_mp4,
    ])

    httpd, port = _start_server(WEB_DIR)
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
            qs = f"style={style_id}&w={width}&h={height}"
            if extra_params:
                for k, v in extra_params.items():
                    qs += f"&{k}={v}"
            url = f"http://127.0.0.1:{port}/{html_file}?{qs}"
            page.goto(url, wait_until="networkidle")
            page.wait_for_function("window.__STAGE_READY__ === true", timeout=25000)

            assert proc.stdin is not None
            for i in range(n_frames):
                t = i / float(fps)
                prog = i / max(1.0, float(n_frames - 1))
                page.evaluate("s => window.renderFrame(s.t, s.p, s.i)", {"t": t, "p": prog, "i": i})
                png = page.screenshot(type="png")
                img = Image.open(io.BytesIO(png)).convert("RGB")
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
            raise RuntimeError(f"FFmpeg encode failed for {style_id}: {err[-300:]}")
    finally:
        httpd.shutdown()
        httpd.server_close()
        if proc.poll() is None:
            proc.kill()

    if fx_preset:
        from .ffmpeg_fx import apply_ffmpeg_fx
        apply_ffmpeg_fx(raw_mp4, out_mp4, preset=fx_preset, crf=crf)
        if os.path.exists(raw_mp4):
            os.unlink(raw_mp4)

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
        "style_id": style_id,
        "video": out_mp4,
        "thumb": thumb_png,
        "gif": gif_path,
        "contact_sheet": sheet,
        "media": media,
        "frames": n_frames,
        "elapsed_s": round(time.time() - t0, 2),
    }
