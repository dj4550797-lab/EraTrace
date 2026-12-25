"""Reusable, data-driven EraTrace graphic design, lecture & CRT terminal engines.

Implements `art_deco_cinema`, `bauhaus_shapes`, `chalkboard_lecture`, and `ascii_crt`
driven strictly by `scene` JSON fields (`title`, `subtitle`, `items`, `equation`,
`lines`, `card`, `caption`).
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

import cairo
from PIL import Image

from .base import apply_finishing, draw_overlay_caption, draw_overlay_card
from .narrative_styles import _make_surface, _surface_to_pil


# ---------------------------------------------------------------------------
# 13. ART DECO CINEMA (Obsidian & brushed-brass sunburst fan & stepped frame)
# ---------------------------------------------------------------------------
def render_art_deco_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    surf, ctx = _make_surface(width, height)
    ctx.set_source_rgb(0.05, 0.06, 0.08)
    ctx.rectangle(0, 0, width, height); ctx.fill()

    cx, cy = width * 0.5, height * 0.54
    gold = (0.86, 0.68, 0.30)
    # Radiating brass sunburst rays
    for i in range(24):
        ang = (i / 24.0) * math.tau + t_local * 0.04
        ctx.set_source_rgba(*gold, 0.16 if i % 2 == 0 else 0.08)
        ctx.move_to(cx, cy)
        ctx.line_to(cx + math.cos(ang - 0.06) * width, cy + math.sin(ang - 0.06) * width)
        ctx.line_to(cx + math.cos(ang + 0.06) * width, cy + math.sin(ang + 0.06) * width)
        ctx.close_path(); ctx.fill()

    # Concentric stepped Art Deco arches
    for k in range(5):
        r = (140 + k * 56) * s
        ctx.set_source_rgba(*gold, 0.72 - k * 0.10)
        ctx.set_line_width(3.0 * s)
        ctx.arc(cx, cy, r, math.pi, math.tau); ctx.stroke()

    # Double stepped rectangular border
    for inset, lw in [(24 * s, 4 * s), (36 * s, 1.8 * s)]:
        ctx.set_source_rgba(*gold, 0.90)
        ctx.set_line_width(lw)
        ctx.rectangle(inset, inset, width - inset * 2, height - inset * 2); ctx.stroke()

    # Theatrical title plaque
    title = str(scene.get("title", "ERATRACE CINEMA")).upper()[:30]
    subtitle = str(scene.get("subtitle", "ORIGINAL PRODUCTION"))[:44]
    ctx.set_source_rgba(0.05, 0.06, 0.08, 0.92)
    ctx.rectangle(cx - 340 * s, cy - 86 * s, 680 * s, 148 * s); ctx.fill()
    ctx.set_source_rgb(*gold)
    ctx.set_line_width(3.2 * s)
    ctx.rectangle(cx - 340 * s, cy - 86 * s, 680 * s, 148 * s); ctx.stroke()
    ctx.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(40 * s)
    tw = ctx.text_extents(title).width
    ctx.move_to(cx - tw * 0.5, cy - 12 * s); ctx.show_text(title)
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(18 * s); ctx.set_source_rgb(0.95, 0.88, 0.68)
    sw = ctx.text_extents(subtitle).width
    ctx.move_to(cx - sw * 0.5, cy + 32 * s); ctx.show_text(subtitle)

    # Shimmer sweep
    sx = ((t_local * 260 * s) % (width + 240 * s)) - 120 * s
    sg = cairo.LinearGradient(sx - 80 * s, 0, sx + 80 * s, 0)
    sg.add_color_stop_rgba(0, 1, 0.95, 0.72, 0.0)
    sg.add_color_stop_rgba(0.5, 1, 0.95, 0.72, 0.14)
    sg.add_color_stop_rgba(1, 1, 0.95, 0.72, 0.0)
    ctx.set_source(sg); ctx.rectangle(0, 0, width, height); ctx.fill()

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.08, vignette=0.25, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#dba94d")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#11100d", "accent": "#dba94d"})
    return img


# ---------------------------------------------------------------------------
# 14. BAUHAUS SHAPES (Constructivist grid & choreographed primary kinetics)
# ---------------------------------------------------------------------------
def render_bauhaus_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    surf, ctx = _make_surface(width, height)
    ctx.set_source_rgb(0.95, 0.92, 0.85)
    ctx.rectangle(0, 0, width, height); ctx.fill()

    red, blue, yellow, dark = (0.86, 0.20, 0.16), (0.10, 0.34, 0.68), (0.94, 0.70, 0.12), (0.10, 0.10, 0.12)
    # Kinetic geometric primitives
    ctx.set_source_rgb(*blue)
    ctx.arc(width * (0.28 + 0.06 * math.sin(t_local * 1.4)), height * 0.48, 170 * s, 0, math.tau); ctx.fill()
    ctx.set_source_rgb(*yellow)
    ctx.save(); ctx.translate(width * 0.56, height * 0.44); ctx.rotate(prog * math.pi * 0.75)
    ctx.rectangle(-120 * s, -120 * s, 240 * s, 240 * s); ctx.restore(); ctx.fill()
    ctx.set_source_rgb(*red)
    ctx.move_to(width * 0.66, height * 0.18)
    ctx.line_to(width * 0.88, height * 0.74)
    ctx.line_to(width * 0.52, height * 0.74); ctx.close_path(); ctx.fill()
    # Structural black rule grid
    ctx.set_source_rgb(*dark)
    ctx.set_line_width(14 * s)
    ctx.move_to(width * 0.08, height * 0.22); ctx.line_to(width * 0.92, height * 0.22); ctx.stroke()
    ctx.set_line_width(7 * s)
    ctx.move_to(width * 0.42, height * 0.08); ctx.line_to(width * 0.42, height * 0.90); ctx.stroke()

    title = str(scene.get("title", "FORM & MOTION")).upper()[:22]
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(52 * s)
    ctx.set_source_rgb(*dark)
    ctx.move_to(width * 0.10, height * 0.19); ctx.show_text(title)

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.06, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#db3329")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#1a1a1f", "accent": "#f0b31f"})
    return img


# ---------------------------------------------------------------------------
# 15. CHALKBOARD LECTURE (Slate-green board, progressive chalk equations)
# ---------------------------------------------------------------------------
def render_chalkboard_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    lines: List[str] = list(scene.get("items") or [
        str(scene.get("equation", "E = m c²")),
        "1. Observe the signal",
        "2. Model the rate of change",
        "3. Verify against data",
    ])
    surf, ctx = _make_surface(width, height)
    bg = cairo.RadialGradient(width * 0.5, height * 0.45, 50 * s, width * 0.5, height * 0.5, width * 0.68)
    bg.add_color_stop_rgb(0.0, 0.14, 0.25, 0.19)
    bg.add_color_stop_rgb(1.0, 0.08, 0.15, 0.11)
    ctx.set_source(bg); ctx.rectangle(0, 0, width, height); ctx.fill()

    # Wooden frame border & chalk tray
    ctx.set_source_rgb(0.42, 0.27, 0.15)
    ctx.set_line_width(24 * s)
    ctx.rectangle(12 * s, 12 * s, width - 24 * s, height - 24 * s); ctx.stroke()
    ctx.set_source_rgba(0.95, 0.96, 0.92, 0.08)
    ctx.arc(width * 0.62, height * 0.48, 220 * s, 0, math.tau); ctx.fill()

    # Chalk heading & progressive line reveal
    ctx.select_font_face("DejaVu Serif", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(40 * s); ctx.set_source_rgba(0.97, 0.96, 0.88, 0.95)
    title = str(scene.get("title", "Lecture Notes"))[:32]
    ctx.move_to(84 * s, 124 * s); ctx.show_text(title)
    ctx.set_line_width(3 * s)
    ctx.move_to(84 * s, 140 * s); ctx.line_to(84 * s + 420 * s * min(1.0, prog * 3.0), 140 * s); ctx.stroke()

    ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(27 * s)
    for i, ln in enumerate(lines[:5]):
        u = max(0.0, min(1.0, prog * (len(lines) + 0.6) - i * 0.85))
        if u <= 0.0:
            continue
        shown = str(ln)[:max(1, int(len(str(ln)) * u))]
        ctx.set_source_rgba(0.98, 0.95, 0.72 if i == 0 else 0.96, 0.92)
        ctx.move_to(92 * s, (226 + i * 74) * s); ctx.show_text(shown)

    # Small chalk sine sketch on right
    ctx.set_source_rgba(0.72, 0.92, 0.82, 0.82)
    ctx.set_line_width(3.2 * s)
    ox, oy = width * 0.64, height * 0.50
    for k in range(int(48 * min(1.0, prog * 1.4))):
        x = ox + k * 7 * s
        y = oy + math.sin(k * 0.25 + t_local) * 48 * s
        if k == 0:
            ctx.move_to(x, y)
        else:
            ctx.line_to(x, y)
    ctx.stroke()

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.14, vignette=0.22, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#e7e5c8")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#111f17", "accent": "#e7e5c8"})
    return img


# ---------------------------------------------------------------------------
# 16. ASCII CRT TERMINAL (Phosphor glow, scanlines, live typing readout)
# ---------------------------------------------------------------------------
def render_ascii_crt_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    phosphor = (1.0, 0.72, 0.22) if scene.get("phosphor") == "amber" else (0.28, 0.98, 0.52)
    lines = list(scene.get("lines") or [
        "$ eratrace doctor --strict-free",
        "[OK] Local engines: Cairo, Three.js, Blender, Manim",
        "[OK] Paid APIs required: 0",
        "$ eratrace render --mode FULL_RENDER",
        "[====>............] Streaming chunks & checking QA",
    ])
    surf, ctx = _make_surface(width, height)
    ctx.set_source_rgb(0.02, 0.04, 0.03)
    ctx.rectangle(0, 0, width, height); ctx.fill()

    # Soft phosphor bezel glow
    glow = cairo.RadialGradient(width * 0.5, height * 0.5, 40 * s, width * 0.5, height * 0.5, width * 0.62)
    glow.add_color_stop_rgba(0, *phosphor, 0.14)
    glow.add_color_stop_rgba(1, 0, 0, 0, 0.0)
    ctx.set_source(glow); ctx.rectangle(0, 0, width, height); ctx.fill()

    # Terminal frame
    ctx.set_source_rgba(*phosphor, 0.55)
    ctx.set_line_width(3 * s)
    ctx.rectangle(46 * s, 96 * s, width - 92 * s, height - 196 * s); ctx.stroke()
    ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(22 * s)
    ctx.set_source_rgb(*phosphor)
    ctx.move_to(72 * s, 146 * s); ctx.show_text(str(scene.get("title", "ERATRACE TERMINAL // v1.0"))[:48])
    ctx.set_line_width(1.6 * s)
    ctx.move_to(72 * s, 162 * s); ctx.line_to(width - 72 * s, 162 * s); ctx.stroke()

    total_chars = sum(len(x) for x in lines)
    budget = int(total_chars * min(1.0, prog * 1.25))
    ctx.set_font_size(21 * s)
    cur_y = 220 * s
    for ln in lines[:8]:
        if budget <= 0:
            break
        part = ln[:budget]
        budget -= len(ln)
        cursor = " █" if (budget <= 0 and int(t_local * 3.0) % 2 == 0) else ""
        ctx.move_to(72 * s, cur_y); ctx.show_text(part + cursor)
        cur_y += 48 * s

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.08, vignette=0.42, scanlines=True, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#f59e0b" if scene.get("phosphor") == "amber" else "#4ade80")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#040d07", "accent": "#4ade80"})
    return img
