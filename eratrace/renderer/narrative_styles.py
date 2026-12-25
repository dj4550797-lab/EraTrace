"""Reusable, data-driven EraTrace narrative, horror, anime, and science explainer engines.

Every style reads dynamic story fields from `scene` JSON (`title`, `card`, `caption`,
`characters`, `action`, `emotion`, `dialogue`, `setting`, `tension`, `elements`,
`palette`, `camera`) so agents can generate completely original films — never hardcoded demos.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import cairo
import numpy as np
from PIL import Image, ImageDraw

from ..camera import evaluate_camera
from .base import apply_finishing, draw_overlay_caption, draw_overlay_card, get_font, hex_to_rgb01


def _make_surface(width: int, height: int) -> Tuple[cairo.ImageSurface, cairo.Context]:
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surf)
    ctx.set_antialias(cairo.ANTIALIAS_BEST)
    return surf, ctx


def _surface_to_pil(surf: cairo.ImageSurface) -> Image.Image:
    buf = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((surf.get_height(), surf.get_width(), 4))
    rgb = buf[:, :, [2, 1, 0]].copy()
    return Image.fromarray(rgb, mode="RGB")


def _apply_cam(ctx: cairo.Context, width: int, height: int, move: str, prog: float, intensity: float = 0.6) -> None:
    cam = evaluate_camera(move, prog, intensity=intensity)
    z = max(1.03, min(1.38, cam.zoom))
    ctx.translate(width * 0.5, height * 0.5)
    ctx.rotate(math.radians(max(-3.0, min(3.0, cam.rot_deg))))
    ctx.scale(z, z)
    ctx.translate(-width * (0.5 + max(-0.08, min(0.08, cam.cx * 0.4))), -height * (0.5 + max(-0.08, min(0.08, cam.cy * 0.4))))


def _wrap_text(ctx: cairo.Context, text: str, max_w: float) -> List[str]:
    words = (text or "").split()
    if not words:
        return []
    lines: List[str] = []
    cur = words[0]
    for w in words[1:]:
        test = f"{cur} {w}"
        if ctx.text_extents(test).width <= max_w:
            cur = test
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines[:3]


def _draw_speech_bubble(ctx: cairo.Context, x: float, y: float, text: str, s: float, tail_left: bool = True, accent: Tuple[float, float, float] = (0.88, 0.35, 0.22)) -> None:
    if not text:
        return
    ctx.save()
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(19 * s)
    lines = _wrap_text(ctx, text, 290 * s)
    max_lw = max(ctx.text_extents(ln).width for ln in lines)
    bw = max(120 * s, max_lw + 36 * s)
    lh = 25 * s
    bh = max(46 * s, len(lines) * lh + 22 * s)
    bx = x - (bw * 0.25 if tail_left else bw * 0.75)
    by = y - bh - 26 * s
    bx = max(24 * s, min(1280 * s - bw - 24 * s, bx))

    # Drop shadow
    r = 12 * s
    def rrect(ox: float, oy: float) -> None:
        ctx.new_sub_path()
        ctx.arc(bx + ox + bw - r, by + oy + r, r, -math.pi / 2, 0)
        ctx.arc(bx + ox + bw - r, by + oy + bh - r, r, 0, math.pi / 2)
        ctx.arc(bx + ox + r, by + oy + bh - r, r, math.pi / 2, math.pi)
        ctx.arc(bx + ox + r, by + oy + r, r, math.pi, 3 * math.pi / 2)
        ctx.close_path()

    rrect(4 * s, 5 * s)
    ctx.set_source_rgba(0.08, 0.10, 0.15, 0.20)
    ctx.fill()

    rrect(0, 0)
    ctx.set_source_rgba(1.0, 0.99, 0.96, 0.96)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.11, 0.13, 0.18)
    ctx.set_line_width(3.0 * s)
    ctx.stroke()

    # Tail pointer
    tx = bx + (bw * 0.25 if tail_left else bw * 0.75)
    ctx.move_to(tx - 10 * s, by + bh - 2 * s)
    ctx.line_to(x, y - 4 * s)
    ctx.line_to(tx + 12 * s, by + bh - 2 * s)
    ctx.set_source_rgba(1.0, 0.99, 0.96, 0.96)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.11, 0.13, 0.18)
    ctx.set_line_width(3.0 * s)
    ctx.stroke()
    # Accent side bar
    ctx.set_source_rgb(*accent)
    ctx.rectangle(bx + 2 * s, by + 10 * s, 5 * s, bh - 20 * s)
    ctx.fill()

    ctx.set_source_rgb(0.10, 0.12, 0.16)
    for idx, ln in enumerate(lines):
        ctx.move_to(bx + 18 * s, by + 29 * s + idx * lh)
        ctx.show_text(ln)
    ctx.restore()


# ---------------------------------------------------------------------------
# 1. STICKMAN STORY (Multi-character, 6 settings, IK poses, speech bubbles)
# ---------------------------------------------------------------------------
def _draw_stickman_env(ctx: cairo.Context, w: int, h: int, setting: str, s: float, t: float) -> float:
    gy = h * 0.78
    palettes = {
        "desk": ((0.97, 0.95, 0.90), (0.90, 0.86, 0.78)),
        "spotlight": ((0.96, 0.94, 0.88), (0.86, 0.82, 0.74)),
        "street": ((0.89, 0.93, 0.96), (0.78, 0.83, 0.88)),
        "mountain": ((0.93, 0.90, 0.84), (0.80, 0.76, 0.68)),
        "boardroom": ((0.94, 0.96, 0.97), (0.85, 0.89, 0.92)),
        "night": ((0.09, 0.12, 0.19), (0.14, 0.18, 0.28)),
    }
    c_top, c_bot = palettes.get(setting, palettes["spotlight"])
    bg = cairo.LinearGradient(0, 0, 0, h)
    bg.add_color_stop_rgb(0, *c_top)
    bg.add_color_stop_rgb(1, *c_bot)
    ctx.set_source(bg)
    ctx.rectangle(0, 0, w, h)
    ctx.fill()

    ink = (0.92, 0.94, 0.97) if setting == "night" else (0.13, 0.15, 0.20)
    if setting == "spotlight":
        cone = cairo.RadialGradient(w * 0.5, h * 0.22, 20 * s, w * 0.5, h * 0.52, w * 0.55)
        cone.add_color_stop_rgba(0, 1.0, 0.94, 0.72, 0.55)
        cone.add_color_stop_rgba(1, 1.0, 0.94, 0.72, 0.0)
        ctx.set_source(cone)
        ctx.rectangle(0, 0, w, h)
        ctx.fill()
    elif setting == "desk":
        # Window + bookshelf + lamp silhouette
        ctx.set_source_rgba(0.18, 0.22, 0.30, 0.10)
        ctx.rectangle(w * 0.10, h * 0.18, w * 0.22, h * 0.34)
        ctx.fill()
        ctx.set_source_rgba(0.18, 0.22, 0.30, 0.24)
        ctx.set_line_width(3 * s)
        ctx.rectangle(w * 0.10, h * 0.18, w * 0.22, h * 0.34)
        ctx.stroke()
        ctx.move_to(w * 0.21, h * 0.18)
        ctx.line_to(w * 0.21, h * 0.52)
        ctx.move_to(w * 0.10, h * 0.35)
        ctx.line_to(w * 0.32, h * 0.35)
        ctx.stroke()
        # Desk surface positioned cleanly behind character line
        ctx.set_source_rgb(0.46, 0.34, 0.24)
        ctx.rectangle(w * 0.42, gy - 84 * s, w * 0.16, 12 * s)
        ctx.fill()
        ctx.set_source_rgb(0.30, 0.22, 0.15)
        ctx.rectangle(w * 0.435, gy - 72 * s, 9 * s, 72 * s)
        ctx.rectangle(w * 0.555, gy - 72 * s, 9 * s, 72 * s)
        ctx.fill()
        ctx.set_source_rgb(0.18, 0.24, 0.32)
        ctx.rectangle(w * 0.465, gy - 110 * s, 54 * s, 26 * s)
        ctx.fill()
        ctx.set_source_rgb(0.32, 0.72, 0.90)
        ctx.rectangle(w * 0.472, gy - 106 * s, 40 * s, 18 * s)
        ctx.fill()
    elif setting == "street":
        # Stylized city silhouettes + lamppost + drifting clouds
        ctx.set_source_rgba(0.20, 0.26, 0.36, 0.18)
        for bx, bw, bh in [(0.04, 0.10, 0.34), (0.16, 0.08, 0.26), (0.34, 0.12, 0.38), (0.58, 0.11, 0.30), (0.76, 0.14, 0.42)]:
            ctx.rectangle(w * bx, gy - h * bh, w * bw, h * bh)
            ctx.fill()
        # Street lamp
        lx = w * 0.86
        ctx.set_source_rgb(0.20, 0.24, 0.30)
        ctx.set_line_width(6 * s)
        ctx.move_to(lx, gy)
        ctx.line_to(lx, gy - 250 * s)
        ctx.line_to(lx - 32 * s, gy - 250 * s)
        ctx.stroke()
        glow = cairo.RadialGradient(lx - 32 * s, gy - 242 * s, 4 * s, lx - 32 * s, gy - 242 * s, 72 * s)
        glow.add_color_stop_rgba(0, 1.0, 0.86, 0.46, 0.75)
        glow.add_color_stop_rgba(1, 1.0, 0.86, 0.46, 0.0)
        ctx.set_source(glow)
        ctx.arc(lx - 32 * s, gy - 242 * s, 72 * s, 0, math.tau)
        ctx.fill()
    elif setting == "mountain":
        for amp, base, col in [(0.26, 0.62, (0.55, 0.61, 0.68)), (0.16, 0.70, (0.36, 0.43, 0.48))]:
            ctx.set_source_rgba(*col, 0.55)
            ctx.move_to(0, gy)
            for i in range(0, 25):
                px = w * i / 24.0
                py = h * base - abs(math.sin(i * 0.62 + amp * 5.0)) * h * amp
                ctx.line_to(px, py)
            ctx.line_to(w, gy)
            ctx.close_path()
            ctx.fill()
    elif setting == "boardroom":
        ctx.set_source_rgb(0.99, 0.99, 1.0)
        ctx.rectangle(w * 0.24, h * 0.14, w * 0.52, h * 0.42)
        ctx.fill()
        ctx.set_source_rgb(0.32, 0.38, 0.46)
        ctx.set_line_width(4 * s)
        ctx.rectangle(w * 0.24, h * 0.14, w * 0.52, h * 0.42)
        ctx.stroke()
        # Live mini trendline on whiteboard
        ctx.set_source_rgb(0.16, 0.56, 0.78)
        ctx.set_line_width(4 * s)
        ctx.move_to(w * 0.29, h * 0.48)
        ctx.line_to(w * 0.42, h * 0.38)
        ctx.line_to(w * 0.54, h * 0.42)
        ctx.line_to(w * 0.70, h * 0.23)
        ctx.stroke()
    elif setting == "night":
        glow = cairo.RadialGradient(w * 0.75, h * 0.22, 12 * s, w * 0.75, h * 0.22, 160 * s)
        glow.add_color_stop_rgba(0, 0.98, 0.92, 0.70, 0.55)
        glow.add_color_stop_rgba(1, 0.98, 0.92, 0.70, 0.0)
        ctx.set_source(glow)
        ctx.arc(w * 0.75, h * 0.22, 160 * s, 0, math.tau)
        ctx.fill()
        ctx.set_source_rgb(0.98, 0.94, 0.78)
        ctx.arc(w * 0.75, h * 0.22, 34 * s, 0, math.tau)
        ctx.fill()

    # Ground line
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(4.0 * s)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(w * 0.06, gy)
    ctx.line_to(w * 0.94, gy)
    ctx.stroke()
    return gy


def _draw_expressive_stickman(
    ctx: cairo.Context,
    cx: float,
    gy: float,
    s: float,
    t: float,
    *,
    action: str = "talk",
    emotion: str = "curious",
    facing: float = 1.0,
    accent: Tuple[float, float, float] = (0.88, 0.35, 0.22),
    accessory: str = "scarf",
    ink: Tuple[float, float, float] = (0.12, 0.14, 0.19),
    bg_fill: Tuple[float, float, float] = (1.0, 0.99, 0.97),
    lip_open: float = 0.0,
) -> Tuple[float, float]:
    """Draw a high-craft articulated stickman with distinct silhouette & facial expression."""
    ctx.save()
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hop = abs(math.sin(t * 7.0)) * 20 * s if action in ("run", "jump") else (abs(math.sin(t * 4.5)) * 7 * s if action == "walk" else 0.0)
    lean = 0.16 * facing if action == "run" else (0.06 * facing if action == "point" else 0.0)
    bob = math.sin(t * 2.6) * 3 * s
    hip_x, hip_y = cx, gy - 88 * s - hop + bob
    sh_x, sh_y = hip_x + math.sin(lean) * 76 * s, hip_y - 76 * s
    hd_x, hd_y = sh_x + math.sin(lean) * 14 * s, sh_y - 36 * s

    # Grounded contact shadow
    sh_scale = max(0.45, 1.0 - hop / (90 * s))
    ctx.set_source_rgba(0.08, 0.10, 0.14, 0.18 * sh_scale)
    ctx.save()
    ctx.translate(cx, gy + 2 * s)
    ctx.scale(34 * s * sh_scale, 7 * s * sh_scale)
    ctx.arc(0, 0, 1.0, 0, math.tau)
    ctx.restore()
    ctx.fill()

    # Legs (2-segment knees)
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(8.2 * s)
    if action in ("walk", "run"):
        cyc = math.sin(t * (9.5 if action == "run" else 5.2))
        stride = 38 * s if action == "run" else 26 * s
        for sgn in (-1, 1):
            ang = cyc * sgn
            fx = cx + ang * stride
            fy = gy - max(0.0, -ang * 12 * s) - hop * 0.45
            kx = (hip_x + fx) * 0.5 + facing * 12 * s
            ky = (hip_y + fy) * 0.5 - 4 * s
            ctx.move_to(hip_x, hip_y)
            ctx.line_to(kx, ky)
            ctx.line_to(fx, fy)
            ctx.stroke()
    elif action == "jump":
        for sgn in (-1, 1):
            ctx.move_to(hip_x, hip_y)
            ctx.line_to(hip_x + sgn * 28 * s, hip_y + 42 * s)
            ctx.line_to(hip_x + sgn * 20 * s, hip_y + 80 * s)
            ctx.stroke()
    else:
        for sgn in (-1, 1):
            ctx.move_to(hip_x, hip_y)
            ctx.line_to(hip_x + sgn * 18 * s, hip_y + 44 * s)
            ctx.line_to(hip_x + sgn * 22 * s, gy)
            ctx.stroke()

    # Torso
    ctx.set_line_width(9.0 * s)
    ctx.move_to(hip_x, hip_y)
    ctx.line_to(sh_x, sh_y)
    ctx.stroke()

    # Arms
    ctx.set_line_width(7.4 * s)
    wave = math.sin(t * 6.5) * 14 * s
    if action == "point":
        ctx.move_to(sh_x, sh_y + 6 * s)
        ctx.line_to(sh_x - facing * 28 * s, sh_y + 38 * s)
        ctx.line_to(sh_x - facing * 24 * s, sh_y + 62 * s)
        ctx.stroke()
        ctx.move_to(sh_x, sh_y + 6 * s)
        ctx.line_to(sh_x + facing * 42 * s, sh_y - 4 * s)
        ctx.line_to(sh_x + facing * 82 * s, sh_y - 18 * s + wave * 0.25)
        ctx.stroke()
    elif action == "think":
        ctx.move_to(sh_x, sh_y + 6 * s)
        ctx.line_to(sh_x - facing * 30 * s, sh_y + 44 * s)
        ctx.line_to(sh_x - facing * 12 * s, sh_y + 52 * s)
        ctx.stroke()
        ctx.move_to(sh_x, sh_y + 6 * s)
        ctx.line_to(sh_x + facing * 34 * s, sh_y + 20 * s)
        ctx.line_to(hd_x + facing * 14 * s, hd_y + 24 * s)
        ctx.stroke()
    elif action == "jump":
        for sgn in (-1, 1):
            ctx.move_to(sh_x, sh_y + 6 * s)
            ctx.line_to(sh_x + sgn * 34 * s, sh_y - 24 * s)
            ctx.line_to(sh_x + sgn * 48 * s, sh_y - 54 * s)
            ctx.stroke()
    else:
        g1 = math.sin(t * 3.8) * 18 * s if action == "talk" else 0.0
        ctx.move_to(sh_x, sh_y + 6 * s)
        ctx.line_to(sh_x - facing * 26 * s, sh_y + 38 * s)
        ctx.line_to(sh_x - facing * 18 * s, sh_y + 68 * s)
        ctx.stroke()
        ctx.move_to(sh_x, sh_y + 6 * s)
        ctx.line_to(sh_x + facing * 30 * s, sh_y + 26 * s)
        ctx.line_to(sh_x + facing * 52 * s, sh_y + 2 * s + g1)
        ctx.stroke()

    # Signature accessory
    if accessory == "scarf":
        ctx.set_source_rgb(*accent)
        ctx.set_line_width(11 * s)
        ctx.move_to(sh_x - 16 * s, sh_y - 4 * s)
        ctx.line_to(sh_x + 16 * s, sh_y - 4 * s)
        ctx.stroke()
        ctx.set_line_width(9 * s)
        ctx.move_to(sh_x - facing * 10 * s, sh_y - 2 * s)
        ctx.curve_to(sh_x - facing * 30 * s, sh_y + 12 * s, sh_x - facing * 42 * s, sh_y + 6 * s + wave * 0.6, sh_x - facing * 54 * s, sh_y + 20 * s + wave * 0.8)
        ctx.stroke()
    elif accessory == "tie":
        ctx.set_source_rgb(*accent)
        ctx.move_to(sh_x, sh_y + 2 * s)
        ctx.line_to(sh_x - 8 * s, sh_y + 42 * s)
        ctx.line_to(sh_x, sh_y + 56 * s)
        ctx.line_to(sh_x + 8 * s, sh_y + 42 * s)
        ctx.close_path()
        ctx.fill()

    # Head
    hr = 31 * s
    ctx.set_source_rgb(*bg_fill)
    ctx.arc(hd_x, hd_y, hr, 0, math.tau)
    ctx.fill_preserve()
    ctx.set_source_rgb(*ink)
    ctx.set_line_width(6.5 * s)
    ctx.stroke()

    if accessory == "headband":
        ctx.set_source_rgb(*accent)
        ctx.set_line_width(9 * s)
        ctx.move_to(hd_x - hr * 0.92, hd_y - hr * 0.34)
        ctx.line_to(hd_x + hr * 0.92, hd_y - hr * 0.34)
        ctx.stroke()
    elif accessory == "glasses":
        ctx.set_source_rgb(*ink)
        ctx.set_line_width(3.0 * s)
        for dx in (-9 * s, 9 * s):
            ctx.arc(hd_x + facing * 6 * s + dx, hd_y - 3 * s, 7.5 * s, 0, math.tau)
            ctx.stroke()

    # Blink & expressive eyes/brows/mouth
    blink = (t % 3.6) > 3.46
    ex_off = facing * 6 * s
    ctx.set_source_rgb(*ink)
    for dx in (-9 * s, 9 * s):
        if blink:
            ctx.set_line_width(3.2 * s)
            ctx.move_to(hd_x + ex_off + dx - 4 * s, hd_y - 3 * s)
            ctx.line_to(hd_x + ex_off + dx + 4 * s, hd_y - 3 * s)
            ctx.stroke()
        else:
            ctx.arc(hd_x + ex_off + dx, hd_y - 3 * s, 3.6 * s, 0, math.tau)
            ctx.fill()
    # Brows
    ctx.set_line_width(3.0 * s)
    brow_tilt = 4 * s if emotion in ("determined", "angry") else (-3 * s if emotion in ("worried", "surprised") else 0.0)
    ctx.move_to(hd_x + ex_off - 14 * s, hd_y - 12 * s - brow_tilt)
    ctx.line_to(hd_x + ex_off - 4 * s, hd_y - 12 * s + brow_tilt)
    ctx.move_to(hd_x + ex_off + 4 * s, hd_y - 12 * s + brow_tilt)
    ctx.line_to(hd_x + ex_off + 14 * s, hd_y - 12 * s - brow_tilt)
    ctx.stroke()
    # Lip-synced mouth
    mx, my = hd_x + ex_off, hd_y + 11 * s
    if lip_open > 0.22:
        ctx.save()
        ctx.translate(mx, my)
        ctx.scale(8 * s, max(3 * s, 10 * s * lip_open))
        ctx.arc(0, 0, 1.0, 0, math.tau)
        ctx.restore()
        ctx.set_source_rgb(*ink)
        ctx.fill()
    elif emotion in ("happy", "excited"):
        ctx.set_line_width(3.4 * s)
        ctx.arc(mx, my - 3 * s, 9 * s, 0.15 * math.pi, 0.85 * math.pi)
        ctx.stroke()
    elif emotion in ("worried", "sad"):
        ctx.set_line_width(3.4 * s)
        ctx.arc(mx, my + 8 * s, 8 * s, 1.15 * math.pi, 1.85 * math.pi)
        ctx.stroke()
    else:
        ctx.set_line_width(3.2 * s)
        ctx.move_to(mx - 8 * s, my)
        ctx.line_to(mx + 8 * s, my)
        ctx.stroke()

    ctx.restore()
    return (hd_x, hd_y - hr)


def render_stickman_story_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    setting = str(scene.get("setting", "spotlight"))
    surf, ctx = _make_surface(width, height)
    ctx.save()
    _apply_cam(ctx, width, height, str(scene.get("camera", "DollyIn")), prog, intensity=0.42)
    gy = _draw_stickman_env(ctx, width, height, setting, s, t_local)

    ink = (0.93, 0.95, 0.98) if setting == "night" else (0.12, 0.14, 0.19)
    bg_fill = (0.13, 0.17, 0.25) if setting == "night" else (1.0, 0.99, 0.96)
    chars = list(scene.get("characters") or ["aarav", "maya"])
    dialogue = scene.get("dialogue") or []
    emotion = str(scene.get("emotion", "curious"))
    action = str(scene.get("action", "talk"))
    lip_open = float((lip_info or {}).get("open", 0.0))
    speaker = str(scene.get("speaker") or chars[0])

    acc_cycle = [("scarf", (0.88, 0.35, 0.22)), ("tie", (0.16, 0.56, 0.78)), ("glasses", (0.16, 0.65, 0.48)), ("headband", (0.86, 0.56, 0.18))]
    anchors: Dict[str, Tuple[float, float]] = {}
    if len(chars) == 1:
        px = width * (0.38 + 0.16 * prog) if action in ("walk", "run") else width * 0.48
        acc, col = acc_cycle[0]
        anchors[chars[0]] = _draw_expressive_stickman(ctx, px, gy, s * 1.15, t_local, action=action, emotion=emotion, facing=1.0, accent=col, accessory=acc, ink=ink, bg_fill=bg_fill, lip_open=lip_open)
    else:
        positions = [width * 0.33, width * 0.67] if len(chars) == 2 else [width * (0.24 + 0.26 * i) for i in range(len(chars))]
        for idx, cid in enumerate(chars[:3]):
            facing = 1.0 if idx == 0 else -1.0
            is_spk = (cid == speaker)
            c_action = action if is_spk else ("listen" if action == "talk" else "idle")
            acc, col = acc_cycle[idx % len(acc_cycle)]
            anchors[cid] = _draw_expressive_stickman(
                ctx, positions[idx], gy, s * 1.08, t_local + idx * 0.5,
                action=c_action, emotion=emotion if is_spk else "calm", facing=facing,
                accent=col, accessory=acc, ink=ink, bg_fill=bg_fill,
                lip_open=lip_open if is_spk else 0.0,
            )

    # Dynamic comic speech bubble driven by scene["dialogue"] or scene["bubble"]
    if dialogue:
        seg = min(len(dialogue) - 1, int(prog * len(dialogue)))
        entry = dialogue[seg]
        if isinstance(entry, dict):
            who = entry.get("speaker", speaker)
            btxt = entry.get("text", "")
        else:
            who = speaker
            btxt = str(entry)
        ax, ay = anchors.get(who, (width * 0.45, gy - 220 * s))
        _draw_speech_bubble(ctx, ax, ay, btxt, s, tail_left=(ax < width * 0.5))
    elif scene.get("bubble"):
        ax, ay = anchors.get(speaker, (width * 0.45, gy - 220 * s))
        _draw_speech_bubble(ctx, ax, ay, str(scene["bubble"]), s, tail_left=(ax < width * 0.5))

    ctx.restore()
    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.05, vignette=0.14, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#e05a3a")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#151923", "accent": "#e05a3a"})
    return img


# ---------------------------------------------------------------------------
# 2. BACKROOMS / LIMINAL HORROR (Perspective corridor, flicker, entity, fog)
# ---------------------------------------------------------------------------
def render_backrooms_horror_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    tension = max(0.0, min(1.0, float(scene.get("tension", 0.35 + 0.55 * prog))))
    mood = str(scene.get("mood", "fluorescent"))  # fluorescent | crimson | moonlight

    # Camera breathing walk-cycle sway
    sway_x = math.sin(t_local * 2.1) * 14 * s
    sway_y = abs(math.sin(t_local * 4.2)) * 9 * s
    vx = width * 0.50 + sway_x
    vy = height * 0.47 + sway_y

    # Realistic fluorescent ballast flicker physics
    flick = 1.0
    phase = (t_local * 3.7) % 5.0
    if 1.8 < phase < 2.05 or 3.9 < phase < 4.02:
        flick = 0.22 + 0.35 * abs(math.sin(t_local * 62.0))
    elif tension > 0.72 and math.sin(t_local * 19.0) > 0.86:
        flick = 0.14

    if mood == "crimson":
        wall_base, ceil_base, floor_base, light_rgb = (0.24, 0.08, 0.09), (0.14, 0.05, 0.06), (0.11, 0.04, 0.05), (1.0, 0.30, 0.26)
    elif mood == "moonlight":
        wall_base, ceil_base, floor_base, light_rgb = (0.14, 0.18, 0.24), (0.09, 0.12, 0.17), (0.07, 0.09, 0.13), (0.68, 0.82, 1.0)
    else:
        wall_base, ceil_base, floor_base, light_rgb = (0.58, 0.54, 0.31), (0.44, 0.42, 0.26), (0.34, 0.30, 0.16), (1.0, 0.96, 0.72)

    surf, ctx = _make_surface(width, height)
    # Dark void at vanishing depth
    ctx.set_source_rgb(wall_base[0] * 0.06, wall_base[1] * 0.06, wall_base[2] * 0.06)
    ctx.rectangle(0, 0, width, height)
    ctx.fill()

    def depth_rect(z: float) -> Tuple[float, float, float, float]:
        # z in (0.08..1.0), 1.0 = near screen
        rw = width * 0.52 * z
        rh = height * 0.52 * z
        return vx - rw, vy - rh, vx + rw, vy + rh

    # Draw corridor rings from back to front with receding perspective & wallpaper strips
    n_rings = 9
    walk_scroll = (t_local * 0.42) % (1.0 / n_rings)
    for k in range(n_rings, 0, -1):
        z0 = max(0.06, (k - 1) / float(n_rings) + walk_scroll)
        z1 = min(1.25, k / float(n_rings) + walk_scroll)
        x0a, y0a, x1a, y1a = depth_rect(z0)
        x0b, y0b, x1b, y1b = depth_rect(z1)
        shade = (z0 ** 1.15) * (0.32 + 0.68 * flick)

        # Ceiling
        ctx.set_source_rgb(ceil_base[0] * shade, ceil_base[1] * shade, ceil_base[2] * shade)
        ctx.move_to(x0a, y0a); ctx.line_to(x1a, y0a); ctx.line_to(x1b, y0b); ctx.line_to(x0b, y0b); ctx.close_path(); ctx.fill()
        # Floor
        ctx.set_source_rgb(floor_base[0] * shade, floor_base[1] * shade, floor_base[2] * shade)
        ctx.move_to(x0a, y1a); ctx.line_to(x1a, y1a); ctx.line_to(x1b, y1b); ctx.line_to(x0b, y1b); ctx.close_path(); ctx.fill()
        # Left & Right walls
        for side in (-1, 1):
            ws = shade * (0.92 if side < 0 else 0.78)
            ctx.set_source_rgb(wall_base[0] * ws, wall_base[1] * ws, wall_base[2] * ws)
            if side < 0:
                ctx.move_to(x0a, y0a); ctx.line_to(x0b, y0b); ctx.line_to(x0b, y1b); ctx.line_to(x0a, y1a)
            else:
                ctx.move_to(x1a, y0a); ctx.line_to(x1b, y0b); ctx.line_to(x1b, y1b); ctx.line_to(x1a, y1a)
            ctx.close_path(); ctx.fill()
            # Subtle vertical wallpaper stripe seams
            ctx.set_source_rgba(0, 0, 0, 0.16 * shade)
            ctx.set_line_width(max(1.0, 2.5 * s * z1))
            if side < 0:
                ctx.move_to(x0a, y0a); ctx.line_to(x0a, y1a)
            else:
                ctx.move_to(x1a, y0a); ctx.line_to(x1a, y1a)
            ctx.stroke()

        # Receding baseboard trim
        ctx.set_source_rgba(0.10, 0.08, 0.05, 0.65 * shade)
        bh_a, bh_b = (y1a - y0a) * 0.07, (y1b - y0b) * 0.07
        ctx.move_to(x0a, y1a - bh_a); ctx.line_to(x0b, y1b - bh_b); ctx.line_to(x0b, y1b); ctx.line_to(x0a, y1a); ctx.close_path(); ctx.fill()
        ctx.move_to(x1a, y1a - bh_a); ctx.line_to(x1b, y1b - bh_b); ctx.line_to(x1b, y1b); ctx.line_to(x1a, y1a); ctx.close_path(); ctx.fill()

        # Side doorway alcove on alternating bays
        if k % 3 == 0:
            da, db = (y1a - y0a) * 0.70, (y1b - y0b) * 0.70
            mx0 = x0a + (x0b - x0a) * 0.25
            mx1 = x0a + (x0b - x0a) * 0.75
            my0 = y1a - da - (y1b - db - (y1a - da)) * 0.25
            my1 = y1a - (y1b - y1a) * 0.25
            ctx.set_source_rgb(0.03, 0.03, 0.03)
            ctx.move_to(mx0, my0); ctx.line_to(mx1, y1a - da - (y1b - db - (y1a - da)) * 0.75)
            ctx.line_to(mx1, y1a + (y1b - y1a) * 0.75); ctx.line_to(mx0, my1); ctx.close_path(); ctx.fill()

        # Overhead recessed fluorescent troffer panel
        if k % 2 == 1:
            lx0, lx1 = vx - (x1a - x0a) * 0.16, vx + (x1a - x0a) * 0.16
            ly0, ly1 = y0a + (y0b - y0a) * 0.28, y0a + (y0b - y0a) * 0.70
            panel_alpha = (0.35 + 0.65 * flick) * min(1.0, z1 * 1.1)
            ctx.set_source_rgba(*light_rgb, panel_alpha)
            ctx.move_to(lx0, ly0); ctx.line_to(lx1, ly0)
            ctx.line_to(vx + (x1b - x0b) * 0.16, ly1); ctx.line_to(vx - (x1b - x0b) * 0.16, ly1); ctx.close_path(); ctx.fill()
            halo = cairo.RadialGradient(vx, (ly0 + ly1) * 0.5, 4 * s, vx, (ly0 + ly1) * 0.5, 190 * s * z1)
            halo.add_color_stop_rgba(0, *light_rgb, 0.26 * panel_alpha)
            halo.add_color_stop_rgba(1, *light_rgb, 0.0)
            ctx.set_source(halo)
            ctx.arc(vx, (ly0 + ly1) * 0.5, 190 * s * z1, 0, math.tau)
            ctx.fill()

    # Distant glowing EXIT sign above end of corridor
    exit_s = 28 * s
    ctx.set_source_rgba(0.18, 0.96, 0.45, 0.48 * flick)
    ctx.rectangle(vx - exit_s, vy - 56 * s, exit_s * 2, 22 * s)
    ctx.fill()
    ctx.set_source_rgba(0.02, 0.16, 0.06, 0.92)
    ctx.select_font_face("DejaVu Sans Mono", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(13 * s)
    ctx.move_to(vx - 17 * s, vy - 40 * s)
    ctx.show_text(str(scene.get("sign", "EXIT"))[:6])

    # Creeping tall shadow entity advancing with tension
    if tension > 0.25:
        es = (0.55 + tension * 0.95) * s
        ey = vy + 10 * s
        ex = vx + math.sin(t_local * 0.9) * 18 * s
        ea = min(0.95, (tension - 0.2) * 1.15)
        ctx.set_source_rgba(0.02, 0.02, 0.03, ea)
        ctx.arc(ex, ey - 72 * es, 18 * es, 0, math.tau)
        ctx.fill()
        ctx.move_to(ex - 26 * es, ey - 48 * es)
        ctx.curve_to(ex - 36 * es, ey + 15 * es, ex - 22 * es, ey + 92 * es, ex - 18 * es, ey + 122 * es)
        ctx.line_to(ex + 22 * es, ey + 122 * es)
        ctx.curve_to(ex + 26 * es, ey + 90 * es, ex + 36 * es, ey + 10 * es, ex + 26 * es, ey - 48 * es)
        ctx.close_path(); ctx.fill()
        if tension > 0.55:
            ctx.set_source_rgba(0.96, 0.94, 0.88, min(0.85, (tension - 0.5) * 1.7))
            ctx.arc(ex - 6 * es, ey - 74 * es, 2.6 * es, 0, math.tau)
            ctx.arc(ex + 6 * es, ey - 74 * es, 2.6 * es, 0, math.tau)
            ctx.fill()

    # Floating airborne dust motes
    for i in range(28):
        dx = ((i * 89 + math.sin(t_local * 0.7 + i) * 35) % width)
        dy = ((i * 53 + t_local * 14) % height)
        ctx.set_source_rgba(1.0, 0.96, 0.80, 0.22 * flick)
        ctx.arc(dx, dy, (1.2 + (i % 3) * 0.7) * s, 0, math.tau)
        ctx.fill()

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.22, vignette=0.58, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#d9534f")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#0b0d10", "accent": "#d9534f"})
    return img


# ---------------------------------------------------------------------------
# 3. NOIR COMIC THRILLER (Venetian blinds, rain window, detective silhouette)
# ---------------------------------------------------------------------------
def render_noir_comic_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    surf, ctx = _make_surface(width, height)
    ctx.save()
    _apply_cam(ctx, width, height, str(scene.get("camera", "DollyIn")), prog, intensity=0.35)

    # High-contrast silver-charcoal wall
    bg = cairo.LinearGradient(0, 0, width, height)
    bg.add_color_stop_rgb(0, 0.04, 0.05, 0.07)
    bg.add_color_stop_rgb(1, 0.14, 0.16, 0.19)
    ctx.set_source(bg)
    ctx.rectangle(0, 0, width, height)
    ctx.fill()

    # Tall rain-streaked window on left
    wx, wy, ww, wh = width * 0.08, height * 0.08, width * 0.34, height * 0.72
    wg = cairo.LinearGradient(wx, wy, wx, wy + wh)
    wg.add_color_stop_rgb(0, 0.32, 0.39, 0.48)
    wg.add_color_stop_rgb(1, 0.11, 0.14, 0.20)
    ctx.set_source(wg)
    ctx.rectangle(wx, wy, ww, wh)
    ctx.fill()
    # Rain streaks sliding down glass
    ctx.set_source_rgba(0.86, 0.92, 0.98, 0.42)
    ctx.set_line_width(1.6 * s)
    for i in range(42):
        rx = wx + (i * 29 + 11) % int(ww)
        ry = wy + ((i * 67 + t_local * (260 + (i % 5) * 45)) % wh)
        ctx.move_to(rx, ry)
        ctx.line_to(rx - 8 * s, min(wy + wh, ry + 34 * s))
        ctx.stroke()

    # Venetian blinds + sweeping diagonal chiaroscuro light stripes across room
    for i in range(11):
        by = wy + i * (wh / 11.0)
        ctx.set_source_rgb(0.03, 0.04, 0.05)
        ctx.rectangle(wx, by, ww, 10 * s)
        ctx.fill()
        # Diagonal light beam onto wall & floor
        ctx.set_source_rgba(0.88, 0.91, 0.96, 0.13)
        ctx.move_to(wx + ww, by + 12 * s)
        ctx.line_to(width * 0.96, by + 150 * s)
        ctx.line_to(width * 0.96, by + 178 * s)
        ctx.line_to(wx + ww, by + 34 * s)
        ctx.close_path(); ctx.fill()

    # Silhouette fedora trench-coat figure
    fx, fy = width * 0.63, height * 0.96
    bob = math.sin(t_local * 1.8) * 3 * s
    ctx.set_source_rgb(0.03, 0.03, 0.04)
    # Coat shoulders & body
    ctx.move_to(fx - 135 * s, fy)
    ctx.curve_to(fx - 125 * s, fy - 240 * s, fx - 108 * s, fy - 335 * s, fx - 44 * s, fy - 360 * s)
    ctx.line_to(fx + 44 * s, fy - 360 * s)
    ctx.curve_to(fx + 108 * s, fy - 335 * s, fx + 125 * s, fy - 240 * s, fx + 135 * s, fy)
    ctx.close_path(); ctx.fill()
    # Head + fedora brim & crown
    ctx.arc(fx, fy - 418 * s + bob, 48 * s, 0, math.tau); ctx.fill()
    ctx.move_to(fx - 106 * s, fy - 446 * s + bob)
    ctx.line_to(fx + 106 * s, fy - 446 * s + bob)
    ctx.line_to(fx + 52 * s, fy - 462 * s + bob)
    ctx.line_to(fx + 38 * s, fy - 516 * s + bob)
    ctx.line_to(fx - 38 * s, fy - 516 * s + bob)
    ctx.line_to(fx - 52 * s, fy - 462 * s + bob)
    ctx.close_path(); ctx.fill()
    # Rim light crescent along left edge of fedora & coat shoulder
    ctx.set_source_rgba(0.90, 0.93, 0.97, 0.72)
    ctx.set_line_width(4.5 * s)
    ctx.arc(fx - 2 * s, fy - 418 * s + bob, 47 * s, math.pi * 0.72, math.pi * 1.18)
    ctx.stroke()
    ctx.move_to(fx - 104 * s, fy - 318 * s)
    ctx.curve_to(fx - 94 * s, fy - 344 * s, fx - 64 * s, fy - 358 * s, fx - 38 * s, fy - 362 * s)
    ctx.stroke()

    # Graphic crimson accent comic slash border
    ctx.set_source_rgb(0.82, 0.16, 0.20)
    ctx.rectangle(0, 0, width, 12 * s)
    ctx.rectangle(0, height - 12 * s, width, 12 * s)
    ctx.fill()
    ctx.restore()

    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.20, vignette=0.45, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#d12933")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#0b0d11", "accent": "#d12933"})
    return img


# ---------------------------------------------------------------------------
# 4. CEL ANIME 80s (City-pop dusk skyline, chromatic sun, expressive cel bust)
# ---------------------------------------------------------------------------
def render_cel_anime_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    lip_open = float((lip_info or {}).get("open", 0.0))
    surf, ctx = _make_surface(width, height)
    ctx.save()
    _apply_cam(ctx, width, height, str(scene.get("camera", "Pan")), prog, intensity=0.32)

    # 80s city-pop sunset sky
    sky = cairo.LinearGradient(0, 0, 0, height * 0.72)
    sky.add_color_stop_rgb(0.0, 0.10, 0.11, 0.30)
    sky.add_color_stop_rgb(0.45, 0.42, 0.21, 0.48)
    sky.add_color_stop_rgb(0.80, 0.92, 0.39, 0.44)
    sky.add_color_stop_rgb(1.0, 0.99, 0.74, 0.42)
    ctx.set_source(sky)
    ctx.rectangle(0, 0, width, height)
    ctx.fill()

    # Large striped retro sun halo
    sx, sy, sr = width * 0.62, height * 0.48, 128 * s
    glow = cairo.RadialGradient(sx, sy, sr * 0.5, sx, sy, sr * 2.1)
    glow.add_color_stop_rgba(0, 1.0, 0.78, 0.45, 0.65)
    glow.add_color_stop_rgba(1, 0.95, 0.35, 0.55, 0.0)
    ctx.set_source(glow)
    ctx.arc(sx, sy, sr * 2.1, 0, math.tau)
    ctx.fill()
    sun_g = cairo.LinearGradient(sx, sy - sr, sx, sy + sr)
    sun_g.add_color_stop_rgb(0, 1.0, 0.92, 0.52)
    sun_g.add_color_stop_rgb(1, 0.96, 0.30, 0.42)
    ctx.set_source(sun_g)
    ctx.arc(sx, sy, sr, 0, math.tau)
    ctx.fill()
    # Horizontal atmospheric cloud slices over sun
    ctx.set_source_rgba(0.28, 0.16, 0.38, 0.55)
    for k in range(4):
        cy = sy + 28 * s + k * 24 * s
        ctx.rectangle(sx - sr * 1.1, cy, sr * 2.2, (4 + k * 2.5) * s)
        ctx.fill()

    # Parallax city skyline silhouettes + warm amber window grids
    pan = prog * 68 * s
    towers = [(0.02, 0.09, 0.46), (0.12, 0.07, 0.34), (0.20, 0.11, 0.54), (0.33, 0.08, 0.38), (0.43, 0.10, 0.30), (0.68, 0.09, 0.44), (0.79, 0.11, 0.56), (0.91, 0.09, 0.39)]
    for bx, bw, bh in towers:
        tx = bx * width - pan * 0.45
        tw, th = bw * width, bh * height
        ty = height - th
        ctx.set_source_rgb(0.08, 0.09, 0.20)
        ctx.rectangle(tx, ty, tw, th)
        ctx.fill()
        ctx.set_source_rgba(1.0, 0.80, 0.42, 0.55)
        for wy in range(int(ty + 18 * s), int(height - 22 * s), int(20 * s)):
            for wx in range(int(tx + 12 * s), int(tx + tw - 12 * s), int(16 * s)):
                if ((wx + wy) // 17) % 3 != 0:
                    ctx.rectangle(wx, wy, 7 * s, 9 * s)
                    ctx.fill()

    # Foreground stylized anime character silhouette/bust looking across sunset city
    hx = width * 0.32
    hy = height * 0.56 + math.sin(t_local * 2.0) * 5 * s
    breeze = math.sin(t_local * 3.8) * 20 * s
    # Hair back flowing in wind
    ctx.set_source_rgb(0.09, 0.08, 0.18)
    ctx.move_to(hx - 62 * s, hy - 58 * s)
    ctx.curve_to(hx - 148 * s, hy - 22 * s + breeze * 0.4, hx - 188 * s, hy + 84 * s + breeze, hx - 224 * s, hy + 138 * s + breeze)
    ctx.line_to(hx + 34 * s, hy + 148 * s)
    ctx.line_to(hx + 66 * s, hy - 44 * s)
    ctx.close_path(); ctx.fill()
    # School/city-pop blazer shoulder
    ctx.set_source_rgb(0.14, 0.18, 0.36)
    ctx.move_to(hx - 108 * s, height)
    ctx.curve_to(hx - 98 * s, hy + 140 * s, hx - 70 * s, hy + 96 * s, hx - 28 * s, hy + 88 * s)
    ctx.line_to(hx + 36 * s, hy + 88 * s)
    ctx.curve_to(hx + 76 * s, hy + 102 * s, hx + 98 * s, hy + 146 * s, hx + 112 * s, height)
    ctx.close_path(); ctx.fill()
    # Scarf accent
    ctx.set_source_rgb(0.95, 0.35, 0.42)
    ctx.rectangle(hx - 36 * s, hy + 78 * s, 74 * s, 22 * s)
    ctx.fill()
    # Face profile-3/4
    ctx.set_source_rgb(0.97, 0.87, 0.80)
    ctx.move_to(hx - 42 * s, hy - 34 * s)
    ctx.curve_to(hx - 44 * s, hy + 24 * s, hx - 12 * s, hy + 62 * s, hx + 10 * s, hy + 64 * s)
    ctx.curve_to(hx + 38 * s, hy + 48 * s, hx + 50 * s, hy + 14 * s, hx + 46 * s, hy - 34 * s)
    ctx.close_path(); ctx.fill()
    # Sunset warm rim light along cheek & hair
    ctx.set_source_rgba(1.0, 0.82, 0.48, 0.85)
    ctx.set_line_width(4 * s)
    ctx.move_to(hx + 46 * s, hy - 32 * s)
    ctx.curve_to(hx + 50 * s, hy + 14 * s, hx + 38 * s, hy + 48 * s, hx + 10 * s, hy + 64 * s)
    ctx.stroke()
    # Expressive anime eye + blink
    blink = (t_local % 3.4) > 3.26
    for ex in (hx - 4 * s, hx + 28 * s):
        if blink:
            ctx.set_source_rgb(0.09, 0.08, 0.16)
            ctx.set_line_width(3.6 * s)
            ctx.move_to(ex - 10 * s, hy + 2 * s); ctx.line_to(ex + 10 * s, hy + 2 * s); ctx.stroke()
        else:
            ctx.set_source_rgb(1.0, 0.99, 0.98)
            ctx.arc(ex, hy + 2 * s, 9.5 * s, 0, math.tau); ctx.fill()
            ctx.set_source_rgb(0.28, 0.16, 0.48)
            ctx.arc(ex + 2 * s, hy + 3 * s, 6.8 * s, 0, math.tau); ctx.fill()
            ctx.set_source_rgb(1.0, 1.0, 1.0)
            ctx.arc(ex - 1 * s, hy - 1 * s, 2.8 * s, 0, math.tau); ctx.fill()
            ctx.set_source_rgb(0.08, 0.07, 0.15)
            ctx.set_line_width(4.2 * s)
            ctx.move_to(ex - 12 * s, hy - 4 * s); ctx.curve_to(ex - 2 * s, hy - 12 * s, ex + 8 * s, hy - 10 * s, ex + 12 * s, hy - 3 * s); ctx.stroke()
    # Lip-synced mouth
    ctx.set_source_rgb(0.68, 0.24, 0.30)
    if lip_open > 0.20:
        ctx.save(); ctx.translate(hx + 12 * s, hy + 42 * s); ctx.scale(7 * s, max(2.5 * s, 8 * s * lip_open)); ctx.arc(0, 0, 1, 0, math.tau); ctx.restore(); ctx.fill()
    else:
        ctx.set_line_width(2.4 * s); ctx.move_to(hx + 4 * s, hy + 42 * s); ctx.line_to(hx + 20 * s, hy + 40 * s); ctx.stroke()
    # Swept front bangs + specular arc
    ctx.set_source_rgb(0.09, 0.08, 0.18)
    ctx.move_to(hx - 62 * s, hy - 26 * s)
    ctx.curve_to(hx - 48 * s, hy - 106 * s, hx + 46 * s, hy - 110 * s, hx + 58 * s, hy - 22 * s)
    ctx.line_to(hx + 34 * s, hy - 44 * s); ctx.line_to(hx + 24 * s, hy - 8 * s); ctx.line_to(hx + 4 * s, hy - 46 * s)
    ctx.line_to(hx - 14 * s, hy - 12 * s); ctx.line_to(hx - 34 * s, hy - 46 * s); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.95, 0.62, 0.78, 0.72)
    ctx.set_line_width(3.2 * s)
    ctx.arc(hx + 2 * s, hy - 42 * s, 40 * s, math.pi * 1.15, math.pi * 1.82)
    ctx.stroke()

    ctx.restore()
    img = _surface_to_pil(surf)
    img = apply_finishing(img, grain=0.08, vignette=0.22, scanlines=True, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#ff7b89")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#141028", "accent": "#ff7b89"})
    return img


# ---------------------------------------------------------------------------
# 5. KURZGESAGT VECTOR SCIENCE (Vibrant layered orbital / planetary diorama)
# ---------------------------------------------------------------------------
def render_kurzgesagt_vector_frame(
    width: int, height: int, scene: Dict[str, Any], cast: Dict[str, Any],
    t_local: float, duration_s: float, frame_idx: int, lip_info: Optional[Dict[str, Any]] = None,
) -> Image.Image:
    s = min(width / 1280.0, height / 720.0)
    prog = max(0.0, min(1.0, t_local / max(0.01, duration_s)))
    elements = list(scene.get("elements") or ["Core", "Grid", "Storage"])
    surf, ctx = _make_surface(width, height)
    ctx.save()
    _apply_cam(ctx, width, height, str(scene.get("camera", "DollyIn")), prog, intensity=0.30)

    # Rich deep-indigo flat-vector cosmos
    bg = cairo.RadialGradient(width * 0.5, height * 0.5, 40 * s, width * 0.5, height * 0.5, width * 0.65)
    bg.add_color_stop_rgb(0, 0.08, 0.14, 0.34)
    bg.add_color_stop_rgb(1, 0.03, 0.05, 0.16)
    ctx.set_source(bg)
    ctx.rectangle(0, 0, width, height)
    ctx.fill()

    # Crisp pill stars
    for i in range(44):
        sx = (i * 107 + 31) % width
        sy = (i * 73 + 19) % height
        pulse = 0.5 + 0.5 * math.sin(t_local * 2.5 + i)
        ctx.set_source_rgba(0.75, 0.90, 1.0, 0.35 + 0.5 * pulse)
        ctx.arc(sx, sy, (1.5 + (i % 3) * 1.1) * s, 0, math.tau)
        ctx.fill()

    cx, cy = width * 0.5, height * 0.48
    # Orbiting rings + vibrant flat-shaded satellite nodes
    ring_colors = [(0.24, 0.78, 0.96), (0.98, 0.64, 0.18), (0.28, 0.88, 0.62), (0.96, 0.34, 0.58)]
    for i, r in enumerate([165 * s, 235 * s, 305 * s][:max(1, len(elements))]):
        ctx.set_source_rgba(*ring_colors[i % len(ring_colors)], 0.28)
        ctx.set_line_width(3.0 * s)
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(1.0, 0.52)
        ctx.arc(0, 0, r, 0, math.tau)
        ctx.restore()
        ctx.stroke()

    # Central vibrant shaded planet/sun sphere
    pr = 96 * s
    pg = cairo.RadialGradient(cx - 28 * s, cy - 28 * s, 12 * s, cx, cy, pr)
    pg.add_color_stop_rgb(0.0, 1.0, 0.88, 0.40)
    pg.add_color_stop_rgb(0.55, 0.98, 0.52, 0.20)
    pg.add_color_stop_rgb(1.0, 0.78, 0.18, 0.42)
    ctx.set_source(pg)
    ctx.arc(cx, cy, pr, 0, math.tau)
    ctx.fill()
    # Soft glow halo
    halo = cairo.RadialGradient(cx, cy, pr * 0.85, cx, cy, pr * 1.8)
    halo.add_color_stop_rgba(0, 1.0, 0.64, 0.24, 0.38)
    halo.add_color_stop_rgba(1, 1.0, 0.42, 0.32, 0.0)
    ctx.set_source(halo)
    ctx.arc(cx, cy, pr * 1.8, 0, math.tau)
    ctx.fill()

    # Orbiting labeled nodes from scene["elements"]
    ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(15 * s)
    for i, label in enumerate(elements[:4]):
        r = [165 * s, 235 * s, 305 * s, 235 * s][i % 4]
        ang = t_local * (0.55 - i * 0.10) + i * (math.tau / max(1, len(elements)))
        nx = cx + math.cos(ang) * r
        ny = cy + math.sin(ang) * r * 0.52
        col = ring_colors[i % len(ring_colors)]
        ctx.set_source_rgb(*col)
        ctx.arc(nx, ny, 24 * s, 0, math.tau)
        ctx.fill()
        ctx.set_source_rgba(1, 1, 1, 0.45)
        ctx.arc(nx - 6 * s, ny - 6 * s, 7 * s, 0, math.tau)
        ctx.fill()
        lbl = str(label)[:18]
        tw = ctx.text_extents(lbl).width
        ctx.set_source_rgba(0.06, 0.10, 0.22, 0.88)
        ctx.rectangle(nx - tw * 0.5 - 10 * s, ny + 30 * s, tw + 20 * s, 26 * s)
        ctx.fill()
        ctx.set_source_rgb(0.95, 0.98, 1.0)
        ctx.move_to(nx - tw * 0.5, ny + 48 * s)
        ctx.show_text(lbl)

    if scene.get("title"):
        ctx.select_font_face("DejaVu Sans", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(34 * s)
        ttl = str(scene["title"])[:42]
        tw = ctx.text_extents(ttl).width
        ctx.set_source_rgb(0.97, 0.99, 1.0)
        ctx.move_to((width - tw) * 0.5, 96 * s)
        ctx.show_text(ttl)

    ctx.restore()
    img = _surface_to_pil(surf)
    if scene.get("card"):
        img = draw_overlay_card(img, str(scene["card"]), "#38bdf8")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, str(scene["caption"]), {"caption_bg": "#0b132b", "accent": "#38bdf8"})
    return img
