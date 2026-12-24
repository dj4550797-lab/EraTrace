"""Original procedural EraTrace (by Flixora) brand asset generator."""

from __future__ import annotations

import math
import os
from typing import Dict

import cairo
from PIL import Image, ImageDraw

from .renderer.base import get_font
from .renderer.cairo_engine import _cairo_to_pil, _rounded_rect


LOGO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 180" width="640" height="180">
  <defs>
    <linearGradient id="et-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0d1321"/>
      <stop offset="100%" stop-color="#1b263b"/>
    </linearGradient>
    <linearGradient id="et-accent" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ff8c42"/>
      <stop offset="100%" stop-color="#4cc9f0"/>
    </linearGradient>
  </defs>
  <rect width="640" height="180" rx="22" fill="url(#et-bg)"/>
  <!-- Original EraTrace emblem: layered film aperture + timeline trace ribbon -->
  <g transform="translate(36,30)">
    <rect x="0" y="0" width="120" height="120" rx="28" fill="#131c2e" stroke="url(#et-accent)" stroke-width="4"/>
    <path d="M26 78 C44 36, 72 86, 94 42" fill="none" stroke="url(#et-accent)" stroke-width="7" stroke-linecap="round"/>
    <circle cx="26" cy="78" r="6" fill="#ff8c42"/>
    <circle cx="60" cy="61" r="6" fill="#ffd166"/>
    <circle cx="94" cy="42" r="6" fill="#4cc9f0"/>
    <polygon points="50,36 74,48 50,60" fill="#ffffff" opacity="0.16"/>
  </g>
  <text x="186" y="96" font-family="DejaVu Sans, Arial, sans-serif" font-size="60" font-weight="700" fill="#f8fafc" letter-spacing="1.5">EraTrace</text>
  <text x="188" y="130" font-family="DejaVu Sans, Arial, sans-serif" font-size="18" font-weight="600" fill="#7dd3fc" letter-spacing="4">BY FLIXORA  •  OPEN STUDIO SKILL</text>
</svg>
"""


def _draw_emblem(ctx: cairo.Context, x: float, y: float, size: float) -> None:
    grad = cairo.LinearGradient(x, y, x + size, y + size)
    grad.add_color_stop_rgb(0.0, 1.0, 0.55, 0.26)
    grad.add_color_stop_rgb(1.0, 0.30, 0.79, 0.94)

    _rounded_rect(ctx, x, y, size, size, size * 0.24)
    ctx.set_source_rgb(0.075, 0.11, 0.18)
    ctx.fill_preserve()
    ctx.set_source(grad)
    ctx.set_line_width(max(3.0, size * 0.036))
    ctx.stroke()

    # Subtle play aperture behind ribbon
    ctx.move_to(x + size * 0.42, y + size * 0.31)
    ctx.line_to(x + size * 0.64, y + size * 0.44)
    ctx.line_to(x + size * 0.42, y + size * 0.57)
    ctx.close_path()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.14)
    ctx.fill()

    # Timeline trace wave ribbon
    p0 = (x + size * 0.22, y + size * 0.66)
    c1 = (x + size * 0.38, y + size * 0.28)
    c2 = (x + size * 0.60, y + size * 0.74)
    p3 = (x + size * 0.78, y + size * 0.34)
    ctx.move_to(*p0)
    ctx.curve_to(*c1, *c2, *p3)
    ctx.set_source(grad)
    ctx.set_line_width(max(4.0, size * 0.062))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()

    for (px, py), col in [
        (p0, (1.0, 0.55, 0.26)),
        ((x + size * 0.50, y + size * 0.51), (1.0, 0.82, 0.40)),
        (p3, (0.30, 0.79, 0.94)),
    ]:
        ctx.arc(px, py, size * 0.056, 0, math.pi * 2)
        ctx.set_source_rgb(*col)
        ctx.fill()


def generate_brand_assets(out_dir: str) -> Dict[str, str]:
    """Generate original EraTrace SVG logo, PNG logo, 512px icon, and 1280x640 GitHub banner."""
    os.makedirs(out_dir, exist_ok=True)
    svg_path = os.path.join(out_dir, "eratrace-logo.svg")
    with open(svg_path, "w", encoding="utf-8") as fh:
        fh.write(LOGO_SVG)

    # 1. Square studio icon (512x512)
    icon_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 512, 512)
    ictx = cairo.Context(icon_surf)
    bg = cairo.LinearGradient(0, 0, 512, 512)
    bg.add_color_stop_rgb(0.0, 0.045, 0.07, 0.13)
    bg.add_color_stop_rgb(1.0, 0.10, 0.15, 0.25)
    ictx.set_source(bg)
    _rounded_rect(ictx, 0, 0, 512, 512, 92)
    ictx.fill()
    _draw_emblem(ictx, 76, 76, 360)
    icon_path = os.path.join(out_dir, "icon.png")
    _cairo_to_pil(icon_surf).save(icon_path)

    # 2. Horizontal logo PNG (960x270)
    lw, lh = 960, 270
    lsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, lw, lh)
    lctx = cairo.Context(lsurf)
    lbg = cairo.LinearGradient(0, 0, lw, lh)
    lbg.add_color_stop_rgb(0.0, 0.05, 0.075, 0.135)
    lbg.add_color_stop_rgb(1.0, 0.105, 0.15, 0.24)
    lctx.set_source(lbg)
    _rounded_rect(lctx, 0, 0, lw, lh, 34)
    lctx.fill()
    _draw_emblem(lctx, 56, 46, 178)
    logo_img = _cairo_to_pil(lsurf)
    ld = ImageDraw.Draw(logo_img)
    ld.text((280, 68), "EraTrace", font=get_font("sans_bold", 96), fill=(248, 250, 252))
    ld.text((284, 178), "BY FLIXORA  •  OPEN STUDIO SKILL", font=get_font("mono", 22), fill=(125, 211, 252))
    logo_png = os.path.join(out_dir, "eratrace-logo.png")
    logo_img.save(logo_png)

    # 3. GitHub hero banner (1280x640)
    bw, bh = 1280, 640
    bsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, bw, bh)
    bctx = cairo.Context(bsurf)
    bbg = cairo.LinearGradient(0, 0, bw, bh)
    bbg.add_color_stop_rgb(0.0, 0.04, 0.065, 0.12)
    bbg.add_color_stop_rgb(0.55, 0.08, 0.125, 0.22)
    bbg.add_color_stop_rgb(1.0, 0.05, 0.09, 0.16)
    bctx.set_source(bbg)
    bctx.rectangle(0, 0, bw, bh)
    bctx.fill()

    # Subtle studio timeline grid & ambient glow arcs
    bctx.set_source_rgba(0.30, 0.79, 0.94, 0.06)
    bctx.set_line_width(1.2)
    for gx in range(0, bw, 64):
        bctx.move_to(gx, 0); bctx.line_to(gx, bh); bctx.stroke()
    for gy in range(0, bh, 64):
        bctx.move_to(0, gy); bctx.line_to(bw, gy); bctx.stroke()

    g1 = cairo.RadialGradient(bw * 0.84, bh * 0.22, 10, bw * 0.84, bh * 0.22, 320)
    g1.add_color_stop_rgba(0.0, 1.0, 0.55, 0.26, 0.22)
    g1.add_color_stop_rgba(1.0, 1.0, 0.55, 0.26, 0.0)
    bctx.set_source(g1)
    bctx.rectangle(0, 0, bw, bh); bctx.fill()

    g2 = cairo.RadialGradient(bw * 0.74, bh * 0.78, 10, bw * 0.74, bh * 0.78, 360)
    g2.add_color_stop_rgba(0.0, 0.30, 0.79, 0.94, 0.20)
    g2.add_color_stop_rgba(1.0, 0.30, 0.79, 0.94, 0.0)
    bctx.set_source(g2)
    bctx.rectangle(0, 0, bw, bh); bctx.fill()

    # Decorative multi-track film timeline ribbon across lower edge
    for idx, (col, amp, ph) in enumerate([
        ((1.0, 0.55, 0.26, 0.34), 22, 0.0),
        ((0.30, 0.79, 0.94, 0.30), 28, 1.4),
        ((1.0, 0.82, 0.40, 0.24), 16, 2.7),
    ]):
        bctx.set_source_rgba(*col)
        bctx.set_line_width(3.2)
        for x in range(0, bw + 16, 16):
            yy = bh - 76 + math.sin(x * 0.0085 + ph) * amp + idx * 14
            if x == 0: bctx.move_to(x, yy)
            else: bctx.line_to(x, yy)
        bctx.stroke()

    _draw_emblem(bctx, 96, 152, 232)

    banner_img = _cairo_to_pil(bsurf)
    bd = ImageDraw.Draw(banner_img, "RGBA")
    bd.text((382, 162), "EraTrace", font=get_font("sans_bold", 118), fill=(248, 250, 252))
    bd.text((388, 298), "Universal Open-Source AI Video Production Skill", font=get_font("sans_regular", 34), fill=(203, 213, 225))
    bd.text((388, 352), "BY FLIXORA  •  STRICT FREE LOCAL CPU ENGINE  •  MIT", font=get_font("mono", 22), fill=(125, 211, 252))

    # Crisp factual capability chips (no fake stars or download stats!)
    chips = ["19 Visual Categories", "24 Camera Moves", "2-Bone IK Rigs", "Zero Paid APIs"]
    cx = 388
    fchip = get_font("mono", 18)
    for ch in chips:
        bb = bd.textbbox((0, 0), ch, font=fchip)
        tw = bb[2] - bb[0]
        bd.rounded_rectangle((cx, 412, cx + tw + 28, 452), radius=20, fill=(22, 33, 52, 220), outline=(76, 201, 240, 170), width=2)
        bd.text((cx + 14, 421), ch, font=fchip, fill=(240, 246, 255))
        cx += tw + 42

    banner_path = os.path.join(out_dir, "eratrace-banner.png")
    banner_img.save(banner_path)

    return {"logo_svg": svg_path, "logo_png": logo_png, "icon_png": icon_path, "banner_png": banner_path}
