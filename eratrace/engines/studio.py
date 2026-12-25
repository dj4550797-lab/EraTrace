"""Unified EraTrace Studio engine registry & production CLI runner.

Integrates every local EraTrace renderer (Cairo mid-century/papercut/documentary,
Three.js WebGL2, Canvas2D studio packs, FFmpeg FX, Blender Cycles/Eevee, and
Manim Community) behind one strict-free production interface.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from typing import Any, Dict, List, Optional

from ..audio import mix_audio_tracks
from ..presets import load_original_cast
from ..qa import extract_contact_sheet, probe_media
from .adapters import adapter_status, run_blender_render, run_manim_render
from .profiles import detect_optional_engines, get_render_profile, validate_engine_mode
from .web_stage import render_web_stage

STUDIO_ENGINES: Dict[str, Dict[str, Any]] = {
    "web3d": {
        "html": "studio3d_pack.html",
        "styles": [
            "product_commercial",
            "arch_daylight",
            "globe_satellite",
            "lidar_scan",
            "exploded_cutaway",
            "voxel_island",
        ],
        "description": "Three.js WebGL2 3D scenes (SwiftShader CPU or hardware GPU).",
    },
    "web2d": {
        "html": "studio2d_pack.html",
        "styles": [
            "watercolor_botanical",
            "impasto_oil",
            "manga_action",
            "thermal_infrared",
            "microscopic_bio",
            "newsroom_broadcast",
            "vhs_archive",
        ],
        "description": "High-craft Canvas2D + optional FFmpeg analog FX pack (Batch 1).",
    },
    "batch2": {
        "html": "batch2_pack.html",
        "styles": [
            "watercolor_botanical",
            "manga_action",
            "stickman_narrative",
            "whiteboard_scribe",
            "horror_corridor",
            "ink_woodcut_doc",
            "risograph_editorial",
            "ukiyoe_wave",
            "stained_glass",
            "blueprint_circuit",
            "pixel_rpg_town",
            "stat_chart_race",
        ],
        "description": "1080p-scalable Canvas2D Batch 2 pack (upgraded watercolor/manga + 10 new styles).",
    },
    "midcentury": {
        "styles": ["midcentury_2d"],
        "description": "Cairo mid-century 2D multi-view character storytelling engine.",
    },
    "papercut": {
        "styles": ["papercut_v2"],
        "description": "Cairo textured cardstock paper-cutout stop-motion engine.",
    },
    "documentary": {
        "styles": ["documentary_v2"],
        "description": "Cairo atlas, chart, timeline, and archive dossier documentary engine.",
    },
    "three3d": {
        "styles": ["stylized_3d"],
        "description": "Three.js WebGL2 stylized courtyard & character 3D film engine.",
    },
    "batch3": {
        "styles": [
            "stickman_story",
            "backrooms_horror",
            "noir_comic_thriller",
            "cel_anime_80s",
            "kurzgesagt_vector",
            "archive_lighttable",
            "briefing_board",
            "battle_map_tactics",
            "assembly_line_diagram",
            "circuit_board",
            "aviation_blackbox_radar",
            "ai_automation_pipeline",
            "art_deco_cinema",
            "bauhaus_shapes",
            "chalkboard_lecture",
            "ascii_crt",
        ],
        "description": "16 reusable, JSON-configurable Cairo storytelling, horror, anime, archival & engineering engines.",
    },
    "blender": {
        "styles": ["product_capsule", "monolith_glass", "kinetic_rings", "architectural_blocks"],
        "description": "Real headless parameterized Blender Cycles/Eevee physically-based ray-tracing engine.",
    },
    "manim": {
        "styles": ["manim_harmonics"],
        "description": "Real Manim Community mathematical animation engine.",
    },
}


def list_studio_engines() -> Dict[str, Any]:
    """Return all registered studio engines, their styles, and real host availability."""
    return {
        "engines": STUDIO_ENGINES,
        "availability": detect_optional_engines(),
        "adapters": adapter_status(),
    }


def _make_gif(mp4_path: str, gif_path: str) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not os.path.exists(mp4_path):
        return
    os.makedirs(os.path.dirname(os.path.abspath(gif_path)), exist_ok=True)
    subprocess.run(
        [
            ffmpeg, "-y", "-i", mp4_path,
            "-vf", "fps=6,scale=420:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse",
            "-loop", "0", gif_path,
        ],
        capture_output=True, shell=False,
    )


def _extract_thumb(mp4_path: str, thumb_png: str, timestamp_s: float = 1.5, width: int = 640) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg or not os.path.exists(mp4_path):
        return
    os.makedirs(os.path.dirname(os.path.abspath(thumb_png)), exist_ok=True)
    subprocess.run(
        [
            ffmpeg, "-y", "-ss", f"{max(0.0, timestamp_s):.2f}", "-i", mp4_path,
            "-frames:v", "1", "-vf", f"scale={width}:-1", thumb_png,
        ],
        capture_output=True, shell=False,
    )


def _render_cairo_clip(
    engine: str,
    out_mp4: str,
    width: int,
    height: int,
    fps: int,
    duration_s: float,
    crf: int,
    audio_wav: Optional[str],
    title: str,
) -> Dict[str, Any]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"ok": False, "error": "ffmpeg is required."}
    t0 = time.time()
    cast = load_original_cast()
    if engine == "midcentury":
        from ..renderer.midcentury_2d import render_midcentury_frame as render_fn
        scene = {
            "id": "midcentury_clip", "backdrop": "boulevard_sunset",
            "characters": ["aarav", "maya"], "action": "walk",
            "caption": title, "text": title, "duration_s": duration_s,
        }
    elif engine == "papercut":
        from ..renderer.papercut_v2 import render_papercut_frame as render_fn
        scene = {
            "id": "papercut_clip", "stage": "twilight_garden",
            "characters": ["aarav", "maya"], "action": "wave",
            "prop": "lantern", "prop_owner": "maya",
            "caption": title, "text": title, "duration_s": duration_s,
        }
    else:
        from ..renderer.documentary_v2 import render_documentary_frame as render_fn
        scene = {
            "id": "doc_clip", "layout": "atlas_trade",
            "title": title, "caption": title, "text": title, "duration_s": duration_s,
        }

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
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, shell=False)
    n_frames = max(2, int(round(duration_s * fps)))
    assert proc.stdin is not None
    for i in range(n_frames):
        img = render_fn(width, height, scene, cast, i / float(fps), duration_s, i, {"viseme": "REST", "open": 0.0})
        proc.stdin.write(img.tobytes())
    proc.stdin.close()
    err = proc.stderr.read().decode(errors="ignore") if proc.stderr else ""
    rc = proc.wait()
    if rc != 0:
        return {"ok": False, "error": f"FFmpeg encode failed: {err[-300:]}"}
    return {"ok": True, "video": os.path.abspath(out_mp4), "frames": n_frames, "elapsed_s": round(time.time() - t0, 2)}


def run_studio_render(
    engine: str,
    style: str,
    out_mp4: str,
    *,
    width: Optional[int] = None,
    height: Optional[int] = None,
    fps: Optional[int] = None,
    duration_s: float = 10.0,
    profile: str = "cpu",
    engine_mode: str = "pure_code",
    allow_optional_ai: bool = False,
    fx_preset: Optional[str] = None,
    sfx_name: Optional[str] = None,
    samples: int = 12,
    manim_quality: str = "h",
    title: str = "EraTrace Studio Demo",
    thumb_png: Optional[str] = None,
    gif_path: Optional[str] = None,
    contact_sheet_jpg: Optional[str] = None,
    blender_engine: str = "CYCLES",
) -> Dict[str, Any]:
    """Execute a real studio render across any supported EraTrace engine."""
    mode_check = validate_engine_mode(engine_mode, allow_optional_ai=allow_optional_ai)
    if not mode_check["ok"]:
        return mode_check

    eng = (engine or "").lower().strip()
    if eng not in STUDIO_ENGINES:
        raise ValueError(f"Unknown studio engine '{engine}'. Choose from {tuple(STUDIO_ENGINES.keys())}.")

    cfg = get_render_profile(profile)
    w = int(width or cfg.max_width)
    h = int(height or cfg.max_height)
    f = int(fps or cfg.default_fps)
    out_mp4 = os.path.abspath(out_mp4)
    os.makedirs(os.path.dirname(out_mp4), exist_ok=True)

    audio_wav = None
    tmp_wav = None
    if sfx_name and eng not in ("blender", "manim"):
        tmp_wav = os.path.splitext(out_mp4)[0] + "._tmp_audio.wav"
        mix_audio_tracks(
            tmp_wav,
            duration_s,
            sfx_events=[(0.3, sfx_name, min(1.8, duration_s * 0.25), 0.28), (duration_s * 0.55, sfx_name, 1.0, 0.22)],
        )
        audio_wav = tmp_wav

    try:
        if eng in ("web3d", "web2d", "batch2"):
            html_file = STUDIO_ENGINES[eng]["html"]
            res = render_web_stage(
                html_file,
                style,
                out_mp4,
                width=w,
                height=h,
                fps=f,
                duration_s=duration_s,
                audio_wav=audio_wav,
                thumb_png=thumb_png,
                gif_path=gif_path,
                contact_sheet_jpg=contact_sheet_jpg,
                crf=cfg.crf,
                fx_preset=fx_preset,
            )
            res["engine"] = eng
            res["profile"] = cfg.profile
            res["engine_mode"] = engine_mode
            return res

        t0 = time.time()
        if eng == "blender":
            frames = max(2, int(round(duration_s * f)))
            res = run_blender_render(
                out_mp4,
                title=title,
                engine=blender_engine,
                width=w,
                height=h,
                fps=f,
                frames=frames,
                samples=samples,
            )
        elif eng == "manim":
            res = run_manim_render(out_mp4, title=title, quality=manim_quality)
        elif eng == "three3d":
            from ..renderer.three_engine import render_three_sequence
            res = render_three_sequence(
                out_mp4,
                width=w,
                height=h,
                fps=f,
                shots=[{"duration_s": duration_s, "shot": "establish", "speaker": "aarav", "card": "EraTrace 3D", "caption": title}],
                audio_wav=audio_wav,
                crf=cfg.crf,
            )
        else:
            res = _render_cairo_clip(eng, out_mp4, w, h, f, duration_s, cfg.crf, audio_wav, title)

        if res.get("ok"):
            if thumb_png:
                _extract_thumb(out_mp4, thumb_png, timestamp_s=min(2.0, duration_s * 0.45))
            if gif_path:
                _make_gif(out_mp4, gif_path)
            sheet = extract_contact_sheet(out_mp4, contact_sheet_jpg, num_frames=8) if contact_sheet_jpg else None
            media = probe_media(out_mp4)
            res.update({
                "style_id": style,
                "engine": eng,
                "profile": cfg.profile,
                "engine_mode": engine_mode,
                "thumb": thumb_png,
                "gif": gif_path,
                "contact_sheet": sheet,
                "media": media,
                "elapsed_s": res.get("elapsed_s", round(time.time() - t0, 2)),
            })
        else:
            res.update({"style_id": style, "engine": eng, "profile": cfg.profile, "engine_mode": engine_mode})
        return res
    finally:
        if tmp_wav and os.path.exists(tmp_wav):
            try:
                os.unlink(tmp_wav)
            except OSError:
                pass
