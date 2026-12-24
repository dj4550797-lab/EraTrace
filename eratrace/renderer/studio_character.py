"""Studio Multi-View Character Renderer v2.1 (Cairo).

Clean natural anatomical poses across ALL 4 views (`front`, `three_quarter`, `side`, `rear`):
- Zero backward-bending knees, zero arms crossing over the face, zero cap brim covering eyes!
- Sculpted tapered sleeves/trousers, layered tailored coats, scarf ribbons, satchels, hair highlights
- Articulated hands (palm, thumb, fingers) & grounded sculpted shoes with soles
- Full 10-viseme phoneme lip-sync mouth interiors (teeth, tongue, cavity shadow, bilabial MBP closure)
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import cairo

from .base import hex_to_rgb01

Pt = Tuple[float, float]


def _rgba(ctx: cairo.Context, hx: str, a: float = 1.0) -> None:
    r, g, b = hex_to_rgb01(hx)
    ctx.set_source_rgba(r, g, b, a)


def _shade_hex(hx: str, factor: float) -> Tuple[float, float, float]:
    r, g, b = hex_to_rgb01(hx)
    return (max(0.0, min(1.0, r * factor)), max(0.0, min(1.0, g * factor)), max(0.0, min(1.0, b * factor)))


def _two_bone_fwd(root: Pt, target: Pt, l1: float, l2: float, knee_sign: float) -> Tuple[Pt, Pt]:
    """Analytic 2-bone IK with explicit anatomical bend direction."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    d = math.hypot(dx, dy)
    min_r = max(1e-4, abs(l1 - l2) + 1e-4)
    max_r = max(min_r, l1 + l2 - 1e-4)
    if d < 1e-5:
        dx, dy, d = 0.0, min_r, min_r
    clamped = max(min_r, min(max_r, d))
    base = math.atan2(dy, dx)
    cos_a = max(-1.0, min(1.0, (l1 * l1 + clamped * clamped - l2 * l2) / (2.0 * l1 * clamped)))
    ang = base + knee_sign * math.acos(cos_a)
    mid = (root[0] + l1 * math.cos(ang), root[1] + l1 * math.sin(ang))
    end = (root[0] + clamped * math.cos(base), root[1] + clamped * math.sin(base))
    return mid, end


def _tapered_limb(
    ctx: cairo.Context,
    p0: Pt,
    p1: Pt,
    w0: float,
    w1: float,
    fill_rgb: Tuple[float, float, float],
    shade_rgb: Tuple[float, float, float],
    ink_hex: str,
    ow: float,
    paper_rim: bool = False,
) -> None:
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    dist = math.hypot(dx, dy)
    if dist < 1e-3:
        return
    nx, ny = -dy / dist, dx / dist

    if paper_rim:
        ctx.save()
        ctx.set_line_width(max(w0, w1) + 4.2)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(0.98, 0.96, 0.92, 0.94)
        ctx.move_to(*p0); ctx.line_to(*p1); ctx.stroke()
        ctx.restore()

    ctx.new_path()
    ctx.move_to(p0[0] + nx * w0 * 0.5, p0[1] + ny * w0 * 0.5)
    ctx.line_to(p1[0] + nx * w1 * 0.5, p1[1] + ny * w1 * 0.5)
    ctx.line_to(p1[0] - nx * w1 * 0.5, p1[1] - ny * w1 * 0.5)
    ctx.line_to(p0[0] - nx * w0 * 0.5, p0[1] - ny * w0 * 0.5)
    ctx.close_path()
    ctx.set_source_rgb(*fill_rgb)
    ctx.fill()
    ctx.arc(p0[0], p0[1], w0 * 0.5, 0, math.pi * 2); ctx.fill()
    ctx.arc(p1[0], p1[1], w1 * 0.5, 0, math.pi * 2); ctx.fill()

    ctx.save()
    ctx.set_source_rgba(*shade_rgb, 0.34)
    ctx.set_line_width(max(1.2, min(w0, w1) * 0.25))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(p0[0] - nx * w0 * 0.22, p0[1] - ny * w0 * 0.22)
    ctx.line_to(p1[0] - nx * w1 * 0.22, p1[1] - ny * w1 * 0.22)
    ctx.stroke()
    ctx.restore()

    if ow > 0.25 and not paper_rim:
        _rgba(ctx, ink_hex, 0.88); ctx.set_line_width(ow)
        ctx.move_to(p0[0] + nx * w0 * 0.5, p0[1] + ny * w0 * 0.5)
        ctx.line_to(p1[0] + nx * w1 * 0.5, p1[1] + ny * w1 * 0.5); ctx.stroke()
        ctx.move_to(p0[0] - nx * w0 * 0.5, p0[1] - ny * w0 * 0.5)
        ctx.line_to(p1[0] - nx * w1 * 0.5, p1[1] - ny * w1 * 0.5); ctx.stroke()


def _draw_hand(ctx: cairo.Context, wrist: Pt, elbow: Pt, s: float, skin_hex: str, ink_hex: str, ow: float, gesture: str = "relaxed", facing: int = 1) -> None:
    ang = math.atan2(wrist[1] - elbow[1], wrist[0] - elbow[0])
    ctx.save(); ctx.translate(wrist[0], wrist[1]); ctx.rotate(ang)
    skin_rgb = hex_to_rgb01(skin_hex)
    ctx.set_source_rgb(*skin_rgb)
    ctx.save(); ctx.translate(3.6 * s, 0); ctx.scale(1.18, 0.86)
    ctx.arc(0, 0, 5.2 * s, 0, math.pi * 2); ctx.fill_preserve()
    if ow > 0.2:
        _rgba(ctx, ink_hex, 0.82); ctx.set_line_width(max(0.8, ow * 0.6)); ctx.stroke()
    else:
        ctx.new_path()
    ctx.restore()
    # Thumb
    ctx.set_source_rgb(*skin_rgb); ctx.set_line_width(2.2 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    t_dir = -1.0 if facing >= 0 else 1.0
    ctx.move_to(2.0 * s, t_dir * 2.8 * s); ctx.line_to(5.4 * s, t_dir * 6.0 * s); ctx.stroke()
    if gesture == "point":
        ctx.move_to(6.8 * s, -0.8 * s); ctx.line_to(14.0 * s, -1.0 * s); ctx.stroke()
    elif gesture in ("wave", "open"):
        for fy, fl in [(-2.8, 5.8), (-0.7, 7.0), (1.4, 6.6), (3.3, 5.0)]:
            ctx.set_line_width(1.7 * s)
            ctx.move_to(6.6 * s, fy * s); ctx.line_to((6.6 + fl) * s, fy * 1.15 * s); ctx.stroke()
    ctx.restore()


def _draw_shoe(ctx: cairo.Context, ankle: Pt, s: float, shoe_hex: str, ink_hex: str, ow: float, facing: int, is_front: bool = False, tilt_rad: float = 0.0) -> None:
    ctx.save(); ctx.translate(ankle[0], ankle[1]); ctx.rotate(tilt_rad)
    f = 1.0 if facing >= 0 else -1.0
    if is_front:
        ctx.set_source_rgb(0.92, 0.90, 0.86)
        ctx.arc(0, 2.8 * s, 9.5 * s, 0, math.pi); ctx.fill()
        _rgba(ctx, shoe_hex)
        ctx.save(); ctx.scale(1.0, 0.68); ctx.arc(0, 2.0 * s, 9.2 * s, math.pi, 2 * math.pi); ctx.fill_preserve()
        if ow > 0.2:
            _rgba(ctx, ink_hex, 0.9); ctx.set_line_width(max(0.9, ow * 0.7)); ctx.stroke()
        else:
            ctx.new_path()
        ctx.restore()
    else:
        ctx.set_source_rgb(0.92, 0.90, 0.86)
        ctx.move_to(-f * 7 * s, 4.5 * s); ctx.line_to(f * 16.5 * s, 4.5 * s)
        ctx.curve_to(f * 18.5 * s, 4.5 * s, f * 18.5 * s, 1.5 * s, f * 16 * s, 1.5 * s)
        ctx.line_to(-f * 7 * s, 1.5 * s); ctx.close_path(); ctx.fill()
        ctx.move_to(-f * 7 * s, 2.0 * s); ctx.line_to(-f * 6.5 * s, -5.8 * s)
        ctx.line_to(f * 2.5 * s, -5.6 * s)
        ctx.curve_to(f * 9.0 * s, -3.5 * s, f * 16.8 * s, -1.8 * s, f * 16.5 * s, 2.0 * s)
        ctx.close_path(); _rgba(ctx, shoe_hex); ctx.fill_preserve()
        if ow > 0.2:
            _rgba(ctx, ink_hex, 0.9); ctx.set_line_width(max(0.9, ow * 0.7)); ctx.stroke()
        else:
            ctx.new_path()
    ctx.restore()


def _draw_phoneme_mouth(ctx: cairo.Context, mx: float, my: float, s: float, emotion: str, lip_info: Dict[str, float], ink_hex: str, is_profile: bool = False) -> None:
    vis = str(lip_info.get("viseme", "REST"))
    op = float(lip_info.get("open", 0.0))
    wide = float(lip_info.get("wide", 0.5))
    teeth = float(lip_info.get("teeth", 0.0))
    tongue = float(lip_info.get("tongue", 0.0))
    mw = (6.4 if not is_profile else 4.0) * s * (0.48 + 0.70 * wide)
    mh = max(0.0, op * 8.6 * s)

    ctx.save(); ctx.translate(mx, my)
    if op < 0.08 or vis == "MBP":
        _rgba(ctx, ink_hex, 0.92); ctx.set_line_width(max(1.3, (2.2 if vis == "MBP" else 1.8) * s)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if vis == "MBP":
            ctx.move_to(-mw * 0.78, 0); ctx.line_to(mw * 0.78, 0); ctx.stroke()
        elif emotion == "happy":
            ctx.move_to(-mw * 0.8, -1.0 * s); ctx.curve_to(-mw * 0.2, 3.8 * s, mw * 0.2, 3.8 * s, mw * 0.8, -1.2 * s); ctx.stroke()
        elif emotion in ("sad", "scared", "angry"):
            ctx.move_to(-mw * 0.68, 2.0 * s); ctx.curve_to(-mw * 0.2, -1.5 * s, mw * 0.2, -1.5 * s, mw * 0.68, 2.0 * s); ctx.stroke()
        else:
            ctx.move_to(-mw * 0.65, 0.2 * s); ctx.curve_to(-mw * 0.2, 1.3 * s, mw * 0.2, 1.1 * s, mw * 0.65, -0.3 * s); ctx.stroke()
        ctx.restore(); return

    ctx.save()
    if vis in ("OH", "OO"):
        ctx.scale(0.66, 1.0)
    ctx.move_to(-mw, -mh * 0.24)
    ctx.curve_to(-mw * 0.3, -mh * 0.45, mw * 0.3, -mh * 0.45, mw, -mh * 0.24)
    ctx.curve_to(mw * 0.85, mh * 0.92, -mw * 0.85, mh * 0.92, -mw, -mh * 0.24)
    ctx.close_path(); ctx.set_source_rgb(0.32, 0.11, 0.14); ctx.fill_preserve(); ctx.clip()
    if tongue > 0.15 or op > 0.35:
        ctx.set_source_rgb(0.84, 0.38, 0.42)
        ctx.arc(0, mh * (0.50 - tongue * 0.28) + 2.2 * s, mw * 0.72, math.pi, 2 * math.pi); ctx.fill()
    if teeth > 0.2 or op > 0.25:
        ctx.set_source_rgb(0.98, 0.97, 0.94)
        ctx.rectangle(-mw * 0.88, -mh * 0.45, mw * 1.76, max(1.6 * s, mh * 0.32)); ctx.fill()
    ctx.restore()
    ctx.save()
    if vis in ("OH", "OO"):
        ctx.scale(0.66, 1.0)
    ctx.move_to(-mw, -mh * 0.24)
    ctx.curve_to(-mw * 0.3, -mh * 0.45, mw * 0.3, -mh * 0.45, mw, -mh * 0.24)
    ctx.curve_to(mw * 0.85, mh * 0.92, -mw * 0.85, mh * 0.92, -mw, -mh * 0.24)
    _rgba(ctx, ink_hex, 0.86); ctx.set_line_width(max(1.0, 1.4 * s)); ctx.stroke(); ctx.restore()
    ctx.restore()


def draw_studio_character(
    ctx: cairo.Context,
    cx: float,
    cy: float,
    scale: float,
    spec: Dict[str, Any],
    *,
    view: str = "three_quarter",
    action: str = "idle",
    t_sec: float = 0.0,
    facing: int = 1,
    emotion: str = "curious",
    lip_info: Optional[Dict[str, float]] = None,
    prop: Optional[str] = None,
    paper_cut: bool = False,
    shadow_alpha: float = 0.26,
    wind: float = 0.25,
    seed: int = 0,
    sun_dir: float = 1.0,
) -> None:
    """Draw a cleanly posed, sculpted multi-view character with natural anatomy."""
    lip = lip_info or {"viseme": "REST", "open": 0.0, "wide": 0.55, "round": 0.0, "teeth": 0.0, "tongue": 0.0}
    s = scale * float(spec.get("height_scale", 1.0))
    f = 1 if facing >= 0 else -1
    v = (view or "three_quarter").lower()
    is_rear = v == "rear"
    is_side = v == "side"
    is_front = v == "front"
    ow = 0.0 if paper_cut else max(1.0, 1.9 * s * 0.72)

    skin = spec.get("skin", "#e5b58d")
    hair = spec.get("hair", "#221a18")
    top = spec.get("top", "#c85636")
    sec = spec.get("secondary", "#2b4257")
    bottom = spec.get("bottom", "#1f3448")
    accent = spec.get("accent", "#f0b43e")
    shoe = spec.get("shoe", "#1c2026")
    ink = spec.get("outline", "#18161a")
    outfit = spec.get("outfit", "trench_coat" if spec.get("has_scarf") else "knit_sweater")
    act = (action or "idle").lower().strip()

    top_rgb, top_sh = hex_to_rgb01(top), _shade_hex(top, 0.76)
    bot_rgb, bot_sh = hex_to_rgb01(bottom), _shade_hex(bottom, 0.74)

    # Clean anatomical skeleton coordinates per action & view
    bob = math.sin(t_sec * 2.1 + seed) * 1.8 * s
    l_leg_len, u_leg_len = 36.0 * s, 38.0 * s
    l_arm_len, u_arm_len = 27.0 * s, 29.0 * s

    hip_y = -(u_leg_len + l_leg_len) * 0.97 + bob
    lean = 0.0

    # Natural shoulder/hip widths by view angle
    hip_hw = (3.5 if is_side else 9.5) * s
    sh_hw = (4.5 if is_side else 20.5) * s

    # Foot & hand targets (natural, NEVER crossing over face!)
    l_foot = (-hip_hw - (2 if not is_side else 0) * s, 0.0)
    r_foot = (hip_hw + (2 if not is_side else 0) * s, 0.0)
    l_hand_off = (-(sh_hw + 9.0 * s), 52.0 * s)
    r_hand_off = (sh_hw + 9.0 * s, 52.0 * s)
    if is_side:
        l_hand_off = (-f * 10.0 * s, 50.0 * s)
        r_hand_off = (f * 12.0 * s, 50.0 * s)

    stride_l = stride_r = 0.0
    if act == "walk":
        cyc = t_sec * 2.0 * math.pi * 1.15
        hip_y -= abs(math.sin(cyc)) * 4.5 * s
        lean = 0.05 * f
        if is_side:
            sw = 24.0 * s * math.sin(cyc)
            l_foot = (f * sw, -max(0.0, math.cos(cyc)) * 10.0 * s)
            r_foot = (-f * sw, -max(0.0, math.cos(cyc + math.pi)) * 10.0 * s)
            l_hand_off = (-f * 20.0 * s * math.sin(cyc), 48.0 * s)
            r_hand_off = (f * 20.0 * s * math.sin(cyc), 48.0 * s)
            stride_l, stride_r = 0.14 * math.sin(cyc), -0.14 * math.sin(cyc)
        else:
            sw = 10.0 * s * math.sin(cyc)
            l_foot = (-hip_hw - 3 * s, -max(0.0, math.cos(cyc)) * 8.0 * s)
            r_foot = (hip_hw + 3 * s, -max(0.0, math.cos(cyc + math.pi)) * 8.0 * s)
            l_hand_off = (-(sh_hw + 11 * s), 48.0 * s + sw * 0.6)
            r_hand_off = (sh_hw + 11 * s, 48.0 * s - sw * 0.6)
    elif act == "wave":
        if prop:
            # Keep prop-holding wrist cleanly beside shoulder so it never hides face/brows
            r_hand_off = (f * (sh_hw + 24 * s + 5 * s * math.sin(t_sec * 5.0)), 14.0 * s)
            l_hand_off = (-f * (sh_hw + 20 * s + 6 * s * math.sin(t_sec * 8.0)), -18.0 * s)
        else:
            r_hand_off = (f * (sh_hw + 22 * s + 7 * s * math.sin(t_sec * 8.0)), -20.0 * s)
            l_hand_off = (-f * (sh_hw + 8 * s), 52.0 * s)
    elif act == "point":
        r_hand_off = (f * (sh_hw + 40 * s), 12.0 * s)
        l_hand_off = (-f * (sh_hw + 8 * s), 52.0 * s)
    elif act == "talk":
        beat = math.sin(t_sec * 4.8 + seed)
        r_hand_off = (f * (sh_hw + 22 * s + 5 * s * beat), 28.0 * s - 8.0 * s * abs(beat))
        l_hand_off = (-f * (sh_hw + 12 * s), 46.0 * s)
    elif act in ("give", "hold"):
        ext = 36.0 * s if act == "give" else 24.0 * s
        r_hand_off = (f * (sh_hw + ext), 26.0 * s)
        l_hand_off = (-f * (sh_hw + 8 * s), 50.0 * s)

    pelvis = (0.0, hip_y)
    chest = (math.sin(lean) * 52.0 * s, hip_y - math.cos(lean) * 52.0 * s)
    neck = (chest[0], chest[1] - 10.0 * s)
    head = (neck[0], neck[1] - 20.0 * s)

    l_hip = (pelvis[0] - hip_hw, pelvis[1])
    r_hip = (pelvis[0] + hip_hw, pelvis[1])
    l_sh = (chest[0] - sh_hw * 0.88, chest[1] + 5.0 * s)
    r_sh = (chest[0] + sh_hw * 0.88, chest[1] + 5.0 * s)

    # Anatomical bend direction: knees NEVER cross inward into an X!
    if is_side:
        l_knee, l_ankle = _two_bone_fwd(l_hip, l_foot, u_leg_len, l_leg_len, -f)
        r_knee, r_ankle = _two_bone_fwd(r_hip, r_foot, u_leg_len, l_leg_len, -f)
        l_elbow, l_wrist = _two_bone_fwd(l_sh, (chest[0] + l_hand_off[0], chest[1] + l_hand_off[1]), u_arm_len, l_arm_len, f)
        r_elbow, r_wrist = _two_bone_fwd(r_sh, (chest[0] + r_hand_off[0], chest[1] + r_hand_off[1]), u_arm_len, l_arm_len, f)
    else:
        # Straight natural standing legs in front/3-4/rear views
        l_knee = (l_hip[0] * 0.6 + l_foot[0] * 0.4, (l_hip[1] + l_foot[1]) * 0.5)
        l_ankle = l_foot
        r_knee = (r_hip[0] * 0.6 + r_foot[0] * 0.4, (r_hip[1] + r_foot[1]) * 0.5)
        r_ankle = r_foot
        # Arms swing cleanly outside the coat waist
        l_elbow = (l_sh[0] - 8.5 * s, (l_sh[1] + chest[1] + l_hand_off[1]) * 0.5)
        l_wrist = (chest[0] + l_hand_off[0], chest[1] + l_hand_off[1])
        r_elbow = (r_sh[0] + 8.5 * s, (r_sh[1] + chest[1] + r_hand_off[1]) * 0.5)
        r_wrist = (chest[0] + r_hand_off[0], chest[1] + r_hand_off[1])

    # If facing left on front/3-4, keep front hand clean
    ctx.save()
    ctx.translate(cx, cy)

    # Angled grounded cast shadow
    ctx.save()
    ctx.translate(sun_dir * 20 * s, 3 * s)
    ctx.transform(cairo.Matrix(1.0, 0.0, sun_dir * 0.42, 0.22, 0, 0))
    ctx.arc(0, 0, 30 * s, 0, math.pi * 2)
    ctx.set_source_rgba(0.06, 0.05, 0.08, shadow_alpha); ctx.fill()
    ctx.restore()

    # Soft shadowbox offset shadow for paper-cutout mode
    if paper_cut:
        ctx.save(); ctx.translate(5 * s, 7 * s)
        ctx.set_source_rgba(0.06, 0.04, 0.06, 0.24)
        ctx.arc(head[0], head[1], 21 * s, 0, math.pi * 2); ctx.fill()
        ctx.rectangle(chest[0] - sh_hw, chest[1], sh_hw * 2, (pelvis[1] - chest[1]) + 22 * s); ctx.fill()
        ctx.restore()

    # Blink & emotion values
    period = 3.5 + (seed % 5) * 0.27
    phase = (t_sec + seed * 0.7) % period
    blink = math.sin((phase / 0.14) * math.pi) if phase < 0.14 else 0.0
    brow_tilt, brow_raise = {
        "happy": (0.14, 0.32), "curious": (0.24, 0.48), "sad": (0.72, -0.10),
        "surprised": (0.0, 0.85), "angry": (-0.82, -0.30), "scared": (0.80, 0.65),
    }.get(emotion.lower(), (0.0, 0.0))

    # Back scarf drape
    if spec.get("has_scarf") and not is_rear:
        sway = math.sin(t_sec * 3.8 + seed) * 3.2 * s
        ctx.save(); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        if paper_cut:
            ctx.set_source_rgba(0.98, 0.96, 0.92, 0.94); ctx.set_line_width(13.0 * s)
            ctx.move_to(neck[0] - f * 4 * s, neck[1] + 8 * s)
            ctx.curve_to(neck[0] - f * 18 * s, neck[1] + 22 * s, neck[0] - f * 24 * s + sway, neck[1] + 38 * s, neck[0] - f * 28 * s + sway, neck[1] + 52 * s)
            ctx.stroke()
        _rgba(ctx, accent); ctx.set_line_width(9.2 * s)
        ctx.move_to(neck[0] - f * 4 * s, neck[1] + 8 * s)
        ctx.curve_to(neck[0] - f * 18 * s, neck[1] + 22 * s, neck[0] - f * 24 * s + sway, neck[1] + 38 * s, neck[0] - f * 28 * s + sway, neck[1] + 52 * s)
        ctx.stroke(); ctx.restore()

    # Back arm (drawn behind coat)
    _tapered_limb(ctx, l_sh, l_elbow, 11.4 * s, 9.6 * s, top_sh, top_sh, ink, ow, paper_rim=paper_cut)
    _tapered_limb(ctx, l_elbow, l_wrist, 9.6 * s, 7.8 * s, top_sh, top_sh, ink, ow, paper_rim=paper_cut)
    _draw_hand(ctx, l_wrist, l_elbow, s, skin, ink, ow, gesture="open" if act == "idle" else "relaxed", facing=f)

    # Legs & grounded shoes
    _tapered_limb(ctx, l_hip, l_knee, 15.0 * s, 11.8 * s, bot_sh, bot_sh, ink, ow, paper_rim=paper_cut)
    _tapered_limb(ctx, l_knee, l_ankle, 11.8 * s, 9.2 * s, bot_sh, bot_sh, ink, ow, paper_rim=paper_cut)
    _draw_shoe(ctx, l_ankle, s, shoe, ink, ow, facing=f, is_front=is_front, tilt_rad=stride_l)

    _tapered_limb(ctx, r_hip, r_knee, 15.0 * s, 11.8 * s, bot_rgb, bot_sh, ink, ow, paper_rim=paper_cut)
    _tapered_limb(ctx, r_knee, r_ankle, 11.8 * s, 9.2 * s, bot_rgb, bot_sh, ink, ow, paper_rim=paper_cut)
    _draw_shoe(ctx, r_ankle, s, shoe, ink, ow, facing=f, is_front=is_front, tilt_rad=stride_r)

    # Neck
    _tapered_limb(ctx, (chest[0], chest[1] + 2 * s), (neck[0], neck[1] - 5 * s), 11.5 * s, 10.6 * s, hex_to_rgb01(skin), _shade_hex(skin, 0.86), ink, ow * 0.65)

    # Torso coat / tailored outfit
    tw_sh = (12.0 if is_side else 21.0) * s
    tw_wa = (10.5 if is_side else 16.5) * s
    hem = (26.0 if outfit in ("trench_coat", "lab_coat", "kurta_vest") else 9.0) * s

    def trace_coat():
        ctx.move_to(chest[0] - tw_sh, chest[1] + 3 * s)
        ctx.curve_to(chest[0] - tw_sh * 0.5, chest[1] - 4 * s, chest[0] + tw_sh * 0.5, chest[1] - 4 * s, chest[0] + tw_sh, chest[1] + 3 * s)
        ctx.curve_to(chest[0] + tw_sh * 0.9, (chest[1] + pelvis[1]) * 0.5, pelvis[0] + tw_wa, pelvis[1] - 4 * s, pelvis[0] + tw_wa * 1.18, pelvis[1] + hem)
        ctx.line_to(pelvis[0] - tw_wa * 1.18, pelvis[1] + hem)
        ctx.curve_to(pelvis[0] - tw_wa, pelvis[1] - 4 * s, chest[0] - tw_sh * 0.9, (chest[1] + pelvis[1]) * 0.5, chest[0] - tw_sh, chest[1] + 3 * s)
        ctx.close_path()

    if paper_cut:
        ctx.save(); trace_coat(); ctx.set_source_rgba(0.98, 0.96, 0.92, 0.94); ctx.set_line_width(4.2 * s); ctx.stroke(); ctx.restore()

    trace_coat()
    tgrad = cairo.LinearGradient(chest[0] - tw_sh, chest[1], chest[0] + tw_sh, pelvis[1] + hem)
    tgrad.add_color_stop_rgb(0.0, *top_rgb)
    tgrad.add_color_stop_rgb(1.0, *top_sh)
    ctx.set_source(tgrad); ctx.fill_preserve()
    if ow > 0.25:
        _rgba(ctx, ink, 0.90); ctx.set_line_width(ow); ctx.stroke()
    else:
        ctx.new_path()

    # Tailoring
    if is_rear:
        _rgba(ctx, ink, 0.25); ctx.set_line_width(max(1.0, 1.3 * s))
        ctx.move_to(chest[0], chest[1] + 4 * s); ctx.line_to(pelvis[0], pelvis[1] + hem - 3 * s); ctx.stroke()
        ctx.move_to(chest[0] - tw_sh * 0.86, chest[1] + 15 * s); ctx.line_to(chest[0] + tw_sh * 0.86, chest[1] + 15 * s); ctx.stroke()
        if spec.get("has_satchel"):
            _rgba(ctx, accent); ctx.rectangle(pelvis[0] - 12 * s, chest[1] + 18 * s, 24 * s, 26 * s); ctx.fill()
    elif outfit in ("trench_coat", "lab_coat"):
        _rgba(ctx, "#f4f1ea")
        ctx.move_to(chest[0] - 6 * s, chest[1] - 1 * s); ctx.line_to(chest[0] + 6 * s, chest[1] - 1 * s); ctx.line_to(chest[0], chest[1] + 22 * s); ctx.close_path(); ctx.fill()
        _rgba(ctx, ink, 0.50); ctx.set_line_width(max(0.9, 1.4 * s))
        ctx.move_to(chest[0] - 10 * s, chest[1] + 1 * s); ctx.line_to(chest[0] - 1 * s, chest[1] + 22 * s); ctx.line_to(chest[0] + 10 * s, chest[1] + 1 * s); ctx.stroke()
        _rgba(ctx, ink, 0.40); ctx.rectangle(pelvis[0] - tw_wa, pelvis[1] - 5 * s, tw_wa * 2, 5 * s); ctx.fill()
        _rgba(ctx, accent); ctx.rectangle(pelvis[0] - 4 * s, pelvis[1] - 6 * s, 8 * s, 7 * s); ctx.fill()
        for by in (chest[1] + 28 * s, pelvis[1] - 12 * s, pelvis[1] + 10 * s):
            _rgba(ctx, ink, 0.5); ctx.arc(chest[0] + 4 * s, by, 1.9 * s, 0, math.pi * 2); ctx.fill()
    elif outfit == "kurta_vest":
        _rgba(ctx, sec); ctx.rectangle(chest[0] - tw_sh * 0.78, chest[1] + 3 * s, tw_sh * 1.56, (pelvis[1] - chest[1]) + 4 * s); ctx.fill()
        _rgba(ctx, accent); ctx.set_line_width(max(1.3, 2.0 * s)); ctx.move_to(chest[0], chest[1] + 2 * s); ctx.line_to(chest[0], pelvis[1] + 6 * s); ctx.stroke()

    if spec.get("has_satchel") and not is_rear:
        _rgba(ctx, "#4a3222", 0.90); ctx.set_line_width(3.8 * s)
        ctx.move_to(chest[0] - 10 * s, chest[1] + 2 * s); ctx.line_to(pelvis[0] + 12 * s, pelvis[1] + 4 * s); ctx.stroke()

    if spec.get("has_scarf"):
        _rgba(ctx, accent); ctx.set_line_width(10.0 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.move_to(chest[0] - (7 if is_side else 12) * s, chest[1] + 2 * s)
        ctx.curve_to(chest[0], chest[1] + 8 * s, chest[0] + 7 * s, chest[1] + 8 * s, chest[0] + (7 if is_side else 12) * s, chest[1] + 1 * s)
        ctx.stroke()

    if paper_cut:
        for jp in (l_sh, r_sh, l_hip, r_hip):
            ctx.set_source_rgb(0.86, 0.69, 0.36); ctx.arc(jp[0], jp[1], 2.4 * s, 0, math.pi * 2); ctx.fill()
            ctx.set_source_rgb(0.45, 0.33, 0.14); ctx.arc(jp[0], jp[1], 1.0 * s, 0, math.pi * 2); ctx.fill()

    # Head (clean lifted hair/cap so eyes & brows are 100% clear!)
    hx, hy = head
    hr = 21.0 * s
    if is_rear:
        _rgba(ctx, hair); ctx.arc(hx, hy - 1 * s, hr * 1.02, 0, math.pi * 2); ctx.fill()
        if spec.get("has_cap"):
            _rgba(ctx, accent); ctx.arc(hx, hy - 5 * s, hr * 1.04, math.pi, 2 * math.pi); ctx.fill()
        if spec.get("has_scarf"):
            _rgba(ctx, accent); ctx.set_line_width(9.5 * s)
            ctx.move_to(hx - 11 * s, hy + hr * 0.85); ctx.line_to(hx + 11 * s, hy + hr * 0.85); ctx.stroke()
    else:
        if spec.get("hair_style") == "bob":
            _rgba(ctx, hair)
            ctx.arc(hx, hy - 3 * s, hr * 1.12, math.pi * 0.78, math.pi * 2.22); ctx.fill()
            ctx.rectangle(hx - hr * 1.08, hy - 3 * s, hr * 2.16, hr * 0.96); ctx.fill()
        elif spec.get("hair_style") == "bun":
            _rgba(ctx, hair); ctx.arc(hx - f * hr * 0.82, hy - hr * 0.86, hr * 0.44, 0, math.pi * 2); ctx.fill()

        # Ears
        _rgba(ctx, skin)
        if not is_side:
            ctx.arc(hx - hr * 0.94, hy + 1 * s, 4.4 * s, 0, math.pi * 2); ctx.fill()
            ctx.arc(hx + hr * 0.94, hy + 1 * s, 4.4 * s, 0, math.pi * 2); ctx.fill()
        else:
            ctx.arc(hx - f * hr * 0.24, hy + 1.5 * s, 4.2 * s, 0, math.pi * 2); ctx.fill()

        face_shift = f * (3.0 if v == "three_quarter" else (6.0 if is_side else 0.0)) * s
        # Subtle thin white edge rim in paper_cut mode
        if paper_cut:
            ctx.save(); ctx.set_source_rgba(0.98, 0.96, 0.92, 0.92); ctx.arc(hx, hy, hr + 1.8 * s, 0, math.pi * 2); ctx.fill(); ctx.restore()

        ctx.move_to(hx - hr * 0.92, hy - hr * 0.14)
        ctx.curve_to(hx - hr * 0.92, hy - hr * 1.12, hx + hr * 0.92, hy - hr * 1.12, hx + hr * 0.92, hy - hr * 0.14)
        ctx.curve_to(hx + hr * 0.92, hy + hr * 0.72, hx + hr * 0.26, hy + hr * 1.08, hx + face_shift * 0.2, hy + hr * 1.08)
        ctx.curve_to(hx - hr * 0.26, hy + hr * 1.08, hx - hr * 0.92, hy + hr * 0.72, hx - hr * 0.92, hy - hr * 0.14)
        ctx.close_path()
        fg = cairo.RadialGradient(hx - f * 5 * s, hy - 5 * s, 2 * s, hx, hy, hr * 1.2)
        fg.add_color_stop_rgb(0.0, *hex_to_rgb01(skin))
        fg.add_color_stop_rgb(1.0, *_shade_hex(skin, 0.89))
        ctx.set_source(fg); ctx.fill_preserve()
        if ow > 0.25:
            _rgba(ctx, ink, 0.90); ctx.set_line_width(ow); ctx.stroke()
        else:
            ctx.new_path()

        # Cheek warmth
        ctx.set_source_rgba(0.92, 0.45, 0.40, 0.20)
        if not is_side:
            ctx.arc(hx - hr * 0.48 + face_shift * 0.5, hy + hr * 0.28, 4.4 * s, 0, math.pi * 2); ctx.fill()
            ctx.arc(hx + hr * 0.42 + face_shift * 0.5, hy + hr * 0.28, 4.4 * s, 0, math.pi * 2); ctx.fill()
        else:
            ctx.arc(hx + f * hr * 0.34, hy + hr * 0.26, 4.2 * s, 0, math.pi * 2); ctx.fill()

        # Eyes (clean, unobstructed!)
        ey = hy - hr * 0.02
        eye_xs = [hx + f * hr * 0.42] if is_side else [hx - hr * 0.33 + face_shift * 0.65, hx + hr * 0.33 + face_shift * 0.65]
        for ex in eye_xs:
            rx = (3.4 if is_side else 4.3) * s
            ry = max(0.8 * s, 4.6 * s * (1.0 - blink * 0.90))
            if blink < 0.72:
                ctx.save(); ctx.translate(ex, ey); ctx.scale(1.0, ry / max(0.5, rx))
                ctx.set_source_rgb(0.99, 0.98, 0.96); ctx.arc(0, 0, rx, 0, math.pi * 2); ctx.fill()
                ctx.set_source_rgb(0.18, 0.14, 0.12); ctx.arc(f * 0.5 * s, 0, rx * 0.58, 0, math.pi * 2); ctx.fill()
                ctx.set_source_rgb(0.05, 0.05, 0.07); ctx.arc(f * 0.5 * s, 0, rx * 0.30, 0, math.pi * 2); ctx.fill()
                ctx.set_source_rgb(1, 1, 1); ctx.arc(f * 0.5 * s - rx * 0.22, -rx * 0.24, max(0.7, rx * 0.22), 0, math.pi * 2); ctx.fill()
                ctx.restore()
            _rgba(ctx, ink, 0.92); ctx.set_line_width(max(1.2, 1.9 * s))
            ctx.move_to(ex - rx * 1.05, ey - ry * 0.52); ctx.curve_to(ex - rx * 0.3, ey - ry * 1.15, ex + rx * 0.3, ey - ry * 1.15, ex + rx * 1.05, ey - ry * 0.42); ctx.stroke()
            # Eyebrow
            by = ey - 8.0 * s - brow_raise * 2.8 * s
            tilt = brow_tilt * (1 if ex < hx else -1) * 2.5 * s
            _rgba(ctx, hair, 0.95); ctx.set_line_width(max(1.6, 2.4 * s)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(ex - rx * 1.0, by - tilt); ctx.line_to(ex + rx * 1.0, by + tilt); ctx.stroke()

        if spec.get("has_glasses"):
            _rgba(ctx, ink, 0.88); ctx.set_line_width(max(1.2, 1.8 * s))
            for ex in eye_xs:
                ctx.arc(ex, ey, 6.2 * s, 0, math.pi * 2); ctx.stroke()
            if len(eye_xs) == 2:
                ctx.move_to(eye_xs[0] + 6.2 * s, ey); ctx.line_to(eye_xs[1] - 6.2 * s, ey); ctx.stroke()

        # Nose bridge
        _rgba(ctx, ink, 0.46); ctx.set_line_width(max(1.0, 1.4 * s)); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        nx_base = hx + (f * hr * 0.86 if is_side else face_shift * 0.7)
        ctx.move_to(nx_base, hy + 0.5 * s); ctx.line_to(nx_base + f * (4.0 if is_side else 2.0) * s, hy + 5.5 * s); ctx.line_to(nx_base - f * 1.0 * s, hy + 6.4 * s); ctx.stroke()

        if spec.get("has_beard"):
            _rgba(ctx, hair, 0.88); ctx.arc(hx + face_shift * 0.4, hy + hr * 0.58, hr * 0.60, 0.05 * math.pi, 0.95 * math.pi); ctx.fill()

        _draw_phoneme_mouth(ctx, hx + (f * hr * 0.46 if is_side else face_shift * 0.58), hy + hr * 0.58, s, emotion, lip, ink, is_profile=is_side)

        # Hair crown / lifted cap (visor sits cleanly ABOVE brows!)
        if spec.get("has_cap"):
            _rgba(ctx, accent)
            ctx.arc(hx, hy - hr * 0.46, hr * 1.02, math.pi * 0.98, math.pi * 2.02)
            ctx.close_path(); ctx.fill()
            _rgba(ctx, top)
            ctx.move_to(hx - f * 6 * s, hy - hr * 0.50)
            ctx.line_to(hx + f * hr * 1.38, hy - hr * 0.42)
            ctx.line_to(hx + f * hr * 0.95, hy - hr * 0.28)
            ctx.line_to(hx - f * 6 * s, hy - hr * 0.34)
            ctx.close_path(); ctx.fill()
        else:
            _rgba(ctx, hair)
            ctx.move_to(hx - hr * 1.02, hy - hr * 0.36)
            ctx.curve_to(hx - hr * 1.12, hy - hr * 1.36, hx + hr * 1.12, hy - hr * 1.38, hx + hr * 1.02, hy - hr * 0.36)
            ctx.curve_to(hx + hr * 0.55, hy - hr * 0.72, hx - f * hr * 0.1, hy - hr * 0.52, hx - hr * 0.48, hy - hr * 0.70)
            ctx.curve_to(hx - hr * 0.78, hy - hr * 0.60, hx - hr * 0.95, hy - hr * 0.46, hx - hr * 1.02, hy - hr * 0.36)
            ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(1, 1, 1, 0.16); ctx.set_line_width(max(1.4, 2.2 * s))
            ctx.arc(hx, hy - hr * 0.66, hr * 0.54, math.pi * 1.18, math.pi * 1.72); ctx.stroke()

    # Front arm + articulated hand + prop
    _tapered_limb(ctx, r_sh, r_elbow, 11.6 * s, 9.8 * s, top_rgb, top_sh, ink, ow, paper_rim=paper_cut)
    _tapered_limb(ctx, r_elbow, r_wrist, 9.8 * s, 8.0 * s, top_rgb, top_sh, ink, ow, paper_rim=paper_cut)
    hg = "point" if act == "point" else ("wave" if act == "wave" else ("grip" if prop else "open"))
    _draw_hand(ctx, r_wrist, r_elbow, s, skin, ink, ow, gesture=hg, facing=f)

    if prop == "lantern":
        lg = cairo.RadialGradient(r_wrist[0], r_wrist[1] + 18 * s, 2 * s, r_wrist[0], r_wrist[1] + 18 * s, 52 * s)
        lg.add_color_stop_rgba(0.0, 1.0, 0.88, 0.42, 0.68)
        lg.add_color_stop_rgba(1.0, 1.0, 0.62, 0.18, 0.0)
        ctx.set_source(lg); ctx.arc(r_wrist[0], r_wrist[1] + 18 * s, 52 * s, 0, math.pi * 2); ctx.fill()
        _rgba(ctx, "#2b2420"); ctx.set_line_width(max(1.2, 1.6 * s))
        ctx.move_to(r_wrist[0], r_wrist[1] + 2 * s); ctx.line_to(r_wrist[0], r_wrist[1] + 9 * s); ctx.stroke()
        _rgba(ctx, "#ffd166"); ctx.rectangle(r_wrist[0] - 7 * s, r_wrist[1] + 9 * s, 14 * s, 18 * s); ctx.fill()
        _rgba(ctx, "#2b2420")
        ctx.rectangle(r_wrist[0] - 8.5 * s, r_wrist[1] + 7 * s, 17 * s, 3 * s); ctx.fill()
        ctx.rectangle(r_wrist[0] - 8.5 * s, r_wrist[1] + 26 * s, 17 * s, 3 * s); ctx.fill()
    elif prop in ("book", "notebook", "sketchbook"):
        ctx.save(); ctx.translate(r_wrist[0] + f * 4 * s, r_wrist[1] - 4 * s); ctx.rotate(-0.18 * f)
        _rgba(ctx, accent); ctx.rectangle(-9 * s, -7 * s, 18 * s, 14 * s); ctx.fill_preserve()
        _rgba(ctx, ink, 0.85); ctx.set_line_width(max(1.0, 1.4 * s)); ctx.stroke()
        _rgba(ctx, "#faf6ed"); ctx.rectangle(-7 * s, -5 * s, 14 * s, 3 * s); ctx.fill()
        ctx.restore()

    ctx.restore()
