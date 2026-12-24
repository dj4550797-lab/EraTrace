"""True pixel-art buffer renderer with nearest-neighbor scaling, dithering, and sprite action FX."""

from __future__ import annotations

import math
from typing import Any, Dict, List

import numpy as np
from PIL import Image, ImageDraw

from ..camera import evaluate_camera
from ..rig import solve_pose
from .base import apply_finishing, draw_overlay_caption, draw_overlay_card, hex_to_rgb


def render_pixel_frame(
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
    px = max(3, min(8, int(sp.get("pixel_size", 6))))
    if min(width, height) < 360:
        px = min(px, 4)
    vw = max(72, width // px)
    vh = max(48, height // px)

    progress = max(0.0, min(1.0, t_local / max(0.05, duration_s)))
    cam = evaluate_camera(scene.get("camera", sp.get("default_camera", "SideTracking")), progress)
    motif = preset.get("motif", "pixel_meadow")

    sky_top = np.array(hex_to_rgb(pal["sky_top"]), dtype=np.float32)
    sky_bot = np.array(hex_to_rgb(pal["sky_bottom"]), dtype=np.float32)
    arr = np.zeros((vh, vw, 3), dtype=np.uint8)

    # Bayer 4x4 ordered dithered sky band
    bayer = np.array([
        [0, 8, 2, 10],
        [12, 4, 14, 6],
        [3, 11, 1, 9],
        [15, 7, 13, 5],
    ], dtype=np.float32) / 16.0 - 0.5
    horizon = int(vh * (0.64 + cam.horizon_offset * 0.2))
    for y in range(min(vh, max(1, horizon))):
        g = y / max(1, horizon - 1)
        band = int(g * 4) / 4.0
        for x in range(vw):
            dith = bayer[y % 4, x % 4] * 0.14
            u = max(0.0, min(1.0, band + (g - band) * 0.5 + dith))
            arr[y, x] = np.clip(sky_top * (1 - u) + sky_bot * u, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGB")
    d = ImageDraw.Draw(img)

    shift_x = int(cam.parallax * vw * 0.4)
    mid_c = hex_to_rgb(pal.get("midground", pal["ground"]))
    gnd_c = hex_to_rgb(pal["ground"])
    acc_c = hex_to_rgb(pal["accent"])
    sec_c = hex_to_rgb(pal.get("secondary", acc_c))
    ink_c = hex_to_rgb(pal["ink"])

    if motif == "pixel_alley":
        # Stars & neon skyline
        rng = np.random.default_rng(7)
        for _ in range(28):
            sx, sy = int(rng.integers(0, vw)), int(rng.integers(0, max(2, horizon // 2)))
            d.point((sx, sy), fill=sec_c if (sx + frame_idx // 6) % 5 == 0 else (240, 240, 255))
        for i in range(12):
            bx = (i * 18 - shift_x // 2) % (vw + 36) - 18
            bh = 20 + (i * 17) % 34
            d.rectangle((bx, horizon - bh, bx + 14, horizon), fill=(26, 22, 46), outline=ink_c)
            for wy in range(horizon - bh + 4, horizon - 3, 6):
                for wx in range(bx + 3, bx + 12, 4):
                    if (wx * 3 + wy * 5) % 7 != 0:
                        wc = acc_c if (wx + wy) % 2 == 0 else sec_c
                        d.rectangle((wx, wy, wx + 1, wy + 2), fill=wc)
        # Neon sign
        nsx = vw // 2 - 12 - shift_x // 3
        d.rectangle((nsx, horizon - 26, nsx + 24, horizon - 18), fill=acc_c, outline=(255, 255, 255))
        # Wet ground & puddles
        d.rectangle((0, horizon, vw, vh), fill=gnd_c)
        for i in range(0, vw, 14):
            rx = (i + shift_x) % vw
            d.line((rx, horizon + 4, rx + 8, horizon + 4), fill=sec_c if i % 28 == 0 else acc_c)
        # Rain pixels
        for i in range(42):
            rx = (i * 19 + frame_idx * 2) % vw
            ry = (i * 13 + frame_idx * 5) % vh
            d.line((rx, ry, rx - 1, ry + 3), fill=(190, 220, 255))
    else:
        # Sun/moon disc
        cx_sun, cy_sun = int(vw * 0.78), int(horizon * 0.34)
        d.ellipse((cx_sun - 7, cy_sun - 7, cx_sun + 7, cy_sun + 7), fill=acc_c)
        # Drifting pixel clouds
        for i in range(4):
            clx = int((i * vw * 0.32 - t_local * 5 - shift_x * 0.3) % (vw + 30)) - 15
            cly = int(horizon * (0.22 + (i % 2) * 0.16))
            d.rectangle((clx, cly, clx + 18, cly + 4), fill=(250, 252, 255))
            d.rectangle((clx + 4, cly - 3, clx + 14, cly), fill=(250, 252, 255))
        # Rolling hills
        for x in range(vw):
            hy = horizon - int(6 + 5 * math.sin((x + shift_x * 0.5) * 0.08))
            d.line((x, hy, x, horizon), fill=mid_c)
        # Ground & stepping tiles
        d.rectangle((0, horizon, vw, vh), fill=gnd_c)
        for y in range(horizon + 2, vh, 5):
            for x in range((y * 3 - shift_x) % 10, vw, 10):
                d.point((x, y), fill=mid_c)
        # Pixel trees
        for i in range(5):
            tx = (i * 34 - shift_x) % (vw + 40) - 16
            d.rectangle((tx + 3, horizon - 10, tx + 5, horizon), fill=(95, 65, 42))
            d.ellipse((tx - 2, horizon - 20, tx + 10, horizon - 8), fill=sec_c, outline=ink_c)

    # Pixel articulated cast sprites (using real IK poses quantized onto pixel grid!)
    chars: List[str] = scene.get("characters", ["aarav"]) or ["aarav"]
    action = scene.get("action", "walk")
    for idx, ch_id in enumerate(chars[:2]):
        spec = cast.get(ch_id, cast.get("aarav", {}))
        offset = (idx - (len(chars[:2]) - 1) / 2.0) * (vw * 0.28)
        cx = int(vw * 0.5 + offset - cam.cx * vw * 0.3)
        cy = int(horizon + vh * 0.12)
        sc = max(0.18, vh / 260.0)
        pose = solve_pose(action, t_local, scale=sc, facing=1 if idx == 0 else -1, lip_open=lip_open, seed=idx)
        skin_c = hex_to_rgb(spec.get("skin", "#e8ba93"))
        top_c = hex_to_rgb(spec.get("top", "#d95d39"))
        bot_c = hex_to_rgb(spec.get("bottom", "#1f3a52"))

        def pt(name: str):
            jx, jy = pose.joints[name]
            return (int(cx + jx), int(cy + jy))

        # Ground shadow
        d.ellipse((cx - 6, cy - 1, cx + 6, cy + 2), fill=(max(0, gnd_c[0] - 40), max(0, gnd_c[1] - 40), max(0, gnd_c[2] - 40)))
        # Legs
        d.line([pt("l_hip"), pt("l_knee"), pt("l_ankle")], fill=bot_c, width=2)
        d.line([pt("r_hip"), pt("r_knee"), pt("r_ankle")], fill=bot_c, width=2)
        # Torso block
        p_ch = pt("chest")
        p_pl = pt("pelvis")
        d.rectangle((p_ch[0] - 4, p_ch[1], p_pl[0] + 4, p_pl[1]), fill=top_c, outline=ink_c)
        # Arms
        d.line([pt("l_shoulder"), pt("l_elbow"), pt("l_wrist")], fill=skin_c, width=2)
        d.line([pt("r_shoulder"), pt("r_elbow"), pt("r_wrist")], fill=skin_c, width=2)
        # Head
        hx, hy = pt("head")
        d.rectangle((hx - 5, hy - 5, hx + 5, hy + 4), fill=skin_c, outline=ink_c)
        d.rectangle((hx - 5, hy - 6, hx + 5, hy - 3), fill=acc_c if spec.get("has_cap") else hex_to_rgb(spec.get("hair", "#222")))
        # Eyes
        d.point((hx - 2, hy - 1), fill=ink_c)
        d.point((hx + 2, hy - 1), fill=ink_c)
        if lip_open > 0.25:
            d.line((hx - 1, hy + 2, hx + 1, hy + 2), fill=ink_c)

    # Floating pixel sparkle / hit FX
    fx_x = int(vw * 0.5 + math.sin(t_local * 4.0) * 14)
    fx_y = int(horizon - 6 - abs(math.cos(t_local * 3.0)) * 10)
    d.line((fx_x - 2, fx_y, fx_x + 2, fx_y), fill=acc_c)
    d.line((fx_x, fx_y - 2, fx_x, fx_y + 2), fill=(255, 255, 255))

    upscaled = img.resize((width, height), Image.Resampling.NEAREST)
    upscaled = apply_finishing(
        upscaled,
        grain=float(sp.get("grain", 0.0)),
        vignette=float(sp.get("vignette", 0.14)),
        scanlines=bool(sp.get("scanlines", False)),
        frame_idx=frame_idx,
    )
    if scene.get("card"):
        upscaled = draw_overlay_card(upscaled, scene["card"], pal["accent"])
    if scene.get("caption"):
        upscaled, _ = draw_overlay_caption(upscaled, scene["caption"], pal)
    return upscaled
