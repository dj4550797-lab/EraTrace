#!/usr/bin/env python3
"""Resumable Batch 1 renderer for 13 distinct EraTrace Studio styles.

Produces for EVERY style:
  - Playable 10s MP4 demo (docs/gallery/media/<id>.mp4)
  - Animated GIF preview (docs/gallery/previews/<id>.gif)
  - Crisp thumbnail PNG (docs/gallery/thumbs/<id>.png)
  - 8-frame QA contact sheet (docs/gallery/qa/<id>.jpg)
  - Measured metrics JSON (docs/gallery/data/batch1_results.json)
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List

from eratrace.audio import mix_audio_tracks
from eratrace.engines.web_stage import render_web_stage

GALLERY = "docs/gallery"
STYLES_3D = [
    {"id": "product_commercial", "name": "Dark Studio Product Commercial", "cat": "Commercial CGI", "engine": "three_js", "engine_mode": "pure_code", "hw": "CPU/GPU", "fx": None, "sfx": "chime", "prompt": "Create a sleek 10s dark-studio commercial orbiting a brushed-gold and matte-black audio capsule with rim light and ACES filmic grading."},
    {"id": "arch_daylight", "name": "Architectural Daylight Pavilion", "cat": "Architecture", "engine": "three_js", "engine_mode": "pure_code", "hw": "CPU/GPU", "fx": None, "sfx": "wind_ambience", "prompt": "Render a sunlit cantilevered glass-and-timber pavilion beside a rippling reflecting pool with crisp architectural shadows."},
    {"id": "globe_satellite", "name": "3D Globe & Satellite Telemetry", "cat": "Maps & Space", "engine": "three_js", "engine_mode": "pure_code", "hw": "CPU/GPU", "fx": None, "sfx": "riser", "prompt": "Build an orbiting 3D Earth globe with Fresnel atmosphere, glowing Great-Circle routes, starfield, and passing satellite."},
    {"id": "lidar_scan", "name": "LiDAR Point-Cloud Survey", "cat": "Scientific & Sensors", "engine": "three_js", "engine_mode": "pure_code", "hw": "CPU/GPU", "fx": None, "sfx": "chime", "prompt": "Scan a stepped monument with 28,000 elevation-colored LiDAR points and a sweeping cyan horizontal laser plane."},
    {"id": "exploded_cutaway", "name": "Engineering Exploded Cutaway", "cat": "Engineering", "engine": "three_js", "engine_mode": "pure_code", "hw": "CPU/GPU", "fx": None, "sfx": "whoosh", "prompt": "Explode an axial turbine assembly along its central shaft showing rotor blades, combustion glow ring, casing, and copper nozzle."},
    {"id": "voxel_island", "name": "Voxel Diorama Floating Island", "cat": "Voxel & Retro", "engine": "three_js", "engine_mode": "pure_code", "hw": "CPU/GPU", "fx": None, "sfx": "wind_ambience", "prompt": "Orbit a floating voxel sanctuary island featuring a cascading waterfall, pine tree, glowing cabin, and drifting clouds."},
]

STYLES_2D = [
    {"id": "watercolor_botanical", "name": "Watercolor Botanical Wash", "cat": "Traditional Media", "engine": "canvas_2d", "engine_mode": "pure_code", "hw": "Lightweight/CPU", "fx": None, "sfx": "wind_ambience", "prompt": "Paint a blooming cherry branch with wet-on-wet translucent watercolor pigment washes on textured cotton paper."},
    {"id": "impasto_oil", "name": "Impasto Oil Painting", "cat": "Traditional Media", "engine": "canvas_2d", "engine_mode": "pure_code", "hw": "Lightweight/CPU", "fx": None, "sfx": "wind_ambience", "prompt": "Animate 1,600 directional palette-knife brushstrokes forming a swirling twilight sky and glowing harbor reflection."},
    {"id": "manga_action", "name": "Manga & Screentone Cel Action", "cat": "Manga & Anime", "engine": "canvas_2d", "engine_mode": "pure_code", "hw": "Lightweight/CPU", "fx": None, "sfx": "impact", "prompt": "Deliver a dramatic monochrome manga reveal with halftone corner shading, radial speed lines, and a vermilion slash."},
    {"id": "thermal_infrared", "name": "Thermal Infrared Imaging", "cat": "Scientific & Sensors", "engine": "canvas_2d", "engine_mode": "pure_code", "hw": "Lightweight/CPU", "fx": None, "sfx": "heartbeat", "prompt": "Visualize a walking figure in false-color ironbow thermal infrared with core heat glow, footstep trail, and calibrated scale bar."},
    {"id": "microscopic_bio", "name": "Microscopic Bioluminescence", "cat": "Medical & Bio", "engine": "canvas_2d", "engine_mode": "pure_code", "hw": "Lightweight/CPU", "fx": None, "sfx": "chime", "prompt": "Render translucent dividing cells with shallow-DoF bokeh, glowing nuclei, and floating organelles under dark-field illumination."},
    {"id": "newsroom_broadcast", "name": "Editorial Newsroom Broadcast", "cat": "Motion & Newsroom", "engine": "canvas_2d", "engine_mode": "pure_code", "hw": "Lightweight/CPU", "fx": None, "sfx": "whoosh", "prompt": "Produce a glassmorphic broadcast briefing with animated comparison bars, kinetic rules, and a scrolling news ticker."},
    {"id": "vhs_archive", "name": "VHS / CRT Analog Archive", "cat": "Film & Retro", "engine": "canvas_2d+ffmpeg", "engine_mode": "pure_code", "hw": "Lightweight/CPU", "fx": "vhs_analog", "sfx": "paper_rustle", "prompt": "Create a 1987 archival tape treatment with SMPTE bars, tracking jitter, OSD timecode, and FFmpeg chromatic aberration."},
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=["3d", "2d", "all"], default="all")
    ap.add_argument("--duration", type=float, default=10.0)
    ap.add_argument("--fps", type=int, default=8)
    args = ap.parse_args()

    for sub in ("media", "previews", "thumbs", "qa", "data"):
        os.makedirs(os.path.join(GALLERY, sub), exist_ok=True)
    tmp_audio = os.path.join("benchmark_renders", "_batch1_audio")
    os.makedirs(tmp_audio, exist_ok=True)

    ledger_path = os.path.join(GALLERY, "data", f"batch1_{args.group}.json")
    existing: Dict[str, Dict] = {}
    if os.path.exists(ledger_path):
        try:
            existing = json.load(open(ledger_path))
        except Exception:
            existing = {}

    todo: List[tuple[str, Dict]] = []
    if args.group in ("3d", "all"):
        todo.extend([("studio3d_pack.html", s) for s in STYLES_3D])
    if args.group in ("2d", "all"):
        todo.extend([("studio2d_pack.html", s) for s in STYLES_2D])

    for html_file, meta in todo:
        sid = meta["id"]
        out_mp4 = os.path.join(GALLERY, "media", f"{sid}.mp4")
        if sid in existing and existing[sid].get("ok") and os.path.exists(out_mp4):
            print(f"[SKIP cached] {sid}")
            continue
        wav_path = os.path.join(tmp_audio, f"{sid}.wav")
        mix_audio_tracks(wav_path, args.duration, sfx_events=[(0.3, meta["sfx"], min(1.8, args.duration * 0.25), 0.28), (args.duration * 0.55, meta["sfx"], 1.0, 0.22)])
        print(f"[RENDER] {sid} ({html_file}, {args.duration}s @ {args.fps}fps)...", flush=True)
        res = render_web_stage(
            html_file, sid, out_mp4,
            width=960, height=540, fps=args.fps, duration_s=args.duration,
            audio_wav=wav_path,
            thumb_png=os.path.join(GALLERY, "thumbs", f"{sid}.png"),
            gif_path=os.path.join(GALLERY, "previews", f"{sid}.gif"),
            contact_sheet_jpg=os.path.join(GALLERY, "qa", f"{sid}.jpg"),
            crf=24, fx_preset=meta["fx"],
        )
        res["meta"] = meta
        res["source_file"] = f"eratrace/web/{html_file}?style={sid}"
        res["render_command"] = f"python3 scripts/render_batch1.py --group {args.group}"
        existing[sid] = res
        with open(ledger_path, "w", encoding="utf-8") as fh:
            json.dump(existing, fh, indent=2)
        print(f"  -> ok={res['ok']} size={res['media'].get('size_bytes')}B time={res['elapsed_s']}s", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
