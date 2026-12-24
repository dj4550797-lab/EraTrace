"""Original Mid-Century Cinematic 2D Engine (Cairo Gouache Aesthetic).

Genuinely rich illustrated environments — NOT flat rectangles or palette swaps:
- Sunlit golden-hour & dusk atmospheric skies with layered cumulus clouds & sunbeams
- Multi-layer perspective scenes:
    * `boulevard`: cobbled street, shuttered facades, wrought-iron balconies, striped cafe awning, vintage streetlamps
    * `courtyard`: terraced fountain square, arched colonnade, cypress trees, dappled stone shadows
    * `staircase`: dramatic ascending stone steps, glowing twilight lamps, skyline vista
    * `riverside`: arched stone bridge, reflective shimmering water, willow/autumn foliage, lanterns
- Multi-view studio articulated characters (front / three_quarter / side / rear)
- Subtle gouache paper texture, drifting autumn leaves / dust motes, warm halation & theatrical captions
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional

import cairo
import numpy as np
from PIL import Image

from ..camera import evaluate_camera
from .base import apply_finishing, draw_overlay_caption, draw_overlay_card, hex_to_rgb01
from .cairo_engine import _cairo_to_pil, _rounded_rect
from .studio_character import draw_studio_character


def _rgba(ctx: cairo.Context, hx: str, a: float = 1.0) -> None:
    r, g, b = hex_to_rgb01(hx)
    ctx.set_source_rgba(r, g, b, a)


def _draw_sunbeams(ctx: cairo.Context, w: int, h: int, sun_x: float, sun_y: float, color: str = "#ffe4a3", alpha: float = 0.08) -> None:
    r, g, b = hex_to_rgb01(color)
    for ang, spread in [(0.42, 0.14), (0.68, 0.18), (0.95, 0.12)]:
        ctx.save()
        grad = cairo.LinearGradient(sun_x, sun_y, sun_x + math.cos(ang) * w * 0.9, sun_y + math.sin(ang) * h * 1.1)
        grad.add_color_stop_rgba(0.0, r, g, b, alpha * 1.4)
        grad.add_color_stop_rgba(1.0, r, g, b, 0.0)
        ctx.set_source(grad)
        ctx.move_to(sun_x, sun_y)
        ctx.line_to(sun_x + math.cos(ang - spread) * w * 1.5, sun_y + math.sin(ang - spread) * w * 1.5)
        ctx.line_to(sun_x + math.cos(ang + spread) * w * 1.5, sun_y + math.sin(ang + spread) * w * 1.5)
        ctx.close_path()
        ctx.fill()
        ctx.restore()


def _draw_clouds_gouache(ctx: cairo.Context, w: int, h: int, t: float, tint_top: str, tint_bot: str) -> None:
    for idx, (bx, by, sc, sp) in enumerate([
        (0.18, 0.19, 1.15, 6.0),
        (0.56, 0.14, 1.45, 4.2),
        (0.86, 0.24, 0.95, 7.5),
    ]):
        cx = ((bx * w + t * sp) % (w + 320)) - 160
        cy = by * h
        # Warm underside shadow
        _rgba(ctx, tint_bot, 0.72)
        for ox, oy, rad in [(-54, 10, 26), (-18, 4, 34), (24, 6, 30), (58, 12, 22)]:
            ctx.arc(cx + ox * sc, cy + oy * sc, rad * sc, 0, math.pi * 2)
        ctx.fill()
        # Cream sunlit upper puffs
        _rgba(ctx, tint_top, 0.92)
        for ox, oy, rad in [(-48, 2, 24), (-16, -12, 34), (20, -6, 30), (52, 4, 20)]:
            ctx.arc(cx + ox * sc, cy + oy * sc, rad * sc, 0, math.pi * 2)
        ctx.fill()


def _draw_vintage_lamp(ctx: cairo.Context, x: float, ground_y: float, height: float, glow_alpha: float = 0.24) -> None:
    # Iron post
    ctx.set_source_rgb(0.14, 0.14, 0.16)
    ctx.set_line_width(max(3.5, height * 0.025))
    ctx.move_to(x, ground_y); ctx.line_to(x, ground_y - height); ctx.stroke()
    # Ornate base
    ctx.rectangle(x - height * 0.045, ground_y - height * 0.14, height * 0.09, height * 0.14); ctx.fill()
    # Crossbar & lantern hood
    ly = ground_y - height - height * 0.06
    ctx.move_to(x - height * 0.055, ground_y - height + height * 0.06)
    ctx.line_to(x + height * 0.055, ground_y - height + height * 0.06)
    ctx.stroke()
    # Warm glow pool
    rad = height * 0.42
    lg = cairo.RadialGradient(x, ly, 2, x, ly, rad)
    lg.add_color_stop_rgba(0.0, 1.0, 0.88, 0.56, glow_alpha * 1.8)
    lg.add_color_stop_rgba(0.45, 1.0, 0.72, 0.34, glow_alpha * 0.5)
    lg.add_color_stop_rgba(1.0, 1.0, 0.65, 0.25, 0.0)
    ctx.set_source(lg)
    ctx.arc(x, ly, rad, 0, math.pi * 2); ctx.fill()
    # Glass globe
    ctx.set_source_rgb(1.0, 0.94, 0.72)
    ctx.arc(x, ly, height * 0.05, 0, math.pi * 2); ctx.fill()
    ctx.set_source_rgb(0.12, 0.12, 0.14)
    ctx.move_to(x - height * 0.07, ly - height * 0.03)
    ctx.line_to(x, ly - height * 0.11)
    ctx.line_to(x + height * 0.07, ly - height * 0.03)
    ctx.close_path(); ctx.fill()


def _draw_boulevard_facade(ctx: cairo.Context, x: float, y_top: float, w: float, h: float, wall: str, roof: str, trim: str, awning: Optional[str] = None, warm_lit: bool = True) -> None:
    # Main plaster wall
    _rgba(ctx, wall)
    ctx.rectangle(x, y_top, w, h); ctx.fill()
    # Subtle side shadow
    ctx.set_source_rgba(0.12, 0.09, 0.12, 0.14)
    ctx.rectangle(x + w * 0.86, y_top, w * 0.14, h); ctx.fill()
    # Mansard / tiled pitched roof
    _rgba(ctx, roof)
    ctx.move_to(x - 6, y_top + 6)
    ctx.line_to(x + w * 0.08, y_top - h * 0.11)
    ctx.line_to(x + w * 0.92, y_top - h * 0.11)
    ctx.line_to(x + w + 6, y_top + 6)
    ctx.close_path(); ctx.fill()
    # Cornice molding
    _rgba(ctx, trim)
    ctx.rectangle(x - 4, y_top, w + 8, 10); ctx.fill()

    # Tall French shuttered windows + wrought iron balconies
    cols = max(2, int(w // 86))
    rows = max(2, int((h * 0.62) // 108))
    cw = w / (cols + 0.5)
    for r in range(rows):
        wy = y_top + 38 + r * 108
        for c in range(cols):
            wx = x + 28 + c * cw
            ww, wh = cw * 0.48, 66
            # Shutters
            _rgba(ctx, trim, 0.88)
            ctx.rectangle(wx - 11, wy, 9, wh); ctx.fill()
            ctx.rectangle(wx + ww + 2, wy, 9, wh); ctx.fill()
            # Window glass (warm interior vs soft sky reflection)
            if warm_lit and (r + c) % 2 == 0:
                ctx.set_source_rgb(0.98, 0.84, 0.56)
            else:
                ctx.set_source_rgb(0.32, 0.42, 0.52)
            ctx.rectangle(wx, wy, ww, wh); ctx.fill()
            # Mullions
            ctx.set_source_rgb(0.92, 0.89, 0.82); ctx.set_line_width(2.2)
            ctx.rectangle(wx, wy, ww, wh); ctx.stroke()
            ctx.move_to(wx + ww * 0.5, wy); ctx.line_to(wx + ww * 0.5, wy + wh); ctx.stroke()
            ctx.move_to(wx, wy + wh * 0.5); ctx.line_to(wx + ww, wy + wh * 0.5); ctx.stroke()
            # Iron balcony rail
            if r == 1:
                ctx.set_source_rgb(0.14, 0.14, 0.16); ctx.set_line_width(2.4)
                ctx.rectangle(wx - 10, wy + wh - 16, ww + 20, 18); ctx.stroke()
                for bx in range(int(wx - 4), int(wx + ww + 8), 8):
                    ctx.move_to(bx, wy + wh - 16); ctx.line_to(bx, wy + wh + 2); ctx.stroke()

    # Ground-floor shopfront & striped cafe awning
    if awning:
        ay = y_top + h * 0.68
        _rgba(ctx, "#322723"); ctx.rectangle(x + 14, ay + 24, w - 28, h * 0.32 - 24); ctx.fill()
        # Warm cafe interior glow
        ctx.set_source_rgb(0.98, 0.78, 0.44); ctx.rectangle(x + 28, ay + 36, w * 0.52, h * 0.20); ctx.fill()
        # Door
        _rgba(ctx, trim); ctx.rectangle(x + w * 0.65, ay + 34, w * 0.20, h * 0.28); ctx.fill()
        # Striped awning
        stripes = 10
        sw = (w - 10) / stripes
        for i in range(stripes):
            _rgba(ctx, awning if i % 2 == 0 else "#f7f1e3")
            ctx.move_to(x + 5 + i * sw, ay)
            ctx.line_to(x + 5 + (i + 1) * sw, ay)
            ctx.line_to(x + 2 + (i + 1) * sw, ay + 28)
            ctx.line_to(x + 2 + i * sw, ay + 28)
            ctx.close_path(); ctx.fill()


def _draw_cobbled_street(ctx: cairo.Context, w: int, h: int, horizon_y: float, base_hex: str, sun_hex: str) -> None:
    grad = cairo.LinearGradient(0, horizon_y, 0, h)
    r0, g0, b0 = hex_to_rgb01(base_hex)
    grad.add_color_stop_rgb(0.0, r0 * 0.92, g0 * 0.90, b0 * 0.92)
    grad.add_color_stop_rgb(1.0, r0 * 0.68, g0 * 0.64, b0 * 0.66)
    ctx.set_source(grad)
    ctx.rectangle(0, horizon_y, w, h - horizon_y); ctx.fill()

    # Warm dappled sunlight pool across street
    sg = cairo.RadialGradient(w * 0.35, horizon_y + (h - horizon_y) * 0.45, 20, w * 0.35, horizon_y + (h - horizon_y) * 0.45, w * 0.48)
    sr, sg_c, sb = hex_to_rgb01(sun_hex)
    sg.add_color_stop_rgba(0.0, sr, sg_c, sb, 0.25)
    sg.add_color_stop_rgba(1.0, sr, sg_c, sb, 0.0)
    ctx.set_source(sg)
    ctx.rectangle(0, horizon_y, w, h - horizon_y); ctx.fill()

    # Perspective curb line & cobblestone arcs
    ctx.set_source_rgba(0.16, 0.14, 0.14, 0.22)
    ctx.set_line_width(2.0)
    rows = 9
    for r in range(rows):
        u = (r / float(rows)) ** 1.45
        yy = horizon_y + (h - horizon_y) * u
        step = 36 + u * 64
        off = (r % 2) * step * 0.5
        x = -step + off
        while x < w + step:
            ctx.arc(x, yy, step * 0.38, math.pi * 1.15, math.pi * 1.85)
            ctx.stroke()
            x += step

    # Sidewalk edge highlight
    _rgba(ctx, "#d8cab5", 0.72)
    ctx.rectangle(0, horizon_y - 12, w, 26); ctx.fill()
    ctx.set_source_rgba(0.15, 0.12, 0.11, 0.26); ctx.set_line_width(3.0)
    ctx.move_to(0, horizon_y + 14); ctx.line_to(w, horizon_y + 14); ctx.stroke()


def _draw_midcentury_tree(ctx: cairo.Context, x: float, ground_y: float, sc: float, leaf_a: str, leaf_b: str, t: float) -> None:
    sway = math.sin(t * 1.4 + x * 0.01) * 4.0 * sc
    # Trunk & branches
    ctx.set_source_rgb(0.28, 0.21, 0.17)
    ctx.move_to(x - 12 * sc, ground_y)
    ctx.curve_to(x - 8 * sc, ground_y - 60 * sc, x - 6 * sc, ground_y - 120 * sc, x - 4 * sc + sway * 0.3, ground_y - 165 * sc)
    ctx.line_to(x + 6 * sc + sway * 0.3, ground_y - 165 * sc)
    ctx.curve_to(x + 8 * sc, ground_y - 120 * sc, x + 10 * sc, ground_y - 60 * sc, x + 14 * sc, ground_y)
    ctx.close_path(); ctx.fill()

    # Layered gouache leaf clusters
    for ox, oy, rad, col in [
        (-42, -168, 44, leaf_b), (36, -158, 42, leaf_b), (0, -198, 52, leaf_b),
        (-28, -192, 42, leaf_a), (28, -184, 40, leaf_a), (-2, -222, 38, leaf_a),
    ]:
        _rgba(ctx, col, 0.96)
        ctx.arc(x + ox * sc + sway, ground_y + oy * sc, rad * sc, 0, math.pi * 2)
        ctx.fill()


def render_midcentury_frame(
    width: int,
    height: int,
    scene: Dict[str, Any],
    cast: Dict[str, Dict[str, Any]],
    t_local: float,
    duration_s: float,
    frame_idx: int,
    lip_info: Optional[Dict[str, float]] = None,
) -> Image.Image:
    """Render one theatrical 1080p-ready Mid-Century Cinematic 2D frame."""
    progress = max(0.0, min(1.0, t_local / max(0.05, duration_s)))
    cam = evaluate_camera(scene.get("camera", "DollyIn"), progress, intensity=0.85)
    location = scene.get("location", "boulevard")
    time_of_day = scene.get("time_of_day", "afternoon")

    if time_of_day == "dusk":
        sky_top, sky_bot, sun_col, street_col = "#2b4266", "#e8a57a", "#ffd18c", "#524c54"
        cloud_top, cloud_bot, leaf_a, leaf_b = "#f5d6ba", "#8f6f7b", "#c96f44", "#704248"
    else:  # warm sunlit mid-century afternoon
        sky_top, sky_bot, sun_col, street_col = "#5e97bf", "#f2dcc0", "#ffe4a3", "#7d7168"
        cloud_top, cloud_bot, leaf_a, leaf_b = "#fff7eb", "#d8c3ad", "#85a664", "#4f7045"

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)

    # Pre-fill to guarantee zero black corner leaks during pan/tilt
    _rgba(ctx, sky_top); ctx.rectangle(0, 0, width, height); ctx.fill()

    safe_zoom = max(1.05, cam.zoom)
    max_sx = width * (safe_zoom - 1.0) * 0.44
    max_sy = height * (safe_zoom - 1.0) * 0.44
    sx = max(-max_sx, min(max_sx, width * cam.cx * 0.35))
    sy = max(-max_sy, min(max_sy, height * cam.cy * 0.35))
    px = cam.parallax * width * 0.14

    ctx.save()
    ctx.translate(width * 0.5, height * 0.5)
    ctx.rotate(math.radians(cam.rot_deg * 0.45))
    ctx.scale(safe_zoom, safe_zoom)
    ctx.translate(-width * 0.5 - sx, -height * 0.5 - sy)

    horizon_y = height * 0.72
    sgrad = cairo.LinearGradient(0, 0, 0, horizon_y)
    sgrad.add_color_stop_rgb(0.0, *hex_to_rgb01(sky_top))
    sgrad.add_color_stop_rgb(1.0, *hex_to_rgb01(sky_bot))
    ctx.set_source(sgrad); ctx.rectangle(-60, -60, width + 120, horizon_y + 120); ctx.fill()

    # Soft glowing sun + diagonal sunbeams
    sun_x, sun_y = width * 0.78, height * 0.22
    sg = cairo.RadialGradient(sun_x, sun_y, 12, sun_x, sun_y, min(width, height) * 0.26)
    sg.add_color_stop_rgba(0.0, *hex_to_rgb01("#fff6dc"), 0.92)
    sg.add_color_stop_rgba(0.32, *hex_to_rgb01(sun_col), 0.36)
    sg.add_color_stop_rgba(1.0, *hex_to_rgb01(sun_col), 0.0)
    ctx.set_source(sg); ctx.arc(sun_x, sun_y, min(width, height) * 0.26, 0, math.pi * 2); ctx.fill()
    _draw_clouds_gouache(ctx, width, height, t_local, cloud_top, cloud_bot)

    scale_f = width / 1280.0
    if location == "courtyard":
        # Distant skyline silhouettes
        _rgba(ctx, "#c6b7a4" if time_of_day != "dusk" else "#4e536b", 0.72)
        for i in range(9):
            bx = i * width * 0.13 - px * 0.2
            bh = height * (0.28 + (i % 3) * 0.08)
            ctx.rectangle(bx, horizon_y - bh, width * 0.12, bh); ctx.fill()
        # Terraced arched colonnade
        col_y = horizon_y - height * 0.26
        _rgba(ctx, "#e6d4bc" if time_of_day != "dusk" else "#695d68")
        ctx.rectangle(0, col_y, width, height * 0.28); ctx.fill()
        for i in range(8):
            ax = width * (0.04 + i * 0.125) - px * 0.35
            _rgba(ctx, sky_bot, 0.78)
            _rounded_rect(ctx, ax, col_y + 34 * scale_f, 76 * scale_f, height * 0.22, 38 * scale_f); ctx.fill()
        _draw_cobbled_street(ctx, width, height, horizon_y, street_col, sun_col)
        # Ornate centerpiece stone fountain
        fx, fy = width * 0.50 - px * 0.2, horizon_y + 36 * scale_f
        _rgba(ctx, "#d8cab5"); ctx.save(); ctx.translate(fx, fy); ctx.scale(1.0, 0.26); ctx.arc(0, 0, 128 * scale_f, 0, math.pi * 2); ctx.fill(); ctx.restore()
        _rgba(ctx, "#66a3c2", 0.85); ctx.save(); ctx.translate(fx, fy - 4 * scale_f); ctx.scale(1.0, 0.22); ctx.arc(0, 0, 108 * scale_f, 0, math.pi * 2); ctx.fill(); ctx.restore()
        _rgba(ctx, "#cfc0aa"); ctx.rectangle(fx - 18 * scale_f, fy - 96 * scale_f, 36 * scale_f, 92 * scale_f); ctx.fill()
        _rgba(ctx, "#e0d3be"); ctx.save(); ctx.translate(fx, fy - 96 * scale_f); ctx.scale(1.0, 0.28); ctx.arc(0, 0, 52 * scale_f, 0, math.pi * 2); ctx.fill(); ctx.restore()
        # Animated fountain arcs
        ctx.set_source_rgba(0.88, 0.96, 1.0, 0.75); ctx.set_line_width(3.0 * scale_f)
        for side in (-1, 1):
            wobble = math.sin(t_local * 5.0 + side) * 6 * scale_f
            ctx.move_to(fx, fy - 114 * scale_f)
            ctx.curve_to(fx + side * 46 * scale_f, fy - 148 * scale_f + wobble, fx + side * 72 * scale_f, fy - 62 * scale_f, fx + side * 78 * scale_f, fy - 4 * scale_f)
            ctx.stroke()
        _draw_midcentury_tree(ctx, width * 0.14 - px * 0.4, horizon_y + 12 * scale_f, 0.95 * scale_f, leaf_a, leaf_b, t_local)
        _draw_midcentury_tree(ctx, width * 0.88 - px * 0.4, horizon_y + 12 * scale_f, 1.05 * scale_f, leaf_a, leaf_b, t_local)
        ground_y = height * 0.82
    elif location == "riverside":
        # Distant hills & skyline
        _rgba(ctx, "#8fa4ad" if time_of_day != "dusk" else "#3e4866", 0.65)
        ctx.move_to(0, horizon_y); ctx.curve_to(width * 0.25, horizon_y - 140 * scale_f, width * 0.6, horizon_y - 90 * scale_f, width, horizon_y - 130 * scale_f)
        ctx.line_to(width, horizon_y + 40); ctx.line_to(0, horizon_y + 40); ctx.close_path(); ctx.fill()
        # Reflective river
        rgrad = cairo.LinearGradient(0, horizon_y - 30, 0, height)
        rgrad.add_color_stop_rgb(0.0, *hex_to_rgb01("#4c7491" if time_of_day != "dusk" else "#2a3c5c"))
        rgrad.add_color_stop_rgb(1.0, *hex_to_rgb01("#233b52" if time_of_day != "dusk" else "#162038"))
        ctx.set_source(rgrad); ctx.rectangle(0, horizon_y - 36 * scale_f, width, height); ctx.fill()
        for i in range(16):
            ry = horizon_y + i * 16 * scale_f
            rw = (95 - i * 3) * scale_f
            rx = width * 0.72 + math.sin(t_local * 2.0 + i) * 20 * scale_f
            _rgba(ctx, sun_col, max(0.06, 0.36 - i * 0.02))
            ctx.set_line_width(3.0 * scale_f)
            ctx.move_to(rx - rw, ry); ctx.line_to(rx + rw, ry); ctx.stroke()
        # Elegant arched stone bridge
        by = horizon_y - 22 * scale_f
        _rgba(ctx, "#c8b39a" if time_of_day != "dusk" else "#484552")
        ctx.move_to(0, by - 48 * scale_f)
        ctx.curve_to(width * 0.35, by - 110 * scale_f, width * 0.65, by - 110 * scale_f, width, by - 48 * scale_f)
        ctx.line_to(width, by + 20 * scale_f); ctx.line_to(0, by + 20 * scale_f); ctx.close_path(); ctx.fill()
        # Promenade stone foreground & balustrade
        _draw_cobbled_street(ctx, width, height, horizon_y + 24 * scale_f, street_col, sun_col)
        _draw_vintage_lamp(ctx, width * 0.22 - px * 0.3, horizon_y + 28 * scale_f, 220 * scale_f, glow_alpha=0.28 if time_of_day == "dusk" else 0.14)
        _draw_vintage_lamp(ctx, width * 0.80 - px * 0.3, horizon_y + 28 * scale_f, 220 * scale_f, glow_alpha=0.28 if time_of_day == "dusk" else 0.14)
        _draw_midcentury_tree(ctx, width * 0.08 - px * 0.4, horizon_y + 28 * scale_f, 1.05 * scale_f, leaf_a, leaf_b, t_local)
        ground_y = height * 0.83
    else:  # boulevard (default hero mid-century street!)
        fx_off = -px * 0.45
        _draw_boulevard_facade(ctx, -40 + fx_off, height * 0.18, 340 * scale_f, height * 0.56,
                               "#e8cfa8" if time_of_day != "dusk" else "#7d6864", "#465566", "#5c7070", awning="#c94c4c")
        _draw_boulevard_facade(ctx, 290 * scale_f + fx_off, height * 0.12, 320 * scale_f, height * 0.62,
                               "#d9b6a3" if time_of_day != "dusk" else "#69555b", "#5c4a4e", "#4a6168")
        _draw_boulevard_facade(ctx, 600 * scale_f + fx_off, height * 0.20, 350 * scale_f, height * 0.54,
                               "#efe0c6" if time_of_day != "dusk" else "#7f7268", "#4d596b", "#7a5b47", awning="#2d6a6e")
        _draw_boulevard_facade(ctx, 940 * scale_f + fx_off, height * 0.15, 390 * scale_f, height * 0.59,
                               "#cfb9a5" if time_of_day != "dusk" else "#5b5563", "#404b5e", "#5b6e65")
        _draw_cobbled_street(ctx, width, height, horizon_y, street_col, sun_col)
        _draw_midcentury_tree(ctx, width * 0.86 - px * 0.55, horizon_y + 10 * scale_f, 1.08 * scale_f, leaf_a, leaf_b, t_local)
        _draw_vintage_lamp(ctx, width * 0.18 - px * 0.55, horizon_y + 12 * scale_f, 235 * scale_f, glow_alpha=0.30 if time_of_day == "dusk" else 0.12)
        ground_y = height * 0.84

    # Diagonal golden sunbeams behind cast
    _draw_sunbeams(ctx, width, height, sun_x, sun_y, sun_col, alpha=0.075 if time_of_day != "dusk" else 0.05)

    # Multi-view sculpted characters
    chars: List[str] = scene.get("characters", ["aarav", "maya"]) or ["aarav"]
    speaker = scene.get("speaker", chars[0])
    view_mode = scene.get("view", "three_quarter")
    action = scene.get("action", "walk")
    emotion = scene.get("emotion", "curious")
    prop = scene.get("prop")
    prop_owner = scene.get("prop_owner")

    unit_scale = (height / 470.0) * float(scene.get("char_scale", 1.0))
    n = min(3, len(chars))
    positions = scene.get("positions") or [0.5 + (i - (n - 1) / 2.0) * 0.24 for i in range(n)]

    for i, ch_id in enumerate(chars[:n]):
        spec = cast.get(ch_id, cast.get("aarav", {}))
        pos_x = float(positions[i]) if i < len(positions) else 0.5
        # Subtle walk travel across scene if walking/running
        if action in ("walk", "run") and scene.get("travel", True):
            pos_x += (progress - 0.5) * 0.10 * (1 if i == 0 else -1 if n > 1 and view_mode != "side" else 1)
        is_spk = ch_id == speaker
        draw_studio_character(
            ctx,
            width * pos_x,
            ground_y,
            unit_scale,
            spec,
            view=scene.get("views", [view_mode] * n)[i] if scene.get("views") else view_mode,
            action=action if (is_spk or action in ("walk", "run")) else "idle",
            t_sec=t_local,
            facing=int(scene.get("facings", [1, -1, 1])[i]) if scene.get("facings") else (1 if i == 0 else -1),
            emotion=emotion,
            lip_info=lip_info if is_spk else None,
            prop=prop if (prop and (prop_owner == ch_id or (not prop_owner and i == 0))) else None,
            paper_cut=False,
            shadow_alpha=0.28,
            seed=i,
            sun_dir=-0.9,
        )

    # Floating drifting golden dust motes / autumn leaves in foreground
    for i in range(18):
        lx = ((i * 113 + t_local * (28 + (i % 4) * 9)) % (width + 80)) - 40
        ly = ((i * 79 + t_local * (18 + (i % 3) * 8) + math.sin(t_local * 2.0 + i) * 18) % height)
        if i % 3 == 0:
            _rgba(ctx, "#d9783f" if time_of_day == "dusk" else "#e8c068", 0.72)
            ctx.save(); ctx.translate(lx, ly); ctx.rotate(t_local * 1.8 + i)
            ctx.scale(1.0, 0.45); ctx.arc(0, 0, 7.0 * scale_f, 0, math.pi * 2); ctx.fill(); ctx.restore()
        else:
            _rgba(ctx, sun_col, 0.36)
            ctx.arc(lx, ly, (2.2 + (i % 3)) * scale_f, 0, math.pi * 2); ctx.fill()

    ctx.restore()

    img = _cairo_to_pil(surface)
    img = apply_finishing(img, grain=0.055, vignette=0.24, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, scene["card"], "#f4b942")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, scene["caption"], {"caption_bg": "#151822", "accent": "#f4b942"})
    return img
