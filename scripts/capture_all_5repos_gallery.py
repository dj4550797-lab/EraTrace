#!/usr/bin/env python3
"""Capture real live preview frames directly from every pure-code MIT upstream engine.

Scans `docs/gallery/data/upstream_230_audit.json`, opens each `pure_code_webgl_or_canvas`
HTML engine locally (strict offline, zero paid APIs) in headless Chromium, captures a real
480x270 JPEG frame at a representative animated timestamp, saves it into
`docs/gallery/five_repos_all/thumbs/`, builds compact composite contact boards for
README.md, and writes `docs/gallery/five_repos_all/live_thumbs_index.json`.

Resumable: pass `--resume` to skip already-captured entries.
"""

from __future__ import annotations

import argparse
import base64
import io
import json
import os
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eratrace.adapters_upstream import _FONT_FALLBACK_JS, _start_local_server
from eratrace.renderer.base import get_font

OUT_DIR = ROOT / "docs" / "gallery" / "five_repos_all" / "thumbs"
INDEX_PATH = ROOT / "docs" / "gallery" / "five_repos_all" / "live_thumbs_index.json"


def _make_board(entries: list[dict], title: str, out_jpg: Path, cols: int = 8, tw: int = 240, th: int = 135) -> None:
    ok_items = [e for e in entries if e.get("ok") and os.path.exists(ROOT / e["thumb_fs"])]
    if not ok_items:
        return
    rows = (len(ok_items) + cols - 1) // cols
    pad = 8
    header = 64
    bw = cols * tw + (cols + 1) * pad
    bh = header + rows * (th + 22) + pad
    board = Image.new("RGB", (bw, bh), (8, 12, 20))
    d = ImageDraw.Draw(board)
    d.text((pad, 14), title, fill=(248, 250, 252), font=get_font("sans_bold", 24))
    d.text((pad, 42), f"{len(ok_items)} real live-captured frames from isolated MIT upstream engines (NOT Flixora original art)", fill=(148, 163, 184), font=get_font("sans_regular", 13))
    fl = get_font("mono", 10)
    for i, e in enumerate(ok_items):
        r, c = divmod(i, cols)
        x = pad + c * (tw + pad)
        y = header + r * (th + 22)
        try:
            im = Image.open(ROOT / e["thumb_fs"]).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
            board.paste(im, (x, y))
        except Exception:
            continue
        d.rectangle((x, y, x + tw, y + th), outline=(45, 65, 95), width=1)
        d.text((x + 2, y + th + 3), e["slug"][:28], fill=(203, 213, 225), font=fl)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    board.save(out_jpg, quality=84, optimize=True)


def capture_suite(suite: str, items: list[dict], *, limit: int = 0, resume: bool = True, existing: dict | None = None) -> list[dict]:
    from playwright.sync_api import sync_playwright

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prefix = "ev" if suite == "explainer-video" else "lo"
    targets = [x for x in items if x.get("class") == "pure_code_webgl_or_canvas"]
    if limit > 0:
        targets = targets[:limit]

    existing = existing or {}
    results = []
    engine_root = str((ROOT / "engines_upstream" / suite).resolve())
    httpd, port = _start_local_server(engine_root)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist", "--no-sandbox"],
            )
            for idx, item in enumerate(targets, 1):
                slug = item["slug"]
                eid = f"{prefix}:{slug}"
                out_jpg = OUT_DIR / f"{prefix}_{slug}.jpg"
                rel_fs = str(out_jpg.relative_to(ROOT))
                rel_web = str(out_jpg.relative_to(ROOT / "docs"))
                if resume and out_jpg.exists() and out_jpg.stat().st_size > 2000:
                    rec = existing.get(eid) or {"id": eid, "suite": suite, "slug": slug, "ok": True, "uses_three": bool(item.get("uses_three")), "thumb": rel_web, "thumb_fs": rel_fs}
                    results.append(rec)
                    continue
                ep = ROOT / item["entry"]
                if not ep.exists():
                    continue
                rel_url = str(ep.resolve().relative_to(Path(engine_root))).replace("\\", "/")
                qs = "?capture=1&hud=0" if suite == "explainer-video" else ""
                url = f"http://127.0.0.1:{port}/{rel_url}{qs}"
                t_sample = 4.0 if suite == "explainer-video" else 8.0
                ok = False
                err = ""
                page = browser.new_page(viewport={"width": 960, "height": 540})
                page.set_default_timeout(12000)
                import signal
                def _on_alarm(_sig, _frm):
                    raise TimeoutError("style_capture_25s")
                old_h = signal.signal(signal.SIGALRM, _on_alarm)
                signal.alarm(25)
                try:
                    page.add_init_script(_FONT_FALLBACK_JS)
                    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith((f"http://127.0.0.1:{port}", "data:", "blob:")) else r.abort())
                    page.goto(url, wait_until="domcontentloaded", timeout=14000)
                    try:
                        page.wait_for_function("window.READY === true || window.__STAGE_READY__ === true", timeout=9000)
                    except Exception:
                        page.wait_for_timeout(1200)
                    page.evaluate(
                        """async (ts) => {
                          if (typeof window.render === 'function') await window.render(ts);
                          else if (typeof window.seek === 'function') window.seek(ts);
                          else if (typeof window.draw === 'function') window.draw(ts);
                        }""",
                        t_sample,
                    )
                    data_url = page.evaluate(
                        """() => {
                          const cs = [...document.querySelectorAll('canvas')];
                          if (!cs.length) return null;
                          const best = cs.sort((a,b)=>(b.width*b.height)-(a.width*a.height))[0];
                          const t = document.createElement('canvas'); t.width = 480; t.height = 270;
                          t.getContext('2d').drawImage(best, 0, 0, 480, 270);
                          return t.toDataURL('image/jpeg', 0.85);
                        }"""
                    )
                    if data_url and "," in data_url:
                        raw = base64.b64decode(data_url.split(",", 1)[1])
                        im = Image.open(io.BytesIO(raw)).convert("RGB")
                        extrema = im.getextrema()
                        spread = sum(hi - lo for lo, hi in extrema)
                        if spread > 30:
                            im.save(out_jpg, quality=84, optimize=True)
                            ok = True
                        else:
                            err = "flat_frame"
                    else:
                        png = page.screenshot(type="jpeg", quality=82, timeout=8000)
                        im = Image.open(io.BytesIO(png)).convert("RGB").resize((480, 270), Image.Resampling.LANCZOS)
                        im.save(out_jpg, quality=84, optimize=True)
                        ok = True
                except Exception as exc:
                    err = str(exc)[:90]
                finally:
                    signal.alarm(0)
                    signal.signal(signal.SIGALRM, old_h)
                    try:
                        page.close()
                    except Exception:
                        pass
                if idx % 10 == 0 or not ok:
                    print(f"[{prefix}] {idx}/{len(targets)} {slug}: ok={ok} {err}", flush=True)
                results.append({"id": eid, "suite": suite, "slug": slug, "ok": ok, "err": err, "uses_three": bool(item.get("uses_three")), "thumb": rel_web, "thumb_fs": rel_fs})
            browser.close()
    finally:
        httpd.shutdown()
        httpd.server_close()
    return results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--suite", default="all", choices=["all", "explainer-video", "lemo-opuscar"])
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--no-resume", dest="resume", action="store_false")
    args = ap.parse_args()

    audit = json.loads((ROOT / "docs" / "gallery" / "data" / "upstream_230_audit.json").read_text(encoding="utf-8"))
    existing_list = json.loads(INDEX_PATH.read_text(encoding="utf-8")) if INDEX_PATH.exists() else []
    existing_map = {x["id"]: x for x in existing_list}

    all_res = dict(existing_map)
    for suite in ("explainer-video", "lemo-opuscar"):
        if args.suite not in ("all", suite):
            continue
        res = capture_suite(suite, audit.get(suite, []), limit=args.limit, resume=args.resume, existing=existing_map)
        for r in res:
            all_res[r["id"]] = r
        final_list = list(all_res.values())
        INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
        INDEX_PATH.write_text(json.dumps(final_list, indent=2), encoding="utf-8")
        sub = [x for x in final_list if x["suite"] == suite]
        board_name = "board_explainer_video_all.jpg" if suite == "explainer-video" else "board_lemo_opuscar_all.jpg"
        _make_board(sub, f"{suite} — Live Captured Visual Library", ROOT / "docs" / "gallery" / "five_repos_all" / board_name)
        print(f"SAVED {suite}: ok={sum(1 for x in sub if x.get('ok'))}/{len(sub)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
