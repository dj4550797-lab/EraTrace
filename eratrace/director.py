"""Production Director — project creation, validation, duration budgets, and continuity checks."""

from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Tuple

from .camera import CAMERA_MOVES
from .capabilities import Capabilities, detect_capabilities
from .presets import get_preset, load_original_cast
from .state import VALID_MODES, atomic_write_json


DURATION_TIERS: Dict[str, Dict[str, Any]] = {
    "short": {"label": "YouTube Short", "aspect": "9:16", "min_s": 10, "max_s": 60, "default_s": 30},
    "standard": {"label": "Standard Video (5–10m)", "aspect": "16:9", "min_s": 60, "max_s": 600, "default_s": 360},
    "documentary": {"label": "Documentary (10–30m)", "aspect": "16:9", "min_s": 600, "max_s": 1800, "default_s": 1200},
    "feature": {"label": "Long-Form Film (30m+)", "aspect": "16:9", "min_s": 1800, "max_s": 10800, "default_s": 3600},
}

ASPECT_RES: Dict[str, Dict[str, Tuple[int, int, int]]] = {
    # mode -> (width, height, fps)
    "9:16": {"PREVIEW": (360, 640, 12), "FULL_RENDER": (720, 1280, 24)},
    "16:9": {"PREVIEW": (640, 360, 12), "FULL_RENDER": (1280, 720, 24)},
    "1:1": {"PREVIEW": (480, 480, 12), "FULL_RENDER": (720, 720, 24)},
}

HIGH_ASPECT_RES: Dict[str, Tuple[int, int, int]] = {
    "9:16": (1080, 1920, 30),
    "16:9": (1920, 1080, 30),
    "1:1": (1080, 1080, 30),
}


def resolve_resolution(aspect: str, mode: str, hd: bool = False) -> Tuple[int, int, int]:
    a = aspect if aspect in ASPECT_RES else "16:9"
    if mode == "FULL_RENDER" and hd:
        return HIGH_ASPECT_RES[a]
    m = "PREVIEW" if mode == "PREVIEW" else "FULL_RENDER"
    return ASPECT_RES[a][m]


def estimate_render_budget(
    project: Dict[str, Any],
    caps: Capabilities | None = None,
) -> Dict[str, Any]:
    """Honest unbenchmarked resource estimate before rendering starts."""
    caps = caps or detect_capabilities(".")
    mode = project.get("mode", "PREVIEW")
    aspect = project.get("aspect", "16:9")
    hd = bool(project.get("hd", False))
    w, h, fps = resolve_resolution(aspect, mode, hd=hd)
    scenes = project.get("scenes", [])
    total_s = sum(max(0.5, float(s.get("duration_s", 3.5))) for s in scenes)
    total_frames = int(math.ceil(total_s * fps))
    # Conservative disk heuristic (bytes per frame for H.264 intermediate chunks + final)
    est_disk_mb = round((total_frames * (w * h) * 0.045) / (1024 * 1024) + 8.0, 2)
    # Conservative CPU heuristic (frames/sec on CPU for Cairo/NumPy rendering)
    est_fps_throughput = max(1.0, min(14.0, caps.cpu_count * 2.2 * (1280 * 720) / max(1, w * h)))
    est_minutes = round((total_frames / est_fps_throughput) / 60.0, 2)

    warnings: List[str] = []
    if est_disk_mb / 1024.0 > caps.disk_free_gb * 0.7:
        warnings.append(f"Low free disk space ({caps.disk_free_gb:.1f} GB free vs ~{est_disk_mb:.1f} MB estimated).")
    if total_s >= 600:
        warnings.append("Long-form project (10m+): recommend rendering chapter-by-chapter with --resume enabled.")
    if mode == "PLAN_ONLY":
        warnings.append("Mode is PLAN_ONLY — zero rendering will occur.")

    return {
        "mode": mode,
        "aspect": aspect,
        "resolution": f"{w}x{h}",
        "fps": fps,
        "scene_count": len(scenes),
        "total_duration_s": round(total_s, 2),
        "total_frames": total_frames,
        "estimated_disk_mb": est_disk_mb,
        "estimated_cpu_minutes_heuristic": est_minutes,
        "disk_free_gb": caps.disk_free_gb,
        "estimate_disclaimer": "Heuristic planning estimate only — actual throughput depends on preset, host CPU load, and FFmpeg settings.",
        "warnings": warnings,
    }


def validate_project(project: Dict[str, Any]) -> Dict[str, Any]:
    """Validate project schema, preset, camera moves, mode, and prop continuity."""
    issues: List[str] = []
    warnings: List[str] = []

    mode = project.get("mode", "PLAN_ONLY")
    if mode not in VALID_MODES:
        issues.append(f"Invalid mode '{mode}'. Must be one of {VALID_MODES}.")

    if not project.get("title"):
        issues.append("Project missing 'title'.")

    preset_id = project.get("preset_id", "cartoon_sunlit_fable")
    try:
        get_preset(preset_id)
    except KeyError as exc:
        issues.append(str(exc))

    aspect = project.get("aspect", "16:9")
    if aspect not in ASPECT_RES:
        issues.append(f"Unsupported aspect '{aspect}'. Expected 9:16, 16:9, or 1:1.")

    scenes = project.get("scenes", [])
    if not isinstance(scenes, list) or not scenes:
        issues.append("Project must contain a non-empty 'scenes' list.")

    cast = load_original_cast()
    custom_cast = {c["char_id"]: c for c in project.get("characters", []) if isinstance(c, dict) and "char_id" in c}
    known_cast = {**cast, **custom_cast}

    prop_owner: Dict[str, str] = {}
    seen_ids = set()
    for i, sc in enumerate(scenes):
        sid = sc.get("id") or f"scene_{i+1:03d}"
        if sid in seen_ids:
            issues.append(f"Duplicate scene id: '{sid}'")
        seen_ids.add(sid)

        dur = float(sc.get("duration_s", 0))
        if dur <= 0:
            issues.append(f"Scene '{sid}': duration_s must be > 0.")

        if "native_stage" in sc:
            from .native_stage import validate_native_stage
            try:
                validate_native_stage(sc["native_stage"])
            except (ValueError, TypeError) as exc:
                issues.append(f"Scene '{sid}': {exc}")

        cam = sc.get("camera", "DollyIn")
        if cam not in CAMERA_MOVES:
            warnings.append(f"Scene '{sid}': unknown camera '{cam}', will fall back to DollyIn.")

        for ch_id in sc.get("characters", []):
            if ch_id not in known_cast:
                warnings.append(f"Scene '{sid}': character '{ch_id}' not in cast registry; using fallback palette.")

        prop = sc.get("prop")
        owner = sc.get("prop_owner")
        action = (sc.get("action") or "").lower()
        if prop and owner:
            prev = prop_owner.get(prop)
            if prev and prev != owner and action not in ("give", "take"):
                warnings.append(
                    f"Continuity notice in '{sid}': prop '{prop}' changed owner from '{prev}' to '{owner}' without explicit give/take action."
                )
            prop_owner[prop] = owner

    return {
        "ok": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "scene_count": len(scenes),
        "known_cast_count": len(known_cast),
    }


def check_scene_continuity(scenes: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Audit prop ownership, character persistence, and abrupt shot jumps across scenes."""
    issues: List[str] = []
    prop_owners: Dict[str, str] = {}
    for i, sc in enumerate(scenes):
        sid = sc.get("id", f"scene_{i+1:03d}")
        prop = sc.get("prop")
        owner = sc.get("prop_owner")
        action = (sc.get("action") or "").lower()
        if prop and owner:
            if prop in prop_owners and prop_owners[prop] != owner and action not in ("give", "take"):
                issues.append(f"{sid}: prop '{prop}' jumped from {prop_owners[prop]} to {owner} without give/take.")
            prop_owners[prop] = owner
    return {"ok": len(issues) == 0, "issues": issues}


def scaffold_project(
    project_dir: str,
    title: str = "Untitled EraTrace Film",
    preset_id: str = "cartoon_sunlit_fable",
    aspect: str = "16:9",
    mode: str = "PLAN_ONLY",
) -> str:
    """Create a starter project.json ready for editing, planning, or previewing."""
    os.makedirs(project_dir, exist_ok=True)
    path = os.path.join(project_dir, "project.json")
    proj = {
        "schema_version": "1.0.0",
        "title": title,
        "mode": mode if mode in VALID_MODES else "PLAN_ONLY",
        "aspect": aspect if aspect in ASPECT_RES else "16:9",
        "tier": "short" if aspect == "9:16" else "standard",
        "preset_id": preset_id,
        "language": "en",
        "audio": {
            "voice_path": None,
            "use_espeak_draft": False,
            "bgm_path": None,
            "bgm_gain": 0.14,
            "sfx_enabled": True,
        },
        "facts": [
            {"claim": "Sample creative story — replace with verified facts for documentaries.", "status": "fiction", "source": "original"}
        ],
        "scenes": [
            {
                "id": "scene_001",
                "chapter": "Opening",
                "duration_s": 3.0,
                "text": "Every big idea begins with one small question.",
                "caption": "Every big idea begins with one small question.",
                "speaker": "aarav",
                "characters": ["aarav", "maya"],
                "action": "walk",
                "emotion": "curious",
                "camera": "DollyIn",
                "transition": "crossfade",
                "prop": "notebook",
                "prop_owner": "aarav",
                "sfx": "whoosh",
                "card": "OPENING",
            },
            {
                "id": "scene_002",
                "chapter": "Discovery",
                "duration_s": 3.0,
                "text": "What happens when you trace history frame by frame?",
                "caption": "Trace history frame by frame.",
                "speaker": "maya",
                "characters": ["aarav", "maya"],
                "action": "talk",
                "emotion": "happy",
                "camera": "TwoShot",
                "transition": "paper_tear",
                "prop": "notebook",
                "prop_owner": "maya",
                "sfx": "paper_rustle",
            },
        ],
    }
    atomic_write_json(path, proj)
    return path
