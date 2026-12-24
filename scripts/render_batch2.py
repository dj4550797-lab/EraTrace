#!/usr/bin/env python3
"""Resumable Batch 2 renderer calling the REAL EraTrace Studio CLI runner.

Renders:
  - Upgraded Batch 1 3D: arch_daylight, globe_satellite (1280x720 @ 12fps SwiftShader)
  - Upgraded Batch 1 2D at full 1080p: watercolor_botanical, manga_action (1920x1080 @ 24fps)
  - 10 new distinct Batch 2 styles at full 1080p (1920x1080 @ 24fps)
  - Real Manim Community math animation (manim_harmonics)
  - Real Blender Cycles CPU ray-traced studio render (blender_cycles_studio)
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from typing import Any, Dict, List

from eratrace.engines.studio import run_studio_render

GALLERY = "docs/gallery"

UPGRADED_3D: List[Dict[str, Any]] = [
    {
        "id": "arch_daylight", "engine": "web3d", "name": "Architectural Daylight Pavilion",
        "cat": "Architecture", "hw": "CPU/GPU (SwiftShader WebGL2)", "w": 1280, "h": 720, "fps": 12, "dur": 10.0, "sfx": "wind_ambience",
        "prompt": "Orbit a sunlit cantilevered glass-and-timber pavilion with illuminated interior lounge, slatted cedar brise-soleil, olive trees, and underwater caustic pool.",
    },
    {
        "id": "globe_satellite", "engine": "web3d", "name": "3D Globe & Satellite Telemetry",
        "cat": "Maps & Space", "hw": "CPU/GPU (SwiftShader WebGL2)", "w": 1280, "h": 720, "fps": 12, "dur": 10.0, "sfx": "riser",
        "prompt": "Render an orbiting 3D Earth with continental polygons, bathymetry, rotating cloud veil, Rayleigh atmosphere halo, Great-Circle data links, and detailed solar satellite.",
    },
]

BATCH2_2D: List[Dict[str, Any]] = [
    {
        "id": "watercolor_botanical", "engine": "batch2", "name": "Watercolor Botanical Wash",
        "cat": "Traditional Media", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "wind_ambience",
        "prompt": "Paint a blooming cherry bough in organic wet-edge watercolor backrun washes over cold-press cotton paper with misty ridges and drifting petals.",
    },
    {
        "id": "manga_action", "engine": "batch2", "name": "Manga & Screentone Cel Action",
        "cat": "Manga & Anime", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "impact",
        "prompt": "Deliver a dynamic 1080p monochrome manga hero reveal with tapered calligraphic speed lines, halftone shading, flowing scarf, cel highlights, and vermilion slash.",
    },
    {
        "id": "stickman_narrative", "engine": "batch2", "name": "Expressive Stickman Storytelling",
        "cat": "Stickman & Explainer", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "whoosh",
        "prompt": "Animate an expressive articulated stickman dialogue story on warm paper grain with comic speech bubbles and dynamic posture shifts.",
    },
    {
        "id": "whiteboard_scribe", "engine": "batch2", "name": "Whiteboard Marker Scribe",
        "cat": "Whiteboard & Edu", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "paper_rustle",
        "prompt": "Draw a step-by-step system diagram in real time on a subtle dry-erase board with a live moving marker nib and progressive ink reveal.",
    },
    {
        "id": "horror_corridor", "engine": "batch2", "name": "Atmospheric Horror Corridor",
        "cat": "Horror & Suspense", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "heartbeat",
        "prompt": "Create a suspenseful flickering hallway with perspective depth, swinging pendant lamp, drifting dust, creeping shadow silhouette, and film grain.",
    },
    {
        "id": "ink_woodcut_doc", "engine": "batch2", "name": "Archival Ink & Woodcut Documentary",
        "cat": "Ink & History", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "paper_rustle",
        "prompt": "Illustrate a historical maritime expedition using cross-hatched ink engraving, compass rose detailing, parchment aging, and sepia washes.",
    },
    {
        "id": "risograph_editorial", "engine": "batch2", "name": "Risograph Editorial Print",
        "cat": "Motion & Print", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "whoosh",
        "prompt": "Compose a tactile two-color misregistered risograph editorial poster animation with halftone overprints and geometric kinetic rhythm.",
    },
    {
        "id": "ukiyoe_wave", "engine": "batch2", "name": "Ukiyo-e Woodblock Wave",
        "cat": "Traditional Media", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "wind_ambience",
        "prompt": "Animate a curling Edo-inspired woodblock cresting wave with layered indigo bands, crisp foam fingers, distant mountain peak, and warm washi texture.",
    },
    {
        "id": "stained_glass", "engine": "batch2", "name": "Cathedral Stained Glass",
        "cat": "Stylized Art", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "chime",
        "prompt": "Illuminate a gothic rose window with jeweled leaded-glass facets, shifting volumetric light shafts, and floating dust motes.",
    },
    {
        "id": "blueprint_circuit", "engine": "batch2", "name": "Cyanotype Blueprint & PCB Trace",
        "cat": "Engineering", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "chime",
        "prompt": "Reveal an animated engineering schematic blueprint with illuminated circuit signal pulses, dimension callouts, and drafting grid.",
    },
    {
        "id": "pixel_rpg_town", "engine": "batch2", "name": "16-Bit Pixel RPG Town",
        "cat": "Voxel & Retro", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "footstep",
        "prompt": "Animate a cozy pixel-art lantern town at twilight with parallax hills, shimmering pond, timber houses, twinkling windows, and strolling villager.",
    },
    {
        "id": "stat_chart_race", "engine": "batch2", "name": "Animated Data Bar-Chart Race",
        "cat": "Data Visualization", "hw": "CPU (1080p)", "w": 1920, "h": 1080, "fps": 24, "dur": 10.0, "sfx": "whoosh",
        "prompt": "Produce a broadcast-grade animated bar-chart race showing smooth interpolated rank swaps, dynamic year counter, and gridline scaling.",
    },
]


def _normalize_web_mp4(mp4_path: str, crf: int = 23) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not os.path.exists(mp4_path):
        return
    tmp = mp4_path + ".web.mp4"
    res = subprocess.run(
        [
            ffmpeg, "-y", "-i", mp4_path,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "veryfast", "-crf", str(crf),
            "-movflags", "+faststart", "-an", tmp,
        ],
        capture_output=True, shell=False,
    )
    if res.returncode == 0 and os.path.exists(tmp) and os.path.getsize(tmp) > 1000:
        os.replace(tmp, mp4_path)
    elif os.path.exists(tmp):
        os.unlink(tmp)


def _save_ledger(path: str, data: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=["upgrades3d", "batch2_2d_a", "batch2_2d_b", "external", "all"], default="all")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    for sub in ("media", "previews", "thumbs", "qa", "data"):
        os.makedirs(os.path.join(GALLERY, sub), exist_ok=True)

    ledger_path = os.path.join(GALLERY, "data", "batch2_results.json")
    existing: Dict[str, Any] = {}
    if os.path.exists(ledger_path):
        try:
            existing = json.load(open(ledger_path))
        except Exception:
            existing = {}

    todo: List[Dict[str, Any]] = []
    if args.group in ("upgrades3d", "all"):
        todo.extend(UPGRADED_3D)
    if args.group in ("batch2_2d_a", "all"):
        todo.extend(BATCH2_2D[:6])
    if args.group in ("batch2_2d_b", "all"):
        todo.extend(BATCH2_2D[6:])

    for meta in todo:
        sid = meta["id"]
        out_mp4 = os.path.join(GALLERY, "media", f"{sid}.mp4")
        if not args.force and sid in existing and existing[sid].get("ok") and os.path.exists(out_mp4):
            print(f"[SKIP cached] {sid}", flush=True)
            continue
        print(f"[RENDER] {sid} ({meta['engine']}, {meta['w']}x{meta['h']} @ {meta['fps']}fps, {meta['dur']}s)...", flush=True)
        res = run_studio_render(
            engine=meta["engine"],
            style=sid,
            out_mp4=out_mp4,
            width=meta["w"],
            height=meta["h"],
            fps=meta["fps"],
            duration_s=meta["dur"],
            profile="cpu",
            sfx_name=meta["sfx"],
            thumb_png=os.path.join(GALLERY, "thumbs", f"{sid}.png"),
            gif_path=os.path.join(GALLERY, "previews", f"{sid}.gif"),
            contact_sheet_jpg=os.path.join(GALLERY, "qa", f"{sid}.jpg"),
            title=meta["name"],
        )
        res["meta"] = meta
        res["source_file"] = f"eratrace/web/{'studio3d_pack.html' if meta['engine']=='web3d' else 'batch2_pack.html'}?style={sid}"
        res["render_command"] = f"python3 -m eratrace studio --engine {meta['engine']} --style {sid} --width {meta['w']} --height {meta['h']} --fps {meta['fps']} --duration {meta['dur']} --out docs/gallery/media/{sid}.mp4"
        existing[sid] = res
        _save_ledger(ledger_path, existing)
        print(f"  -> ok={res['ok']} size={res.get('media',{}).get('size_bytes')}B time={res.get('elapsed_s')}s", flush=True)

    if args.group in ("external", "all"):
        # 1) Manim Community real render
        sid = "manim_harmonics"
        out_mp4 = os.path.join(GALLERY, "media", f"{sid}.mp4")
        if args.force or sid not in existing or not os.path.exists(out_mp4):
            print("[RENDER] manim_harmonics (Manim Community real subprocess)...", flush=True)
            res = run_studio_render(
                engine="manim", style=sid, out_mp4=out_mp4, manim_quality="m",
                title="Harmonic Wave Synthesis",
                thumb_png=os.path.join(GALLERY, "thumbs", f"{sid}.png"),
                gif_path=os.path.join(GALLERY, "previews", f"{sid}.gif"),
                contact_sheet_jpg=os.path.join(GALLERY, "qa", f"{sid}.jpg"),
            )
            if res.get("ok"):
                _normalize_web_mp4(out_mp4, crf=22)
                from eratrace.qa import probe_media
                res["media"] = probe_media(out_mp4)
            res["meta"] = {
                "id": sid, "engine": "manim", "name": "Manim Fourier Wave Synthesis",
                "cat": "Math & Scientific", "hw": "CPU (720p @ 30fps Manim)", "w": 1280, "h": 720, "fps": 30,
                "prompt": "Animate harmonic Fourier sine wave synthesis using Manim Community with axes, progressive transforms, and clean typography.",
            }
            res["source_file"] = "eratrace/engines/adapters.py (generate_manim_script)"
            res["render_command"] = "python3 -m eratrace studio --engine manim --quality m --out docs/gallery/media/manim_harmonics.mp4"
            existing[sid] = res
            _save_ledger(ledger_path, existing)
            print(f"  -> ok={res['ok']} size={res.get('media',{}).get('size_bytes')}B time={res.get('elapsed_s')}s", flush=True)

        # 2) Blender Cycles CPU real render
        sid = "blender_cycles_studio"
        out_mp4 = os.path.join(GALLERY, "media", f"{sid}.mp4")
        if args.force or sid not in existing or not os.path.exists(out_mp4):
            print("[RENDER] blender_cycles_studio (Blender 4.0 Cycles CPU real subprocess)...", flush=True)
            res = run_studio_render(
                engine="blender", style=sid, out_mp4=out_mp4,
                width=960, height=540, fps=12, duration_s=5.0, samples=8,
                title="EraTrace Cycles Studio",
                thumb_png=os.path.join(GALLERY, "thumbs", f"{sid}.png"),
                gif_path=os.path.join(GALLERY, "previews", f"{sid}.gif"),
                contact_sheet_jpg=os.path.join(GALLERY, "qa", f"{sid}.jpg"),
            )
            if res.get("ok"):
                _normalize_web_mp4(out_mp4, crf=22)
                from eratrace.qa import probe_media
                res["media"] = probe_media(out_mp4)
            res["meta"] = {
                "id": sid, "engine": "blender", "name": "Blender Cycles Studio Sculpture",
                "cat": "Commercial CGI", "hw": "CPU (Cycles 8spp, 960x540 @ 12fps)", "w": 960, "h": 540, "fps": 12,
                "prompt": "Ray-trace an orbiting brushed-gold torus, glowing cyan core, and obsidian plinth with 3-point studio area lights in Blender Cycles CPU.",
            }
            res["source_file"] = "eratrace/engines/adapters.py (generate_blender_script)"
            res["render_command"] = "python3 -m eratrace studio --engine blender --width 960 --height 540 --fps 12 --duration 5 --samples 8 --out docs/gallery/media/blender_cycles_studio.mp4"
            existing[sid] = res
            _save_ledger(ledger_path, existing)
            print(f"  -> ok={res['ok']} size={res.get('media',{}).get('size_bytes')}B time={res.get('elapsed_s')}s", flush=True)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
