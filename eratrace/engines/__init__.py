"""EraTrace multi-engine architecture (profiles, FFmpeg FX, WebGL2/Canvas2D stages, optional adapters)."""

from .adapters import adapter_status, generate_blender_script, generate_manim_script
from .ffmpeg_fx import apply_ffmpeg_fx
from .profiles import ENGINE_MODES, RENDER_PROFILES, detect_optional_engines, get_render_profile, validate_engine_mode

__all__ = [
    "ENGINE_MODES",
    "RENDER_PROFILES",
    "adapter_status",
    "apply_ffmpeg_fx",
    "detect_optional_engines",
    "generate_blender_script",
    "generate_manim_script",
    "get_render_profile",
    "validate_engine_mode",
]
