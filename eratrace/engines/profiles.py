"""Production engine modes, hardware rendering profiles, and capability-gated adapters.

Separates:
  - Run Mode      : PLAN_ONLY | PREVIEW | FULL_RENDER
  - Engine Mode   : pure_code (default, 100% free local) | ai_assisted (optional user-configured) | hybrid_code_ai
  - Render Profile: cpu | gpu | lightweight
"""

from __future__ import annotations

import shutil
from dataclasses import asdict, dataclass
from typing import Dict, List

ENGINE_MODES = ("pure_code", "ai_assisted", "hybrid_code_ai")
RENDER_PROFILES = ("cpu", "gpu", "lightweight")


@dataclass
class ProfileConfig:
    profile: str
    max_width: int
    max_height: int
    default_fps: int
    crf: int
    preset: str
    use_hw_gl: bool
    shadow_map_size: int
    description: str

    def to_dict(self) -> Dict:
        return asdict(self)


def get_render_profile(profile: str = "cpu") -> ProfileConfig:
    p = (profile or "cpu").lower().strip()
    if p == "gpu":
        return ProfileConfig(
            profile="gpu", max_width=1920, max_height=1080, default_fps=30,
            crf=19, preset="medium", use_hw_gl=True, shadow_map_size=2048,
            description="Hardware-accelerated WebGL2 / Blender Eevee-Cycles profile (requires local GPU).",
        )
    if p == "lightweight":
        return ProfileConfig(
            profile="lightweight", max_width=854, max_height=480, default_fps=12,
            crf=26, preset="ultrafast", use_hw_gl=False, shadow_map_size=512,
            description="Low-RAM / mobile remote-agent friendly CPU profile.",
        )
    return ProfileConfig(
        profile="cpu", max_width=1280, max_height=720, default_fps=24,
        crf=22, preset="veryfast", use_hw_gl=False, shadow_map_size=1024,
        description="Default strict-free CPU rendering profile (SwiftShader WebGL2 / Cairo / Canvas2D).",
    )


def detect_optional_engines() -> Dict[str, Dict]:
    """Honestly detect optional local engines without faking availability."""
    blender = shutil.which("blender")
    manim = shutil.which("manim")
    ffmpeg = shutil.which("ffmpeg")
    node = shutil.which("node")
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    try:
        import playwright  # noqa: F401
        pw = True
    except Exception:
        pw = False
    return {
        "cairo_2d": {"available": True, "license": "LGPL-2.1/MPL-1.1 (via pycairo)", "free_local": True},
        "canvas_webgl2": {"available": bool(pw and chrome), "license": "BSD-3/Apache-2.0 (Chromium)", "free_local": True},
        "three_js": {"available": bool(pw and chrome and node), "license": "MIT", "free_local": True},
        "ffmpeg_fx": {"available": bool(ffmpeg), "license": "LGPL-2.1+/GPL-2.0+", "free_local": True},
        "blender": {"available": bool(blender), "path": blender, "license": "GPL-2.0+", "free_local": True, "note": "Eevee/Cycles adapter ready; install Blender to run locally."},
        "manim": {"available": bool(manim), "path": manim, "license": "MIT", "free_local": True, "note": "Math animation adapter ready; install Manim Community to run locally."},
        "ai_assisted_external": {
            "available": False,
            "free_local": False,
            "note": "Optional only. EraTrace never calls paid image/video APIs automatically or requires keys.",
        },
    }


def validate_engine_mode(mode: str, allow_optional_ai: bool = False) -> Dict:
    m = (mode or "pure_code").lower().strip()
    if m not in ENGINE_MODES:
        raise ValueError(f"Invalid engine_mode '{mode}'. Choose from {ENGINE_MODES}.")
    if m in ("ai_assisted", "hybrid_code_ai") and not allow_optional_ai:
        return {
            "ok": False,
            "engine_mode": m,
            "strict_free_blocked": True,
            "message": "Optional AI-assisted mode requires explicit opt-in and user-supplied external model access. Defaulting to pure_code keeps production 100% free.",
        }
    return {"ok": True, "engine_mode": m, "strict_free_blocked": False}
