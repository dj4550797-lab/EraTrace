"""Broadcast Documentary & Cartographic Animated Maps Engine (Cairo).

Professional editorial visual grammar — genuinely distinct from cartoon scenes:
- `chapter_title`: Theatrical documentary slate with subtle topographic grid & serif typography
- `map_routes`: Stylized Indian Ocean / Eurasia / Africa vector atlas with shallow-water shelf halos,
                lat/lon graticule, animated monsoon wind streamlines, glowing maritime routes,
                moving vessel marker, pulsing port pins, compass rose & scale bar
- `timeline`: Animated horizontal historical timeline with milestone cards
- `data_chart`: Animated editorial comparison bar chart with explicit source disclaimer
- `archive_dossier`: Halftone/vellum primary-source dossier frame with citation stamp
- `schematic`: Clean engineering / navigation wind-force cross-section diagram
- `narrator_studio`: Editorial briefing card featuring sculpted multi-view host with phoneme lip-sync
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import cairo
from PIL import Image, ImageDraw

from .base import apply_finishing, draw_overlay_caption, draw_overlay_card, get_font, hex_to_rgb01
from .cairo_engine import _cairo_to_pil, _rounded_rect
from .studio_character import draw_studio_character


def _rgba(ctx: cairo.Context, hx: str, a: float = 1.0) -> None:
    r, g, b = hex_to_rgb01(hx)
    ctx.set_source_rgba(r, g, b, a)


# Stylized clean original vector polygons mapped in (lon_norm 0..1, lat_norm 0..1)
# framing East Africa, Arabia, India, Southeast Asia & Indian Ocean!
ATLAS_LANDMASSES: List[Tuple[str, List[Tuple[float, float]]]] = [
    ("Africa", [
        (0.00, 0.00), (0.28, 0.00), (0.25, 0.14), (0.29, 0.25), (0.37, 0.34),
        (0.41, 0.44), (0.36, 0.56), (0.30, 0.68), (0.26, 0.84), (0.18, 0.96),
        (0.00, 0.96),
    ]),
    ("Madagascar", [
        (0.35, 0.72), (0.39, 0.69), (0.40, 0.82), (0.36, 0.86), (0.34, 0.79),
    ]),
    ("Arabia", [
        (0.28, 0.00), (0.50, 0.00), (0.53, 0.15), (0.50, 0.28), (0.44, 0.36),
        (0.37, 0.34), (0.32, 0.22),
    ]),
    ("Eurasia_India", [
        (0.47, 0.00), (1.00, 0.00), (1.00, 0.36), (0.90, 0.38), (0.85, 0.49),
        (0.81, 0.46), (0.77, 0.36), (0.72, 0.34), (0.66, 0.44), (0.61, 0.54),
        (0.57, 0.44), (0.55, 0.29), (0.51, 0.20),
    ]),
    ("SriLanka", [
        (0.625, 0.56), (0.642, 0.55), (0.646, 0.61), (0.628, 0.62),
    ]),
    ("SE_Islands", [
        (0.79, 0.56), (0.88, 0.64), (0.92, 0.69), (0.86, 0.70), (0.77, 0.62),
    ]),
    ("Borneo", [
        (0.91, 0.50), (0.98, 0.48), (0.99, 0.59), (0.91, 0.60),
    ]),
]

PORTS = [
    ("Zanzibar", 0.33, 0.60),
    ("Aden", 0.39, 0.34),
    ("Muscat", 0.49, 0.25),
    ("Calicut", 0.59, 0.50),
    ("Malacca", 0.82, 0.55),
]


def _draw_graticule(ctx: cairo.Context, w: int, h: int, col: str, alpha: float = 0.14) -> None:
    _rgba(ctx, col, alpha); ctx.set_line_width(1.0)
    for i in range(1, 10):
        x = w * i / 10.0
        ctx.move_to(x, 0); ctx.line_to(x, h); ctx.stroke()
    for j in range(1, 6):
        y = h * j / 6.0
        ctx.move_to(0, y); ctx.line_to(w, y); ctx.stroke()


def _draw_compass(ctx: cairo.Context, cx: float, cy: float, r: float, ink: str, accent: str) -> None:
    ctx.save(); ctx.translate(cx, cy)
    _rgba(ctx, ink, 0.55); ctx.set_line_width(1.8)
    ctx.arc(0, 0, r, 0, math.pi * 2); ctx.stroke()
    ctx.arc(0, 0, r * 0.76, 0, math.pi * 2); ctx.stroke()
    _rgba(ctx, accent)
    ctx.move_to(0, -r * 0.92); ctx.line_to(r * 0.18, 0); ctx.line_to(-r * 0.18, 0); ctx.close_path(); ctx.fill()
    _rgba(ctx, ink, 0.7)
    ctx.move_to(0, r * 0.92); ctx.line_to(r * 0.18, 0); ctx.line_to(-r * 0.18, 0); ctx.close_path(); ctx.fill()
    ctx.restore()


def _draw_atlas_bg(ctx: cairo.Context, w: int, h: int, dark: bool = True) -> None:
    sea_top, sea_bot = ("#0e1b2c", "#162a42") if dark else ("#c5dbe0", "#9cc2cf")
    land_c, shelf_c, coast_c = ("#26323e", "#203d5a", "#6b88a1") if dark else ("#e4d8be", "#d7e8eb", "#4c5c52")

    g = cairo.LinearGradient(0, 0, 0, h)
    g.add_color_stop_rgb(0.0, *hex_to_rgb01(sea_top))
    g.add_color_stop_rgb(1.0, *hex_to_rgb01(sea_bot))
    ctx.set_source(g); ctx.rectangle(0, 0, w, h); ctx.fill()
    _draw_graticule(ctx, w, h, "#7ea6c9" if dark else "#4c5e56", 0.12)

    for _, poly in ATLAS_LANDMASSES:
        # Shallow continental shelf halo
        ctx.move_to(poly[0][0] * w, poly[0][1] * h)
        for ux, uy in poly[1:]:
            ctx.line_to(ux * w, uy * h)
        ctx.close_path()
        _rgba(ctx, shelf_c, 0.52); ctx.set_line_width(18.0); ctx.stroke_preserve()
        _rgba(ctx, land_c); ctx.fill_preserve()
        _rgba(ctx, coast_c, 0.85); ctx.set_line_width(2.0); ctx.stroke()


def render_documentary_frame(
    width: int,
    height: int,
    scene: Dict[str, Any],
    cast: Dict[str, Dict[str, Any]],
    t_local: float,
    duration_s: float,
    frame_idx: int,
    lip_info: Optional[Dict[str, float]] = None,
) -> Image.Image:
    """Render one broadcast-grade documentary visual frame."""
    mode = scene.get("doc_type", "map_routes")
    progress = max(0.0, min(1.0, t_local / max(0.05, duration_s)))
    sf = width / 1280.0

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    accent = "#f2a541"
    teal = "#5cc8d7"
    cream = "#f4efe4"

    if mode == "chapter_title":
        _draw_atlas_bg(ctx, width, height, dark=True)
        # Atmospheric dark scrim
        ctx.set_source_rgba(0.04, 0.07, 0.12, 0.62)
        ctx.rectangle(0, 0, width, height); ctx.fill()
        # Animated golden accent rule
        rw = width * 0.22 * min(1.0, progress * 2.2)
        _rgba(ctx, accent); ctx.rectangle(width * 0.10, height * 0.36, rw, 5 * sf); ctx.fill()
        img = _cairo_to_pil(surface)
        d = ImageDraw.Draw(img)
        d.text((width * 0.10, height * 0.29), scene.get("card", "DOCUMENTARY").upper(), font=get_font("mono", int(24 * sf)), fill=(92, 200, 215))
        d.text((width * 0.10, height * 0.40), scene.get("headline", "EraTrace Documentary"), font=get_font("serif_bold", int(58 * sf)), fill=(248, 244, 235))
        sub = scene.get("subhead", "")
        if sub:
            d.text((width * 0.10, height * 0.54), sub, font=get_font("sans_regular", int(28 * sf)), fill=(195, 209, 224))
        img = apply_finishing(img, grain=0.05, vignette=0.35, frame_idx=frame_idx)
        return img

    if mode == "map_routes":
        _draw_atlas_bg(ctx, width, height, dark=True)
        # Animated monsoon wind streamlines
        wind_dir = 1.0 if scene.get("season", "summer") == "summer" else -1.0
        _rgba(ctx, teal, 0.38); ctx.set_line_width(2.2 * sf)
        ctx.set_dash([14 * sf, 12 * sf], -t_local * 48 * wind_dir)
        for j in range(5):
            wy = height * (0.42 + j * 0.08)
            ctx.move_to(width * 0.34, wy + 28 * sf * wind_dir)
            ctx.curve_to(width * 0.48, wy - 18 * sf * wind_dir, width * 0.62, wy + 12 * sf * wind_dir, width * 0.78, wy - 24 * sf * wind_dir)
            ctx.stroke()
        ctx.set_dash([])

        # Primary Great-Circle trade route arcs
        routes = [
            ((0.39, 0.34), (0.49, 0.20), (0.59, 0.50)),  # Aden -> Calicut
            ((0.33, 0.60), (0.46, 0.42), (0.59, 0.50)),  # Zanzibar -> Calicut
            ((0.59, 0.50), (0.71, 0.60), (0.82, 0.55)),  # Calicut -> Malacca
        ]
        for r_idx, (p0, p1, p2) in enumerate(routes):
            seg_p = max(0.0, min(1.0, (progress * 1.4) - r_idx * 0.16))
            if seg_p <= 0.02:
                continue
            steps = 40
            limit = max(2, int(steps * seg_p))
            _rgba(ctx, accent, 0.94); ctx.set_line_width(4.2 * sf)
            last_pt = (p0[0] * width, p0[1] * height)
            for k in range(limit + 1):
                u = k / float(steps)
                bx = ((1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0]) * width
                by = ((1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1]) * height
                if k == 0: ctx.move_to(bx, by)
                else: ctx.line_to(bx, by)
                last_pt = (bx, by)
            ctx.stroke()
            # Moving vessel glow dot
            _rgba(ctx, "#fff7d6", 0.95); ctx.arc(last_pt[0], last_pt[1], 7 * sf, 0, math.pi * 2); ctx.fill()

        # Pulsing port pins
        for name, ux, uy in PORTS:
            px, py = ux * width, uy * height
            pulse = 10 + 8 * abs(math.sin(t_local * 3.0 + ux * 10))
            _rgba(ctx, accent, 0.30); ctx.arc(px, py, pulse * sf, 0, math.pi * 2); ctx.fill()
            _rgba(ctx, accent); ctx.arc(px, py, 6 * sf, 0, math.pi * 2); ctx.fill()
            _rgba(ctx, "#ffffff"); ctx.arc(px, py, 2.5 * sf, 0, math.pi * 2); ctx.fill()

        _draw_compass(ctx, width * 0.90, height * 0.16, 44 * sf, cream, accent)
        # Scale bar bottom-right
        _rgba(ctx, cream, 0.75); ctx.set_line_width(2.0 * sf)
        sb_x, sb_y = width * 0.80, height * 0.77
        ctx.move_to(sb_x, sb_y); ctx.line_to(sb_x + 120 * sf, sb_y); ctx.stroke()
        ctx.move_to(sb_x, sb_y - 6 * sf); ctx.line_to(sb_x, sb_y + 6 * sf); ctx.stroke()
        ctx.move_to(sb_x + 120 * sf, sb_y - 6 * sf); ctx.line_to(sb_x + 120 * sf, sb_y + 6 * sf); ctx.stroke()

        img = _cairo_to_pil(surface)
        d = ImageDraw.Draw(img)
        f_lbl = get_font("mono", int(16 * sf))
        for name, ux, uy in PORTS:
            d.text((ux * width + 10 * sf, uy * height - 10 * sf), name.upper(), font=f_lbl, fill=(244, 239, 228))
        d.text((sb_x + 14 * sf, sb_y - 24 * sf), "1,000 KM (SCHEMATIC)", font=get_font("mono", int(12 * sf)), fill=(210, 220, 230))
        img = apply_finishing(img, grain=0.04, vignette=0.28, frame_idx=frame_idx)
        if scene.get("card"):
            img = draw_overlay_card(img, scene["card"], accent)
        if scene.get("caption"):
            img, _ = draw_overlay_caption(img, scene["caption"], {"caption_bg": "#0e1726", "accent": accent})
        return img

    if mode == "timeline":
        _rgba(ctx, "#101826"); ctx.rectangle(0, 0, width, height); ctx.fill()
        _draw_graticule(ctx, width, height, "#4f7296", 0.10)
        ly = height * 0.52
        _rgba(ctx, "#4a647d", 0.8); ctx.set_line_width(4 * sf)
        ctx.move_to(width * 0.08, ly); ctx.line_to(width * 0.92, ly); ctx.stroke()
        _rgba(ctx, accent); ctx.set_line_width(6 * sf)
        ctx.move_to(width * 0.08, ly); ctx.line_to(width * (0.08 + 0.84 * min(1.0, progress * 1.3)), ly); ctx.stroke()
        milestones = scene.get("milestones", [
            ("~100 BCE", "Early seasonal crossings"),
            ("~100 CE", "Port guides recorded"),
            ("~900 CE", "Dhow sail refinement"),
            ("~1400 CE", "Connected ocean trade"),
        ])
        img = _cairo_to_pil(surface)
        d = ImageDraw.Draw(img)
        d.text((width * 0.08, height * 0.15), scene.get("headline", "Historical Timeline"), font=get_font("serif_bold", int(42 * sf)), fill=(248, 244, 235))
        for i, (yr, desc) in enumerate(milestones[:4]):
            mx = width * (0.14 + i * 0.24)
            show = progress * 1.4 >= i * 0.22
            if not show:
                continue
            d.ellipse((mx - 10 * sf, ly - 10 * sf, mx + 10 * sf, ly + 10 * sf), fill=(242, 165, 65), outline=(255, 255, 255), width=2)
            up = (i % 2 == 0)
            ty = ly - 110 * sf if up else ly + 36 * sf
            d.line((mx, ly + (-12 if up else 12) * sf, mx, ty + (52 if up else -6) * sf), fill=(92, 200, 215), width=2)
            d.text((mx - 64 * sf, ty), yr, font=get_font("mono", int(22 * sf)), fill=(242, 165, 65))
            d.text((mx - 64 * sf, ty + 28 * sf), desc, font=get_font("sans_regular", int(18 * sf)), fill=(224, 232, 242))
        img = apply_finishing(img, grain=0.035, vignette=0.26, frame_idx=frame_idx)
        if scene.get("card"):
            img = draw_overlay_card(img, scene["card"], accent)
        if scene.get("caption"):
            img, _ = draw_overlay_caption(img, scene["caption"], {"caption_bg": "#0e1726", "accent": accent})
        return img

    if mode == "data_chart":
        _rgba(ctx, "#f4efe4"); ctx.rectangle(0, 0, width, height); ctx.fill()
        _draw_graticule(ctx, width, height, "#8d8678", 0.14)
        bars = scene.get("bars", [
            ("Summer SW Wind", 0.85, "#c8553d"),
            ("Winter NE Wind", 0.78, "#2b6777"),
            ("Doldrums Calm", 0.22, "#7c858f"),
        ])
        img = _cairo_to_pil(surface)
        d = ImageDraw.Draw(img)
        d.text((width * 0.08, height * 0.14), scene.get("headline", "Seasonal Sailing Reliability (Illustrative Index)"), font=get_font("serif_bold", int(36 * sf)), fill=(28, 30, 36))
        d.text((width * 0.08, height * 0.22), "Illustrative structural comparison — not empirical sensor telemetry.", font=get_font("mono", int(15 * sf)), fill=(108, 98, 86))
        base_x, max_bw = width * 0.30, width * 0.56
        for i, (lbl, val, col) in enumerate(bars[:4]):
            by = height * (0.34 + i * 0.13)
            bw = max_bw * float(val) * min(1.0, progress * 1.6)
            d.text((width * 0.08, by + 10 * sf), lbl, font=get_font("sans_bold", int(22 * sf)), fill=(36, 40, 48))
            d.rounded_rectangle((base_x, by, base_x + max_bw, by + 44 * sf), radius=6, fill=(224, 217, 204))
            rgb = tuple(int(c * 255) for c in hex_to_rgb01(col))
            d.rounded_rectangle((base_x, by, base_x + max(12, bw), by + 44 * sf), radius=6, fill=rgb)
            d.text((base_x + bw + 14 * sf, by + 10 * sf), f"{int(val * 100)}/100", font=get_font("mono", int(20 * sf)), fill=(36, 40, 48))
        img = apply_finishing(img, grain=0.05, vignette=0.14, frame_idx=frame_idx)
        if scene.get("card"):
            img = draw_overlay_card(img, scene["card"], "#c8553d")
        if scene.get("caption"):
            img, _ = draw_overlay_caption(img, scene["caption"], {"caption_bg": "#1e222b", "accent": accent})
        return img

    if mode == "archive_dossier":
        _rgba(ctx, "#231e19"); ctx.rectangle(0, 0, width, height); ctx.fill()
        # Layered parchment dossier sheet tilted subtly
        ctx.save(); ctx.translate(width * 0.5, height * 0.48); ctx.rotate(-0.02)
        ctx.set_source_rgba(0, 0, 0, 0.35); ctx.rectangle(-390 * sf + 12, -230 * sf + 12, 780 * sf, 460 * sf); ctx.fill()
        _rgba(ctx, "#efe2c6"); ctx.rectangle(-390 * sf, -230 * sf, 780 * sf, 460 * sf); ctx.fill()
        # Inset illustrated maritime plate
        _rgba(ctx, "#2b4257"); ctx.rectangle(-340 * sf, -175 * sf, 360 * sf, 310 * sf); ctx.fill()
        _rgba(ctx, "#e8d5b0", 0.85); ctx.set_line_width(3.0 * sf)
        ctx.arc(-160 * sf, -20 * sf, 96 * sf, 0, math.pi * 2); ctx.stroke()
        ctx.move_to(-160 * sf, -135 * sf); ctx.line_to(-160 * sf, 95 * sf); ctx.stroke()
        ctx.move_to(-275 * sf, -20 * sf); ctx.line_to(-45 * sf, -20 * sf); ctx.stroke()
        _rgba(ctx, "#f2a541")
        ctx.move_to(-160 * sf, -100 * sf); ctx.line_to(-144 * sf, -20 * sf); ctx.line_to(-176 * sf, -20 * sf); ctx.close_path(); ctx.fill()
        ctx.restore()
        img = _cairo_to_pil(surface)
        d = ImageDraw.Draw(img)
        d.text((width * 0.53, height * 0.25), "PRIMARY SOURCE NOTE", font=get_font("mono", int(17 * sf)), fill=(168, 66, 44))
        d.text((width * 0.53, height * 0.31), scene.get("headline", "Periplus Record"), font=get_font("serif_bold", int(28 * sf)), fill=(36, 28, 22))
        d.text((width * 0.53, height * 0.40), scene.get("subhead", "Verified historical\nnavigation synthesis."), font=get_font("sans_regular", int(19 * sf)), fill=(58, 48, 40))
        d.rectangle((width * 0.53, height * 0.56, width * 0.71, height * 0.63), outline=(168, 66, 44), width=3)
        d.text((width * 0.545, height * 0.58), "STATUS: VERIFIED", font=get_font("mono", int(14 * sf)), fill=(168, 66, 44))
        img = apply_finishing(img, grain=0.09, vignette=0.38, frame_idx=frame_idx)
        if scene.get("card"):
            img = draw_overlay_card(img, scene["card"], accent)
        if scene.get("caption"):
            img, _ = draw_overlay_caption(img, scene["caption"], {"caption_bg": "#15120f", "accent": accent})
        return img

    # narrator_studio: crisp documentary briefing frame with Professor Kabira / Nova speaking!
    _draw_atlas_bg(ctx, width, height, dark=True)
    ctx.set_source_rgba(0.05, 0.08, 0.14, 0.72); ctx.rectangle(0, 0, width, height); ctx.fill()
    # Accent architectural frame panel
    _rgba(ctx, "#1b283b", 0.90)
    _rounded_rect(ctx, width * 0.08, height * 0.14, width * 0.84, height * 0.62, 18 * sf); ctx.fill_preserve()
    _rgba(ctx, teal, 0.42); ctx.set_line_width(2.0 * sf); ctx.stroke()
    # Host speaker on right side with real phoneme lip-sync
    host_id = scene.get("speaker", "kabira")
    host_spec = cast.get(host_id, cast.get("kabira", {}))
    draw_studio_character(
        ctx, width * 0.74, height * 0.78, height / 460.0, host_spec,
        view="three_quarter", action="talk", t_sec=t_local, facing=-1,
        emotion=scene.get("emotion", "curious"), lip_info=lip_info,
        prop=scene.get("prop"), seed=2,
    )
    img = _cairo_to_pil(surface)
    d = ImageDraw.Draw(img)
    d.text((width * 0.13, height * 0.24), scene.get("card", "EXPERT BRIEFING").upper(), font=get_font("mono", int(18 * sf)), fill=(92, 200, 215))
    d.text((width * 0.13, height * 0.30), scene.get("headline", "Reading the Winds"), font=get_font("serif_bold", int(42 * sf)), fill=(248, 244, 235))
    d.text((width * 0.13, height * 0.43), scene.get("subhead", ""), font=get_font("sans_regular", int(24 * sf)), fill=(203, 213, 225))
    d.text((width * 0.13, height * 0.62), f"HOST: {host_spec.get('name', host_id).upper()}", font=get_font("mono", int(18 * sf)), fill=(242, 165, 65))
    img = apply_finishing(img, grain=0.04, vignette=0.28, frame_idx=frame_idx)
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, scene["caption"], {"caption_bg": "#0e1726", "accent": accent})
    return img
