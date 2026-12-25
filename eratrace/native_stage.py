"""Native, deterministic upstream scene rendering (no upstream source edits).

A project scene may use a verified spec template or author an original HTML
stage against an isolated native engine. Imported upstream demo films are not
production scenes. No external network calls are allowed during capture.
"""
from __future__ import annotations

import hashlib
import http.server
import io
import json
import math
import os
from pathlib import Path
import shutil
import threading
from urllib.parse import unquote, urlsplit

from PIL import Image, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parent.parent
KIT = ROOT / 'engines_upstream/claude-animation-skills/kit'
DEPS = ROOT / 'eratrace/web/native-deps/node_modules'
THREE = ROOT / 'eratrace/web/node_modules/three'
# Only explicit, generic configurable templates are exposed. The remaining
# imported code is inventory, not a claim of a working production adapter.
TEMPLATES = {
    'ca:graph': ({'label': '', 'values': None, 'labels': [], 'final': None,
                  'prefix': '', 'suffix': '', 'decimals': 0, 'dark': False}, 4.0),
    'ca:map-route': ({'destination': None, 'minutes': None, 'distance': None,
                      'unit': 'km', 'places': [], 'accent': '#2f7cf6', 'seed': 7}, 4.0),
    'ca:breakdown': ({'title': 'Device', 'subtitle': 'Exploded view', 'labels': None,
                      'time': '9:41', 'date': '', 'accent': '#F08A5D'}, 4.2),
    'ca:minimalistic-graphics': ({'lines': None, 'steps': 5, 'light': False}, 4.0),
}
AUTHOR_ENGINES = {'ev': 'explainer-video', 'lo': 'lemo-opuscar'}
ASSET_FORMATS = {'.html', '.js', '.mjs', '.css', '.json', '.png', '.jpg', '.jpeg',
                 '.webp', '.svg', '.woff', '.woff2', '.ttf', '.otf', '.glb', '.gltf', '.bin'}


def _number(x):
    return isinstance(x, (float, int)) and not isinstance(x, bool) and math.isfinite(x)


def _text(x, limit=80):
    return isinstance(x, str) and len(x) <= limit


def _color(x):
    import re
    return isinstance(x, str) and bool(re.fullmatch(r'#[0-9A-Fa-f]{6}', x))


def template_spec(entry_id, supplied):
    if entry_id not in TEMPLATES:
        raise ValueError(f'Native spec adapter not implemented for {entry_id}; choose a supported adapter or author an original stage.')
    if not isinstance(supplied, dict):
        raise ValueError('native_stage.spec must be an object')
    defaults, duration = TEMPLATES[entry_id]
    extra = set(supplied) - set(defaults)
    if extra:
        raise ValueError(f'Unsupported native spec keys: {sorted(extra)}')
    s = {**defaults, **supplied}
    if entry_id == 'ca:graph':
        v = s['values']
        if not isinstance(v, list) or not 2 <= len(v) <= 80 or not all(_number(x) and x >= 0 for x in v) or max(v) <= 0 or v[-1] <= 0:
            raise ValueError('Graph requires 2–80 finite nonnegative values and a positive final sample')
        if not isinstance(s['labels'], list) or len(s['labels']) > len(v) or not all(_text(x, 20) for x in s['labels']):
            raise ValueError('Graph labels must be a list of short strings')
        if s['final'] is not None and not _number(s['final']):
            raise ValueError('Graph final must be numeric')
        if type(s['decimals']) is not int or not 0 <= s['decimals'] <= 3 or not all(_text(s[k], 40) for k in ('label', 'prefix', 'suffix')) or type(s['dark']) is not bool:
            raise ValueError('Invalid graph formatting')
    elif entry_id == 'ca:map-route':
        if not _text(s['destination'], 26) or not s['destination'] or not all(_number(s[k]) and s[k] > 0 for k in ('minutes', 'distance')):
            raise ValueError('Map route requires destination, positive minutes and distance')
        if not isinstance(s['places'], list) or len(s['places']) > 5 or not all(_text(x, 24) for x in s['places']) or not _color(s['accent']) or not _text(s['unit'], 4) or type(s['seed']) is not int:
            raise ValueError('Invalid map route labels, accent or seed')
        s['places'] = (s['places'] + [''] * 5)[:5]
    elif entry_id == 'ca:breakdown':
        if not isinstance(s['labels'], list) or len(s['labels']) != 6 or not all(isinstance(x, list) and 1 <= len(x) <= 2 and all(_text(y, 22) for y in x) for x in s['labels']):
            raise ValueError('Breakdown requires six [name, optional note] labels')
        if not _color(s['accent']) or not all(_text(s[k], 30) for k in ('title', 'subtitle', 'time', 'date')):
            raise ValueError('Invalid breakdown labels or accent')
    else:
        if not isinstance(s['lines'], list) or not 1 <= len(s['lines']) <= 2 or not all(_text(x, 34) for x in s['lines']) or type(s['steps']) is not int or not 3 <= s['steps'] <= 7 or type(s['light']) is not bool:
            raise ValueError('Minimal graphics requires 1–2 short lines and 3–7 steps')
        duration = .42 + min(.5, max(.3, 1.6 / (s['steps'] - 1))) * (s['steps'] - 2) + .58 + 1.6
    return s, duration


def validate_native_stage(stage):
    if not isinstance(stage, dict):
        raise ValueError('native_stage must be an object')
    eid = stage.get('entry_id', '')
    if isinstance(eid, str) and eid in TEMPLATES:
        if 'html' in stage:
            raise ValueError('Template adapter uses spec, not html')
        template_spec(eid, stage.get('spec'))
        return
    if not isinstance(eid, str) or eid.partition(':')[0] not in AUTHOR_ENGINES:
        raise ValueError('Unsupported native entry; use a spec adapter or an authored ev:/lo: stage')
    html = stage.get('html')
    if not isinstance(html, str) or not html.endswith('.html') or Path(html).is_absolute() or '..' in Path(html).parts or Path(html).parts[:1] != ('native',):
        raise ValueError('Authored native scene must point to an original HTML file under project/native/')
    if not isinstance(stage.get('spec', {}), dict):
        raise ValueError('native_stage.spec must be an object')
    # Resolve the exact registered entry instead of silently accepting a typo.
    from .adapters_upstream import find_catalog_entry
    entry = find_catalog_entry(eid)
    if not entry or entry['id'] != eid or entry.get('status') == 'excluded_trademark':
        raise ValueError(f'Unknown or excluded native entry: {eid}')


def _relative_file(root, rel):
    p = (root / rel).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file() or p.suffix.lower() not in ASSET_FORMATS:
        return None
    return p


def _font_path(name):
    if '/' in name or '\\' in name:
        return None
    f = KIT / 'fonts' / name
    if f.is_file():
        return f
    # The pinned npm fonts are installed locally, never fetched during render.
    families = ('inter-tight', 'inter', 'poppins', 'jetbrains-mono')
    for family in families:
        if name.startswith(family + '-'):
            suffix = name[len(family)+1:]
            suffix = suffix.removeprefix('latin-')
            p = DEPS / '@fontsource' / family / 'files' / f'{family}-latin-{suffix}'
            if p.is_file():
                return p
    return None


def _stage_handler(html, engine_root, authored_root, authored_name):
    class Handler(http.server.BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            import mimetypes
            path = unquote(urlsplit(self.path).path)
            if path == '/index.html' and html is not None:
                body, content_type = html.encode('utf-8'), 'text/html; charset=utf-8'
            else:
                f = None
                if path.startswith('/fonts/') and html is not None:
                    f = _font_path(path.removeprefix('/fonts/'))
                elif path == '/vendor/gsap.min.js' and html is not None:
                    f = DEPS / 'gsap/dist/gsap.min.js'
                elif path.startswith('/vendor/three/addons/') and html is not None:
                    f = _relative_file(DEPS / 'three/examples/jsm', path.removeprefix('/vendor/three/addons/'))
                elif path.startswith('/vendor/three/') and html is not None:
                    f = _relative_file(DEPS / 'three/build', path.removeprefix('/vendor/three/'))
                elif path.startswith('/node_modules/three/') and engine_root:
                    f = _relative_file(THREE, path.removeprefix('/node_modules/three/'))
                elif path.startswith('/engine/') and engine_root:
                    f = _relative_file(engine_root, path.removeprefix('/engine/'))
                elif path.startswith('/project/') and authored_root:
                    f = _relative_file(authored_root, path.removeprefix('/project/'))
                if not f or not f.is_file():
                    self.send_error(404)
                    return
                body = f.read_bytes()
                content_type = mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
                if f.suffix in ('.js', '.mjs'):
                    content_type = 'application/javascript'
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.end_headers()
            self.wfile.write(body)
    return Handler


def stage_fingerprint(stage, project_dir):
    """Include authored code and renderer code in resume hashes."""
    validate_native_stage(stage)
    h = hashlib.sha256(Path(__file__).read_bytes())
    eid = stage['entry_id']
    if eid in TEMPLATES:
        p = KIT.parent / 'skills' / eid.split(':')[1] / 'template.html'
        h.update(p.read_bytes())
        lock = DEPS.parent / 'package-lock.json'
        if lock.exists():
            h.update(lock.read_bytes())
    else:
        base = Path(project_dir).resolve() / 'native'
        p = _relative_file(base, str(Path(stage['html']).relative_to('native')))
        if not p:
            raise ValueError('Missing original native HTML scene or path outside native/')
        for f in sorted(base.rglob('*')):
            if f.is_file() and f.resolve().is_relative_to(base.resolve()) and f.suffix.lower() in ASSET_FORMATS:
                h.update(str(f.relative_to(base)).encode())
                h.update(f.read_bytes())
        # Source revisions of vendored code are recorded in the repo. Hash the
        # selected engine tree so a renderer change cannot reuse a stale chunk.
        engine = ROOT / 'engines_upstream' / AUTHOR_ENGINES[eid.partition(':')[0]]
        for f in sorted(engine.rglob('*')):
            if f.is_file() and f.suffix.lower() in ('.js', '.mjs', '.html', '.css', '.json'):
                h.update(str(f.relative_to(engine)).encode())
                h.update(f.read_bytes())
    return h.hexdigest()


def iter_native_frames(stage, project_dir, width, height, fps, duration_s, *, scene=None):
    """Yield actual RGB frames. Fail on missing hooks, errors or frozen/blank output."""
    from playwright.sync_api import sync_playwright
    validate_native_stage(stage)
    eid = stage['entry_id']
    html = engine_root = authored_root = authored_name = None
    template = eid in TEMPLATES
    if template:
        spec, native_dur = template_spec(eid, stage['spec'])
        tpl = KIT.parent / 'skills' / eid.split(':')[1] / 'template.html'
        if not (DEPS / 'three/build/three.module.js').is_file() or not (DEPS / 'gsap/dist/gsap.min.js').is_file():
            raise RuntimeError('Native dependencies missing. Run npm ci --prefix eratrace/web/native-deps first.')
        html = tpl.read_text(encoding='utf-8').replace('__SPEC__', json.dumps(spec, ensure_ascii=False).replace('<', '\\u003c')).replace('__DURATION__', str(native_dur))
        viewport = {'width': 1080, 'height': 1920}
        scale = min(1.0, max(width / 1080, height / 1920))
        path = '/index.html'
    else:
        authored_root = Path(project_dir).resolve() / 'native'
        authored_name = str(Path(stage['html']).relative_to('native')).replace('\\', '/')
        if not _relative_file(authored_root, authored_name):
            raise ValueError('Original HTML stage not found under project/native/')
        engine_root = ROOT / 'engines_upstream' / AUTHOR_ENGINES[eid.partition(':')[0]]
        viewport = {'width': width, 'height': height}
        scale = 1.0
        path = '/project/' + authored_name + '?capture=1&hud=0&aspect=' + ('9:16' if height > width else '16:9')
        native_dur = duration_s
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), _stage_handler(html, engine_root, authored_root, authored_name))
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    origin = f'http://127.0.0.1:{server.server_port}'
    errors = []
    frame_hashes = set()
    n = max(2, round(duration_s * fps))
    try:
        with sync_playwright() as p:
            chrome = os.environ.get('ERATRACE_CHROMIUM') or shutil.which('chromium') or shutil.which('google-chrome') or shutil.which('chromium-browser')
            browser = p.chromium.launch(headless=True, executable_path=chrome, args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
            try:
                context = browser.new_context(viewport=viewport, device_scale_factor=scale, service_workers='block')
                context.route('**/*', lambda r: r.continue_() if r.request.url.startswith((origin + '/', 'data:', 'blob:')) else r.abort())
                page = context.new_page()
                page.on('pageerror', lambda exc: errors.append(str(exc)))
                page.on('response', lambda r: errors.append(f'{r.status} {r.url}') if r.status >= 400 and not r.url.endswith('/favicon.ico') else None)
                page.on('requestfailed', lambda r: errors.append(f'Blocked or failed resource: {r.url}') if not r.url.endswith('/favicon.ico') else None)
                cfg = {'spec': stage.get('spec', {}), 'scene': scene or {}, 'duration': duration_s, 'width': width, 'height': height, 'fps': fps}
                page.add_init_script('window.ERATRACE_SCENE = ' + json.dumps(cfg, ensure_ascii=False).replace('<', '\\u003c') + '; const old = window.addEventListener; window.addEventListener = function(type, ...args) { if(type === "hf-seek") window.__eratraceHF = true; return old.call(this, type, ...args); };')
                page.goto(origin + path, wait_until='load', timeout=30000)
                page.wait_for_function('''() => (window.READY === true && typeof window.render === 'function') || !!window.__timelines?.main || window.__eratraceHF === true''', timeout=20000)
                page.evaluate('async () => { await document.fonts.ready; if (window.__hf?.buildReady) await Promise.all(Object.values(window.__hf.buildReady)); }')
                for i in range(n):
                    t = i / max(1, n - 1) * native_dur if template else i / fps
                    page.evaluate('''async (t) => { if (window.READY === true && typeof window.render === 'function') await window.render(t); else if (window.__timelines?.main) window.__timelines.main.pause().time(Math.min(t, window.__timelines.main.duration())); else if (window.__eratraceHF) window.dispatchEvent(new CustomEvent('hf-seek',{detail:{time:t}})); else throw Error('Native seek hook missing'); }''', t)
                    if errors:
                        raise RuntimeError('Native stage error: ' + '; '.join(errors[:3]))
                    png = page.screenshot(type='png', timeout=30000, animations='allow')
                    im = Image.open(io.BytesIO(png)).convert('RGB')
                    if im.size != (width, height):
                        fitted = ImageOps.contain(im, (width, height), Image.Resampling.LANCZOS)
                        im = Image.new('RGB', (width, height), '#080c12')
                        im.paste(fitted, ((width - fitted.width)//2, (height - fitted.height)//2))
                    if i in {0, n//4, n//2, 3*n//4, n-1}:
                        small = im.resize((64, 64))
                        if max(ImageStat.Stat(small).stddev) > 1:
                            frame_hashes.add(hashlib.sha256(small.tobytes()).digest())
                    yield im
                if len(frame_hashes) < 2:
                    raise RuntimeError('Native stage produced blank or frozen output; no successful render recorded')
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
