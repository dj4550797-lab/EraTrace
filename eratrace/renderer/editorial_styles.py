"""Reusable, data-driven EraTrace archival documentary, tactical map & engineering diagram engines.

All titles, evidence pins, KPI items, tactical moves, PCB/pipeline nodes, and radar
tracks are read dynamically from `scene` JSON so agents can build original documentaries
and technical explainers on any topic.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import cairo
import numpy as np
from PIL import Image

from .base import apply_finishing, draw_overlay_caption, draw_overlay_card
from .narrative_styles import _apply_cam, _make_surface, _surface_to_pil


# ---------------------------------------------------------------------------
# 6. ARCHIVE LIGHTTABLE (Backlit glass, evidence pins, red string, magnifier)
# ---------------------------------------------------------------------------
def render_archive_lighttable_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    pins = list(scene.get("pins") or [
        {"title": "LOG 01", "date": "1974", "x": 0.22, "y": 0.38, "rot": -0.06},
        {"title": "SIGNAL", "date": "1976", "x": 0.51, "y": 0.30, "rot": 0.04},
        {"title": "FILE 04", "date": "1979", "x": 0.78, "y": 0.44, "rot": -0.03},
    ])
    surf, ctx = _make_surface(width, height)
    ctx.save()
    _apply_cam(ctx, width, height, str(scene.get("camera", "Pan")), prog, intensity=0.25)

    # Warm backlit frosted glass inspection surface
    bg = cairo.RadialGradient(width * 0.5, height * 0.46, 50 * s, width * 0.5, height * 0.5, width * 0.65)
    bg.add_color_stop_rgb(0.0, 0.96, 0.91, 0.78)
    bg.add_color_stop_rgb(0.75, 0.80, 0.72, 0.56)
    bg.add_color_stop_rgb(1.0, 0.52, 0.44, 0.32)
    ctx.set_source(bg)
    ctx.rectangle(0, 0, width, height)
    ctx.fill()

    # Subtle frosted millimeter rule grid
    ctx.set_source_rgba(0.28, 0.22, 0.14, 0.12)
    ctx.set_line_width(1.0 * s)
    for gx in range(0, width, int(48 * s)):
        ctx.move_to(gx, 0); ctx.line_to(gx, height)
    for gy in range(0, height, int(48 * s)):
        ctx.move_to(0, gy); ctx.line_to(width, gy)
    ctx.stroke()

    pts: List[Tuple[float, float]] = []
    for i, p in enumerate(pins[:4]):
        px = width * float(p.get("x", 0.22 + i * 0.26))
        py = height * float(p.get("y", 0.36 + (i % 2) * 0.10))
        pts.append((px, py))

    # Pinned archival dossier photo cards
    for i, p in enumerate(pins[:4]):
        px, py = pts[i]
        rot = float(p.get("rot", -0.05 if i % 2 == 0 else 0.04))
        cw, ch = 225 * s, 210 * s
        ctx.save()
        ctx.translate(px, py)
        ctx.rotate(rot)
        ctx.set_source_rgba(0.10, 0.08, 0.04, 0.28)
        ctx.rectangle(-cw * 0.5 + 8 * s, -ch * 0.5 + 10 * s, cw, ch)
        ctx.fill()
        ctx.set_source_rgb(0.98, 0.96, 0.90)
        ctx.rectangle(-cw * 0.5, -ch * 0.5, cw, ch)
        ctx.fill()
        # Monochrome evidence frame inside card
        ctx.set_source_rgb(0.16, 0.16, 0.18)
        ctx.rectangle(-cw * 0.44, -ch * 0.42, cw * 0.88, ch * 0.56)
        ctx.fill()
        # Stylized waveform / chart graphic inside evidence photo
        ctx.set_source_rgba(0.88, 0.82, 0.68, 0.72)
        ctx.set_line_width(2.2 * s)
        for k in range(28):
            ex = -cw * 0.40 + k * (cw * 0.80 / 27.0)
            ey = -ch * 0.14 + math.sin(k * 0.8 + i * 2.1) * 26 * s * math.sin(k * 0.25)
            if k == 0:
                ctx.move_to(ex, ey)
            else:
                ctx.line_to(ex, ey)
        ctx.stroke()
        # Title & date
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(18 * s)
        ctx.set_source_rgb(0.14, 0.12, 0.10)
        ctx.move_to(-cw * 0.43, ch * 0.28)
        ctx.show_text(str(p.get("title", f"ITEM {i+1}"))[:16])
        ctx.set_font_size(14 * s)
        ctx.set_source_rgb(0.46, 0.36, 0.24)
        ctx.move_to(-cw * 0.43, ch * 0.41)
        ctx.show_text(str(p.get("date", "ARCHIVE"))[:14])
        # Push-pin brass tack
        ctx.set_source_rgb(0.76, 0.16, 0.14)
        ctx.arc(0, -ch * 0.44, 9 * s, 0, math.tau)
        ctx.fill()
        ctx.set_source_rgba(1, 0.9, 0.8, 0.7)
        ctx.arc(-3 * s, -ch * 0.45, 3 * s, 0, math.tau)
        ctx.fill()
        ctx.restore()

    # Animated red investigation string linking pins
    if len(pts) >= 2:
        ctx.set_source_rgb(0.78, 0.14, 0.14)
        ctx.set_line_width(3.6 * s)
        total_segs = len(pts) - 1
        draw_u = min(total_segs, prog * (total_segs + 0.35))
        for i in range(total_segs):
            if draw_u <= i:
                break
            u = min(1.0, draw_u - i)
            x0, y0 = pts[i][0], pts[i][1] - 92 * s
            x1, y1 = pts[i + 1][0], pts[i + 1][1] - 92 * s
            ex, ey = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            ctx.move_to(x0, y0)
            ctx.curve_to((x0 + ex) * 0.5, (y0 + ey) * 0.5 + 32 * s * u, (x0 + ex) * 0.5, (y0 + ey) * 0.5 + 24 * s * u, ex, ey)
            ctx.stroke()

    # Rubber stamp reveal
    if prog > 0.48:
        ctx.save()
        ctx.translate(width * 0.76, height * 0.22)
        ctx.rotate(-0.18)
        st_a = min(0.86, (prog - 0.48) * 3.0)
        stamp = str(scene.get("stamp", "VERIFIED"))[:12].upper()
        ctx.set_source_rgba(0.72, 0.12, 0.12, st_a)
        ctx.set_line_width(4 * s)
        ctx.rectangle(-98 * s, -28 * s, 196 * s, 56 * s)
        ctx.stroke()
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(24 * s)
        tw = ctx.text_extents(stamp).width
        ctx.move_to(-tw * 0.5, 9 * s)
        ctx.show_text(stamp)
        ctx.restore()

    # Gliding magnifying glass lens across active clue
    if pts:
        idx_f = prog * (len(pts) - 1)
        i0 = min(len(pts) - 1, int(idx_f))
        i1 = min(len(pts) - 1, i0 + 1)
        frac = idx_f - i0
        mx = pts[i0][0] + (pts[i1][0] - pts[i0][0]) * frac
        my = pts[i0][1] + (pts[i1][1] - pts[i0][1]) * frac
        mr = 62 * s
        ctx.set_source_rgba(0.95, 0.98, 1.0, 0.16)
        ctx.arc(mx, my, mr, 0, math.tau); ctx.fill()
        ctx.set_source_rgb(0.24, 0.20, 0.16)
        ctx.set_line_width(8 * s)
        ctx.arc(mx, my, mr, 0, math.tau); ctx.stroke()
        ctx.set_line_width(14 * s)
        ctx.move_to(mx + mr * 0.72, my + mr * 0.72)
        ctx.line_to(mx + mr * 1.48, my + mr * 1.48)
        ctx.stroke()

    ctx.restore()
    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.12, vignette=0.34, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#c94038")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#1e1812", "accent": "#c94038"})
    return img


# ---------------------------------------------------------------------------
# 7. BRIEFING BOARD (Intelligence wall, KPI cards, timeline scrubber)
# ---------------------------------------------------------------------------
def render_briefing_board_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    items = list(scene.get("items") or [
        {"label": "PHASE 1", "value": "DETECT", "detail": "Anomalous beacon logged"},
        {"label": "PHASE 2", "value": "VERIFY", "detail": "Cross-check radar trace"},
        {"label": "PHASE 3", "value": "BRIEF", "detail": "Publish field dossier"},
    ])
    surf, ctx = _make_surface(width, height)
    ctx.set_source_rgb(0.07, 0.10, 0.15)
    ctx.rectangle(0, 0, width, height)
    ctx.fill()
    # Slate dot grid
    ctx.set_source_rgba(0.32, 0.45, 0.62, 0.22)
    for gx in range(int(36 * s), width, int(44 * s)):
        for gy in range(int(96 * s), height - int(90 * s), int(44 * s)):
            ctx.arc(gx, gy, 1.8 * s, 0, math.tau)
            ctx.fill()

    # Heading
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(34 * s)
    ctx.set_source_rgb(0.95, 0.97, 1.0)
    ctx.move_to(56 * s, 118 * s)
    ctx.show_text(str(scene.get("title", "Operational Briefing"))[:40])

    # Cards sliding in sequentially
    n = min(4, max(1, len(items)))
    gap = 28 * s
    usable_w = width - 112 * s - gap * (n - 1)
    cw = usable_w / n
    ch = 290 * s
    cy = 185 * s
    for i, it in enumerate(items[:n]):
        reveal = max(0.0, min(1.0, prog * (n + 0.5) - i * 0.72))
        if reveal <= 0.01:
            continue
        x = 56 * s + i * (cw + gap)
        y = cy + (1.0 - reveal) * 34 * s
        ctx.save()
        ctx.set_source_rgba(0.11, 0.16, 0.24, 0.94 * reveal)
        ctx.rectangle(x, y, cw, ch); ctx.fill()
        ctx.set_source_rgba(0.22, 0.74, 0.97, 0.95 * reveal)
        ctx.rectangle(x, y, cw, 5 * s); ctx.fill()
        ctx.set_source_rgba(0.24, 0.36, 0.52, 0.7 * reveal)
        ctx.set_line_width(1.6 * s)
        ctx.rectangle(x, y, cw, ch); ctx.stroke()
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(14 * s)
        ctx.set_source_rgba(0.22, 0.74, 0.97, reveal)
        ctx.move_to(x + 22 * s, y + 40 * s); ctx.show_text(str(it.get("label", ""))[:18])
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(34 * s)
        ctx.set_source_rgba(0.96, 0.98, 1.0, reveal)
        ctx.move_to(x + 22 * s, y + 112 * s); ctx.show_text(str(it.get("value", ""))[:12])
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_NORMAL)
        ctx.set_font_size(17 * s)
        ctx.set_source_rgba(0.72, 0.80, 0.90, reveal)
        ctx.move_to(x + 22 * s, y + 178 * s); ctx.show_text(str(it.get("detail", ""))[:26])
        # Progress bar per card
        ctx.set_source_rgba(0.20, 0.28, 0.40, 0.8)
        ctx.rectangle(x + 22 * s, y + ch - 42 * s, cw - 44 * s, 8 * s); ctx.fill()
        ctx.set_source_rgba(0.96, 0.65, 0.25, reveal)
        ctx.rectangle(x + 22 * s, y + ch - 42 * s, (cw - 44 * s) * min(1.0, reveal * 1.15), 8 * s); ctx.fill()
        ctx.restore()

    # Bottom briefing progress scrubber
    ctx.set_source_rgba(0.20, 0.28, 0.40, 0.75)
    ctx.rectangle(56 * s, height - 118 * s, width - 112 * s, 6 * s); ctx.fill()
    ctx.set_source_rgb(0.22, 0.74, 0.97)
    ctx.rectangle(56 * s, height - 118 * s, (width - 112 * s) * prog, 6 * s); ctx.fill()

    img = _surface_to_pil(surf)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#38bdf8")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#0f172a", "accent": "#38bdf8"})
    return img


# ---------------------------------------------------------------------------
# 8. BATTLE MAP TACTICS (Contour parchment, dynamic flanking arrows & units)
# ---------------------------------------------------------------------------
def render_battle_map_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    moves = list(scene.get("moves") or [
        {"from": [0.18, 0.62], "to": [0.48, 0.40], "color": "blue", "label": "FLANK N"},
        {"from": [0.22, 0.70], "to": [0.58, 0.56], "color": "blue", "label": "CENTER"},
        {"from": [0.80, 0.34], "to": [0.58, 0.42], "color": "red", "label": "HOLD"},
    ])
    surf, ctx = _make_surface(width, height)
    bg = cairo.RadialGradient(width * 0.5, height * 0.5, 40 * s, width * 0.5, height * 0.5, width * 0.68)
    bg.add_color_stop_rgb(0.0, 0.90, 0.84, 0.68)
    bg.add_color_stop_rgb(1.0, 0.74, 0.65, 0.46)
    ctx.set_source(bg)
    ctx.rectangle(0, 0, width, height); ctx.fill()

    # Topographic elevation contours
    ctx.set_source_rgba(0.46, 0.36, 0.22, 0.28)
    ctx.set_line_width(1.6 * s)
    for cx_r, cy_r, base_r in [(0.36, 0.34, 150 * s), (0.68, 0.62, 180 * s)]:
        for k in range(1, 5):
            r = base_r * k * 0.32
            ctx.save(); ctx.translate(width * cx_r, height * cy_r); ctx.scale(1.35, 0.78)
            ctx.arc(0, 0, r, 0, math.tau); ctx.restore(); ctx.stroke()
    # Winding river
    ctx.set_source_rgba(0.24, 0.46, 0.60, 0.55)
    ctx.set_line_width(22 * s)
    ctx.move_to(0, height * 0.22)
    ctx.curve_to(width * 0.35, height * 0.45, width * 0.62, height * 0.28, width, height * 0.74)
    ctx.stroke()

    # Animated troop blocks & tactical maneuver arrows
    for i, mv in enumerate(moves[:5]):
        x0, y0 = width * float(mv["from"][0]), height * float(mv["from"][1])
        x1, y1 = width * float(mv["to"][0]), height * float(mv["to"][1])
        u = max(0.05, min(1.0, prog * 1.35 - i * 0.14))
        col = (0.14, 0.36, 0.68) if mv.get("color", "blue") == "blue" else (0.72, 0.16, 0.16)
        ex, ey = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        ctx.set_source_rgba(*col, 0.85)
        ctx.set_line_width(12 * s)
        ctx.move_to(x0, y0); ctx.line_to(ex, ey); ctx.stroke()
        ang = math.atan2(y1 - y0, x1 - x0)
        ctx.move_to(ex, ey)
        ctx.line_to(ex - math.cos(ang - 0.55) * 24 * s, ey - math.sin(ang - 0.55) * 24 * s)
        ctx.line_to(ex - math.cos(ang + 0.55) * 24 * s, ey - math.sin(ang + 0.55) * 24 * s)
        ctx.close_path(); ctx.fill()
        # Unit marker block at origin
        ctx.set_source_rgb(*col)
        ctx.rectangle(x0 - 20 * s, y0 - 12 * s, 40 * s, 24 * s); ctx.fill()
        ctx.set_source_rgb(0.98, 0.96, 0.90)
        ctx.set_line_width(2 * s)
        ctx.move_to(x0 - 20 * s, y0 - 12 * s); ctx.line_to(x0 + 20 * s, y0 + 12 * s)
        ctx.move_to(x0 + 20 * s, y0 - 12 * s); ctx.line_to(x0 - 20 * s, y0 + 12 * s); ctx.stroke()
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(14 * s)
        ctx.set_source_rgb(0.18, 0.14, 0.10)
        ctx.move_to(x0 - 24 * s, y0 + 30 * s); ctx.show_text(str(mv.get("label", ""))[:12])

    # Compass rose (upper right)
    rx, ry = width - 92 * s, 96 * s
    ctx.set_source_rgba(0.24, 0.18, 0.12, 0.85)
    ctx.set_line_width(2.2 * s)
    ctx.arc(rx, ry, 34 * s, 0, math.tau); ctx.stroke()
    ctx.move_to(rx, ry - 42 * s); ctx.line_to(rx + 8 * s, ry); ctx.line_to(rx, ry + 34 * s); ctx.line_to(rx - 8 * s, ry); ctx.close_path(); ctx.fill()

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.14, vignette=0.28, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#8c2d24")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#241b12", "accent": "#c9a354"})
    return img


# ---------------------------------------------------------------------------
# 9. ASSEMBLY LINE DIAGRAM (Dynamic engineering flow & moving workpieces)
# ---------------------------------------------------------------------------
def render_assembly_line_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    nodes = list(scene.get("nodes") or ["INPUT", "PROCESS", "INSPECT", "OUTPUT"])
    surf, ctx = _make_surface(width, height)
    ctx.set_source_rgb(0.07, 0.10, 0.16)
    ctx.rectangle(0, 0, width, height); ctx.fill()
    # Technical drafting grid
    ctx.set_source_rgba(0.32, 0.54, 0.72, 0.14)
    ctx.set_line_width(1 * s)
    for x in range(0, width, int(40 * s)):
        ctx.move_to(x, 0); ctx.line_to(x, height)
    for y in range(0, height, int(40 * s)):
        ctx.move_to(0, y); ctx.line_to(width, y)
    ctx.stroke()

    if scene.get("title"):
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(32 * s); ctx.set_source_rgb(0.95, 0.98, 1.0)
        ctx.move_to(56 * s, 118 * s); ctx.show_text(str(scene["title"])[:42])

    belt_y = height * 0.62
    # Conveyor belt rail + spinning rollers
    ctx.set_source_rgb(0.20, 0.25, 0.34)
    ctx.rectangle(64 * s, belt_y, width - 128 * s, 28 * s); ctx.fill()
    for rx in range(int(90 * s), int(width - 80 * s), int(64 * s)):
        ctx.set_source_rgb(0.45, 0.54, 0.66)
        ctx.arc(rx, belt_y + 14 * s, 9 * s, 0, math.tau); ctx.fill()
        ang = t_local * 5.0
        ctx.set_source_rgb(0.10, 0.14, 0.20)
        ctx.move_to(rx, belt_y + 14 * s)
        ctx.line_to(rx + math.cos(ang) * 8 * s, belt_y + 14 * s + math.sin(ang) * 8 * s)
        ctx.stroke()

    # Traveling workpieces along conveyor
    for k in range(5):
        wx = 90 * s + ((t_local * 145 * s + k * ((width - 180 * s) / 5.0)) % (width - 180 * s))
        ctx.set_source_rgb(0.95, 0.66, 0.22)
        ctx.rectangle(wx - 18 * s, belt_y - 34 * s, 36 * s, 30 * s); ctx.fill()
        ctx.set_source_rgb(0.16, 0.12, 0.06)
        ctx.set_line_width(2 * s)
        ctx.rectangle(wx - 18 * s, belt_y - 34 * s, 36 * s, 30 * s); ctx.stroke()

    # Overhead station gantries from scene["nodes"]
    n = min(5, max(2, len(nodes)))
    active = int(prog * n) % n
    span = (width - 180 * s) / n
    for i, label in enumerate(nodes[:n]):
        sx = 90 * s + span * (i + 0.5)
        is_act = (i == active)
        col = (0.20, 0.84, 0.62) if is_act else (0.30, 0.62, 0.88)
        ctx.set_source_rgb(0.12, 0.17, 0.26)
        ctx.rectangle(sx - 78 * s, height * 0.28, 156 * s, 118 * s); ctx.fill()
        ctx.set_source_rgb(*col)
        ctx.set_line_width((4.0 if is_act else 2.2) * s)
        ctx.rectangle(sx - 78 * s, height * 0.28, 156 * s, 118 * s); ctx.stroke()
        # Piston arm reaching down to belt
        drop = (14 + 12 * abs(math.sin(t_local * 4.5 + i))) * s if is_act else 10 * s
        ctx.set_source_rgb(0.55, 0.64, 0.74)
        ctx.rectangle(sx - 6 * s, height * 0.28 + 118 * s, 12 * s, 46 * s + drop); ctx.fill()
        # Status LED
        ctx.set_source_rgb(*col)
        ctx.arc(sx + 56 * s, height * 0.28 + 20 * s, 6 * s, 0, math.tau); ctx.fill()
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(15 * s)
        txt = str(label)[:14].upper()
        tw = ctx.text_extents(txt).width
        ctx.set_source_rgb(0.95, 0.98, 1.0)
        ctx.move_to(sx - tw * 0.5, height * 0.28 + 70 * s); ctx.show_text(txt)
        ctx.set_font_size(12 * s); ctx.set_source_rgb(*col)
        ctx.move_to(sx - 62 * s, height * 0.28 + 25 * s); ctx.show_text(f"STG {i+1:02d}")

    img = _surface_to_pil(surf)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#34d399")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#0f172a", "accent": "#34d399"})
    return img


# ---------------------------------------------------------------------------
# 10. CIRCUIT BOARD PCB (Emerald solder mask, IC chips, animated signal pulses)
# ---------------------------------------------------------------------------
def render_circuit_board_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    nodes = list(scene.get("nodes") or ["SOLAR IN", "MPPT", "MCU", "INVERTER", "LOAD"])
    surf, ctx = _make_surface(width, height)
    ctx.set_source_rgb(0.04, 0.24, 0.16)
    ctx.rectangle(0, 0, width, height); ctx.fill()
    # Copper trace matrix
    ctx.set_source_rgba(0.16, 0.58, 0.36, 0.55)
    ctx.set_line_width(3.2 * s)
    cy = height * 0.50
    for i in range(-4, 5):
        oy = cy + i * 26 * s
        ctx.move_to(48 * s, oy); ctx.line_to(width - 48 * s, oy); ctx.stroke()
        # Traveling golden signal pulses
        u = ((t_local * 0.55 + (i + 4) * 0.13) % 1.0)
        px = 48 * s + u * (width - 96 * s)
        ctx.set_source_rgb(0.98, 0.82, 0.28)
        ctx.arc(px, oy, 5.5 * s, 0, math.tau); ctx.fill()
        ctx.set_source_rgba(0.16, 0.58, 0.36, 0.55)

    # Mounted QFP IC chips along PCB bus
    n = min(5, max(2, len(nodes)))
    span = (width - 140 * s) / n
    for i, label in enumerate(nodes[:n]):
        ix = 70 * s + span * (i + 0.5)
        cw, ch = 128 * s, 128 * s
        # Silver solder pins
        ctx.set_source_rgb(0.82, 0.85, 0.88)
        for p in range(-3, 4):
            ctx.rectangle(ix + p * 16 * s - 3 * s, cy - ch * 0.5 - 12 * s, 6 * s, 14 * s)
            ctx.rectangle(ix + p * 16 * s - 3 * s, cy + ch * 0.5 - 2 * s, 6 * s, 14 * s)
            ctx.fill()
        # IC body
        ctx.set_source_rgb(0.08, 0.10, 0.12)
        ctx.rectangle(ix - cw * 0.5, cy - ch * 0.5, cw, ch); ctx.fill()
        ctx.set_source_rgb(0.75, 0.88, 0.78)
        ctx.set_line_width(1.8 * s)
        ctx.rectangle(ix - cw * 0.44, cy - ch * 0.44, cw * 0.88, ch * 0.88); ctx.stroke()
        # Pin-1 dimple
        ctx.set_source_rgb(0.96, 0.80, 0.26)
        ctx.arc(ix - cw * 0.34, cy - ch * 0.34, 4.5 * s, 0, math.tau); ctx.fill()
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(14 * s); ctx.set_source_rgb(0.95, 0.98, 0.95)
        lbl = str(label)[:10].upper()
        tw = ctx.text_extents(lbl).width
        ctx.move_to(ix - tw * 0.5, cy + 5 * s); ctx.show_text(lbl)

    img = _surface_to_pil(surf)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#facc15")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#061d14", "accent": "#facc15"})
    return img


# ---------------------------------------------------------------------------
# 11. AVIATION BLACKBOX RADAR (Phosphor scope, rotating sweep, track telemetry)
# ---------------------------------------------------------------------------
def render_radar_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    tracks = list(scene.get("tracks") or [
        {"callsign": "ET-404", "angle": 0.4, "dist": 0.48, "alt": "FL340"},
        {"callsign": "SIG-09", "angle": 2.1, "dist": 0.68, "alt": "FL220"},
        {"callsign": "NAV-12", "angle": 4.2, "dist": 0.35, "alt": "FL180"},
    ])
    surf, ctx = _make_surface(width, height)
    ctx.set_source_rgb(0.02, 0.06, 0.04)
    ctx.rectangle(0, 0, width, height); ctx.fill()

    cx, cy = width * 0.42, height * 0.50
    R = min(width, height) * 0.40
    # Concentric phosphor rings & crosshairs
    ctx.set_source_rgba(0.16, 0.88, 0.48, 0.34)
    ctx.set_line_width(1.6 * s)
    for k in range(1, 5):
        ctx.arc(cx, cy, R * k / 4.0, 0, math.tau); ctx.stroke()
    ctx.move_to(cx - R, cy); ctx.line_to(cx + R, cy)
    ctx.move_to(cx, cy - R); ctx.line_to(cx, cy + R); ctx.stroke()

    # Rotating sweep wedge with phosphor persistence
    sweep = (t_local * 1.45) % math.tau
    for step in range(12):
        a0 = sweep - step * 0.055
        a1 = a0 + 0.06
        alpha = (1.0 - step / 12.0) * 0.28
        ctx.set_source_rgba(0.18, 0.96, 0.52, alpha)
        ctx.move_to(cx, cy); ctx.arc(cx, cy, R, a0, a1); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0.55, 1.0, 0.72)
    ctx.set_line_width(3.0 * s)
    ctx.move_to(cx, cy); ctx.line_to(cx + math.cos(sweep) * R, cy + math.sin(sweep) * R); ctx.stroke()

    # Aircraft blips & callsigns
    ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    for i, tr in enumerate(tracks[:5]):
        ang = float(tr.get("angle", i * 1.4)) + t_local * 0.08
        dist = float(tr.get("dist", 0.5)) * R
        bx, by = cx + math.cos(ang) * dist, cy + math.sin(ang) * dist
        delta = (sweep - ang) % math.tau
        bright = 1.0 if delta < 0.7 else 0.45
        ctx.set_source_rgba(0.32, 1.0, 0.62, bright)
        ctx.arc(bx, by, 7 * s, 0, math.tau); ctx.fill()
        ctx.set_source_rgba(0.32, 1.0, 0.62, bright * 0.7)
        ctx.rectangle(bx - 13 * s, by - 13 * s, 26 * s, 26 * s); ctx.stroke()
        ctx.set_font_size(13 * s)
        ctx.move_to(bx + 18 * s, by - 4 * s); ctx.show_text(f"{tr.get('callsign','TRK')} {tr.get('alt','')}")

    # Right-side blackbox telemetry rail + scrolling audio waveform
    rx = width * 0.72
    ctx.set_source_rgba(0.06, 0.14, 0.10, 0.90)
    ctx.rectangle(rx, 88 * s, width - rx - 36 * s, height - 180 * s); ctx.fill()
    ctx.set_source_rgba(0.18, 0.92, 0.48, 0.55)
    ctx.set_line_width(1.6 * s)
    ctx.rectangle(rx, 88 * s, width - rx - 36 * s, height - 180 * s); ctx.stroke()
    ctx.set_font_size(15 * s); ctx.set_source_rgb(0.42, 1.0, 0.68)
    ctx.move_to(rx + 20 * s, 124 * s); ctx.show_text("RECORDER TELEMETRY")
    for idx, tr in enumerate(tracks[:4]):
        ctx.set_font_size(14 * s); ctx.set_source_rgb(0.75, 0.98, 0.84)
        ctx.move_to(rx + 20 * s, (168 + idx * 42) * s)
        ctx.show_text(f"{tr.get('callsign','TRK'):7s} | {tr.get('alt','FL000')} | OK")
    # Waveform strip
    ctx.set_source_rgb(0.28, 0.98, 0.56)
    ctx.set_line_width(2.0 * s)
    wy = height - 155 * s
    for k in range(52):
        wx = rx + 18 * s + k * ((width - rx - 72 * s) / 51.0)
        amp = (12 + 24 * abs(math.sin(k * 0.55 + t_local * 8.0))) * s
        if k == 0:
            ctx.move_to(wx, wy)
        else:
            ctx.line_to(wx, wy + (amp if k % 2 == 0 else -amp))
    ctx.stroke()

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.06, vignette=0.28, scanlines=True, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#22c55e")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#04140b", "accent": "#22c55e"})
    return img


# ---------------------------------------------------------------------------
# 12. AI AUTOMATION PIPELINE (Dark glass node graph with pulsing Bezier packets)
# ---------------------------------------------------------------------------
def render_ai_pipeline_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    nodes = list(scene.get("nodes") or ["PROMPT", "RESEARCH", "SCRIPT", "RENDER", "QA"])
    surf, ctx = _make_surface(width, height)
    bg = cairo.LinearGradient(0, 0, width, height)
    bg.add_color_stop_rgb(0, 0.04, 0.06, 0.12)
    bg.add_color_stop_rgb(1, 0.08, 0.11, 0.20)
    ctx.set_source(bg); ctx.rectangle(0, 0, width, height); ctx.fill()

    n = min(5, max(2, len(nodes)))
    span = (width - 140 * s) / n
    pts = [(70 * s + span * (i + 0.5), height * (0.48 + (0.08 if i % 2 else -0.08))) for i in range(n)]
    # Curved Bezier edges + animated data orbs
    for i in range(n - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        cx0, cx1 = (x0 + x1) * 0.5, (x0 + x1) * 0.5
        ctx.set_source_rgba(0.36, 0.72, 0.98, 0.45)
        ctx.set_line_width(4 * s)
        ctx.move_to(x0, y0); ctx.curve_to(cx0, y0, cx1, y1, x1, y1); ctx.stroke()
        u = (t_local * 0.9 + i * 0.28) % 1.0
        m = 1.0 - u
        px = m**3 * x0 + 3 * m**2 * u * cx0 + 3 * m * u**2 * cx1 + u**3 * x1
        py = m**3 * y0 + 3 * m**2 * u * y0 + 3 * m * u**2 * y1 + u**3 * y1
        ctx.set_source_rgb(0.98, 0.72, 0.28)
        ctx.arc(px, py, 8 * s, 0, math.tau); ctx.fill()

    # Glass cards
    palette = [(0.22, 0.74, 0.97), (0.65, 0.55, 0.98), (0.98, 0.65, 0.25), (0.20, 0.84, 0.62), (0.96, 0.40, 0.52)]
    for i, label in enumerate(nodes[:n]):
        nx, ny = pts[i]
        col = palette[i % len(palette)]
        ctx.set_source_rgba(0.11, 0.16, 0.28, 0.92)
        ctx.rectangle(nx - 84 * s, ny - 52 * s, 168 * s, 104 * s); ctx.fill()
        ctx.set_source_rgb(*col)
        ctx.set_line_width(3 * s)
        ctx.rectangle(nx - 84 * s, ny - 52 * s, 168 * s, 104 * s); ctx.stroke()
        ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(15 * s); ctx.set_source_rgb(0.96, 0.98, 1.0)
        txt = str(label)[:14].upper()
        tw = ctx.text_extents(txt).width
        ctx.move_to(nx - tw * 0.5, ny + 6 * s); ctx.show_text(txt)

    if scene.get("title"):
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(32 * s); ctx.set_source_rgb(0.96, 0.98, 1.0)
        ctx.move_to(56 * s, 118 * s); ctx.show_text(str(scene["title"])[:42])

    img = _surface_to_pil(surf)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#a78bfa")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#0b1020", "accent": "#a78bfa"})
    return img
