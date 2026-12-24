"""Custom original character & environment theme creator for EraTrace (by Flixora)."""

from __future__ import annotations

from typing import Any, Dict, List, Optional

ALLOWED_OUTFITS = ("trench_coat", "bomber_jacket", "kurta_vest", "lab_coat", "field_vest", "knit_sweater")
ALLOWED_HAIR_STYLES = ("swept", "bob", "bun", "curly", "spiky", "ponytail")
ALLOWED_VIEWS = ("front", "three_quarter", "side", "rear")
ALLOWED_ENV_STYLES = ("midcentury_street", "papercut_valley", "stylized_3d_town", "documentary_atlas")


def create_custom_character(
    char_id: str,
    name: str,
    *,
    skin: str = "#d9a67f",
    hair: str = "#221a18",
    hair_style: str = "swept",
    outfit: str = "trench_coat",
    primary_color: str = "#355c7d",
    secondary_color: str = "#c06c84",
    trouser_color: str = "#263242",
    accent_color: str = "#f4b942",
    shoe_color: str = "#1c1f26",
    outline: str = "#18161a",
    height_scale: float = 1.0,
    has_scarf: bool = False,
    has_glasses: bool = False,
    has_cap: bool = False,
    has_satchel: bool = False,
    has_beard: bool = False,
    role: str = "Custom original character",
) -> Dict[str, Any]:
    """Build and validate a persistent, multi-view original character sheet."""
    clean_id = "".join(c if c.isalnum() or c == "_" else "_" for c in char_id.lower()).strip("_")
    if not clean_id:
        raise ValueError("char_id must contain alphanumeric characters.")
    if outfit not in ALLOWED_OUTFITS:
        raise ValueError(f"Unsupported outfit '{outfit}'. Choose from {ALLOWED_OUTFITS}.")
    if hair_style not in ALLOWED_HAIR_STYLES:
        raise ValueError(f"Unsupported hair_style '{hair_style}'. Choose from {ALLOWED_HAIR_STYLES}.")

    return {
        "char_id": clean_id,
        "name": name.strip() or clean_id.title(),
        "role": role,
        "skin": skin,
        "hair": hair,
        "hair_style": hair_style,
        "outfit": outfit,
        "top": primary_color,
        "secondary": secondary_color,
        "bottom": trouser_color,
        "accent": accent_color,
        "shoe": shoe_color,
        "outline": outline,
        "height_scale": max(0.70, min(1.25, float(height_scale))),
        "head_ratio": 0.23,
        "has_scarf": bool(has_scarf),
        "has_glasses": bool(has_glasses),
        "has_cap": bool(has_cap),
        "has_satchel": bool(has_satchel),
        "has_beard": bool(has_beard),
        "supported_views": list(ALLOWED_VIEWS),
    }


def create_custom_environment(
    env_id: str,
    name: str,
    style: str = "midcentury_street",
    *,
    time_of_day: str = "golden_hour",
    weather: str = "clear",
    sky_top: str = "#4f7fa8",
    sky_bottom: str = "#f3d1a4",
    ground: str = "#6d655e",
    midground: str = "#d9c3a5",
    accent: str = "#d95d39",
    secondary: str = "#2f6e73",
    ink: str = "#1f1b1a",
    lighting_dir: str = "left",
    props: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """Create a validated original environment theme usable across EraTrace renderers."""
    if style not in ALLOWED_ENV_STYLES:
        raise ValueError(f"Unsupported env style '{style}'. Choose from {ALLOWED_ENV_STYLES}.")
    return {
        "env_id": "".join(c if c.isalnum() or c == "_" else "_" for c in env_id.lower()).strip("_") or "custom_env",
        "name": name.strip(),
        "style": style,
        "time_of_day": time_of_day,
        "weather": weather,
        "lighting_dir": lighting_dir,
        "palette": {
            "sky_top": sky_top,
            "sky_bottom": sky_bottom,
            "ground": ground,
            "midground": midground,
            "accent": accent,
            "secondary": secondary,
            "ink": ink,
        },
        "props": props or ["lamp", "trees", "benches"],
    }
