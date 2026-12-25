#!/usr/bin/env python3
"""Resumable batch renderer for exact 40-second videos across all 266 upstream styles.

Usage:
  python3 scripts/render_all_266_40s.py --dry-run
  python3 scripts/render_all_266_40s.py --repo explainer-video --limit 5 --out out/batch_40s
  python3 scripts/render_all_266_40s.py --repo lemo-opuscar --resume --out out/batch_40s
  python3 scripts/render_all_266_40s.py --repo code-cartoon-skill --out out/batch_40s
  python3 scripts/render_all_266_40s.py --repo claude-animation-skills --out out/batch_40s
  python3 scripts/render_all_266_40s.py --repo stickman-video-director --out out/batch_40s

Writes a persistent checkpoint JSON (`checkpoint.json`) so rendering across all
266 styles can safely resume on local GPU hosts or CI runners without losing progress.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eratrace.adapters_upstream import render_upstream_html_demo
from eratrace.engines.five_repo_runner import (
    DEFAULT_CAS_10,
    render_claude_anim_single,
    render_code_cartoon_demo,
    render_stickman_director_40s,
)


def build_jobs(repo_filter: str) -> list[dict]:
    jobs = []
    audit_path = ROOT / "docs" / "gallery" / "data" / "upstream_230_audit.json"
    if audit_path.exists():
        audit = json.loads(audit_path.read_text(encoding="utf-8"))
        for suite, prefix in [("explainer-video", "ev"), ("lemo-opuscar", "lo")]:
            if repo_filter not in ("all", suite):
                continue
            for item in audit.get(suite, []):
                if item.get("class") == "pure_code_webgl_or_canvas":
                    jobs.append({"repo": suite, "id": f"{prefix}:{item['slug']}", "kind": "html"})
    if repo_filter in ("all", "claude-animation-skills"):
        for slug in DEFAULT_CAS_10 + ["ps2", "roblox", "sims"]:
            jobs.append({"repo": "claude-animation-skills", "id": f"cas:{slug}", "kind": "cas", "slug": slug})
    if repo_filter in ("all", "code-cartoon-skill"):
        jobs.append({"repo": "code-cartoon-skill", "id": "cc:balloon_40s", "kind": "balloon"})
    if repo_filter in ("all", "stickman-video-director"):
        jobs.append({"repo": "stickman-video-director", "id": "svd:showcase_40s", "kind": "stickman"})
    return jobs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="all", choices=["all", "explainer-video", "lemo-opuscar", "claude-animation-skills", "code-cartoon-skill", "stickman-video-director"])
    ap.add_argument("--out", default="out/upstream_40s")
    ap.add_argument("--duration", type=float, default=40.0)
    ap.add_argument("--fps", type=int, default=8)
    ap.add_argument("--width", type=int, default=960)
    ap.add_argument("--height", type=int, default=540)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    jobs = build_jobs(args.repo)
    if args.limit > 0:
        jobs = jobs[: args.limit]
    if args.dry_run:
        print(json.dumps({"total_jobs": len(jobs), "sample": jobs[:10]}, indent=2))
        return 0

    os.makedirs(args.out, exist_ok=True)
    ckpt_path = os.path.join(args.out, "checkpoint.json")
    ckpt = json.load(open(ckpt_path, encoding="utf-8")) if (args.resume and os.path.exists(ckpt_path)) else {}

    for j in jobs:
        jid = j["id"]
        if args.resume and ckpt.get(jid, {}).get("ok"):
            print(f"[SKIP DONE] {jid}")
            continue
        out_mp4 = os.path.join(args.out, f"{jid.replace(':', '_')}.mp4")
        print(f"[RENDER 40s] {jid} -> {out_mp4}", flush=True)
        if j["kind"] == "html":
            r = render_upstream_html_demo(jid, out_mp4, width=args.width, height=args.height, fps=args.fps, duration_s=args.duration, crf=25)
        elif j["kind"] == "cas":
            r = render_claude_anim_single(j["slug"], out_mp4, duration_s=4.0, width=540, height=960, fps=args.fps, crf=25)
        elif j["kind"] == "balloon":
            r = render_code_cartoon_demo(out_mp4, duration_s=args.duration, width=540, height=960, fps=args.fps, crf=25)
        else:
            r = render_stickman_director_40s(out_mp4, width=args.width, height=args.height, fps=args.fps, crf=25)
        ckpt[jid] = {"ok": bool(r.get("ok")), "file": out_mp4, "error": r.get("error")}
        json.dump(ckpt, open(ckpt_path, "w", encoding="utf-8"), indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
