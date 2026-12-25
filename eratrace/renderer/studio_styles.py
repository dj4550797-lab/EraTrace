"""Unified registry and dispatcher for EraTrace Studio Batch 3 reusable scene styles.

Every registered style is fully parameterized via `scene` JSON fields and works
directly inside the main `eratrace/renderer/pipeline.py` timeline (narration,
phoneme lip-sync, camera moves, subtitles, SFX, SHA-256 resume caching, and QA).
"""

from __future__ import annotations

from typing import Any, Callable, Dict, Optional

from PIL import Image

from .editorial_styles import (
    render_ai_pipeline_frame,
    render_archive_lighttable_frame,
    render_assembly_line_frame,
    render_battle_map_frame,
    render_briefing_board_frame,
    render_circuit_board_frame,
    render_radar_frame,
)
from .graphic_styles import (
    render_art_deco_frame,
    render_ascii_crt_frame,
    render_bauhaus_frame,
    render_chalkboard_frame,
)
from .narrative_styles import (
    render_backrooms_horror_frame,
    render_cel_anime_frame,
    render_kurzgesagt_vector_frame,
    render_noir_comic_frame,
    render_stickman_story_frame,
)

FrameFn = Callable[[int, int, Dict[str, Any], Dict[str, Any], float, float, int, Optional[Dict[str, Any]]], Image.Image]

STUDIO_STYLE_REGISTRY: Dict[str, FrameFn] = {
    "stickman_story": render_stickman_story_frame,
    "backrooms_horror": render_backrooms_horror_frame,
    "noir_comic_thriller": render_noir_comic_frame,
    "cel_anime_80s": render_cel_anime_frame,
    "kurzgesagt_vector": render_kurzgesagt_vector_frame,
    "archive_lighttable": render_archive_lighttable_frame,
    "briefing_board": render_briefing_board_frame,
    "battle_map_tactics": render_battle_map_frame,
    "assembly_line_diagram": render_assembly_line_frame,
    "circuit_board": render_circuit_board_frame,
    "aviation_blackbox_radar": render_radar_frame,
    "ai_automation_pipeline": render_ai_pipeline_frame,
    "art_deco_cinema": render_art_deco_frame,
    "bauhaus_shapes": render_bauhaus_frame,
    "chalkboard_lecture": render_chalkboard_frame,
    "ascii_crt": render_ascii_crt_frame,
}


def render_studio_style_frame(
    width: int,
    height: int,
    style_id: str,
    scene: Dict[str, Any],
    cast: Dict[str, Any],
    t_local: float,
    duration_s: float,
    frame_idx: int,
    lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    """Dispatch frame render to any registered reusable EraTrace Studio style."""
    fn = STUDIO_STYLE_REGISTRY.get(style_id)
    if fn is None:
        raise ValueError(f"Unknown studio_style '{style_id}'. Valid styles: {sorted(STUDIO_STYLE_REGISTRY.keys())}")
    return fn(width, height, scene, cast, t_local, duration_s, frame_idx, lip_info)
