"""Visual Preset Library — 19 required categories, 57 genuinely executable presets.

Honesty guarantee:
- Every preset returned here is backed by executable local rendering code.
- `render_verified` status is applied ONLY to presets recorded as actually rendered
  and verified in `presets/verified_manifest.json`.
- Target 500+ expansion matrix is tracked separately as roadmap metadata — never inflated.
"""

from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional


REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRESETS_DIR = os.path.join(REPO_ROOT, "presets")
CATEGORIES_DIR = os.path.join(PRESETS_DIR, "categories")
CATALOG_PATH = os.path.join(PRESETS_DIR, "catalog.json")
VERIFIED_MANIFEST_PATH = os.path.join(PRESETS_DIR, "verified_manifest.json")
CAST_PATH = os.path.join(PRESETS_DIR, "characters", "original_cast.json")

ROADMAP_TARGET_TOTAL = 500


def _p(
    pid: str,
    name: str,
    category: str,
    category_label: str,
    engine: str,
    motif: str,
    sky_top: str,
    sky_bottom: str,
    ground: str,
    midground: str,
    accent: str,
    secondary: str,
    ink: str,
    text: str,
    description: str,
    *,
    is_hero: bool = False,
    outline_width: float = 2.6,
    paper_shadow: bool = False,
    grain: float = 0.04,
    vignette: float = 0.16,
    scanlines: bool = False,
    step_fps: int = 0,
    pixel_size: int = 8,
    fog_strength: float = 0.25,
    default_camera: str = "DollyIn",
    default_transition: str = "crossfade",
    character_style: str = "cartoon",
    caption_bg: str = "#0d131d",
) -> Dict[str, Any]:
    return {
        "id": pid,
        "name": name,
        "category": category,
        "category_label": category_label,
        "engine": engine,
        "motif": motif,
        "is_hero": is_hero,
        "status": "executable",
        "description": description,
        "palette": {
            "sky_top": sky_top,
            "sky_bottom": sky_bottom,
            "ground": ground,
            "midground": midground,
            "accent": accent,
            "secondary": secondary,
            "ink": ink,
            "text": text,
            "caption_bg": caption_bg,
        },
        "style_params": {
            "outline_width": outline_width,
            "paper_shadow": paper_shadow,
            "grain": grain,
            "vignette": vignette,
            "scanlines": scanlines,
            "step_fps": step_fps,
            "pixel_size": pixel_size,
            "fog_strength": fog_strength,
            "default_camera": default_camera,
            "default_transition": default_transition,
            "character_style": character_style,
        },
    }


def _seed_presets() -> List[Dict[str, Any]]:
    """Return 57 original, genuinely distinct executable presets across all 19 categories."""
    return [
        # 1. 2D Cartoon Storytelling
        _p("cartoon_sunlit_fable", "Sunlit Fable", "2d_cartoon", "2D Cartoon Storytelling", "cairo", "meadow_story",
           "#5ba8e8", "#cfe8f7", "#5b8f4c", "#8ab16b", "#f4b942", "#e06d44", "#1b1d24", "#ffffff",
           "Warm rounded 2D storybook cartoon with ink outlines, soft clouds, and articulated cast.", is_hero=True, default_camera="TwoShot", default_transition="iris"),
        _p("cartoon_midcentury_city", "Mid-Century Street", "2d_cartoon", "2D Cartoon Storytelling", "cairo", "city_boulevard",
           "#f0c99e", "#f7e7ce", "#7c6f65", "#c8a98a", "#c94c4c", "#3a6b7c", "#211c1a", "#fff8ea",
           "Editorial mid-century 2D streetscape with crisp geometric architecture and warm palette.", default_camera="SideTracking", default_transition="whip_pan"),
        _p("cartoon_bold_comedy", "Bold Comedy Stage", "2d_cartoon", "2D Cartoon Storytelling", "cairo", "park_bench",
           "#2ec4b6", "#cbf3f0", "#ff9f1c", "#ffbf69", "#e71d36", "#011627", "#11131a", "#ffffff",
           "High-energy saturated cartoon look built for snappy comedic timing and reaction shots.", outline_width=3.6, default_camera="SnapZoom", default_transition="whip_pan"),

        # 2. Realistic 3D Animation
        _p("r3d_architectural_day", "Architectural Daylight", "realistic_3d", "Realistic 3D Animation", "proj3d", "monolith_plaza",
           "#2b5876", "#b8d0e8", "#7c858f", "#53606e", "#f5a65b", "#3a86ff", "#1c2430", "#ffffff",
           "Procedural shaded 3D plaza with directional sunlight, ground shadows, and atmospheric haze.", is_hero=True, outline_width=0.6, fog_strength=0.38, default_camera="Crane", default_transition="crossfade"),
        _p("r3d_studio_obsidian", "Studio Obsidian", "realistic_3d", "Realistic 3D Animation", "proj3d", "studio_pedestal",
           "#0d1117", "#1f2937", "#111827", "#27303f", "#38bdf8", "#f59e0b", "#090c10", "#f8fafc",
           "Clean dark product-film 3D stage with rim-lit monolithic geometry and crisp reflections.", outline_width=0.4, vignette=0.32, default_camera="RisingSpiral"),
        _p("r3d_golden_coast", "Golden Coast", "realistic_3d", "Realistic 3D Animation", "proj3d", "coastal_cliff",
           "#f79d65", "#f9e2b8", "#3d5a80", "#98c1d9", "#ee6c4d", "#ffd166", "#25303f", "#fffaf0",
           "Sunset-lit procedural 3D coastal environment with warm specular planes and calm fog.", outline_width=0.5, fog_strength=0.45, default_camera="DollyOut"),

        # 3. Stylized 3D Animation
        _p("s3d_vinyl_village", "Vinyl Toy Village", "stylized_3d", "Stylized 3D Animation", "proj3d", "painted_town",
           "#4ea8de", "#d4edff", "#72b05a", "#e8b4a0", "#ff6b6b", "#ffd166", "#1d2230", "#ffffff",
           "Charming painted 3D town blocks with crisp ink contours and saturated daylight sky.", is_hero=True, outline_width=1.8, fog_strength=0.28, default_camera="DollyIn"),
        _p("s3d_bean_world", "Pastel Toybox", "stylized_3d", "Stylized 3D Animation", "proj3d", "pastel_blocks",
           "#a8dadc", "#f1faee", "#e9c46a", "#f4a261", "#e76f51", "#457b9d", "#1d3557", "#ffffff",
           "Playful low-poly stylized world designed for crisp storytelling shorts.", outline_width=1.5, default_camera="Follow"),
        _p("s3d_cobalt_diorama", "Night Diorama", "stylized_3d", "Stylized 3D Animation", "proj3d", "painted_town",
           "#10172b", "#2a3b6b", "#1e273d", "#334770", "#ffcb69", "#72efdd", "#0a0e1a", "#f0f4ff",
           "Moonlit stylized 3D miniature town glowing with warm golden window accents.", outline_width=1.4, vignette=0.35, default_camera="CraneOut"),

        # 4. Ink Illustration
        _p("ink_sepia_chronicle", "Sepia Chronicle", "ink_illustration", "Ink Illustration", "cairo", "ink_scroll",
           "#efe2c6", "#dcc79f", "#b0966e", "#c9b38c", "#7c3f2c", "#3a4f5c", "#241b15", "#241b15",
           "Cross-hatched fountain-pen illustration on warm aged rag paper.", is_hero=True, grain=0.14, outline_width=2.8, vignette=0.28, default_camera="Pan", default_transition="ink_bleed", character_style="ink", caption_bg="#f4e9d2"),
        _p("ink_sumi_monochrome", "Sumi Wash", "ink_illustration", "Ink Illustration", "cairo", "mountain_mist",
           "#f2f2ee", "#d8dbd5", "#4a4e52", "#9ca3a8", "#b33a3a", "#26282a", "#141517", "#141517",
           "Minimalist brush-and-wash monochrome ink landscape with vermilion seal accent.", grain=0.10, outline_width=2.4, default_camera="PushIn", default_transition="ink_bleed", character_style="ink", caption_bg="#eceee8"),
        _p("ink_editorial_hatch", "Editorial Hatch", "ink_illustration", "Ink Illustration", "cairo", "city_boulevard",
           "#f4f1ea", "#e3ddd1", "#687078", "#b2afa5", "#c8553d", "#2f6690", "#181a1f", "#181a1f",
           "Magazine-style fine pen linework with selective accent color washes.", grain=0.08, outline_width=2.0, default_camera="SCurveTracking", character_style="ink", caption_bg="#efeae0"),

        # 5. Archive Documentary
        _p("doc_newsreel_silver", "Silver Newsreel", "archive_documentary", "Archive Documentary", "cairo", "archive_frame",
           "#2c2f33", "#646970", "#1d1f22", "#474c52", "#d8c39e", "#8f9499", "#101214", "#f2efe9",
           "High-contrast archival documentary look with film grain, date cards, and measured pans.", is_hero=True, grain=0.22, vignette=0.40, scanlines=True, default_camera="PushIn", default_transition="crossfade"),
        _p("doc_warm_vellum", "Archival Vellum", "archive_documentary", "Archive Documentary", "cairo", "archive_frame",
           "#4a3b2c", "#9c856b", "#2f2419", "#6e5a44", "#e6c785", "#a85a44", "#1b140d", "#fbf5e6",
           "Warm museum-dossier aesthetic suited to historical biographies and primary sources.", grain=0.18, vignette=0.35, default_camera="DollyOut"),
        _p("doc_classified_slate", "Classified Dossier", "archive_documentary", "Archive Documentary", "cairo", "archive_frame",
           "#111820", "#263342", "#0d131a", "#1d2836", "#f2a541", "#5cc8ff", "#090d12", "#eaf1f8",
           "Investigative slate briefing style with clean evidence highlights and timestamp overlays.", grain=0.12, vignette=0.30, default_camera="Pan"),

        # 6. Stickman Animation
        _p("stick_minimal_paper", "Minimal Line Paper", "stickman", "Stickman Animation", "cairo", "stickman_stage",
           "#f9f7f2", "#eee9de", "#e0d8c8", "#c8bfae", "#e05a3a", "#2b6cb0", "#17181c", "#17181c",
           "Crisp articulated stickman figures on warm cream paper for high-clarity explainers.", is_hero=True, outline_width=4.0, grain=0.06, default_camera="TwoShot", default_transition="wipe", character_style="stickman", caption_bg="#fffdf8"),
        _p("stick_chalk_noir", "Chalkboard Noir", "stickman", "Stickman Animation", "cairo", "stickman_stage",
           "#171b20", "#242c35", "#11151a", "#303a45", "#ffd166", "#5ce1e6", "#f4f6f8", "#f4f6f8",
           "White/gold chalk stickman storytelling on deep slate board for mystery & philosophy.", outline_width=3.8, grain=0.10, vignette=0.28, character_style="stickman"),
        _p("stick_vibrant_explainer", "Vibrant Explainer", "stickman", "Stickman Animation", "cairo", "stickman_stage",
           "#e8f4fc", "#ffffff", "#d0e4f2", "#9ec5e0", "#ff5c5c", "#00b4d8", "#102133", "#102133",
           "Clean modern stickman explainer with bright callout badges and snappy motion.", outline_width=3.8, character_style="stickman", caption_bg="#f2f9ff"),

        # 7. Paper Cutout Animation
        _p("paper_warm_craft", "Warm Craft Layers", "paper_cutout", "Paper Cutout Animation", "cairo", "paper_valley",
           "#f7d7a8", "#fae8cc", "#76985f", "#c97b52", "#e85d3f", "#2f7d8a", "#2a201b", "#fffaf0",
           "Multi-layered torn-paper diorama with soft drop shadows and tactile craft grain.", is_hero=True, paper_shadow=True, grain=0.12, outline_width=0.0, default_camera="DollyIn", default_transition="paper_tear", character_style="papercut"),
        _p("paper_night_lantern", "Lantern Paper Night", "paper_cutout", "Paper Cutout Animation", "cairo", "paper_valley",
           "#162238", "#2d4066", "#1d2d3b", "#3a4d66", "#ffbe55", "#ff6f59", "#0f1624", "#fff6e5",
           "Shadowbox paper cutout bathed in indigo sky and glowing warm lantern accents.", paper_shadow=True, grain=0.11, vignette=0.30, outline_width=0.0, default_transition="paper_tear", character_style="papercut"),
        _p("paper_folk_pastel", "Folk Pastel Cutout", "paper_cutout", "Paper Cutout Animation", "cairo", "paper_valley",
           "#f2c6c2", "#f9ebe8", "#8cb89b", "#e39c7b", "#3a5f7d", "#f4d35e", "#2b2525", "#ffffff",
           "Soft matte pastel paper layers crafted for gentle fables and family storytelling.", paper_shadow=True, grain=0.10, outline_width=0.0, default_transition="paper_tear", character_style="papercut"),

        # 8. Horror Animation
        _p("horror_crimson_mist", "Crimson Mist", "horror", "Horror Animation", "cairo", "horror_woods",
           "#0d0a0f", "#2e1118", "#0a080b", "#1e1217", "#b8293d", "#e8d5c4", "#060407", "#f7ecec",
           "Atmospheric silhouette horror with drifting crimson fog, flickering lamp, and deep vignette.", is_hero=True, grain=0.20, vignette=0.62, default_camera="PendulumSwing", default_transition="ink_bleed", character_style="horror"),
        _p("horror_moonlit_corridor", "Moonlit Corridor", "horror", "Horror Animation", "cairo", "horror_woods",
           "#080f18", "#1c2d42", "#070b11", "#142030", "#7cc6fe", "#ff595e", "#04070b", "#e8f2ff",
           "Cold lunar fog and trembling silhouette framing built for folklore suspense tales.", grain=0.18, vignette=0.60, default_camera="GroundSkim", character_style="horror"),
        _p("horror_crt_signal", "Late-Night CRT", "horror", "Horror Animation", "cairo", "archive_frame",
           "#09100e", "#162620", "#060a08", "#111f1a", "#66ff99", "#ff4d6d", "#030605", "#d8ffe6",
           "Analog phosphor CRT broadcast horror aesthetic with scanlines and static noise.", grain=0.24, vignette=0.58, scanlines=True, default_camera="POV", character_style="horror"),

        # 9. Scientific Visualization
        _p("sci_orbital_cobalt", "Orbital Cobalt", "scientific_viz", "Scientific Visualization", "cairo", "orbital_lab",
           "#0a1324", "#172a4a", "#0d1b30", "#1f3d66", "#4de1c1", "#ffbe55", "#070d18", "#eef7ff",
           "Clean orbital mechanics, telemetry arcs, vector plots, and crisp data callouts.", is_hero=True, outline_width=1.8, vignette=0.22, default_camera="PushIn", default_transition="crossfade"),
        _p("sci_quantum_grid", "Quantum Grid", "scientific_viz", "Scientific Visualization", "cairo", "wave_plot",
           "#0e0b1f", "#1e1a3d", "#090714", "#2c2459", "#7c83fd", "#00f5d4", "#06040f", "#f3f1ff",
           "Mathematical harmonic waves, coordinate grids, and glowing parametric curves.", outline_width=2.0, default_camera="Pan"),
        _p("sci_botanical_clean", "Clean Lab White", "scientific_viz", "Scientific Visualization", "cairo", "wave_plot",
           "#f4f7f9", "#e6eef2", "#d8e3e8", "#b9cbd6", "#0077b6", "#e07a5f", "#182936", "#182936",
           "High-clarity light textbook visualization ideal for classrooms and explainers.", outline_width=2.0, caption_bg="#f2f7fa"),

        # 10. Geography & Animated Maps
        _p("map_cartographic_atlas", "Cartographic Atlas", "maps_geography", "Geography & Animated Maps", "cairo", "animated_map",
           "#dce6d8", "#cad8c5", "#8fb399", "#b7ccb2", "#c84b31", "#2c698d", "#243028", "#1b241d",
           "Parchment-and-sage atlas map with animated route arcs, compass rose, and location pins.", is_hero=True, grain=0.10, outline_width=2.0, default_camera="SCurveTracking", default_transition="wipe", caption_bg="#f0f4ea"),
        _p("map_tactical_night", "Night Telemetry Map", "maps_geography", "Geography & Animated Maps", "cairo", "animated_map",
           "#0c1420", "#162336", "#101b2b", "#20334d", "#ffb703", "#00b4d8", "#070c14", "#eaf4ff",
           "Dark geopolitical briefing map with crisp coastlines, glowing routes, and vector labels.", outline_width=1.8, vignette=0.28, default_camera="OverheadDive"),
        _p("map_terrain_relief", "Warm Relief Map", "maps_geography", "Geography & Animated Maps", "cairo", "animated_map",
           "#efe2c9", "#dfc9a2", "#b89668", "#d1b387", "#2b6777", "#b83b3b", "#2d241c", "#2d241c",
           "Layered topographic elevation contours suited to ancient migrations and trade routes.", grain=0.11, outline_width=1.8, caption_bg="#f6ecda"),

        # 11. Motion Graphics
        _p("mg_swiss_kinetic", "Swiss Kinetic", "motion_graphics", "Motion Graphics", "cairo", "kinetic_grid",
           "#f4f3ef", "#e8e5dd", "#17181c", "#d6d1c4", "#e63946", "#1d3557", "#111214", "#111214",
           "Bold modernist grid, crisp geometric shapes, and purposeful kinetic typography.", is_hero=True, outline_width=0.0, default_camera="SnapZoom", default_transition="wipe", caption_bg="#ffffff"),
        _p("mg_editorial_amber", "Editorial Amber", "motion_graphics", "Motion Graphics", "cairo", "kinetic_grid",
           "#14161a", "#20242b", "#0f1114", "#2a303a", "#f4a261", "#e9c46a", "#0b0c0e", "#f8f9fa",
           "High-contrast editorial documentary graphics with amber rules and clean bars.", outline_width=0.0, default_camera="PushIn"),
        _p("mg_midnight_signal", "Midnight Signal", "motion_graphics", "Motion Graphics", "cairo", "kinetic_grid",
           "#0d1021", "#18203f", "#090c18", "#242f59", "#4cc9f0", "#f72585", "#070912", "#f4f7ff",
           "Energetic tech explainer motion graphics with sleek geometric transitions.", outline_width=0.0, default_camera="WhipPan"),

        # 12. Whiteboard Animation
        _p("wb_classroom_marker", "Classroom Marker", "whiteboard", "Whiteboard Animation", "cairo", "whiteboard_sketch",
           "#fcfcfc", "#f2f4f7", "#e8edf2", "#d6dee6", "#e63946", "#1d63dc", "#1a1f29", "#1a1f29",
           "Clean dry-erase whiteboard sketches with progressive stroke reveals and marker accents.", is_hero=True, outline_width=3.2, default_camera="Pan", default_transition="wipe", character_style="stickman", caption_bg="#ffffff"),
        _p("wb_blueprint_chalk", "Blueprint Draft", "whiteboard", "Whiteboard Animation", "cairo", "whiteboard_sketch",
           "#0e3a5c", "#16507d", "#0b2e4a", "#1f6191", "#ffd166", "#9be7ff", "#eaf6ff", "#eaf6ff",
           "Architectural white-line drafting board with precision grid and callouts.", outline_width=2.4, character_style="stickman"),
        _p("wb_notebook_sketch", "Dot-Grid Notebook", "whiteboard", "Whiteboard Animation", "cairo", "whiteboard_sketch",
           "#faf6ed", "#f0e9da", "#e6decb", "#d6ccb4", "#2a9d8f", "#e76f51", "#252422", "#252422",
           "Warm dot-grid bullet journal aesthetic with crisp pen diagrams.", outline_width=3.0, character_style="stickman", caption_bg="#fbf7ee"),

        # 13. Pixel Art
        _p("px_16bit_meadow", "16-Bit Meadow", "pixel_art", "Pixel Art", "pixel", "pixel_meadow",
           "#3b78e7", "#9ad9ea", "#4a8f3e", "#6bb358", "#ffbe3b", "#e84a5f", "#141824", "#ffffff",
           "True pixel-buffer retro scene with stepped palette, dithering, and animated sprite FX.", is_hero=True, pixel_size=8, default_camera="SideTracking", default_transition="wipe", character_style="pixel"),
        _p("px_cyber_alley", "Neon Alley 16-Bit", "pixel_art", "Pixel Art", "pixel", "pixel_alley",
           "#100f26", "#2a1f4a", "#1a182e", "#352854", "#ff3b9a", "#3df5ff", "#090814", "#ffffff",
           "Rain-slicked retro cyberpunk pixel street with glowing sign reflections and rain pixels.", pixel_size=8, default_camera="Follow", character_style="pixel"),
        _p("px_gameboy_classic", "Pocket Mono Green", "pixel_art", "Pixel Art", "pixel", "pixel_meadow",
           "#9bbc0f", "#8bac0f", "#0f380f", "#306230", "#8bac0f", "#306230", "#0f380f", "#0f380f",
           "Authentic 4-shade handheld LCD green pixel aesthetic with crisp pixel typography.", pixel_size=10, caption_bg="#9bbc0f", character_style="pixel"),

        # 14. Stop Motion
        _p("sm_clay_hearth", "Clay Hearth", "stop_motion", "Stop Motion", "cairo", "paper_valley",
           "#f2d2b6", "#e6b89c", "#6f4e37", "#9c6f4f", "#d95d39", "#e9c46a", "#2b1d14", "#fff6ed",
           "Stepped 12fps clay-and-craft stop motion aesthetic with soft shadows and tactile grain.", is_hero=True, paper_shadow=True, grain=0.16, step_fps=12, outline_width=0.5, default_camera="TwoShot", character_style="papercut"),
        _p("sm_cardboard_stage", "Cardboard Theater", "stop_motion", "Stop Motion", "cairo", "paper_valley",
           "#d9c3a3", "#c4aa84", "#8c6d46", "#ad8c62", "#c84b31", "#2b6777", "#2e2217", "#fff7e8",
           "Corrugated kraft-cardboard puppet theater shot on twos with warm stage light.", paper_shadow=True, grain=0.20, step_fps=12, outline_width=0.8, character_style="papercut"),
        _p("sm_felt_forest", "Felt Forest", "stop_motion", "Stop Motion", "cairo", "meadow_story",
           "#4a6b5d", "#9ab5a3", "#324a3e", "#5d8270", "#f4a261", "#e76f51", "#1d2b24", "#f8f4ec",
           "Cozy wool-felt diorama look with gentle stepped motion and muted woodland colors.", paper_shadow=True, grain=0.18, step_fps=12, outline_width=0.0),

        # 15. Isometric Animation
        _p("iso_metro_transit", "Metro Transit Grid", "isometric", "Isometric Animation", "proj3d", "iso_city",
           "#dce6f2", "#eff4fa", "#a8b8c8", "#7e93a8", "#e85d3f", "#2a9d8f", "#1e293b", "#1e293b",
           "Crisp isometric 2.5D city block infrastructure with layered cubes and subtle shadows.", is_hero=True, outline_width=1.4, default_camera="Pan", caption_bg="#eef4fa"),
        _p("iso_desert_citadel", "Desert Citadel", "isometric", "Isometric Animation", "proj3d", "iso_city",
           "#f6bd60", "#fae1bd", "#c98a55", "#e0a972", "#2b6777", "#bc4749", "#3d2618", "#3d2618",
           "Warm sandstone isometric settlement lit by crisp overhead desert sun.", outline_width=1.2, caption_bg="#fbf0df"),
        _p("iso_green_lab", "Eco Tech Campus", "isometric", "Isometric Animation", "proj3d", "iso_city",
           "#102a2e", "#1d4d4f", "#133336", "#235c59", "#64dfdf", "#ffd166", "#0b1c1f", "#eefcf8",
           "Clean futuristic dark-teal isometric campus highlighting energy and systems flows.", outline_width=1.3),

        # 16. Cinematic Environments
        _p("env_dusk_bridge", "Dusk River Bridge", "cinematic_env", "Cinematic Environments", "cairo", "bridge_dusk",
           "#263859", "#e07a5f", "#1c2541", "#3d405b", "#f4b942", "#81b29a", "#141824", "#ffffff",
           "Wide painterly dusk landscape featuring arched bridge, glowing lanterns, and water reflections.", is_hero=True, fog_strength=0.35, vignette=0.30, default_camera="DollyOut", default_transition="crossfade"),
        _p("env_alpine_dawn", "Alpine Dawn", "cinematic_env", "Cinematic Environments", "cairo", "mountain_mist",
           "#355070", "#eaac8b", "#2a3d45", "#6d597a", "#e56b6f", "#f9dcc4", "#1b242c", "#fffaf5",
           "Layered misty mountain peaks rising under coral morning sky with drifting clouds.", fog_strength=0.45, vignette=0.22, default_camera="CraneOut"),
        _p("env_rain_neon_street", "Rainy Dusk Street", "cinematic_env", "Cinematic Environments", "cairo", "city_boulevard",
           "#16213e", "#3a4f7a", "#141a29", "#24304c", "#ff9f1c", "#4cc9f0", "#0b0f1a", "#f0f6ff",
           "Atmospheric rain streaks, wet ground reflections, and moody evening streetlights.", grain=0.08, vignette=0.38, default_camera="GroundSkim"),

        # 17. Historical Reconstruction
        _p("hist_terracotta_citadel", "Terracotta Citadel", "historical_recon", "Historical Reconstruction", "cairo", "ancient_citadel",
           "#d98a5f", "#f4d7b2", "#8f5b3c", "#b87a52", "#2b6777", "#e9c46a", "#2b1c12", "#fff7eb",
           "Warm sunbaked brick reconstruction for ancient civilization and archaeology stories.", is_hero=True, grain=0.12, outline_width=1.8, default_camera="Crane", default_transition="crossfade"),
        _p("hist_classical_marble", "Classical Agora", "historical_recon", "Historical Reconstruction", "cairo", "ancient_citadel",
           "#4f86c6", "#cfe3f7", "#c9c0b1", "#dfd8cc", "#c8553d", "#3c6e71", "#252930", "#ffffff",
           "Sunlit colonnade and terraced courtyard suited to classical history explainers.", grain=0.09, outline_width=1.6, default_camera="LowAngle"),
        _p("hist_maritime_harbor", "Maritime Harbor", "historical_recon", "Historical Reconstruction", "cairo", "bridge_dusk",
           "#457b9d", "#a8dadc", "#6c584c", "#8d7b68", "#e07a5f", "#f4d35e", "#1d2d35", "#ffffff",
           "Atmospheric historical port scene framed for trade-route and exploration narratives.", grain=0.10, outline_width=1.8, default_camera="Pan"),

        # 18. Anime-Inspired Original Animation
        _p("anime_autumn_town", "Autumn Bridge Town", "anime_inspired", "Anime-Inspired Original", "cairo", "bridge_dusk",
           "#4b79a1", "#f3b582", "#5c4738", "#8f5a3e", "#e65c2e", "#56cfe1", "#1d1a24", "#ffffff",
           "Painterly cel-style autumn riverside town with warm lanterns, falling leaves, and glowing sky.", is_hero=True, outline_width=2.0, fog_strength=0.32, default_camera="RisingSpiral", default_transition="crossfade", character_style="anime"),
        _p("anime_starlit_rooftop", "Starlit Rooftop", "anime_inspired", "Anime-Inspired Original", "cairo", "mountain_mist",
           "#0e1a3a", "#324b8a", "#1c2033", "#2b3559", "#ffd166", "#72efdd", "#0d101c", "#f5f8ff",
           "Deep twilight blue sky studded with crisp stars and glowing wind-swept highlights.", outline_width=2.0, vignette=0.25, default_camera="CloseUp", character_style="anime"),
        _p("anime_azure_horizon", "Azure Horizon", "anime_inspired", "Anime-Inspired Original", "cairo", "meadow_story",
           "#1f80d8", "#a8e0ff", "#4c9f5c", "#7bc47f", "#ffd166", "#ff6b6b", "#142238", "#ffffff",
           "Crisp sunlit cumulus clouds over rolling green hills with bold original cel silhouettes.", outline_width=2.2, default_camera="FPV", character_style="anime"),

        # 19. Original Hybrid Styles
        _p("hyb_2d_in_3d_town", "2D Cast in 3D Town", "hybrid_original", "Original Hybrid Styles", "proj3d", "painted_town",
           "#3b91d9", "#d6eeff", "#6da856", "#e0ab92", "#f4b942", "#e85d3f", "#141822", "#ffffff",
           "Expressive flat 2D outlined character cards gliding inside a sunlit procedural 3D town.", is_hero=True, outline_width=2.2, fog_strength=0.30, default_camera="Follow", default_transition="crossfade"),
        _p("hyb_ink_and_telemetry", "Ink & Telemetry", "hybrid_original", "Original Hybrid Styles", "cairo", "orbital_lab",
           "#f3ead8", "#e3d6be", "#2c353d", "#b5a68a", "#c84b31", "#2b6777", "#1e1b18", "#1e1b18",
           "Aged archival paper meets crisp vector telemetry overlays and animated paths.", grain=0.11, outline_width=2.2, character_style="ink", caption_bg="#f6efe2"),
        _p("hyb_paper_and_orbit", "Paper & Orbit", "hybrid_original", "Original Hybrid Styles", "cairo", "paper_valley",
           "#132238", "#2d4c73", "#20334a", "#3a5a78", "#f4b942", "#5ce1c6", "#0b1422", "#ffffff",
           "Tactile shadowbox paper terrain crowned with glowing scientific orbital diagrams.", paper_shadow=True, grain=0.10, outline_width=0.0, character_style="papercut"),
    ]


def load_verified_manifest() -> Dict[str, Any]:
    if os.path.exists(VERIFIED_MANIFEST_PATH):
        try:
            with open(VERIFIED_MANIFEST_PATH, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            pass
    return {"verified_presets": {}}


def rebuild_catalog() -> Dict[str, Any]:
    """Write per-category files and compiled master catalog.json with honest counts."""
    os.makedirs(CATEGORIES_DIR, exist_ok=True)
    presets = _seed_presets()
    verified = load_verified_manifest().get("verified_presets", {})

    by_cat: Dict[str, List[Dict[str, Any]]] = {}
    for preset in presets:
        if preset["id"] in verified:
            preset["status"] = "render_verified"
        by_cat.setdefault(preset["category"], []).append(preset)

    for cat, items in sorted(by_cat.items()):
        cat_path = os.path.join(CATEGORIES_DIR, f"{cat}.json")
        with open(cat_path, "w", encoding="utf-8") as fh:
            json.dump({"category": cat, "count": len(items), "presets": items}, fh, indent=2)
            fh.write("\n")

    verified_count = sum(1 for p in presets if p["status"] == "render_verified")
    catalog = {
        "schema_version": "1.0.0",
        "brand": "Flixora",
        "product": "EraTrace",
        "counts": {
            "categories": len(by_cat),
            "implemented_executable": len(presets),
            "render_verified": verified_count,
            "roadmap_target": ROADMAP_TARGET_TOTAL,
            "roadmap_remaining": max(0, ROADMAP_TARGET_TOTAL - len(presets)),
        },
        "honesty_note": (
            "Counts distinguish implemented executable presets from presets actually "
            "render-verified in CI. The 500+ target is a documented roadmap, never claimed as completed."
        ),
        "presets": presets,
    }
    with open(CATALOG_PATH, "w", encoding="utf-8") as fh:
        json.dump(catalog, fh, indent=2)
        fh.write("\n")
    return catalog


def load_catalog() -> Dict[str, Any]:
    if not os.path.exists(CATALOG_PATH):
        return rebuild_catalog()
    with open(CATALOG_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def get_preset(preset_id: str) -> Dict[str, Any]:
    cat = load_catalog()
    for p in cat.get("presets", []):
        if p["id"] == preset_id:
            return p
    raise KeyError(f"Unknown preset '{preset_id}'. Run `python3 -m eratrace catalog` to list valid presets.")


def list_presets(category: Optional[str] = None, engine: Optional[str] = None) -> List[Dict[str, Any]]:
    items = load_catalog().get("presets", [])
    if category:
        items = [p for p in items if p["category"] == category]
    if engine:
        items = [p for p in items if p["engine"] == engine]
    return items


def load_original_cast() -> Dict[str, Dict[str, Any]]:
    if not os.path.exists(CAST_PATH):
        return {}
    with open(CAST_PATH, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    return {c["char_id"]: c for c in data.get("characters", [])}


def write_catalog_markdown(out_path: str) -> str:
    """Generate honest docs/VISUAL_CATALOG.md directly from compiled catalog.json."""
    cat = load_catalog()
    counts = cat["counts"]
    lines = [
        "# EraTrace Visual Preset Catalog",
        "",
        "Every preset listed below is backed by real, executable local rendering code in `eratrace/renderer/`.",
        "",
        "## Honest Count Summary",
        "",
        "| Metric | Count |",
        "| --- | --- |",
        f"| Visual Categories | **{counts['categories']}** |",
        f"| Implemented Executable Presets | **{counts['implemented_executable']}** |",
        f"| Render-Verified Presets (in local CI) | **{counts['render_verified']}** |",
        f"| Long-Term Catalog Target (Roadmap) | {counts['roadmap_target']}+ (remaining: {counts['roadmap_remaining']}) |",
        "",
        "> **Honesty Note:** EraTrace never invents style counts. Presets are marked `render_verified` only after an actual frame is rendered and checked by our verification pipeline.",
        "",
        "## Implemented Presets by Category",
        "",
    ]
    by_cat: Dict[str, List[Dict[str, Any]]] = {}
    for p in cat["presets"]:
        by_cat.setdefault(p["category_label"], []).append(p)
    for label, items in by_cat.items():
        lines.append(f"### {label} (`{items[0]['category']}`)")
        lines.append("")
        lines.append("| ID | Name | Engine | Status | Default Camera | Description |")
        lines.append("| --- | --- | --- | --- | --- | --- |")
        for p in items:
            cam = p.get("style_params", {}).get("default_camera", "DollyIn")
            lines.append(f"| `{p['id']}` | {p['name']} | `{p['engine']}` | `{p['status']}` | `{cam}` | {p['description']} |")
        lines.append("")
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))
    return out_path
