"""Scene-wise chunked rendering pipeline with caching, checkpoints, retries & crash recovery.

Guarantees:
- PLAN_ONLY mode NEVER renders images or encodes video.
- PREVIEW renders fast low-res drafts + QA contact sheet.
- FULL_RENDER encodes target resolution scenes independently, caches via SHA-256,
  checkpoints atomically after each chunk, retries bounded failures, and concats cleanly.
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

from PIL import Image

from ..audio import (
    SAMPLE_RATE,
    compute_lipsync_curve,
    load_audio_mono,
    mix_audio_tracks,
    synthesize_espeak_draft,
)
from ..capabilities import detect_capabilities
from ..director import estimate_render_budget, resolve_resolution, validate_project
from ..presets import get_preset, load_original_cast
from ..qa import probe_media, run_qa_suite
from ..state import ProjectState, atomic_write_json, canonical_hash, file_sha256
from ..subtitles import build_cues_from_scenes, export_ass, export_srt, export_vtt
from .cairo_engine import render_cairo_frame
from .pixel_engine import render_pixel_frame
from .projection3d import render_proj3d_frame
from .transitions import apply_transition


def render_single_frame(
    width: int,
    height: int,
    preset: Dict[str, Any],
    scene: Dict[str, Any],
    cast: Dict[str, Dict[str, Any]],
    t_local: float = 0.8,
    duration_s: float = 3.0,
    frame_idx: int = 12,
    lip_open: float = 0.25,
    lip_wide: float = 0.55,
    lip_info: Optional[Dict[str, float]] = None,
) -> Image.Image:
    """Dispatch single frame to the appropriate free local rendering engine."""
    if scene.get("native_stage") is not None:
        raise ValueError("Native stages require the project timeline renderer, not a static-frame fallback")
    studio_eng = scene.get("studio_engine") or preset.get("style_params", {}).get("studio_engine")
    lip = lip_info or {"viseme": "EH" if lip_open > 0.25 else "REST", "open": lip_open, "wide": lip_wide, "teeth": 0.3, "tongue": 0.2}
    if studio_eng == "midcentury":
        from .midcentury_2d import render_midcentury_frame
        return render_midcentury_frame(width, height, scene, cast, t_local, duration_s, frame_idx, lip_info=lip)
    if studio_eng == "papercut_v2":
        from .papercut_v2 import render_papercut_frame
        return render_papercut_frame(width, height, scene, cast, t_local, duration_s, frame_idx, lip_info=lip)
    if studio_eng == "documentary_v2":
        from .documentary_v2 import render_documentary_frame
        return render_documentary_frame(width, height, scene, cast, t_local, duration_s, frame_idx, lip_info=lip)
    if studio_eng:
        from .studio_styles import STUDIO_STYLE_REGISTRY, render_studio_style_frame
        if studio_eng in STUDIO_STYLE_REGISTRY:
            return render_studio_style_frame(width, height, studio_eng, scene, cast, t_local, duration_s, frame_idx, lip_info=lip)

    engine = preset.get("engine", "cairo")
    if engine == "pixel":
        return render_pixel_frame(width, height, preset, scene, cast, t_local, duration_s, frame_idx, lip_open, lip_wide)
    if engine == "proj3d":
        return render_proj3d_frame(width, height, preset, scene, cast, t_local, duration_s, frame_idx, lip_open, lip_wide)
    return render_cairo_frame(width, height, preset, scene, cast, t_local, duration_s, frame_idx, lip_open, lip_wide)


def _encode_scene_chunk(
    chunk_path: str,
    width: int,
    height: int,
    fps: int,
    preset: Dict[str, Any],
    scene: Dict[str, Any],
    cast: Dict[str, Dict[str, Any]],
    duration_s: float,
    lipsync: List[Dict[str, float]],
    prev_tail: Optional[Image.Image] = None,
    threads: int = 2,
    crf: int = 23,
    project_dir: str = ".",
) -> Tuple[int, Image.Image]:
    """Stream raw RGB frames straight into FFmpeg stdin (flat RAM usage!)."""
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg is not installed.")
    total_frames = max(2, int(round(duration_s * fps)))
    trans_kind = scene.get("transition", preset.get("style_params", {}).get("default_transition", "crossfade"))
    trans_frames = min(int(fps * 0.45), max(1, total_frames // 4)) if prev_tail is not None else 0

    tmp_out = chunk_path + ".partial.mp4"
    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-s",
        f"{width}x{height}",
        "-pix_fmt",
        "rgb24",
        "-r",
        str(fps),
        "-i",
        "-",
        "-an",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-preset",
        "veryfast",
        "-crf",
        str(crf),
        "-threads",
        str(max(1, threads)),
        tmp_out,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, shell=False)
    last_frame: Optional[Image.Image] = None
    native_frames = None
    try:
        assert proc.stdin is not None
        if scene.get("native_stage") is not None:
            from ..native_stage import iter_native_frames
            native_frames = iter_native_frames(scene["native_stage"], project_dir, width, height, fps, duration_s, scene=scene)
        for i in range(total_frames):
            t_local = i / float(fps)
            lip = lipsync[i] if i < len(lipsync) else {"open": 0.0, "wide": 0.5}
            frame = next(native_frames) if native_frames is not None else render_single_frame(
                width,
                height,
                preset,
                scene,
                cast,
                t_local=t_local,
                duration_s=duration_s,
                frame_idx=i,
                lip_open=float(lip.get("open", 0.0)),
                lip_wide=float(lip.get("wide", 0.5)),
                lip_info=lip,
            )
            if prev_tail is not None and i < trans_frames:
                u = (i + 1) / float(trans_frames + 1)
                frame = apply_transition(prev_tail, frame, trans_kind, u)
            proc.stdin.write(frame.tobytes())
            last_frame = frame
        # Exhaust the generator so its motion QA runs before committing the chunk.
        if native_frames is not None:
            if next(native_frames, None) is not None:
                raise RuntimeError("Native stage returned too many frames")
        proc.stdin.close()
        stderr = proc.stderr.read().decode(errors="ignore") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0 or not os.path.exists(tmp_out):
            raise RuntimeError(f"FFmpeg encode failed (rc={rc}): {stderr[-300:]}")
        os.replace(tmp_out, chunk_path)
    except Exception:
        if proc.poll() is None:
            proc.kill()
        if os.path.exists(tmp_out):
            try:
                os.unlink(tmp_out)
            except OSError:
                pass
        raise
    finally:
        if native_frames is not None:
            native_frames.close()
    assert last_frame is not None
    return total_frames, last_frame


def render_project(
    project: Dict[str, Any],
    project_dir: str,
    out_video: str,
    *,
    mode: Optional[str] = None,
    resume: bool = True,
    retries: int = 2,
    override_scene_fn=None,
) -> Dict[str, Any]:
    """Execute end-to-end production pipeline according to explicit mode."""
    effective_mode = (mode or project.get("mode") or "PLAN_ONLY").upper()
    state = ProjectState(project_dir)
    state.set_mode(effective_mode)
    state.data["preset_id"] = project.get("preset_id")
    state.save()

    val = validate_project(project)
    budget = estimate_render_budget({**project, "mode": effective_mode})
    if not val["ok"]:
        return {"ok": False, "mode": effective_mode, "validation": val, "budget": budget, "rendered": False}

    # STRICT PLAN_ONLY GUARANTEE: Zero rendering, zero encoding!
    if effective_mode == "PLAN_ONLY":
        state.set_stage("preview_approval", "PLAN_ONLY completed — zero media rendered.")
        return {
            "ok": True,
            "mode": "PLAN_ONLY",
            "rendered": False,
            "message": "PLAN_ONLY mode honored: zero images or videos rendered.",
            "validation": val,
            "budget": budget,
        }

    caps = detect_capabilities(project_dir)
    if caps.missing_for_render:
        return {
            "ok": False,
            "mode": effective_mode,
            "rendered": False,
            "error": f"Missing rendering prerequisites: {', '.join(caps.missing_for_render)}",
            "budget": budget,
        }

    preset = get_preset(project.get("preset_id", "cartoon_sunlit_fable"))
    base_cast = load_original_cast()
    custom_cast = {c["char_id"]: c for c in project.get("characters", []) if isinstance(c, dict) and "char_id" in c}
    cast = {**base_cast, **custom_cast}

    aspect = project.get("aspect", "16:9")
    hd = bool(project.get("hd", False))
    width, height, fps = resolve_resolution(aspect, effective_mode, hd=hd)
    crf = 28 if effective_mode == "PREVIEW" else 22

    audio_cfg = project.get("audio", {}) or {}
    voice_path = audio_cfg.get("voice_path")
    if voice_path and not os.path.isabs(voice_path):
        voice_path = os.path.join(project_dir, voice_path)
    bgm_path = audio_cfg.get("bgm_path")
    if bgm_path and not os.path.isabs(bgm_path):
        bgm_path = os.path.join(project_dir, bgm_path)

    # Optional offline eSpeak NG draft voice when explicitly requested
    tmp_dir = os.path.join(project_dir, ".eratrace_tmp")
    os.makedirs(tmp_dir, exist_ok=True)
    if not voice_path and audio_cfg.get("use_espeak_draft") and caps.espeak_ng:
        full_text = " ... ".join(sc.get("text", "") for sc in project.get("scenes", []) if sc.get("text"))
        draft_wav = os.path.join(tmp_dir, "espeak_draft.wav")
        lang = str(project.get("language", "en")).split("-")[0]
        if synthesize_espeak_draft(full_text, draft_wav, voice=lang):
            voice_path = draft_wav

    voice_samples = None
    voice_sr = SAMPLE_RATE
    if voice_path and os.path.exists(voice_path):
        voice_samples, voice_sr = load_audio_mono(voice_path, SAMPLE_RATE)

    scenes = project.get("scenes", [])
    chunk_paths: List[str] = []
    scene_timings: List[Dict[str, Any]] = []
    sfx_events: List[Tuple[float, str, float, float]] = []
    prev_tail: Optional[Image.Image] = None
    cursor_s = 0.0
    cache_hits = 0
    rendered_count = 0

    state.set_stage("render", f"Starting {effective_mode} ({width}x{height}@{fps}fps)")

    for idx, sc in enumerate(scenes):
        sid = sc.get("id") or f"scene_{idx + 1:03d}"
        dur_s = max(0.5, float(sc.get("duration_s", 3.0)))
        native_hash = None
        if sc.get("native_stage") is not None:
            from ..native_stage import stage_fingerprint
            try:
                native_hash = stage_fingerprint(sc["native_stage"], project_dir)
            except (ValueError, OSError) as exc:
                return {"ok": False, "mode": effective_mode, "rendered": False, "failed_scene": sid, "error": str(exc)}
        sc_hash = canonical_hash(
            {
                "scene": sc,
                "native_source_hash": native_hash,
                "preset": preset,
                "width": width,
                "height": height,
                "fps": fps,
                "mode": effective_mode,
                "voice_hash": file_sha256(voice_path, 262144) if (voice_path and os.path.exists(voice_path)) else None,
            }
        )
        chunk_path = state.scene_chunk_path(sid, sc_hash)

        if resume:
            cached = state.get_cached_chunk(sid, sc_hash)
            if cached and probe_media(cached).get("ok"):
                chunk_paths.append(cached)
                cache_hits += 1
                scene_timings.append({"id": sid, "start_s": round(cursor_s, 3), "duration_s": round(dur_s, 3), "cached": True})
                if sc.get("sfx") and audio_cfg.get("sfx_enabled", True):
                    sfx_events.append((cursor_s, sc["sfx"], min(1.2, dur_s * 0.4), 0.35))
                cursor_s += dur_s
                continue

        # Slice lip-sync envelope for this scene window
        total_frames = max(2, int(round(dur_s * fps)))
        if voice_samples is not None:
            s0 = int(cursor_s * voice_sr)
            s1 = int((cursor_s + dur_s) * voice_sr)
            lipsync = compute_lipsync_curve(voice_samples[s0:s1], voice_sr, fps, total_frames)
        else:
            # Gentle speaking cadence fallback when text exists without recorded audio
            has_speech = bool(sc.get("text"))
            lipsync = [
                {"open": round(0.15 + 0.45 * abs(math.sin(i * 0.55)), 3) if has_speech else 0.0, "wide": 0.55}
                for i in range(total_frames)
            ]

        last_err: Optional[Exception] = None
        max_attempts = max(1, min(4, int(retries) + 1))
        for attempt in range(1, max_attempts + 1):
            try:
                if override_scene_fn is not None:
                    override_scene_fn(sid, attempt, chunk_path)
                th = max(1, 2 if attempt == 1 else 1)
                frames_written, prev_tail = _encode_scene_chunk(
                    chunk_path,
                    width,
                    height,
                    fps,
                    preset,
                    sc,
                    cast,
                    dur_s,
                    lipsync,
                    prev_tail=prev_tail,
                    threads=th,
                    crf=crf,
                    project_dir=project_dir,
                )
                state.mark_scene_complete(sid, sc_hash, chunk_path, frames_written, dur_s)
                rendered_count += 1
                last_err = None
                break
            except Exception as exc:
                last_err = exc
                state.mark_scene_failed(sid, str(exc), attempt)
                if attempt < max_attempts:
                    time.sleep(0.2 * attempt)

        if last_err is not None:
            return {
                "ok": False,
                "mode": effective_mode,
                "rendered": False,
                "failed_scene": sid,
                "error": str(last_err),
                "cache_hits": cache_hits,
                "rendered_chunks": rendered_count,
            }

        chunk_paths.append(chunk_path)
        scene_timings.append({"id": sid, "start_s": round(cursor_s, 3), "duration_s": round(dur_s, 3), "cached": False})
        if sc.get("sfx") and audio_cfg.get("sfx_enabled", True):
            sfx_events.append((cursor_s, sc["sfx"], min(1.2, dur_s * 0.4), 0.35))
        cursor_s += dur_s

    # Mix optional audio (works cleanly with zero BGM and zero voice!)
    mix_wav = os.path.join(tmp_dir, "mix.wav")
    mix_audio_tracks(
        mix_wav,
        total_duration_s=cursor_s,
        voice_path=voice_path,
        bgm_path=bgm_path,
        bgm_gain=float(audio_cfg.get("bgm_gain", 0.14)),
        sfx_events=sfx_events if audio_cfg.get("sfx_enabled", True) else None,
    )

    # Lossless concat demuxer assembly + AAC audio mux
    concat_txt = os.path.join(tmp_dir, "concat.txt")
    with open(concat_txt, "w", encoding="utf-8") as fh:
        for cp in chunk_paths:
            safe_cp = os.path.abspath(cp).replace("'", "'\\''")
            fh.write(f"file '{safe_cp}'\n")

    os.makedirs(os.path.dirname(os.path.abspath(out_video)), exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    assert ffmpeg is not None
    cmd_mux = [
        ffmpeg,
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        concat_txt,
        "-i",
        mix_wav,
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-shortest",
        "-movflags",
        "+faststart",
        out_video,
    ]
    res = subprocess.run(cmd_mux, capture_output=True, text=True, shell=False)
    if res.returncode != 0:
        return {"ok": False, "mode": effective_mode, "error": f"Final mux failed: {res.stderr[-300:]}"}

    # Export sidecar subtitles & timing JSON
    base_stem = os.path.splitext(out_video)[0]
    cues = build_cues_from_scenes(scenes, scene_timings)
    srt_path = export_srt(cues, base_stem + ".srt")
    vtt_path = export_vtt(cues, base_stem + ".vtt")
    ass_path = export_ass(cues, base_stem + ".ass", width=width, height=height)
    timing_path = base_stem + ".timing.json"
    atomic_write_json(timing_path, {"title": project.get("title"), "total_duration_s": round(cursor_s, 3), "scenes": scene_timings})

    # Real QA verification
    state.set_stage("quality_inspection", "Running QA suite on rendered output.")
    qa_report = run_qa_suite(out_video, project=project, scene_timings=scene_timings)
    state.data["qa_summary"] = qa_report
    state.register_artifact("video", out_video)
    state.register_artifact("qa_sheet", qa_report.get("contact_sheet", {}).get("path", ""))
    state.register_artifact("srt", srt_path)
    state.register_artifact("vtt", vtt_path)
    state.register_artifact("ass", ass_path)
    state.register_artifact("timing", timing_path)
    if qa_report.get("ok"):
        state.set_stage("final_delivery" if effective_mode == "FULL_RENDER" else "preview_approval", "Render & QA passed.")

    return {
        "ok": qa_report.get("ok", False),
        "mode": effective_mode,
        "rendered": True,
        "video": os.path.abspath(out_video),
        "subtitles": {"srt": srt_path, "vtt": vtt_path, "ass": ass_path},
        "timing": timing_path,
        "cache_hits": cache_hits,
        "rendered_chunks": rendered_count,
        "qa": qa_report,
    }
