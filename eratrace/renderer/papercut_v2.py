"""Museum-Grade Tactile Paper-Cutout Diorama Engine (Cairo + NumPy Fiber Textures).

Every layer genuinely feels like physical cut cardstock inside a lit shadowbox:
- Seamless procedural cotton-fiber cardstock grain overlaid on every paper layer
- Deckle / hand-cut scalloped mountain & hill ridges
- Multi-depth directional soft offset drop shadows beneath every stacked layer
- Hanging paper moon/stars suspended on faint craft threads
- Cut-window gabled cottages with warm glowing parchment interiors
- Layered cutout trees with inner leaf cutouts
- Brass-brad jointed articulated paper puppets (front/side/rear views, white cutout rim)
- Stepped tactile 12fps stop-motion cadence!
"""

from __future__ import annotations

import math
from functools import lru_cache
from typing import Any, Dict, List, Optional

import cairo
import numpy as np
from PIL import Image, ImageFilter

from ..camera import evaluate_camera
from .base import apply_finishing, draw_overlay_caption, draw_overlay_card, hex_to_rgb01
from .cairo_engine import _cairo_to_pil, _rounded_rect
from .studio_character import draw_studio_character


def _rgba(ctx: cairo.Context, hx: str, a: float = 1.0) -> None:
    r, g, b = hex_to_rgb01(hx)
    ctx.set_source_rgba(r, g, b, a)


@lru_cache(maxsize=6)
def _paper_fiber_tile(size: int = 256) -> np.ndarray:
    """Deterministic seamless fibrous cardstock grain centered at 0."""
    rng = np.random.default_rng(2026)
    coarse = rng.normal(0.0, 0.5, (size // 4, size // 4)).astype(np.float32)
    coarse_img = Image.fromarray(((coarse + 1.5) * 85).clip(0, 255).astype(np.uint8)).resize((size, size), Image.Resampling.BICUBIC)
    coarse_f = (np.asarray(coarse_img, dtype=np.float32) / 255.0 - 0.5) * 18.0
    fine = rng.normal(0.0, 4.5, (size, size)).astype(np.float32)
    # Occasional warm cotton pulp flecks
    flecks = (rng.random((size, size)) > 0.992).astype(np.float32) * (-14.0)
    return (coarse_f + fine + flecks).astype(np.float32)


def _apply_paper_texture(img: Image.Image, strength: float = 0.85) -> Image.Image:
    w, h = img.size
    tile = _paper_fiber_tile(256)
    reps_y = (h + 255) // 256
    reps_x = (w + 255) // 256
    tex = np.tile(tile, (reps_y, reps_x))[:h, :w] * strength
    arr = np.asarray(img.convert("RGB"), dtype=np.float32) + tex[:, :, None]
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), mode="RGB")


def _deckle_ridge(ctx: cairo.Context, w: int, h: int, y_base: float, amp: float, freq: float, phase: float, color: str, edge_highlight: str = "#fff9ed", shadow_dx: float = 0.0, shadow_dy: float = 12.0, shadow_alpha: float = 0.28) -> None:
    pts = []
    step = max(14, w // 70)
    for x in range(-20, w + 40, step):
        jag = math.sin(x * 0.13 + phase * 3.0) * 2.4
        yy = y_base - amp * (0.58 * math.sin(x * freq + phase) + 0.42 * math.cos(x * freq * 0.53 - phase * 0.8)) + jag
        pts.append((x, yy))

    # Multi-pass soft shadow cast onto layer behind/below
    for mult, a in [(1.5, shadow_alpha * 0.45), (0.9, shadow_alpha * 0.72)]:
        ctx.save()
        ctx.translate(shadow_dx * mult, -abs(shadow_dy) * mult * 0.45)
        ctx.move_to(-20, h + 40)
        for px, py in pts:
            ctx.line_to(px, py)
        ctx.line_to(w + 40, h + 40); ctx.close_path()
        ctx.set_source_rgba(0.05, 0.03, 0.06, a)
        ctx.fill()
        ctx.restore()

    # Main cardstock polygon
    ctx.move_to(-20, h + 40)
    for px, py in pts:
        ctx.line_to(px, py)
    ctx.line_to(w + 40, h + 40); ctx.close_path()
    _rgba(ctx, color)
    ctx.fill_preserve()

    # Tactile lit top paper thickness rim!
    ctx.set_line_width(2.4)
    _rgba(ctx, edge_highlight, 0.58)
    ctx.stroke()


def _paper_cloud(ctx: cairo.Context, cx: float, cy: float, sc: float, color: str, thread_y: float = 0.0) -> None:
    # Subtle hanging craft thread
    ctx.set_source_rgba(0.95, 0.92, 0.84, 0.28)
    ctx.set_line_width(1.2)
    ctx.move_to(cx, thread_y); ctx.line_to(cx, cy - 16 * sc); ctx.stroke()
    # Soft drop shadow
    ctx.save(); ctx.translate(6 * sc, 9 * sc)
    ctx.set_source_rgba(0.04, 0.03, 0.06, 0.26)
    for ox, oy, r in [(-42, 6, 20), (-14, -10, 28), (18, -4, 24), (44, 8, 18)]:
        ctx.arc(cx + ox * sc, cy + oy * sc, r * sc, 0, math.pi * 2)
    ctx.fill(); ctx.restore()
    # Crisp white cardstock edge + face
    _rgba(ctx, "#fffaf0", 0.94)
    for ox, oy, r in [(-42, 6, 22), (-14, -10, 30), (18, -4, 26), (44, 8, 20)]:
        ctx.arc(cx + ox * sc, cy + oy * sc, r * sc, 0, math.pi * 2)
    ctx.fill()
    _rgba(ctx, color)
    for ox, oy, r in [(-42, 6, 19.5), (-14, -10, 27.5), (18, -4, 23.5), (44, 8, 17.5)]:
        ctx.arc(cx + ox * sc, cy + oy * sc, r * sc, 0, math.pi * 2)
    ctx.fill()


def _paper_cottage(ctx: cairo.Context, x: float, ground_y: float, sc: float, wall: str, roof: str, warm_win: str = "#ffd166") -> None:
    cw, ch = 128 * sc, 92 * sc
    # Soft offset shadow
    ctx.save(); ctx.translate(10 * sc, 8 * sc)
    ctx.set_source_rgba(0.05, 0.03, 0.05, 0.30)
    ctx.rectangle(x - cw * 0.5, ground_y - ch, cw, ch); ctx.fill()
    ctx.move_to(x - cw * 0.62, ground_y - ch + 4 * sc); ctx.line_to(x, ground_y - ch - 62 * sc); ctx.line_to(x + cw * 0.62, ground_y - ch + 4 * sc); ctx.close_path(); ctx.fill()
    ctx.restore()

    # Wall cardstock
    _rgba(ctx, wall)
    ctx.rectangle(x - cw * 0.5, ground_y - ch, cw, ch); ctx.fill_preserve()
    _rgba(ctx, "#fff8ec", 0.45); ctx.set_line_width(2.0); ctx.stroke()
    # Warm glowing cutout windows casting radial pool onto porch!
    for wx in (-28 * sc, 24 * sc):
        wy = ground_y - ch + 30 * sc
        wg = cairo.RadialGradient(x + wx, wy + 12 * sc, 2, x + wx, wy + 12 * sc, 48 * sc)
        wg.add_color_stop_rgba(0.0, 1.0, 0.86, 0.42, 0.42)
        wg.add_color_stop_rgba(1.0, 1.0, 0.72, 0.25, 0.0)
        ctx.set_source(wg); ctx.arc(x + wx, wy + 12 * sc, 48 * sc, 0, math.pi * 2); ctx.fill()
        _rgba(ctx, warm_win)
        _rounded_rect(ctx, x + wx - 13 * sc, wy, 26 * sc, 28 * sc, 4 * sc); ctx.fill()
        _rgba(ctx, "#3d2a20", 0.7); ctx.set_line_width(1.6 * sc)
        ctx.move_to(x + wx, wy); ctx.line_to(x + wx, wy + 28 * sc); ctx.stroke()
    # Arched doorway
    _rgba(ctx, "#402a21")
    _rounded_rect(ctx, x - 12 * sc, ground_y - 40 * sc, 24 * sc, 40 * sc, 10 * sc); ctx.fill()
    # Overhanging gable roof
    _rgba(ctx, roof)
    ctx.move_to(x - cw * 0.62, ground_y - ch + 4 * sc)
    ctx.line_to(x, ground_y - ch - 62 * sc)
    ctx.line_to(x + cw * 0.62, ground_y - ch + 4 * sc)
    ctx.close_path(); ctx.fill_preserve()
    _rgba(ctx, "#fff8ec", 0.50); ctx.set_line_width(2.2); ctx.stroke()


def _paper_tree(ctx: cairo.Context, x: float, ground_y: float, sc: float, col_outer: str, col_inner: str, t: float) -> None:
    sway = math.sin(t * 1.2 + x * 0.02) * 3.0 * sc
    # Shadow
    ctx.save(); ctx.translate(9 * sc, 6 * sc); ctx.set_source_rgba(0.05, 0.03, 0.05, 0.25)
    ctx.arc(x + sway, ground_y - 102 * sc, 48 * sc, 0, math.pi * 2); ctx.fill(); ctx.restore()
    # Trunk
    _rgba(ctx, "#4d3528")
    ctx.rectangle(x - 9 * sc, ground_y - 72 * sc, 18 * sc, 74 * sc); ctx.fill()
    # Outer cut ring
    _rgba(ctx, col_outer)
    ctx.arc(x + sway, ground_y - 102 * sc, 48 * sc, 0, math.pi * 2); ctx.fill_preserve()
    _rgba(ctx, "#fff8ec", 0.45); ctx.set_line_width(2.0); ctx.stroke()
    # Inner decorative cutout leaf medallion
    _rgba(ctx, col_inner)
    ctx.arc(x + sway, ground_y - 106 * sc, 28 * sc, 0, math.pi * 2); ctx.fill()
    # Subtle cut veins
    _rgba(ctx, "#fff8ec", 0.28); ctx.set_line_width(1.8 * sc)
    ctx.move_to(x + sway, ground_y - 128 * sc); ctx.line_to(x + sway, ground_y - 76 * sc); ctx.stroke()


def render_papercut_frame(
    width: int,
    height: int,
    scene: Dict[str, Any],
    cast: Dict[str, Dict[str, Any]],
    t_local: float,
    duration_s: float,
    frame_idx: int,
    lip_info: Optional[Dict[str, float]] = None,
) -> Image.Image:
    """Render one tactile museum-grade paper-cutout diorama frame (12fps stepped feel)."""
    # Authentic tactile stop-motion cadence (12fps on twos)
    t_step = math.floor(t_local * 12.0) / 12.0
    progress = max(0.0, min(1.0, t_step / max(0.05, duration_s)))
    cam = evaluate_camera(scene.get("camera", "DollyIn"), progress, intensity=0.78)
    mood = scene.get("mood", "night_lantern")

    if mood == "warm_craft":
        sky_top, sky_bot = "#efb98a", "#f8e3c4"
        hill1, hill2, hill3, fg = "#c9855c", "#9e6b52", "#698759", "#465e3c"
        tree_a, tree_b, roof_c, wall_c = "#d96b43", "#f0a64d", "#a63d2d", "#f4e6cf"
    else:  # Signature indigo night-lantern paper shadowbox
        sky_top, sky_bot = "#162442", "#2d456e"
        hill1, hill2, hill3, fg = "#263859", "#1d2c47", "#1e3a42", "#14262e"
        tree_a, tree_b, roof_c, wall_c = "#b84f3a", "#e68e45", "#943a2e", "#e8d8c0"

    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, width, height)
    ctx = cairo.Context(surface)
    _rgba(ctx, sky_top); ctx.rectangle(0, 0, width, height); ctx.fill()

    safe_zoom = max(1.05, cam.zoom)
    max_sx = width * (safe_zoom - 1.0) * 0.44
    max_sy = height * (safe_zoom - 1.0) * 0.44
    sx = max(-max_sx, min(max_sx, width * cam.cx * 0.32))
    sy = max(-max_sy, min(max_sy, height * cam.cy * 0.32))
    px = cam.parallax * width * 0.16

    ctx.save()
    ctx.translate(width * 0.5, height * 0.5)
    ctx.rotate(math.radians(cam.rot_deg * 0.35))
    ctx.scale(safe_zoom, safe_zoom)
    ctx.translate(-width * 0.5 - sx, -height * 0.5 - sy)

    sgrad = cairo.LinearGradient(0, 0, 0, height * 0.72)
    sgrad.add_color_stop_rgb(0.0, *hex_to_rgb01(sky_top))
    sgrad.add_color_stop_rgb(1.0, *hex_to_rgb01(sky_bot))
    ctx.set_source(sgrad); ctx.rectangle(-60, -60, width + 120, height + 120); ctx.fill()

    scale_f = width / 1280.0

    # Hanging cutout paper stars & moon on thin craft strings!
    moon_x, moon_y = width * 0.78, height * 0.21
    ctx.set_source_rgba(0.95, 0.92, 0.84, 0.25); ctx.set_line_width(1.2)
    ctx.move_to(moon_x, -40); ctx.line_to(moon_x, moon_y - 54 * scale_f); ctx.stroke()
    mg = cairo.RadialGradient(moon_x, moon_y, 16 * scale_f, moon_x, moon_y, 180 * scale_f)
    mg.add_color_stop_rgba(0.0, 1.0, 0.88, 0.56, 0.48)
    mg.add_color_stop_rgba(1.0, 1.0, 0.75, 0.40, 0.0)
    ctx.set_source(mg); ctx.arc(moon_x, moon_y, 180 * scale_f, 0, math.pi * 2); ctx.fill()
    # Layered concentric cardstock moon rings
    ctx.set_source_rgba(0.05, 0.04, 0.08, 0.25)
    ctx.arc(moon_x + 8 * scale_f, moon_y + 10 * scale_f, 62 * scale_f, 0, math.pi * 2); ctx.fill()
    _rgba(ctx, "#fff6dc"); ctx.arc(moon_x, moon_y, 62 * scale_f, 0, math.pi * 2); ctx.fill()
    _rgba(ctx, "#ffd77a"); ctx.arc(moon_x, moon_y, 46 * scale_f, 0, math.pi * 2); ctx.fill()

    for i, (sx_r, sy_r) in enumerate([(0.12, 0.14), (0.28, 0.22), (0.44, 0.11), (0.62, 0.18), (0.91, 0.15)]):
        stx, sty = width * sx_r, height * sy_r + math.sin(t_step * 1.4 + i) * 3.0
        ctx.set_source_rgba(0.95, 0.92, 0.84, 0.20); ctx.set_line_width(1.0)
        ctx.move_to(stx, -30); ctx.line_to(stx, sty - 8 * scale_f); ctx.stroke()
        _rgba(ctx, "#ffe8a3"); ctx.arc(stx, sty, 5.5 * scale_f, 0, math.pi * 2); ctx.fill()

    _paper_cloud(ctx, ((width * 0.22 + t_step * 5.0) % (width + 200)) - 100, height * 0.24, 1.1 * scale_f, "#f2e5d0" if mood == "warm_craft" else "#485c82", -30)
    _paper_cloud(ctx, ((width * 0.58 - t_step * 3.8) % (width + 200)) - 100, height * 0.17, 0.95 * scale_f, "#f7ecdb" if mood == "warm_craft" else "#586d94", -30)

    # Stacked deckle-cut ridges (4 depth planes!)
    _deckle_ridge(ctx, width, height, height * 0.56, 128 * scale_f, 0.0040, px * 0.004 + 0.4, hill1, shadow_dy=18, shadow_alpha=0.22)
    _deckle_ridge(ctx, width, height, height * 0.64, 92 * scale_f, 0.0052, -px * 0.008 + 1.9, hill2, shadow_dy=18, shadow_alpha=0.26)

    # Midground paper cottages & trees
    _paper_cottage(ctx, width * 0.22 - px * 0.3, height * 0.72, 1.05 * scale_f, wall_c, roof_c)
    _paper_cottage(ctx, width * 0.79 - px * 0.3, height * 0.73, 0.92 * scale_f, wall_c, roof_c)
    _deckle_ridge(ctx, width, height, height * 0.72, 46 * scale_f, 0.0065, px * 0.012 + 0.8, hill3, shadow_dy=16, shadow_alpha=0.30)

    _paper_tree(ctx, width * 0.11 - px * 0.42, height * 0.79, 1.10 * scale_f, tree_a, tree_b, t_step)
    _paper_tree(ctx, width * 0.90 - px * 0.42, height * 0.79, 1.02 * scale_f, tree_a, tree_b, t_step)
    _deckle_ridge(ctx, width, height, height * 0.81, 22 * scale_f, 0.008, -px * 0.016, fg, shadow_dy=14, shadow_alpha=0.34)

    # Articulated brass-brad paper puppets!
    ground_y = height * 0.84
    chars: List[str] = scene.get("characters", ["aarav", "maya"]) or ["aarav"]
    speaker = scene.get("speaker", chars[0])
    view_mode = scene.get("view", "three_quarter")
    action = scene.get("action", "walk")
    emotion = scene.get("emotion", "curious")
    prop = scene.get("prop")
    prop_owner = scene.get("prop_owner")
    unit_scale = (height / 470.0) * float(scene.get("char_scale", 1.0))
    n = min(3, len(chars))
    positions = scene.get("positions") or [0.5 + (i - (n - 1) / 2.0) * 0.23 for i in range(n)]

    for i, ch_id in enumerate(chars[:n]):
        spec = cast.get(ch_id, cast.get("aarav", {}))
        px_pos = float(positions[i])
        if action in ("walk", "run") and scene.get("travel", True):
            px_pos += (progress - 0.5) * 0.08 * (1 if i == 0 else -1)
        is_spk = ch_id == speaker
        draw_studio_character(
            ctx,
            width * px_pos,
            ground_y,
            unit_scale,
            spec,
            view=view_mode,
            action=action if (is_spk or action in ("walk", "run")) else "idle",
            t_sec=t_step,
            facing=1 if i == 0 else -1,
            emotion=emotion,
            lip_info=lip_info if is_spk else None,
            prop=prop if (prop and (prop_owner == ch_id or (not prop_owner and i == 0))) else None,
            paper_cut=True,
            shadow_alpha=0.32,
            seed=i,
        )

    # Subtle foreground shadowbox frame mat
    ctx.set_source_rgba(0.05, 0.04, 0.07, 0.42)
    ctx.set_line_width(22 * scale_f)
    ctx.rectangle(0, 0, width, height); ctx.stroke()
    ctx.restore()

    img = _cairo_to_pil(surface)
    img = _apply_paper_texture(img, strength=0.92)
    img = apply_finishing(img, grain=0.025, vignette=0.28, frame_idx=frame_idx)
    if scene.get("card"):
        img = draw_overlay_card(img, scene["card"], "#ffbe55")
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, scene["caption"], {"caption_bg": "#151a28", "accent": "#ffbe55"})
    return img
