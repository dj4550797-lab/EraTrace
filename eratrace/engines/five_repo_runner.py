"""Exact native-engine runner for all 5 core MIT upstream visual suites.

Runs each repository's real executable engine isolated inside `engines_upstream/`
with runtime-only dependencies under gitignored `engines_upstream/_runtime/`:
  1. explainer-video      (HTML + Three.js, window.render(t))
  2. lemo-opuscar         (MIT code only, HTML + Canvas/WebGL, window.render(t))
  3. code-cartoon-skill   (balloon.html, 16-style continuous film, window.draw(t))
  4. claude-animation-skills (template.html + runtime GSAP/Three, gsap.globalTimeline.seek(t))
  5. stickman-video-director (b10-window @napi-rs/canvas + b5 pure-SVG stages)

Zero paid APIs, zero outbound network requests, zero Cairo substitutions.
"""

from __future__ import annotations

import base64
import http.server
import io
import json
import os
import re
import shutil
import socketserver
import subprocess
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from PIL import Image

from ..qa import extract_contact_sheet, probe_media

REPO_ROOT = Path(__file__).resolve().parents[2]
RUNTIME_NM = REPO_ROOT / "engines_upstream" / "_runtime" / "node_modules"
THREE159_DIR = REPO_ROOT / "engines_upstream" / "_runtime" / "three159" / "node_modules" / "three"
THREE170_DIR = RUNTIME_NM / "three"
GSAP_MIN = RUNTIME_NM / "gsap" / "dist" / "gsap.min.js"

FONT_STUB_JS = r"""
(() => {
  if (typeof FontFace !== 'undefined') {
    const _o = FontFace.prototype.load;
    FontFace.prototype.load = function() { return _o.apply(this, arguments).catch(() => this); };
  }
  if (document.fonts && typeof document.fonts.load === 'function') {
    const _f = document.fonts.load.bind(document.fonts);
    document.fonts.load = (...a) => _f(...a).catch(() => []);
  }
})();
"""

DEFAULT_CAS_10 = [
    "kurzgesagt",
    "anthropic",
    "dan-koe",
    "graph",
    "minimalistic-graphics",
    "ps2",
    "map-route",
    "low-poly",
    "minecraft",
    "breakdown",
]


def _ffmpeg_bin() -> str:
    ff = shutil.which("ffmpeg")
    if not ff:
        raise RuntimeError("ffmpeg is required.")
    return ff


def _make_artifacts(out_mp4: str, thumb_png: Optional[str], gif_path: Optional[str], qa_jpg: Optional[str], duration_s: float) -> Dict[str, Any]:
    ff = _ffmpeg_bin()
    if thumb_png:
        os.makedirs(os.path.dirname(os.path.abspath(thumb_png)), exist_ok=True)
        subprocess.run(
            [ff, "-y", "-ss", f"{min(duration_s * 0.35, 14.0):.2f}", "-i", out_mp4, "-frames:v", "1", "-vf", "scale=640:-1", thumb_png],
            capture_output=True, shell=False,
        )
    if gif_path:
        os.makedirs(os.path.dirname(os.path.abspath(gif_path)), exist_ok=True)
        subprocess.run(
            [
                ff, "-y", "-t", "12", "-i", out_mp4,
                "-vf", "fps=4,scale=360:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=80[p];[s1][p]paletteuse",
                "-loop", "0", gif_path,
            ],
            capture_output=True, shell=False,
        )
    sheet = extract_contact_sheet(out_mp4, qa_jpg, num_frames=8) if qa_jpg else None
    return {"thumb": thumb_png, "gif": gif_path, "contact_sheet": sheet, "media": probe_media(out_mp4)}


def _concat_mp4s(segments: Sequence[str], out_mp4: str, width: int, height: int, fps: int, crf: int = 26) -> None:
    ff = _ffmpeg_bin()
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for seg in segments:
            safe = os.path.abspath(seg).replace("'", "'\\''")
            lst.write(f"file '{safe}'\n")
        list_path = lst.name
    try:
        r = subprocess.run(
            [
                ff, "-y", "-f", "concat", "-safe", "0", "-i", list_path,
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,fps={fps},format=yuv420p",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-an", "-movflags", "+faststart", out_mp4,
            ],
            capture_output=True, shell=False,
        )
        if r.returncode != 0:
            raise RuntimeError(f"FFmpeg concat failed: {r.stderr.decode(errors='ignore')[-400:]}")
    finally:
        if os.path.exists(list_path):
            os.unlink(list_path)


def _serve_dir(root_dir: str, extra_map: Optional[Dict[str, Path]] = None, html_overrides: Optional[Dict[str, bytes]] = None):
    extra_map = extra_map or {}
    html_overrides = html_overrides or {}

    class _H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=root_dir, **kwargs)

        def log_message(self, fmt, *args):
            return

        def translate_path(self, path: str) -> str:
            clean = path.split("?", 1)[0].split("#", 1)[0]
            for prefix, target_dir in extra_map.items():
                if clean.startswith(prefix):
                    rel = clean[len(prefix):].lstrip("/")
                    cand = (target_dir / rel).resolve()
                    if str(cand).startswith(str(target_dir.resolve())) and cand.exists():
                        return str(cand)
            return super().translate_path(path)

        def do_GET(self):
            clean = self.path.split("?", 1)[0]
            if clean in html_overrides:
                body = html_overrides[clean]
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if clean.endswith("favicon.ico"):
                self.send_response(204)
                self.end_headers()
                return
            if clean.endswith((".woff2", ".woff", ".ttf")) and not os.path.exists(self.translate_path(self.path)):
                self.send_response(404)
                self.end_headers()
                return
            super().do_GET()

    httpd = socketserver.TCPServer(("127.0.0.1", 0), _H)
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, httpd.server_address[1]


def _chromium_args() -> List[str]:
    return [
        "--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
        "--ignore-gpu-blocklist", "--no-sandbox",
    ]


def _open_ffmpeg_pipe(out_mp4: str, width: int, height: int, fps: int, crf: int = 26) -> subprocess.Popen:
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    return subprocess.Popen(
        [
            _ffmpeg_bin(), "-y", "-f", "rawvideo", "-vcodec", "rawvideo",
            "-s", f"{width}x{height}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
            "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast",
            "-crf", str(crf), "-movflags", "+faststart", out_mp4,
        ],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE, shell=False,
    )


def render_code_cartoon_demo(
    out_mp4: str,
    *,
    duration_s: float = 40.0,
    start_t: float = 0.0,
    width: int = 540,
    height: int = 960,
    fps: int = 8,
    crf: int = 26,
    only_scenes: Optional[str] = "book,comic,pixel,chrome",
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    qa_jpg: Optional[str] = None,
) -> Dict[str, Any]:
    """Render exact native code-cartoon-skill `balloon.html` continuous animation."""
    from playwright.sync_api import sync_playwright

    root = REPO_ROOT / "engines_upstream" / "code-cartoon-skill" / "example"
    if not (root / "balloon.html").exists():
        return {"ok": False, "error": "engines_upstream/code-cartoon-skill/example/balloon.html missing"}
    if not THREE159_DIR.exists():
        return {"ok": False, "error": "Run: npm --prefix engines_upstream/_runtime/three159 install three@0.159.0"}

    t0 = time.time()
    extra = {"/node_modules/three/": THREE159_DIR}
    httpd, port = _serve_dir(str(root), extra_map=extra)
    proc = _open_ffmpeg_pipe(out_mp4, width, height, fps, crf)
    n_frames = max(2, int(round(duration_s * fps)))
    errs: List[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=_chromium_args())
            page = browser.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=max(0.5, width / 1080.0))
            page.add_init_script(FONT_STUB_JS)
            page.on("pageerror", lambda e: errs.append(str(e)[:120]))
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith((f"http://127.0.0.1:{port}", "data:", "blob:")) else r.abort())
            qs = f"?only={only_scenes}&t={start_t}" if only_scenes else f"?t={start_t}"
            page.goto(f"http://127.0.0.1:{port}/balloon.html{qs}", wait_until="domcontentloaded", timeout=30000)
            page.wait_for_function("window.ready && typeof window.draw === 'function'", timeout=25000)
            page.evaluate("() => window.ready")
            assert proc.stdin is not None
            for i in range(n_frames):
                t = start_t + i / float(fps)
                page.evaluate("(ts) => window.draw(ts)", t)
                raw = page.screenshot(type="jpeg", quality=90, clip={"x": 0, "y": 0, "width": 1080, "height": 1920}, timeout=25000)
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                if im.size != (width, height):
                    im = im.resize((width, height), Image.Resampling.LANCZOS)
                proc.stdin.write(im.tobytes())
            browser.close()
        proc.stdin.close()
        err = proc.stderr.read().decode(errors="ignore") if proc.stderr else ""
        if proc.wait() != 0:
            return {"ok": False, "error": err[-300:], "errs": errs[:4]}
    except Exception as exc:
        if proc.poll() is None:
            proc.kill()
        return {"ok": False, "error": str(exc), "errs": errs[:4]}
    finally:
        httpd.shutdown()
        httpd.server_close()

    art = _make_artifacts(out_mp4, thumb_png, gif_path, qa_jpg, duration_s)
    return {
        "ok": bool(art["media"].get("ok")),
        "repo": "code-cartoon-skill",
        "license": "MIT (upstream isolated)",
        "file": out_mp4,
        "res": f"{width}x{height}@{fps}fps",
        "dur": f"{duration_s:.1f}s",
        "elapsed_s": round(time.time() - t0, 2),
        "errs": errs[:4],
        **art,
    }


def render_claude_anim_single(
    slug: str,
    out_mp4: str,
    *,
    duration_s: float = 4.0,
    width: int = 540,
    height: int = 960,
    fps: int = 8,
    crf: int = 26,
) -> Dict[str, Any]:
    """Render one exact native claude-animation-skills `template.html` via isolated GSAP + Three.js."""
    from playwright.sync_api import sync_playwright

    skill_dir = REPO_ROOT / "engines_upstream" / "claude-animation-skills" / "skills" / slug
    cas_fonts = REPO_ROOT / "engines_upstream" / "claude-animation-skills" / "kit" / "fonts"
    tpl_path = skill_dir / "template.html"
    if not tpl_path.exists():
        return {"ok": False, "error": f"Missing claude-animation-skills template: {slug}"}
    if not GSAP_MIN.exists():
        return {"ok": False, "error": "Run: npm --prefix engines_upstream/_runtime install gsap"}

    html = tpl_path.read_text(encoding="utf-8")
    # Resolve specs cleanly (handles non-literal DEFAULTS like BUILT_IN, values=None, and world.json)
    defaults: Dict[str, Any] = {}
    if slug == "anthropic":
        defaults = {"title": "Keep going", "worlds": ["savanna", "steppe", "sea", "dune", "ice", "orbit", "moon", "mars"], "grain": 1}
    elif slug == "graph":
        defaults = {"label": "Solar Output", "values": [12, 24, 38, 61, 89, 128], "labels": ["2021", "2022", "2023", "2024", "2025", "2026"], "suffix": " GW", "dark": False}
    elif slug == "vox":
        w_json = skill_dir / "world.json"
        world_data = json.loads(w_json.read_text(encoding="utf-8")) if w_json.exists() else {}
        defaults = {
            "title": ["Why planes", "avoid Tibet"], "highlight": "Tibet", "label": "avg 14,800 ft",
            "region": "TIBET", "from": "EUROPE", "to": "EAST ASIA", "accent": "#ffd800", "line": "#e0261c",
            "world": world_data,
        }
    else:
        bp = skill_dir / "build.py"
        if bp.exists():
            try:
                import ast
                tree = ast.parse(bp.read_text(encoding="utf-8"))
                for node in tree.body:
                    if isinstance(node, ast.Assign):
                        for tgt in node.targets:
                            if isinstance(tgt, ast.Name) and tgt.id == "DEFAULTS":
                                defaults = ast.literal_eval(node.value)
            except Exception:
                defaults = {}
    html = html.replace("__DURATION__", f"{duration_s:.3f}")
    html = html.replace("__SPEC__", json.dumps(defaults, ensure_ascii=False).replace("</", "<\\/"))
    # Capture all gsap.timeline({paused:true}) instances and scrub them synchronously
    gsap_patch = """<script src="vendor/gsap.min.js"></script><script>
window.__CAS_TLS__ = [];
if (window.gsap && typeof window.gsap.timeline === 'function') {
  const _origTL = window.gsap.timeline.bind(window.gsap);
  window.gsap.timeline = function(...args) {
    const tl = _origTL(...args);
    window.__CAS_TLS__.push(tl);
    return tl;
  };
}
</script>"""
    html = html.replace('<script src="vendor/gsap.min.js"></script>', gsap_patch, 1)
    hook = """<script>
window.__CAS_SEEK__ = (t) => {
  if (window.gsap && window.gsap.globalTimeline) {
    window.gsap.globalTimeline.pause();
    window.gsap.globalTimeline.time(t, false);
  }
  for (const tl of (window.__CAS_TLS__ || [])) {
    try { tl.pause(); tl.time(t, false); } catch (e) {}
  }
  if (typeof window.render === 'function') window.render(t);
  if (typeof window.seek === 'function') window.seek(t);
};
</script></body>"""
    html = html.replace("</body>", hook) if "</body>" in html else html + hook

    extra = {
        "/vendor/three/addons/": THREE170_DIR / "examples" / "jsm",
        "/vendor/three/": THREE170_DIR / "build",
        "/fonts/": cas_fonts,
    }
    overrides = {
        "/index.html": html.encode("utf-8"),
        "/vendor/gsap.min.js": GSAP_MIN.read_bytes(),
    }

    t0 = time.time()
    httpd, port = _serve_dir(str(skill_dir), extra_map=extra, html_overrides=overrides)
    proc = _open_ffmpeg_pipe(out_mp4, width, height, fps, crf)
    n_frames = max(2, int(round(duration_s * fps)))
    errs: List[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=_chromium_args())
            page = browser.new_page(viewport={"width": 1080, "height": 1920})
            page.add_init_script(FONT_STUB_JS)
            page.on("pageerror", lambda e: errs.append(str(e)[:120]))
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith((f"http://127.0.0.1:{port}", "data:", "blob:")) else r.abort())
            page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(800)
            assert proc.stdin is not None
            for i in range(n_frames):
                t = i / float(fps)
                page.evaluate("(ts) => window.__CAS_SEEK__ && window.__CAS_SEEK__(ts)", t)
                raw = page.screenshot(type="jpeg", quality=88, clip={"x": 0, "y": 0, "width": 1080, "height": 1920}, timeout=20000)
                im = Image.open(io.BytesIO(raw)).convert("RGB")
                if im.size != (width, height):
                    im = im.resize((width, height), Image.Resampling.LANCZOS)
                proc.stdin.write(im.tobytes())
            browser.close()
        proc.stdin.close()
        err = proc.stderr.read().decode(errors="ignore") if proc.stderr else ""
        if proc.wait() != 0:
            return {"ok": False, "error": err[-300:], "errs": errs[:4]}
    except Exception as exc:
        if proc.poll() is None:
            proc.kill()
        return {"ok": False, "error": str(exc), "errs": errs[:4]}
    finally:
        httpd.shutdown()
        httpd.server_close()

    return {"ok": True, "slug": slug, "file": out_mp4, "elapsed_s": round(time.time() - t0, 2), "errs": errs[:3]}


def render_claude_anim_40s(
    out_mp4: str,
    *,
    slugs: Optional[List[str]] = None,
    per_style_s: float = 4.0,
    width: int = 540,
    height: int = 960,
    fps: int = 8,
    crf: int = 26,
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    qa_jpg: Optional[str] = None,
) -> Dict[str, Any]:
    """Render 10 distinct native claude-animation-skills templates back-to-back = exact 40.0s."""
    chosen = slugs or DEFAULT_CAS_10
    t0 = time.time()
    tmp_dir = Path(tempfile.mkdtemp(prefix="eratrace_cas_"))
    segs: List[str] = []
    details: List[Dict[str, Any]] = []
    try:
        for s in chosen:
            seg = str(tmp_dir / f"{s}.mp4")
            r = render_claude_anim_single(s, seg, duration_s=per_style_s, width=width, height=height, fps=fps, crf=crf)
            details.append(r)
            if r.get("ok") and os.path.exists(seg):
                segs.append(seg)
        if not segs:
            return {"ok": False, "error": "No claude-animation-skills segments succeeded.", "details": details}
        _concat_mp4s(segs, out_mp4, width, height, fps, crf=crf)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    dur = len(segs) * per_style_s
    art = _make_artifacts(out_mp4, thumb_png, gif_path, qa_jpg, dur)
    return {
        "ok": bool(art["media"].get("ok")),
        "repo": "claude-animation-skills",
        "license": "MIT (upstream isolated; runtime GSAP not redistributed)",
        "file": out_mp4,
        "styles_rendered": [d["slug"] for d in details if d.get("ok")],
        "res": f"{width}x{height}@{fps}fps",
        "dur": f"{dur:.1f}s",
        "elapsed_s": round(time.time() - t0, 2),
        "errs": [f"{d['slug']}:{d['errs'][0]}" for d in details if d.get("errs")][:4],
        **art,
    }


def render_stickman_director_40s(
    out_mp4: str,
    *,
    width: int = 960,
    height: int = 540,
    fps: int = 8,
    crf: int = 25,
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    qa_jpg: Optional[str] = None,
) -> Dict[str, Any]:
    """Render 40.0s of 100% unique native stickman-video-director animations (zero looping):
    0–20s: b10-window (@napi-rs/canvas IK night-window short)
    20–30s: b5-causal-interruption (pure SVG human + dog + chair)
    30–40s: b5-mei-event-relay (pure SVG coffee spill & phone relay)
    """
    from playwright.sync_api import sync_playwright

    svd_root = REPO_ROOT / "engines_upstream" / "stickman-video-director" / "skills" / "directing-stickman-videos" / "examples"
    t0 = time.time()
    tmp_dir = Path(tempfile.mkdtemp(prefix="eratrace_svd_"))
    ff = _ffmpeg_bin()
    segs: List[str] = []
    errs: List[str] = []

    try:
        # 1) 20.0s of b10-window via exact Node @napi-rs/canvas stage.cjs
        seg_b10 = str(tmp_dir / "b10_window.mp4")
        b10_dir = svd_root / "b10-window"
        b10_fps = fps
        n_b10 = 20 * b10_fps
        step_60 = max(1, round(60 / b10_fps))
        driver = tmp_dir / "run_b10.cjs"
        driver.write_text(
            f"""
const stage = require({json.dumps(str(b10_dir / "stage.cjs"))});
const total = {n_b10};
for (let i = 0; i < total; i++) {{
  stage.frame(Math.min(1199, Math.round(i * 60 / {b10_fps})));
  const b = stage.main.data();
  for (let off = 0; off < b.length; ) {{
    off += require('fs').writeSync(1, b, off, b.length - off);
  }}
}}
""",
            encoding="utf-8",
        )
        env = dict(os.environ)
        env["NODE_PATH"] = str(RUNTIME_NM)
        n_proc = subprocess.Popen(["node", str(driver)], cwd=str(b10_dir), stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, shell=False)
        v_proc = subprocess.Popen(
            [
                ff, "-y", "-f", "rawvideo", "-video_size", "1080x1920", "-pix_fmt", "rgba",
                "-framerate", str(b10_fps), "-i", "-",
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:#0c1324,format=yuv420p",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-an", seg_b10,
            ],
            stdin=n_proc.stdout, stderr=subprocess.PIPE, shell=False,
        )
        assert n_proc.stdout is not None
        n_proc.stdout.close()
        n_err = n_proc.stderr.read().decode(errors="ignore") if n_proc.stderr else ""
        v_err = v_proc.stderr.read().decode(errors="ignore") if v_proc.stderr else ""
        if n_proc.wait() == 0 and v_proc.wait() == 0:
            segs.append(seg_b10)
        else:
            errs.append(f"b10:{n_err[-120:] or v_err[-120:]}")

        # 2) 10.0s of b5-causal-interruption (pure SVG) + 10.0s of b5-mei-event-relay (pure SVG)
        svg_script = tmp_dir / "dump_svg.cjs"
        svg_script.write_text(
            f"""
const dog = require({json.dumps(str(svd_root / "b5-causal-interruption" / "stage.cjs"))});
const mei = require({json.dumps(str(svd_root / "b5-mei-event-relay" / "render-frame.cjs"))});
const mode = process.argv[2], t = Number(process.argv[3]);
if (mode === 'dog') {{
  process.stdout.write(`<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080"><rect width="1920" height="1080" fill="#EBE7E1"/>${{dog.draw(t)}}<text x="120" y="180" fill="#1E1C1A" font-family="DejaVu Sans,sans-serif" font-size="68" font-weight="900">WHY YOUR LAP?</text></svg>`);
}} else {{
  process.stdout.write(mei.frame(Math.min(mei.LAST_TIME - 0.01, t)));
}}
""",
            encoding="utf-8",
        )
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=_chromium_args())
            page = browser.new_page(viewport={"width": width, "height": height})
            for mode, seg_name, dur in [("dog", "b5_dog.mp4", 10.0), ("mei", "b5_mei.mp4", 10.0)]:
                seg_p = str(tmp_dir / seg_name)
                proc = _open_ffmpeg_pipe(seg_p, width, height, fps, crf)
                nf = int(round(dur * fps))
                assert proc.stdin is not None
                for i in range(nf):
                    t = i / float(fps)
                    svg_bytes = subprocess.check_output(["node", str(svg_script), mode, f"{t:.4f}"], shell=False)
                    html = (
                        f"<!doctype html><html><head><style>"
                        f"html,body{{margin:0;padding:0;width:{width}px;height:{height}px;background:#EBE7E1;overflow:hidden;}}"
                        f"svg{{width:{width}px!important;height:{height}px!important;display:block;}}"
                        f"</style></head><body>{svg_bytes.decode('utf-8')}</body></html>"
                    )
                    page.set_content(html, wait_until="load")
                    png = page.screenshot(type="jpeg", quality=92, timeout=15000)
                    im = Image.open(io.BytesIO(png)).convert("RGB")
                    if im.size != (width, height):
                        im = im.resize((width, height), Image.Resampling.LANCZOS)
                    proc.stdin.write(im.tobytes())
                proc.stdin.close()
                proc.wait()
                segs.append(seg_p)
            browser.close()

        if len(segs) < 1:
            return {"ok": False, "error": "No stickman segments rendered", "errs": errs}
        _concat_mp4s(segs, out_mp4, width, height, fps, crf=crf)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    art = _make_artifacts(out_mp4, thumb_png, gif_path, qa_jpg, 40.0)
    return {
        "ok": bool(art["media"].get("ok")),
        "repo": "stickman-video-director",
        "license": "MIT (upstream isolated)",
        "file": out_mp4,
        "res": f"{width}x{height}@{fps}fps",
        "dur": f"{art['media'].get('video_duration_s', 0.0):.1f}s",
        "elapsed_s": round(time.time() - t0, 2),
        "errs": errs[:4],
        **art,
    }


def render_explainer_video_40s(
    out_mp4: str,
    *,
    entries: Optional[List[Tuple[str, float, float]]] = None,
    width: int = 960,
    height: int = 540,
    fps: int = 8,
    crf: int = 25,
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    qa_jpg: Optional[str] = None,
) -> Dict[str, Any]:
    """Render exact 40.0s native explainer-video reel (default: 20s 3d-globe + 20s battle-map)."""
    from ..adapters_upstream import render_upstream_html_demo

    plan = entries or [("ev:3d-globe-network", 0.0, 20.0), ("ev:battle-map-tactics", 0.0, 20.0)]
    t0 = time.time()
    tmp_dir = Path(tempfile.mkdtemp(prefix="eratrace_ev40_"))
    segs: List[str] = []
    errs: List[str] = []
    try:
        for idx, (eid, st, dur) in enumerate(plan):
            seg = str(tmp_dir / f"ev_{idx}.mp4")
            r = render_upstream_html_demo(eid, seg, width=width, height=height, fps=fps, duration_s=dur, start_t=st, crf=crf)
            if r.get("ok") and os.path.exists(seg):
                segs.append(seg)
            else:
                errs.append(f"{eid}:{r.get('error')}")
        if not segs:
            return {"ok": False, "error": "No explainer-video segments rendered", "errs": errs}
        _concat_mp4s(segs, out_mp4, width, height, fps, crf=crf)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    art = _make_artifacts(out_mp4, thumb_png, gif_path, qa_jpg, 40.0)
    return {
        "ok": bool(art["media"].get("ok")),
        "repo": "explainer-video",
        "license": "MIT (upstream isolated)",
        "entries": [p[0] for p in plan],
        "file": out_mp4,
        "res": f"{width}x{height}@{fps}fps",
        "dur": f"{art['media'].get('video_duration_s', 0.0):.1f}s",
        "elapsed_s": round(time.time() - t0, 2),
        "errs": errs[:4],
        **art,
    }


def render_lemo_opuscar_40s(
    out_mp4: str,
    *,
    entry_id: str = "lo:bauhaus-shapes",
    duration_s: float = 40.0,
    start_t: float = 0.0,
    width: int = 960,
    height: int = 540,
    fps: int = 8,
    crf: int = 25,
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    qa_jpg: Optional[str] = None,
) -> Dict[str, Any]:
    """Render continuous exact 40.0s native lemo-opuscar film (MIT code only)."""
    from ..adapters_upstream import render_upstream_html_demo

    t0 = time.time()
    r = render_upstream_html_demo(
        entry_id, out_mp4, width=width, height=height, fps=fps, duration_s=duration_s, start_t=start_t, crf=crf,
        thumb_png=thumb_png, gif_path=gif_path, contact_sheet_jpg=qa_jpg,
    )
    return {
        "ok": bool(r.get("ok")),
        "repo": "lemo-opuscar",
        "entry_id": entry_id,
        "license": "MIT code only (LemoLab, docs excluded)",
        "file": out_mp4,
        "res": f"{width}x{height}@{fps}fps",
        "dur": f"{r.get('media', {}).get('video_duration_s', 0.0):.1f}s",
        "elapsed_s": round(time.time() - t0, 2),
        "errs": r.get("page_errors", [])[:4],
        "media": r.get("media"),
        "thumb": thumb_png,
        "gif": gif_path,
        "contact_sheet": r.get("contact_sheet"),
    }
