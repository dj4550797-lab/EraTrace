"""Shared rendering helpers: color parsing, font caching, grain/vignette, captions & cards."""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Dict, List, Optional, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ..capabilities import find_system_fonts
from ..subtitles import wrap_caption_lines


def hex_to_rgb01(hx: str) -> Tuple[float, float, float]:
    s = (hx or "#000000").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return (0.2, 0.2, 0.2)
    return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)


def hex_to_rgb(hx: str) -> Tuple[int, int, int]:
    r, g, b = hex_to_rgb01(hx)
    return (int(round(r * 255)), int(round(g * 255)), int(round(b * 255)))


def mix_hex(a: str, b: str, t: float) -> Tuple[float, float, float]:
    t = max(0.0, min(1.0, t))
    ra, ga, ba = hex_to_rgb01(a)
    rb, gb, bb = hex_to_rgb01(b)
    return (ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t)


def contains_devanagari(text: str) -> bool:
    return any("\u0900" <= ch <= "\u097f" for ch in text)


@lru_cache(maxsize=24)
def get_font(role: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    fonts = find_system_fonts()
    path = fonts.get(role) or fonts.get("sans_bold") or fonts.get("sans_regular")
    if path:
        try:
            return ImageFont.truetype(path, max(10, int(size)))
        except Exception:
            pass
    return ImageFont.load_default()


@lru_cache(maxsize=8)
def _vignette_mask(width: int, height: int) -> np.ndarray:
    yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
    nx = (xx / max(1, width - 1) - 0.5) * 2.0
    ny = (yy / max(1, height - 1) - 0.5) * 2.0
    r = np.sqrt(nx * nx + ny * ny) / math.sqrt(2.0)
    return np.clip((r - 0.35) / 0.72, 0.0, 1.0) ** 1.7


def apply_finishing(
    img: Image.Image,
    grain: float = 0.0,
    vignette: float = 0.0,
    scanlines: bool = False,
    frame_idx: int = 0,
) -> Image.Image:
    """Apply subtle film grain, radial vignette, and optional CRT scanlines."""
    if grain <= 0.01 and vignette <= 0.01 and not scanlines:
        return img
    arr = np.asarray(img.convert("RGB"), dtype=np.float32)
    h, w, _ = arr.shape
    if grain > 0.01:
        rng = np.random.default_rng(1337 + (frame_idx % 97))
        # Generate lower-res grain and upsample softly for organic texture & speed
        gh, gw = max(1, h // 2), max(1, w // 2)
        g = rng.normal(0.0, 22.0 * grain, (gh, gw, 1)).astype(np.float32)
        g_full = np.repeat(np.repeat(g, 2, axis=0), 2, axis=1)[:h, :w, :]
        arr += g_full
    if vignette > 0.01:
        vm = _vignette_mask(w, h) * min(0.85, vignette)
        arr *= (1.0 - vm[:, :, None])
    if scanlines:
        arr[::3, :, :] *= 0.80
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def draw_overlay_card(img: Image.Image, label: str, accent_hex: str) -> Image.Image:
    """Draw a minimal cinema date/location/chapter card in the upper-left safe zone."""
    if not label or not label.strip():
        return img
    w, h = img.size
    draw = ImageDraw.Draw(img, "RGBA")
    fsize = max(14, int(min(w, h) * 0.032))
    font = get_font("mono", fsize)
    text = label.strip().upper()[:38]
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = int(fsize * 0.75), int(fsize * 0.42)
    x0, y0 = int(w * 0.045), int(h * 0.055)
    draw.rounded_rectangle(
        (x0, y0, x0 + tw + pad_x * 2, y0 + th + pad_y * 2),
        radius=6,
        fill=(12, 16, 24, 195),
        outline=(*hex_to_rgb(accent_hex), 220),
        width=2,
    )
    draw.rectangle((x0, y0, x0 + 5, y0 + th + pad_y * 2), fill=(*hex_to_rgb(accent_hex), 255))
    draw.text((x0 + pad_x + 2, y0 + pad_y - bbox[1]), text, font=font, fill=(246, 248, 252, 255))
    return img


def draw_overlay_caption(
    img: Image.Image,
    caption: str,
    palette: Dict[str, str],
) -> Tuple[Image.Image, bool]:
    """Composite crisp safe-margin overlay captions. Returns (image, overflowed)."""
    text = (caption or "").strip()
    if not text:
        return img, False
    w, h = img.size
    is_vertical = h > w
    fsize = max(16, int(min(w, h) * (0.052 if is_vertical else 0.044)))
    role = "devanagari" if contains_devanagari(text) else "sans_bold"
    font = get_font(role, fsize)
    draw = ImageDraw.Draw(img, "RGBA")

    max_w = int(w * 0.84)

    def measure(s: str) -> int:
        bb = draw.textbbox((0, 0), s, font=font)
        return bb[2] - bb[0]

    lines, overflow = wrap_caption_lines(text, max_w, measure, max_lines=2)
    line_h = int(fsize * 1.28)
    total_h = len(lines) * line_h
    center_y = int(h * (0.76 if is_vertical else 0.86))
    y_start = center_y - total_h // 2

    max_lw = max((measure(ln) for ln in lines), default=0)
    bg_rgb = hex_to_rgb(palette.get("caption_bg", "#0d131d"))
    # High-contrast text choice against caption pill
    luma = 0.299 * bg_rgb[0] + 0.587 * bg_rgb[1] + 0.114 * bg_rgb[2]
    fg_rgb = (20, 24, 32) if luma > 165 else (250, 252, 255)
    accent_rgb = hex_to_rgb(palette.get("accent", "#f4b942"))

    pad_x, pad_y = int(fsize * 0.65), int(fsize * 0.38)
    bx0 = max(10, (w - max_lw) // 2 - pad_x)
    bx1 = min(w - 10, (w + max_lw) // 2 + pad_x)
    by0 = max(10, y_start - pad_y)
    by1 = min(h - 10, y_start + total_h + pad_y)

    draw.rounded_rectangle(
        (bx0, by0, bx1, by1),
        radius=max(8, int(fsize * 0.32)),
        fill=(*bg_rgb, 210),
        outline=(*accent_rgb, 145),
        width=2,
    )
    for i, ln in enumerate(lines):
        bb = draw.textbbox((0, 0), ln, font=font)
        lw = bb[2] - bb[0]
        tx = (w - lw) // 2
        ty = y_start + i * line_h - bb[1]
        draw.text((tx, ty), ln, font=font, fill=(*fg_rgb, 255))
    return img, overflow
