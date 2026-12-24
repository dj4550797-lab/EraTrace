"""High-craft Cairo 2D rendering engine for EraTrace.

Handles cartoon, paper cutout, ink illustration, archive documentary, stickman,
horror, scientific visualization, animated maps, motion graphics, whiteboard,
stop motion, cinematic environments, historical reconstruction, anime-inspired,
and hybrid motifs — all driven by real IK characters and 24 camera moves.
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

import cairo
import numpy as np
from PIL import Image

from ..camera import evaluate_camera
from ..rig import solve_pose
from .base import apply_finishing, draw_overlay_caption, draw_overlay_card, hex_to_rgb01


def _set_rgb(ctx: cairo.Context, hx: str, alpha: float = 1.0) -> None:
    r, g, b = hex_to_rgb01(hx)
    ctx.set_source_rgba(r, g, b, alpha)


def _rounded_rect(ctx: cairo.Context, x: float, y: float, w: float, h: float, r: float) -> None:
    r = max(0.0, min(r, w * 0.5, h * 0.5))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def _cairo_to_pil(surface: cairo.ImageSurface) -> Image.Image:
    w, h = surface.get_width(), surface.get_height()
    buf = np.frombuffer(surface.get_data(), dtype=np.uint8).reshape((h, w, 4))
    # Cairo ARGB32 on little-endian is BGRA
    rgb = buf[:, :, [2, 1, 0]].copy()
    return Image.fromarray(rgb, mode="RGB")


def _draw_background_sky(ctx: cairo.Context, w: int, h: int, pal: Dict[str, str], horizon_y: float) -> None:
    grad = cairo.LinearGradient(0, 0, 0, max(1.0, horizon_y))
    r0, g0, b0 = hex_to_rgb01(pal["sky_top"])
    r1, g1, b1 = hex_to_rgb01(pal["sky_bottom"])
    grad.add_color_stop_rgb(0.0, r0, g0, b0)
    grad.add_color_stop_rgb(1.0, r1, g1, b1)
    ctx.set_source(grad)
    ctx.rectangle(0, 0, w, h)
    ctx.fill()


def _draw_cloud(ctx: cairo.Context, cx: float, cy: float, s: float, color: str, alpha: float = 0.9) -> None:
    _set_rgb(ctx, color, alpha)
    for ox, oy, rad in [(-32, 4, 20), (-12, -10, 26), (16, -6, 23), (36, 6, 17)]:
        ctx.arc(cx + ox * s, cy + oy * s, rad * s, 0, math.pi * 2)
    ctx.fill()


def _draw_hills(ctx: cairo.Context, w: int, h: int, y_base: float, amp: float, freq: float, phase: float, color: str, paper_shadow: bool = False) -> None:
    if paper_shadow:
        ctx.save()
        ctx.translate(0, 6)
        ctx.move_to(0, h)
        for x in range(0, w + 24, 24):
            y = y_base - amp * (0.55 * math.sin(x * freq + phase) + 0.45 * math.cos(x * freq * 0.6 - phase * 0.7))
            ctx.line_to(x, y)
        ctx.line_to(w, h)
        ctx.close_path()
        ctx.set_source_rgba(0, 0, 0, 0.18)
        ctx.fill()
        ctx.restore()

    ctx.move_to(0, h)
    for x in range(0, w + 24, 24):
        y = y_base - amp * (0.55 * math.sin(x * freq + phase) + 0.45 * math.cos(x * freq * 0.6 - phase * 0.7))
        ctx.line_to(x, y)
    ctx.line_to(w, h)
    ctx.close_path()
    _set_rgb(ctx, color)
    ctx.fill()


def _draw_character_cairo(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    scale: float,
    spec: Dict[str, Any],
    pose,
    style: str,
    ink_override: str | None = None,
    outline_w: float = 2.6,
    paper_shadow: bool = False,
    prop: str | None = None,
) -> None:
    ctx.save()
    ctx.translate(cx, cy)
    ctx.scale(pose.squash_x, pose.squash_y)

    s = scale * float(spec.get("height_scale", 1.0))
    j = pose.joints
    ink = ink_override or spec.get("outline", "#161922")
    ow = max(0.0, outline_w) * max(0.7, s * 0.9)

    # Contact shadow
    ctx.save()
    ctx.translate(0, 3 * s)
    ctx.scale(1.0, 0.28)
    ctx.arc(0, 0, 30 * s, 0, math.pi * 2)
    ctx.set_source_rgba(0, 0, 0, 0.24)
    ctx.fill()
    ctx.restore()

    if paper_shadow:
        ctx.save()
        ctx.translate(5 * s, 6 * s)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(0, 0, 0, 0.16)
        ctx.set_line_width(14 * s)
        ctx.move_to(*j["pelvis"]); ctx.line_to(*j["chest"]); ctx.stroke()
        ctx.arc(j["head"][0], j["head"][1], 21 * s, 0, math.pi * 2); ctx.fill()
        ctx.restore()

    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)

    def limb(a, b, c, color: str, thickness: float) -> None:
        if ow > 0.2 and style != "stickman":
            _set_rgb(ctx, ink)
            ctx.set_line_width(thickness + ow * 1.7)
            ctx.move_to(*a); ctx.line_to(*b); ctx.line_to(*c); ctx.stroke()
        _set_rgb(ctx, ink if style == "horror" else color)
        ctx.set_line_width(thickness)
        ctx.move_to(*a); ctx.line_to(*b); ctx.line_to(*c); ctx.stroke()

    if style == "stickman":
        sw = max(2.8, 5.2 * s)
        _set_rgb(ctx, ink)
        ctx.set_line_width(sw)
        # Torso & limbs
        ctx.move_to(*j["pelvis"]); ctx.line_to(*j["neck"]); ctx.stroke()
        for a, b, c in [
            ("l_hip", "l_knee", "l_ankle"),
            ("r_hip", "r_knee", "r_ankle"),
            ("l_shoulder", "l_elbow", "l_wrist"),
            ("r_shoulder", "r_elbow", "r_wrist"),
        ]:
            ctx.move_to(*j[a]); ctx.line_to(*j[b]); ctx.line_to(*j[c]); ctx.stroke()
        # Accent scarf badge so characters stay visually distinct
        if spec.get("has_scarf"):
            _set_rgb(ctx, spec.get("accent", "#e05a3a"))
            ctx.set_line_width(sw * 1.2)
            ctx.move_to(*pose.scarf_trail[0])
            for pt in pose.scarf_trail[1:]:
                ctx.line_to(*pt)
            ctx.stroke()
        # Head
        hx, hy = j["head"]
        _set_rgb(ctx, "#ffffff" if ink != "#f4f6f8" else "#1a222c")
        ctx.arc(hx, hy, 20 * s, 0, math.pi * 2); ctx.fill()
        _set_rgb(ctx, ink)
        ctx.set_line_width(sw)
        ctx.arc(hx, hy, 20 * s, 0, math.pi * 2); ctx.stroke()
    else:
        skin_c = "#141016" if style == "horror" else spec.get("skin", "#e8ba93")
        top_c = "#120d14" if style == "horror" else spec.get("top", "#d95d39")
        bot_c = "#0e0a10" if style == "horror" else spec.get("bottom", "#1f3a52")
        hair_c = "#0b080c" if style == "horror" else spec.get("hair", "#1f1817")
        acc_c = spec.get("accent", "#f4b942")

        # Back scarf ribbon
        if spec.get("has_scarf") and len(pose.scarf_trail) > 1 and style != "horror":
            ctx.set_line_width(9.5 * s)
            _set_rgb(ctx, acc_c)
            ctx.move_to(*pose.scarf_trail[0])
            for pt in pose.scarf_trail[1:]:
                ctx.line_to(*pt)
            ctx.stroke()

        # Legs + shoes
        limb(j["l_hip"], j["l_knee"], j["l_ankle"], bot_c, 11.5 * s)
        limb(j["r_hip"], j["r_knee"], j["r_ankle"], bot_c, 11.5 * s)
        for ak in ("l_ankle", "r_ankle"):
            ax, ay = j[ak]
            _set_rgb(ctx, spec.get("shoe", "#1a202c"))
            _rounded_rect(ctx, ax - 7 * s, ay - 3 * s, 18 * s, 8 * s, 3.5 * s)
            ctx.fill()

        # Torso jacket
        px, py = j["pelvis"]
        chx, chy = j["chest"]
        tw = 19 * s
        _rounded_rect(ctx, min(px, chx) - tw, chy - 4 * s, tw * 2 + abs(px - chx), (py - chy) + 12 * s, 10 * s)
        _set_rgb(ctx, top_c)
        ctx.fill_preserve()
        if ow > 0.2:
            _set_rgb(ctx, ink); ctx.set_line_width(ow); ctx.stroke()
        else:
            ctx.new_path()

        # Collar accent
        if style not in ("horror", "ink"):
            _set_rgb(ctx, acc_c)
            ctx.arc(j["neck"][0], j["neck"][1] + 5 * s, 7.5 * s, 0, math.pi)
            ctx.fill()

        # Arms
        limb(j["l_shoulder"], j["l_elbow"], j["l_wrist"], top_c, 9.0 * s)
        limb(j["r_shoulder"], j["r_elbow"], j["r_wrist"], top_c, 9.0 * s)
        for wr in ("l_wrist", "r_wrist"):
            wx, wy = j[wr]
            _set_rgb(ctx, skin_c)
            ctx.arc(wx, wy, 5.5 * s, 0, math.pi * 2)
            ctx.fill_preserve()
            if ow > 0.2:
                _set_rgb(ctx, ink); ctx.set_line_width(max(1.0, ow * 0.65)); ctx.stroke()
            else:
                ctx.new_path()

        # Head
        hx, hy = j["head"]
        hr = 21.0 * s * (spec.get("head_ratio", 0.24) / 0.24)
        _set_rgb(ctx, skin_c)
        ctx.arc(hx, hy, hr, 0, math.pi * 2)
        ctx.fill_preserve()
        if ow > 0.2:
            _set_rgb(ctx, ink); ctx.set_line_width(ow); ctx.stroke()
        else:
            ctx.new_path()

        # Anime highlight blush / cel shine
        if style == "anime":
            _set_rgb(ctx, "#ff8b94", 0.32)
            ctx.arc(hx - hr * 0.42, hy + hr * 0.18, hr * 0.18, 0, math.pi * 2); ctx.fill()
            ctx.arc(hx + hr * 0.42, hy + hr * 0.18, hr * 0.18, 0, math.pi * 2); ctx.fill()

        # Hair / Cap
        if spec.get("has_cap") and style != "horror":
            _set_rgb(ctx, acc_c)
            ctx.arc(hx, hy - hr * 0.16, hr * 1.03, math.pi, 2 * math.pi)
            ctx.close_path(); ctx.fill_preserve()
            if ow > 0.2:
                _set_rgb(ctx, ink); ctx.set_line_width(ow * 0.85); ctx.stroke()
            else:
                ctx.new_path()
            # Cap visor
            _set_rgb(ctx, spec.get("top", "#d95d39"))
            dir_v = pose.facing
            ctx.move_to(hx - dir_v * hr * 0.2, hy - hr * 0.18)
            ctx.line_to(hx + dir_v * hr * 1.38, hy - hr * 0.12)
            ctx.line_to(hx + dir_v * hr * 0.85, hy + hr * 0.03)
            ctx.line_to(hx - dir_v * hr * 0.2, hy - hr * 0.02)
            ctx.close_path(); ctx.fill()
        else:
            _set_rgb(ctx, hair_c)
            ctx.arc(hx, hy - hr * 0.14, hr * 1.04, math.pi * 0.92, math.pi * 2.08)
            ctx.close_path(); ctx.fill()
            if spec.get("hair_style") == "bob" and style != "horror":
                ctx.rectangle(hx - hr * 1.04, hy - hr * 0.15, hr * 0.36, hr * 0.95)
                ctx.rectangle(hx + hr * 0.68, hy - hr * 0.15, hr * 0.36, hr * 0.95)
                ctx.fill()
            elif spec.get("hair_style") == "bun" and style != "horror":
                ctx.arc(hx - pose.facing * hr * 0.72, hy - hr * 0.92, hr * 0.42, 0, math.pi * 2); ctx.fill()

    # Facial expressions (eyes, brows, glasses, lip-synced mouth)
    hx, hy = j["head"]
    hr = 20.5 * s
    eye_col = "#ffd166" if style == "horror" else ink
    eye_y = hy - hr * 0.08 + pose.face.gaze_y * 2.5 * s
    gx = pose.face.gaze_x * 2.5 * s
    eye_r = (3.4 if style == "anime" else 2.8) * s
    eh = max(0.8 * s, eye_r * (1.0 - pose.face.blink * 0.88))

    for ex_off in (-hr * 0.34, hr * 0.34):
        ex = hx + ex_off + gx
        ctx.save()
        ctx.translate(ex, eye_y)
        ctx.scale(1.0, eh / max(0.5, eye_r))
        _set_rgb(ctx, eye_col)
        ctx.arc(0, 0, eye_r, 0, math.pi * 2)
        ctx.fill()
        ctx.restore()
        # Specular eye gleam for lively look
        if pose.face.blink < 0.4 and style != "horror":
            _set_rgb(ctx, "#ffffff")
            ctx.arc(ex - 1.0 * s, eye_y - 1.0 * s, max(0.8, 1.1 * s), 0, math.pi * 2)
            ctx.fill()

    if spec.get("has_glasses") and style not in ("horror", "stickman"):
        _set_rgb(ctx, ink)
        ctx.set_line_width(max(1.2, 1.8 * s))
        ctx.arc(hx - hr * 0.34, eye_y, 6.2 * s, 0, math.pi * 2); ctx.stroke()
        ctx.arc(hx + hr * 0.34, eye_y, 6.2 * s, 0, math.pi * 2); ctx.stroke()
        ctx.move_to(hx - hr * 0.34 + 6.2 * s, eye_y)
        ctx.line_to(hx + hr * 0.34 - 6.2 * s, eye_y); ctx.stroke()

    # Brows driven by emotion
    if style != "horror":
        _set_rgb(ctx, ink)
        ctx.set_line_width(max(1.4, 2.1 * s))
        by_base = eye_y - 7.5 * s - pose.face.brow_raise * 3.5 * s
        tilt = pose.face.brow_tilt * 3.2 * s
        ctx.move_to(hx - hr * 0.50, by_base - tilt); ctx.line_to(hx - hr * 0.16, by_base + tilt); ctx.stroke()
        ctx.move_to(hx + hr * 0.16, by_base + tilt); ctx.line_to(hx + hr * 0.50, by_base - tilt); ctx.stroke()

    # Mouth (lip-sync openness & emotion curve)
    my = hy + hr * 0.42
    mw = 7.5 * s * pose.face.mouth_wide
    if pose.face.mouth_open > 0.12:
        _set_rgb(ctx, "#8c2332" if style != "stickman" else ink)
        ctx.save()
        ctx.translate(hx, my)
        ctx.scale(1.0, max(0.28, pose.face.mouth_open * 0.85))
        ctx.arc(0, 0, mw, 0, math.pi * 2)
        ctx.fill()
        ctx.restore()
    else:
        _set_rgb(ctx, eye_col)
        ctx.set_line_width(max(1.5, 2.2 * s))
        if pose.face.emotion == "happy":
            ctx.arc(hx, my - 3 * s, mw * 0.85, 0.15 * math.pi, 0.85 * math.pi); ctx.stroke()
        elif pose.face.emotion in ("sad", "angry", "scared"):
            ctx.arc(hx, my + 5 * s, mw * 0.72, 1.15 * math.pi, 1.85 * math.pi); ctx.stroke()
        else:
            ctx.move_to(hx - mw * 0.65, my); ctx.line_to(hx + mw * 0.65, my); ctx.stroke()

    # Optional handheld prop attached strictly to owning right wrist
    if prop:
        wx, wy = j["r_wrist"]
        if prop in ("book", "notebook"):
            _rounded_rect(ctx, wx - 5 * s, wy - 10 * s, 16 * s, 13 * s, 2 * s)
            _set_rgb(ctx, spec.get("accent", "#f4b942"))
            ctx.fill_preserve()
            _set_rgb(ctx, ink); ctx.set_line_width(max(1.0, 1.6 * s)); ctx.stroke()
        elif prop == "lantern":
            _set_rgb(ctx, "#ffcf56", 0.35)
            ctx.arc(wx, wy + 12 * s, 22 * s, 0, math.pi * 2); ctx.fill()
            _set_rgb(ctx, "#ffcf56")
            _rounded_rect(ctx, wx - 6 * s, wy + 4 * s, 12 * s, 15 * s, 3 * s); ctx.fill()

    ctx.restore()


def _draw_motif_scene(
    ctx: cairo.Context,
    w: int,
    h: int,
    motif: str,
    pal: Dict[str, str],
    sp: Dict[str, Any],
    t_local: float,
    progress: float,
    parallax: float,
    horizon_y: float,
) -> float:
    """Render environment backdrop for each motif. Returns ground_y for character placement."""
    paper_sh = bool(sp.get("paper_shadow", False))
    _draw_background_sky(ctx, w, h, pal, horizon_y)
    px = parallax * w * 0.25

    if motif == "orbital_lab":
        # Starfield + coordinate grid + animated planets & orbit arcs
        ctx.set_line_width(1.0)
        _set_rgb(ctx, pal["secondary"], 0.14)
        step = max(36, w // 18)
        for gx in range(0, w, step):
            ctx.move_to(gx, 0); ctx.line_to(gx, h); ctx.stroke()
        for gy in range(0, h, step):
            ctx.move_to(0, gy); ctx.line_to(w, gy); ctx.stroke()
        cx, cy = w * 0.56, h * 0.44
        base_r = min(w, h) * 0.16
        for i in range(1, 4):
            rx, ry = base_r * (0.9 + i * 0.65), base_r * (0.45 + i * 0.30)
            ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.22)
            ctx.scale(1.0, ry / max(1.0, rx))
            _set_rgb(ctx, pal["accent"] if i == 2 else pal["secondary"], 0.45)
            ctx.set_line_width(2.0)
            ctx.arc(0, 0, rx, 0, math.pi * 2); ctx.stroke()
            ang = t_local * (0.9 / i) + i * 1.4
            px_o, py_o = math.cos(ang) * rx, math.sin(ang) * rx
            _set_rgb(ctx, pal["accent"] if i % 2 == 0 else pal["secondary"])
            ctx.arc(px_o, py_o, 10.0 + i * 2.0, 0, math.pi * 2); ctx.fill()
            ctx.restore()
        # Central luminous star
        _set_rgb(ctx, pal["accent"], 0.24)
        ctx.arc(cx, cy, base_r * 0.56, 0, math.pi * 2); ctx.fill()
        _set_rgb(ctx, pal["accent"])
        ctx.arc(cx, cy, base_r * 0.28, 0, math.pi * 2); ctx.fill()
        return h * 0.80

    if motif == "wave_plot":
        _set_rgb(ctx, pal["secondary"], 0.18)
        ctx.set_line_width(1.2)
        for gx in range(0, w, max(40, w // 16)):
            ctx.move_to(gx, 0); ctx.line_to(gx, h); ctx.stroke()
        for gy in range(0, h, max(40, h // 10)):
            ctx.move_to(0, gy); ctx.line_to(w, gy); ctx.stroke()
        # Axes
        _set_rgb(ctx, pal["text"], 0.6)
        ctx.set_line_width(2.2)
        ctx.move_to(w * 0.08, h * 0.5); ctx.line_to(w * 0.92, h * 0.5); ctx.stroke()
        # Dual animated harmonic waves
        for k, col in [(1.0, pal["accent"]), (1.6, pal["secondary"])]:
            _set_rgb(ctx, col, 0.92)
            ctx.set_line_width(4.0)
            for i in range(120):
                u = i / 119.0
                xx = w * (0.08 + 0.84 * u)
                yy = h * 0.5 - math.sin(u * math.pi * 4 * k - t_local * 2.6 * k) * h * 0.16 * (0.4 + 0.6 * math.sin(u * math.pi))
                if i == 0: ctx.move_to(xx, yy)
                else: ctx.line_to(xx, yy)
            ctx.stroke()
        return h * 0.84

    if motif == "animated_map":
        # Stylized landmass polygons + animated dashed flight/migration route + compass rose
        _set_rgb(ctx, pal["ground"], 0.85)
        polys = [
            [(0.06, 0.24), (0.28, 0.16), (0.38, 0.34), (0.31, 0.56), (0.14, 0.62), (0.05, 0.42)],
            [(0.44, 0.20), (0.72, 0.15), (0.90, 0.30), (0.86, 0.58), (0.64, 0.68), (0.46, 0.48)],
            [(0.22, 0.70), (0.36, 0.66), (0.42, 0.82), (0.26, 0.88)],
        ]
        for poly in polys:
            ctx.move_to(poly[0][0] * w, poly[0][1] * h)
            for u, v in poly[1:]:
                ctx.line_to(u * w, v * h)
            ctx.close_path()
            _set_rgb(ctx, pal["ground"])
            ctx.fill_preserve()
            _set_rgb(ctx, pal["ink"], 0.55)
            ctx.set_line_width(2.0); ctx.stroke()
        # Graticule lines
        _set_rgb(ctx, pal["ink"], 0.12)
        ctx.set_line_width(1.0)
        for i in range(1, 6):
            ctx.move_to(0, h * i / 6); ctx.line_to(w, h * i / 6); ctx.stroke()
            ctx.move_to(w * i / 6, 0); ctx.line_to(w * i / 6, h); ctx.stroke()
        # Animated bezier route arc
        p0 = (w * 0.22, h * 0.42)
        p1 = (w * 0.50, h * 0.18)
        p2 = (w * 0.74, h * 0.46)
        _set_rgb(ctx, pal["accent"])
        ctx.set_line_width(4.5)
        steps = max(2, int(progress * 60) + 12)
        for i in range(min(61, steps)):
            u = i / 60.0
            bx = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0]
            by = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1]
            if i == 0: ctx.move_to(bx, by)
            else: ctx.line_to(bx, by)
        ctx.stroke()
        # Location pins
        for px_pt, py_pt in (p0, p2):
            _set_rgb(ctx, pal["accent"]); ctx.arc(px_pt, py_pt, 10, 0, math.pi * 2); ctx.fill()
            _set_rgb(ctx, "#ffffff"); ctx.arc(px_pt, py_pt, 4, 0, math.pi * 2); ctx.fill()
        # Compass rose
        crx, cry = w * 0.88, h * 0.16
        _set_rgb(ctx, pal["ink"], 0.65); ctx.set_line_width(2.0)
        ctx.arc(crx, cry, 24, 0, math.pi * 2); ctx.stroke()
        ctx.move_to(crx, cry - 20); ctx.line_to(crx + 6, cry); ctx.line_to(crx, cry + 20); ctx.line_to(crx - 6, cry); ctx.close_path(); ctx.fill()
        return h * 0.84

    if motif == "kinetic_grid":
        # Bold modernist Swiss shapes & animated bars
        for i in range(5):
            bw = w * (0.14 + 0.08 * math.sin(t_local * 2.0 + i))
            by = h * (0.14 + i * 0.14)
            _set_rgb(ctx, pal["accent"] if i % 2 == 0 else pal["secondary"], 0.90)
            _rounded_rect(ctx, w * 0.08, by, bw * (0.4 + 0.6 * progress), h * 0.08, 6)
            ctx.fill()
        # Big orbiting ring + disc
        cx, cy = w * 0.68, h * 0.44
        r = min(w, h) * 0.22
        _set_rgb(ctx, pal["accent"])
        ctx.arc(cx, cy, r * (0.75 + 0.12 * math.sin(t_local * 2.4)), 0, math.pi * 2); ctx.fill()
        _set_rgb(ctx, pal["sky_top"])
        ctx.arc(cx + r * 0.3, cy - r * 0.2, r * 0.42, 0, math.pi * 2); ctx.fill()
        _set_rgb(ctx, pal["ground"])
        ctx.set_line_width(4.0)
        ctx.move_to(w * 0.08, h * 0.82); ctx.line_to(w * (0.28 + 0.64 * progress), h * 0.82); ctx.stroke()
        return h * 0.84

    if motif == "whiteboard_sketch":
        # Subtle dot grid
        _set_rgb(ctx, pal["midground"], 0.55)
        sp_g = max(28, w // 22)
        for gx in range(sp_g, w, sp_g):
            for gy in range(sp_g, h, sp_g):
                ctx.arc(gx, gy, 1.5, 0, math.pi * 2); ctx.fill()
        # Progressive sketched diagram box + arrow
        _set_rgb(ctx, pal["ink"])
        ctx.set_line_width(3.2)
        _rounded_rect(ctx, w * 0.54, h * 0.22, w * 0.34, h * 0.32, 12); ctx.stroke()
        _set_rgb(ctx, pal["accent"])
        ctx.move_to(w * 0.58, h * 0.44)
        for i in range(max(2, int(20 * progress) + 6)):
            u = i / 25.0
            ctx.line_to(w * (0.58 + u * 0.25), h * (0.44 - u * 0.14 - math.sin(u * 6.0) * 0.02))
        ctx.stroke()
        _set_rgb(ctx, pal["secondary"])
        ctx.set_line_width(3.0)
        ctx.arc(w * 0.72, h * 0.30, 18, 0, math.pi * 2 * (0.4 + 0.6 * progress)); ctx.stroke()
        return h * 0.78

    if motif == "horror_woods":
        # Eerie moon + silhouette twisted trees + drifting mist + flickering warm lamp
        _set_rgb(ctx, pal["secondary"], 0.82)
        ctx.arc(w * 0.74, h * 0.22, min(w, h) * 0.085, 0, math.pi * 2); ctx.fill()
        _set_rgb(ctx, pal["accent"], 0.16)
        ctx.arc(w * 0.74, h * 0.22, min(w, h) * 0.16, 0, math.pi * 2); ctx.fill()
        # Layered silhouette pines
        for layer, col in [(0.55, pal["midground"]), (0.72, pal["ground"])]:
            _set_rgb(ctx, col)
            for i in range(8):
                tx = (i * w / 7.0 - px * layer) % (w + 120) - 60
                tw = 32 + (i % 3) * 14
                th = h * (0.36 + (i % 4) * 0.07)
                ctx.move_to(tx, horizon_y + 20)
                ctx.line_to(tx - tw, horizon_y + 20)
                ctx.line_to(tx - tw * 0.2, horizon_y - th)
                ctx.line_to(tx + tw * 0.2, horizon_y - th)
                ctx.line_to(tx + tw, horizon_y + 20)
                ctx.close_path(); ctx.fill()
        # Ground plane + drifting crimson mist bands
        _set_rgb(ctx, pal["ground"]); ctx.rectangle(0, horizon_y, w, h - horizon_y); ctx.fill()
        for i in range(4):
            mx = (math.sin(t_local * 0.7 + i) * 45) + w * 0.5
            my = horizon_y + i * 24
            _set_rgb(ctx, pal["accent"], 0.10 + 0.04 * math.sin(t_local * 2.0 + i))
            ctx.save(); ctx.translate(mx, my); ctx.scale(1.0, 0.18)
            ctx.arc(0, 0, w * 0.55, 0, math.pi * 2); ctx.fill(); ctx.restore()
        return h * 0.76

    if motif == "bridge_dusk":
        # Sun/moon glow + layered mountains + arched stone bridge + shimmering river reflection
        _set_rgb(ctx, pal["accent"], 0.24)
        ctx.arc(w * 0.65, horizon_y - 24, min(w, h) * 0.18, 0, math.pi * 2); ctx.fill()
        _set_rgb(ctx, pal["accent"], 0.88)
        ctx.arc(w * 0.65, horizon_y - 24, min(w, h) * 0.08, 0, math.pi * 2); ctx.fill()
        _draw_hills(ctx, w, h, horizon_y - 10, h * 0.14, 0.0045, px * 0.01, pal["midground"], paper_shadow=False)
        # Water below horizon
        _set_rgb(ctx, pal["ground"]); ctx.rectangle(0, horizon_y, w, h - horizon_y); ctx.fill()
        for i in range(12):
            ry = horizon_y + 12 + i * (h - horizon_y) / 13.0
            rx_off = math.sin(t_local * 2.2 + i) * 18
            _set_rgb(ctx, pal["accent"], 0.35 - i * 0.02)
            ctx.set_line_width(3.0)
            ctx.move_to(w * 0.56 + rx_off, ry); ctx.line_to(w * 0.74 + rx_off, ry); ctx.stroke()
        # Iconic arch bridge
        _set_rgb(ctx, pal["ink"], 0.90)
        by = horizon_y + 20
        ctx.move_to(0, by - 36); ctx.curve_to(w * 0.35, by - 68, w * 0.65, by - 68, w, by - 36)
        ctx.line_to(w, by + 18); ctx.line_to(0, by + 18); ctx.close_path(); ctx.fill()
        # Glowing lanterns along bridge
        for lx in (0.18, 0.38, 0.62, 0.82):
            _set_rgb(ctx, pal["accent"], 0.40)
            ctx.arc(w * lx, by - 62, 16, 0, math.pi * 2); ctx.fill()
            _set_rgb(ctx, "#fff3b0")
            ctx.arc(w * lx, by - 62, 5, 0, math.pi * 2); ctx.fill()
        # Falling autumn petals / embers
        for i in range(18):
            lx = (i * 83 + t_local * 38) % (w + 40) - 20
            ly = (i * 57 + t_local * 44) % h
            _set_rgb(ctx, pal["accent"], 0.78)
            ctx.arc(lx, ly, 3.2, 0, math.pi * 2); ctx.fill()
        return h * 0.78

    if motif == "ancient_citadel":
        # Terraced historical bricks, columns & warm sunlit arches
        _set_rgb(ctx, pal["accent"], 0.28)
        ctx.arc(w * 0.78, h * 0.22, min(w, h) * 0.14, 0, math.pi * 2); ctx.fill()
        _draw_hills(ctx, w, h, horizon_y, h * 0.08, 0.005, px * 0.01, pal["midground"])
        # Stepped citadel wall
        _set_rgb(ctx, pal["midground"])
        ctx.rectangle(w * 0.14 - px * 0.2, horizon_y - h * 0.22, w * 0.72, h * 0.24); ctx.fill()
        # Colonnade arches
        for i in range(6):
            ax = w * (0.19 + i * 0.105) - px * 0.2
            _set_rgb(ctx, pal["sky_bottom"], 0.85)
            _rounded_rect(ctx, ax, horizon_y - h * 0.14, w * 0.06, h * 0.14, w * 0.03); ctx.fill()
        # Battlements
        _set_rgb(ctx, pal["accent"])
        for i in range(12):
            bx = w * (0.14 + i * 0.062) - px * 0.2
            ctx.rectangle(bx, horizon_y - h * 0.245, w * 0.035, h * 0.025); ctx.fill()
        _set_rgb(ctx, pal["ground"]); ctx.rectangle(0, horizon_y, w, h - horizon_y); ctx.fill()
        return h * 0.78

    if motif == "archive_frame":
        # Documentary frame border + vignette dossier stripes
        _draw_hills(ctx, w, h, horizon_y + 16, h * 0.06, 0.006, 0.5, pal["midground"])
        _set_rgb(ctx, pal["ground"]); ctx.rectangle(0, horizon_y + 12, w, h - horizon_y); ctx.fill()
        _set_rgb(ctx, pal["accent"], 0.45)
        ctx.set_line_width(2.0)
        ctx.rectangle(w * 0.04, h * 0.06, w * 0.92, h * 0.88); ctx.stroke()
        # Subtle archival ruler ticks
        for i in range(1, 10):
            tx = w * (0.04 + i * 0.092)
            ctx.move_to(tx, h * 0.06); ctx.line_to(tx, h * 0.08); ctx.stroke()
        return h * 0.78

    if motif == "city_boulevard":
        # Mid-century flat-geometric buildings with parallax
        for i in range(8):
            bx = (i * w / 6.5 - px * 0.45) % (w + 180) - 90
            bw = w * 0.13
            bh = h * (0.28 + (i % 3) * 0.12)
            _set_rgb(ctx, pal["midground"] if i % 2 == 0 else pal["secondary"], 0.92)
            ctx.rectangle(bx, horizon_y - bh, bw, bh); ctx.fill()
            _set_rgb(ctx, pal["ink"], 0.65); ctx.set_line_width(2.0)
            ctx.rectangle(bx, horizon_y - bh, bw, bh); ctx.stroke()
            # Window grid
            _set_rgb(ctx, pal["sky_bottom"], 0.75)
            for wy in range(int(horizon_y - bh + 18), int(horizon_y - 16), 28):
                for wx in range(int(bx + 12), int(bx + bw - 18), 24):
                    ctx.rectangle(wx, wy, 12, 16); ctx.fill()
        _set_rgb(ctx, pal["ground"]); ctx.rectangle(0, horizon_y, w, h - horizon_y); ctx.fill()
        return h * 0.80

    # Default lush storytelling motifs: meadow_story, paper_valley, stickman_stage, ink_scroll, mountain_mist, park_bench
    if motif != "stickman_stage":
        _set_rgb(ctx, pal["accent"], 0.20)
        ctx.arc(w * 0.78, h * 0.22, min(w, h) * 0.13, 0, math.pi * 2); ctx.fill()
        _set_rgb(ctx, pal["accent"])
        ctx.arc(w * 0.78, h * 0.22, min(w, h) * 0.065, 0, math.pi * 2); ctx.fill()
        for i in range(3):
            cx_cl = ((i * w * 0.36 - t_local * 14 - px * 0.3) % (w + 180)) - 90
            _draw_cloud(ctx, cx_cl, h * (0.16 + (i % 2) * 0.10), min(w, h) / 680.0, "#ffffff", 0.75 if motif != "ink_scroll" else 0.35)
        _draw_hills(ctx, w, h, horizon_y - h * 0.05, h * 0.11, 0.0042, px * 0.008, pal["midground"], paper_shadow=paper_sh)
        _draw_hills(ctx, w, h, horizon_y + h * 0.06, h * 0.06, 0.0065, -px * 0.015 + 1.2, pal["ground"], paper_shadow=paper_sh)
        # Trees along midground
        if motif in ("meadow_story", "paper_valley", "park_bench"):
            for i in range(5):
                tx = ((i * w * 0.24 - px * 0.5) % (w + 120)) - 60
                ty = horizon_y + 12
                _set_rgb(ctx, "#5c4332")
                ctx.rectangle(tx - 5, ty - 34, 10, 40); ctx.fill()
                _set_rgb(ctx, pal["secondary"] if i % 2 == 0 else pal["accent"])
                ctx.arc(tx, ty - 46, 26, 0, math.pi * 2); ctx.fill()
    else:
        # Clean stage floor line for stickman clarity
        _set_rgb(ctx, pal["ink"], 0.45)
        ctx.set_line_width(3.0)
        ctx.move_to(w * 0.06, h * 0.76); ctx.line_to(w * 0.94, h * 0.76); ctx.stroke()
        return h * 0.76

    return h * 0.78


def render_cairo_frame(
    width: int,
    height: int,
    preset: Dict[str, Any],
    scene: Dict[str, Any],
    cast: Dict[str, Dict[str, Any]],
    t_local: float,
    duration_s: float,
    frame_idx: int,
    lip_open: float = 0.0,
    lip_wide: float = 0.5,
) -> Image.Image:
    pal = preset["palette"]
    sp = preset.get("style_params", {})

    # Optional stepped stop-motion cadence (e.g., 12fps on twos!)
    step_fps = int(sp.get("step_fps", 0))
    t_anim = (math.floor(t_local * step_fps) / step_fps) if step_fps > 0 else t_local
    progress = max(0.0, min(1.0, t_anim / max(0.05, duration_s)))
    cam = evaluate_camera(scene.get("camera", sp.get("default_camera", "DollyIn")), progress)

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    _set_rgb(ctx, pal["sky_top"])
    ctx.rectangle(0, 0, width, height * 0.65)
    ctx.fill()
    _set_rgb(ctx, pal["ground"])
    ctx.rectangle(0, height * 0.65, width, height * 0.35)
    ctx.fill()

    # Apply smooth camera transform around center (zoom >= 1.04 prevents exposed black edges)
    safe_zoom = max(1.04, cam.zoom)
    max_shift_x = width * (safe_zoom - 1.0) * 0.42
    max_shift_y = height * (safe_zoom - 1.0) * 0.42
    shift_x = max(-max_shift_x, min(max_shift_x, width * cam.cx * 0.35))
    shift_y = max(-max_shift_y, min(max_shift_y, height * cam.cy * 0.35))
    ctx.save()
    ctx.translate(width * 0.5, height * 0.5)
    ctx.rotate(math.radians(cam.rot_deg))
    ctx.scale(safe_zoom, safe_zoom)
    ctx.translate(-width * 0.5 - shift_x, -height * 0.5 - shift_y)

    horizon_y = height * (0.58 + cam.horizon_offset * 0.18)
    ground_y = _draw_motif_scene(
        ctx, width, height, preset.get("motif", "meadow_story"), pal, sp, t_anim, progress, cam.parallax, horizon_y
    )

    # Render articulated cast members
    chars: List[str] = scene.get("characters", ["aarav"]) or ["aarav"]
    action = scene.get("action", "walk")
    emotion = scene.get("emotion", "curious")
    prop = scene.get("prop")
    prop_owner = scene.get("prop_owner")
    char_style = sp.get("character_style", "cartoon")
    outline_w = float(sp.get("outline_width", 2.6))
    paper_sh = bool(sp.get("paper_shadow", False))
    unit_scale = max(0.75, min(2.4, min(width, height) / 420.0))

    # Avoid crowding characters in maps/orbital/wave/kinetic motifs by placing neatly side-cornered
    if preset.get("motif") in ("orbital_lab", "wave_plot", "animated_map", "kinetic_grid", "whiteboard_sketch"):
        anchors = [width * 0.20, width * 0.34]
        unit_scale *= 0.85
    else:
        n = min(3, len(chars))
        anchors = [width * (0.5 + (i - (n - 1) / 2.0) * 0.24) for i in range(n)]

    for idx, ch_id in enumerate(chars[: len(anchors)]):
        spec = cast.get(ch_id, cast.get("aarav", {}))
        is_speaker = (scene.get("speaker") == ch_id) or (idx == 0 and not scene.get("speaker"))
        pose = solve_pose(
            action if is_speaker or action in ("walk", "run") else "idle",
            t_anim,
            scale=unit_scale,
            facing=1 if idx == 0 else -1,
            emotion=emotion,
            lip_open=lip_open if is_speaker else 0.0,
            lip_wide=lip_wide if is_speaker else 0.5,
            seed=idx,
        )
        ch_prop = prop if (prop and (prop_owner == ch_id or (not prop_owner and idx == 0))) else None
        _draw_character_cairo(
            ctx,
            anchors[idx],
            ground_y,
            unit_scale,
            spec,
            pose,
            style=char_style,
            ink_override=pal["ink"] if char_style in ("stickman", "ink") else None,
            outline_w=outline_w,
            paper_shadow=paper_sh,
            prop=ch_prop,
        )

    ctx.restore()

    img = _cairo_to_pil(surface)
    img = apply_finishing(
        img,
        grain=float(sp.get("grain", 0.04)),
        vignette=float(sp.get("vignette", 0.16)),
        scanlines=bool(sp.get("scanlines", False)),
        frame_idx=frame_idx,
    )
    if scene.get("card"):
        img = draw_overlay_card(img, scene["card"], pal["accent"])
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, scene["caption"], pal)
    return img
