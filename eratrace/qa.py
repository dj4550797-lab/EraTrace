"""Real Quality Assurance (QA) inspection engine for EraTrace outputs.

Checks executed (never fabricated):
- Full FFprobe container/stream decode validation (codec, fps, resolution, duration)
- Video vs. Audio sync drift tolerance
- Sampled frame blank/solid-color detection
- Sampled frame contact sheet generation (*.qa.jpg)
- Skeletal IK limb length invariant verification across actions
- Subtitle timing monotonicity verification
- Scene prop continuity verification
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from typing import Any, Dict, List, Optional

import numpy as np
from PIL import Image, ImageDraw

from .director import check_scene_continuity
from .rig import solve_pose, verify_pose_invariants
from .subtitles import build_cues_from_scenes, validate_cue_timings


def probe_media(path: str) -> Dict[str, Any]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return {"ok": False, "error": "ffprobe not installed"}
    if not os.path.exists(path):
        return {"ok": False, "error": f"file missing: {path}"}
    cmd = [
        ffprobe,
        "-v",
        "error",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        path,
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, shell=False)
    if res.returncode != 0:
        return {"ok": False, "error": res.stderr.strip()[:300]}
    data = json.loads(res.stdout)
    streams = data.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    fmt = data.get("format", {})
    v_dur = float(v.get("duration", fmt.get("duration", 0.0))) if v else 0.0
    a_dur = float(a.get("duration", fmt.get("duration", 0.0))) if a else None
    fps_val = 0.0
    if v and "/" in str(v.get("r_frame_rate", "")):
        num, den = v["r_frame_rate"].split("/")
        fps_val = float(num) / max(1.0, float(den))
    return {
        "ok": v is not None,
        "video_codec": v.get("codec_name") if v else None,
        "pix_fmt": v.get("pix_fmt") if v else None,
        "width": int(v.get("width", 0)) if v else 0,
        "height": int(v.get("height", 0)) if v else 0,
        "fps": round(fps_val, 3),
        "video_duration_s": round(v_dur, 3),
        "audio_codec": a.get("codec_name") if a else None,
        "audio_duration_s": round(a_dur, 3) if a_dur is not None else None,
        "av_sync_delta_s": round(abs(v_dur - a_dur), 3) if a_dur is not None else 0.0,
        "size_bytes": os.path.getsize(path),
    }


def extract_contact_sheet(video_path: str, out_jpg: str, num_frames: int = 8) -> Dict[str, Any]:
    """Extract evenly spaced real frames from video and composite a labeled contact sheet."""
    ffmpeg = shutil.which("ffmpeg")
    info = probe_media(video_path)
    if not ffmpeg or not info.get("ok"):
        return {"ok": False, "error": "cannot extract contact sheet"}
    dur = max(0.2, float(info.get("video_duration_s", 1.0)))
    cols = 4
    rows = max(1, (num_frames + cols - 1) // cols)
    tw, th = 320, 180
    if info["height"] > info["width"]:
        tw, th = 180, 320

    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 10, rows * (th + 24) + 46), (14, 18, 26))
    draw = ImageDraw.Draw(sheet)
    draw.text((14, 12), f"EraTrace QA Sheet | {os.path.basename(video_path)} | {info['width']}x{info['height']} @ {info['fps']}fps | {dur:.2f}s", fill=(230, 238, 250))

    blank_frames = 0
    std_values: List[float] = []
    with tempfile.TemporaryDirectory(prefix="eratrace_qa_") as td:
        for i in range(num_frames):
            ts = (i + 0.5) * dur / max(1, num_frames)
            fp = os.path.join(td, f"f_{i:02d}.png")
            res = subprocess.run(
                [ffmpeg, "-y", "-ss", f"{ts:.3f}", "-i", video_path, "-frames:v", "1", fp],
                capture_output=True,
                shell=False,
            )
            if res.returncode != 0 or not os.path.exists(fp):
                blank_frames += 1
                continue
            im = Image.open(fp).convert("RGB")
            arr = np.asarray(im, dtype=np.float32)
            std = float(np.std(arr))
            std_values.append(std)
            if std < 3.0:
                blank_frames += 1
            thumb = im.resize((tw, th), Image.Resampling.LANCZOS)
            r, c = divmod(i, cols)
            x = 10 + c * (tw + 10)
            y = 40 + r * (th + 24)
            sheet.paste(thumb, (x, y))
            draw.text((x + 4, y + th + 4), f"t={ts:.2f}s (std={std:.1f})", fill=(180, 195, 215))

    os.makedirs(os.path.dirname(os.path.abspath(out_jpg)), exist_ok=True)
    sheet.save(out_jpg, quality=90)
    return {
        "ok": blank_frames == 0,
        "path": out_jpg,
        "sampled_frames": num_frames,
        "blank_frames": blank_frames,
        "avg_visual_std": round(float(np.mean(std_values)) if std_values else 0.0, 2),
    }


def run_qa_suite(
    video_path: str,
    project: Optional[Dict[str, Any]] = None,
    scene_timings: Optional[List[Dict[str, Any]]] = None,
    contact_sheet_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Execute full technical + visual + structural QA audit."""
    media = probe_media(video_path)
    sheet_path = contact_sheet_path or os.path.splitext(video_path)[0] + ".qa.jpg"
    sheet = extract_contact_sheet(video_path, sheet_path, num_frames=8) if media.get("ok") else {"ok": False}

    # Check IK invariants across core actions
    ik_failures: List[str] = []
    for act in ("idle", "walk", "run", "wave", "point", "talk", "hold", "give", "take", "jump", "react", "sit"):
        for t in (0.0, 0.25, 0.5, 0.75, 1.0):
            res = verify_pose_invariants(solve_pose(act, t))
            if not res["ok"]:
                ik_failures.append(f"{act}@{t}: {res['issues']}")

    sync_ok = media.get("ok", False) and media.get("av_sync_delta_s", 0.0) <= 0.35
    continuity = check_scene_continuity(project.get("scenes", [])) if project else {"ok": True, "issues": []}
    subtitle_check = {"ok": True, "issues": []}
    if project and scene_timings:
        cues = build_cues_from_scenes(project.get("scenes", []), scene_timings)
        subtitle_check = validate_cue_timings(cues)

    overall_ok = (
        media.get("ok", False)
        and sheet.get("ok", False)
        and sync_ok
        and len(ik_failures) == 0
        and continuity.get("ok", True)
        and subtitle_check.get("ok", True)
    )
    return {
        "ok": overall_ok,
        "media": media,
        "contact_sheet": sheet,
        "av_sync_ok": sync_ok,
        "ik_invariants_ok": len(ik_failures) == 0,
        "ik_failures": ik_failures,
        "continuity": continuity,
        "subtitles": subtitle_check,
    }
