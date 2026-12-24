"""Pure-CPU 3D / 2.5D / Isometric Procedural Projection Engine.

Zero GPU, zero Node, zero cloud APIs required!
Supports:
- Perspective & Isometric camera transforms driven by EraTrace's 24 camera moves
- Lambert directional sunlight shading & atmospheric depth fog
- Crisp optional ink contours for stylized 3D worlds
- Ground contact shadows
- Flat 2D outlined articulated character cards embedded in the 3D scene (hybrid 2.5D!)
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw

from ..camera import evaluate_camera
from ..rig import solve_pose
from .base import apply_finishing, draw_overlay_caption, draw_overlay_card, hex_to_rgb

Vec3 = Tuple[float, float, float]


def _sub(a: Vec3, b: Vec3) -> Vec3:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a: Vec3, b: Vec3) -> Vec3:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _norm(a: Vec3) -> Vec3:
    m = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / m, a[1] / m, a[2] / m) if m > 1e-8 else (0.0, 1.0, 0.0)


def _dot(a: Vec3, b: Vec3) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _box_faces(cx: float, cy: float, cz: float, sx: float, sy: float, sz: float, color: Tuple[int, int, int], roof_color: Tuple[int, int, int] | None = None):
    hx, hy, hz = sx * 0.5, sy * 0.5, sz * 0.5
    v = [
        (cx - hx, cy - hy, cz - hz),
        (cx + hx, cy - hy, cz - hz),
        (cx + hx, cy + hy, cz - hz),
        (cx - hx, cy + hy, cz - hz),
        (cx - hx, cy - hy, cz + hz),
        (cx + hx, cy - hy, cz + hz),
        (cx + hx, cy + hy, cz + hz),
        (cx - hx, cy + hy, cz + hz),
    ]
    top_c = roof_color or color
    return [
        ([v[0], v[1], v[2], v[3]], color),  # back
        ([v[4], v[5], v[6], v[7]], color),  # front
        ([v[0], v[4], v[7], v[3]], color),  # left
        ([v[1], v[5], v[6], v[2]], color),  # right
        ([v[3], v[2], v[6], v[7]], top_c),  # top
    ]


def _build_world(motif: str, pal: Dict[str, str]) -> List[Tuple[List[Vec3], Tuple[int, int, int]]]:
    gnd = hex_to_rgb(pal["ground"])
    mid = hex_to_rgb(pal.get("midground", "#9aa8b8"))
    acc = hex_to_rgb(pal["accent"])
    sec = hex_to_rgb(pal.get("secondary", "#4ea8de"))
    faces = []

    if motif == "monolith_plaza":
        faces.extend(_box_faces(0.0, 1.8, 4.0, 2.2, 3.6, 1.4, mid, acc))
        faces.extend(_box_faces(-3.4, 1.1, 2.5, 1.5, 2.2, 1.5, (int(mid[0] * 0.9), int(mid[1] * 0.9), int(mid[2] * 0.9)), sec))
        faces.extend(_box_faces(3.5, 1.5, 3.2, 1.6, 3.0, 1.6, mid, acc))
        faces.extend(_box_faces(-1.8, 0.35, 1.0, 1.2, 0.7, 1.0, sec, acc))
        faces.extend(_box_faces(2.0, 0.45, 0.6, 1.3, 0.9, 1.1, (120, 130, 145), mid))
    elif motif == "studio_pedestal":
        faces.extend(_box_faces(0.0, 0.4, 0.0, 3.6, 0.8, 3.6, mid, (70, 82, 100)))
        faces.extend(_box_faces(0.0, 1.8, 0.0, 1.4, 2.0, 1.4, acc, sec))
        faces.extend(_box_faces(-2.4, 0.9, -1.5, 0.9, 1.8, 0.9, sec, acc))
        faces.extend(_box_faces(2.4, 1.2, -1.2, 0.9, 2.4, 0.9, (60, 72, 92), sec))
    elif motif == "coastal_cliff":
        faces.extend(_box_faces(-2.6, 0.9, 2.2, 4.4, 1.8, 3.0, mid, gnd))
        faces.extend(_box_faces(-3.2, 2.2, 3.0, 2.2, 1.6, 2.2, (165, 135, 110), acc))
        faces.extend(_box_faces(2.6, 0.5, 3.8, 2.6, 1.0, 2.4, mid, sec))
        faces.extend(_box_faces(-2.9, 3.3, 3.0, 0.7, 1.4, 0.7, (240, 232, 220), sec))
    elif motif == "iso_city":
        layout = [
            (-3.2, 1.2, 1.0, 1.6, 2.4, 1.6, mid, acc),
            (-1.1, 2.1, 2.4, 1.7, 4.2, 1.7, (int(mid[0] * 0.9), int(mid[1] * 0.95), min(255, int(mid[2] * 1.05))), sec),
            (1.3, 1.4, 1.4, 1.5, 2.8, 1.5, mid, acc),
            (3.4, 1.8, 2.8, 1.6, 3.6, 1.6, (int(mid[0] * 0.85), int(mid[1] * 0.9), int(mid[2] * 0.95)), sec),
            (-2.0, 0.7, -1.5, 1.4, 1.4, 1.4, sec, acc),
            (0.6, 0.9, -1.2, 1.4, 1.8, 1.4, acc, mid),
            (2.8, 0.65, -0.6, 1.3, 1.3, 1.3, gnd, sec),
        ]
        for bx, by, bz, sx, sy, sz, c, rc in layout:
            faces.extend(_box_faces(bx, by, bz, sx, sy, sz, c, rc))
    else:  # painted_town / pastel_blocks
        houses = [
            (-3.6, 1.1, 3.4, 1.9, 2.2, 1.8, mid, acc),
            (-1.2, 1.5, 4.6, 2.0, 3.0, 1.9, (min(255, mid[0] + 15), min(255, mid[1] + 10), min(255, mid[2] + 5)), sec),
            (1.6, 1.25, 4.0, 1.8, 2.5, 1.8, mid, acc),
            (3.9, 1.7, 3.2, 2.1, 3.4, 1.8, sec, acc),
            (-4.2, 0.85, 0.8, 1.5, 1.7, 1.5, (235, 224, 206), acc),
            (4.1, 0.95, 0.6, 1.6, 1.9, 1.5, (235, 224, 206), sec),
        ]
        for bx, by, bz, sx, sy, sz, c, rc in houses:
            faces.extend(_box_faces(bx, by, bz, sx, sy, sz, c, rc))
        # Cute street lanterns / trees
        for lx in (-2.4, 2.4):
            faces.extend(_box_faces(lx, 0.7, 0.2, 0.22, 1.4, 0.22, (70, 58, 52), (70, 58, 52)))
            faces.extend(_box_faces(lx, 1.7, 0.2, 0.9, 0.85, 0.9, gnd, (min(255, gnd[0] + 25), min(255, gnd[1] + 30), gnd[2])))

    return faces


def render_proj3d_frame(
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
    progress = max(0.0, min(1.0, t_local / max(0.05, duration_s)))
    cam_state = evaluate_camera(scene.get("camera", sp.get("default_camera", "DollyIn")), progress)
    motif = preset.get("motif", "painted_town")

    # Sky gradient background
    top_rgb = np.array(hex_to_rgb(pal["sky_top"]), dtype=np.float32)
    bot_rgb = np.array(hex_to_rgb(pal["sky_bottom"]), dtype=np.float32)
    gnd_rgb = np.array(hex_to_rgb(pal["ground"]), dtype=np.float32)
    horizon_y = int(height * (0.48 + cam_state.horizon_offset * 0.22))
    horizon_y = max(int(height * 0.22), min(int(height * 0.78), horizon_y))

    canvas = np.zeros((height, width, 3), dtype=np.uint8)
    ys = np.linspace(0.0, 1.0, max(1, horizon_y), dtype=np.float32)[:, None]
    sky_grad = (top_rgb[None, :] * (1.0 - ys) + bot_rgb[None, :] * ys).astype(np.uint8)
    canvas[:horizon_y, :, :] = sky_grad[:, None, :]
    # Ground plane gradient
    gh = max(1, height - horizon_y)
    gys = np.linspace(0.0, 1.0, gh, dtype=np.float32)[:, None]
    fog_c = bot_rgb
    fog_str = float(sp.get("fog_strength", 0.28))
    g_near = gnd_rgb
    g_far = gnd_rgb * (1.0 - fog_str * 0.75) + fog_c * (fog_str * 0.75)
    g_grad = (g_far[None, :] * (1.0 - gys) + g_near[None, :] * gys).astype(np.uint8)
    canvas[horizon_y:, :, :] = g_grad[:, None, :]

    img = Image.fromarray(canvas, mode="RGB")
    draw = ImageDraw.Draw(img)

    # Camera orbit & position in 3D space
    yaw = cam_state.cx * 1.4 + math.radians(cam_state.rot_deg * 2.0)
    dist = 8.4 / max(0.7, cam_state.zoom)
    cam_y = 2.6 - cam_state.cy * 5.0 + (1.8 if motif == "iso_city" else 0.0)
    cam_x = math.sin(yaw) * dist
    cam_z = -math.cos(yaw) * dist + 1.4
    focal = min(width, height) * (0.95 if motif == "iso_city" else (0.5 / math.tan(math.radians(cam_state.fov_deg) * 0.5)))

    cy_cos, cy_sin = math.cos(-yaw), math.sin(-yaw)
    pitch = -0.18 if motif != "iso_city" else -0.34
    cp_cos, cp_sin = math.cos(pitch), math.sin(pitch)

    def project(pt: Vec3) -> Tuple[float, float, float]:
        x = pt[0] - cam_x
        y = pt[1] - cam_y
        z = pt[2] - cam_z
        # Yaw
        rx = x * cy_cos - z * cy_sin
        rz = x * cy_sin + z * cy_cos
        # Pitch
        ry = y * cp_cos - rz * cp_sin
        rz2 = y * cp_sin + rz * cp_cos
        if rz2 < 0.25:
            return (0.0, 0.0, rz2)
        if motif == "iso_city":
            iso_s = focal * 0.145 * cam_state.zoom
            return (width * 0.5 + rx * iso_s, horizon_y + height * 0.16 - ry * iso_s, rz2)
        return (width * 0.5 + (rx / rz2) * focal, horizon_y - (ry / rz2) * focal, rz2)

    # Ground road/grid lines for real depth feel
    grid_col = tuple(int(c * 0.85) for c in hex_to_rgb(pal["ground"]))
    for gx in range(-8, 9, 2):
        p0 = project((float(gx), 0.0, -4.0))
        p1 = project((float(gx), 0.0, 10.0))
        if p0[2] > 0.3 and p1[2] > 0.3:
            draw.line((p0[0], p0[1], p1[0], p1[1]), fill=grid_col, width=1)
    for gz in range(-2, 11, 2):
        p0 = project((-8.0, 0.0, float(gz)))
        p1 = project((8.0, 0.0, float(gz)))
        if p0[2] > 0.3 and p1[2] > 0.3:
            draw.line((p0[0], p0[1], p1[0], p1[1]), fill=grid_col, width=1)

    sun_dir = _norm((0.55, 0.78, -0.45))
    ink_rgb = hex_to_rgb(pal["ink"])
    ow = max(0, int(round(float(sp.get("outline_width", 1.5)))))

    faces = _build_world(motif, pal)
    render_list = []
    for verts, base_col in faces:
        e1 = _sub(verts[1], verts[0])
        e2 = _sub(verts[3], verts[0])
        nrm = _norm(_cross(e1, e2))
        pts_2d = [project(v) for v in verts]
        if any(p[2] <= 0.35 for p in pts_2d):
            continue
        avg_z = sum(p[2] for p in pts_2d) / len(pts_2d)
        # Shade using Lambert + ambient + depth fog
        ndotl = max(0.0, abs(_dot(nrm, sun_dir)))
        light = 0.42 + 0.58 * ndotl
        fog_k = max(0.0, min(fog_str, (avg_z - 5.0) / 14.0 * fog_str))
        col = tuple(
            int(max(0, min(255, base_col[i] * light * (1.0 - fog_k) + fog_c[i] * fog_k)))
            for i in range(3)
        )
        render_list.append((avg_z, [(p[0], p[1]) for p in pts_2d], col))

    render_list.sort(key=lambda item: item[0], reverse=True)
    for _, poly, col in render_list:
        draw.polygon(poly, fill=col, outline=ink_rgb if ow > 0 else None)
        if ow > 1:
            draw.line(poly + [poly[0]], fill=ink_rgb, width=ow)

    # Embedded 2D articulated character cards inside the 3D world (hybrid 2.5D!)
    chars: List[str] = scene.get("characters", ["aarav"]) or ["aarav"]
    action = scene.get("action", "walk")
    emotion = scene.get("emotion", "curious")
    for idx, ch_id in enumerate(chars[:2]):
        spec = cast.get(ch_id, cast.get("aarav", {}))
        wx = (idx - (len(chars[:2]) - 1) / 2.0) * 1.45
        wz = -0.7 if motif != "iso_city" else -2.2
        foot = project((wx, 0.0, wz))
        head_top = project((wx, 1.85, wz))
        if foot[2] <= 0.35 or head_top[2] <= 0.35:
            continue
        char_h = max(40.0, abs(foot[1] - head_top[1]))
        sc = char_h / 148.0
        pose = solve_pose(action, t_local, scale=sc, facing=1 if idx == 0 else -1, emotion=emotion, lip_open=lip_open, lip_wide=lip_wide, seed=idx)
        cx, cy = foot[0], foot[1]
        # Contact shadow on 3D ground plane
        sw = max(14, int(34 * sc))
        sh = max(5, int(10 * sc))
        draw.ellipse((cx - sw, cy - sh, cx + sw, cy + sh), fill=(int(gnd_rgb[0] * 0.55), int(gnd_rgb[1] * 0.55), int(gnd_rgb[2] * 0.55)))

        def pt(jn: str) -> Tuple[float, float]:
            jx, jy = pose.joints[jn]
            return (cx + jx, cy + jy)

        # Bold card-style ink silhouette
        top_c = hex_to_rgb(spec.get("top", "#d95d39"))
        bot_c = hex_to_rgb(spec.get("bottom", "#1f3a52"))
        skin_c = hex_to_rgb(spec.get("skin", "#e8ba93"))
        acc_c = hex_to_rgb(spec.get("accent", "#f4b942"))
        lw = max(2, int(5 * sc))
        # Scarf ribbon
        if spec.get("has_scarf") and len(pose.scarf_trail) > 1:
            st = [(cx + p[0], cy + p[1]) for p in pose.scarf_trail]
            draw.line(st, fill=acc_c, width=max(3, int(7 * sc)))
        # Limbs
        draw.line([pt("l_hip"), pt("l_knee"), pt("l_ankle")], fill=bot_c, width=max(3, int(9 * sc)))
        draw.line([pt("r_hip"), pt("r_knee"), pt("r_ankle")], fill=bot_c, width=max(3, int(9 * sc)))
        # Torso
        p_ch, p_pl = pt("chest"), pt("pelvis")
        draw.rounded_rectangle((p_ch[0] - 16 * sc, p_ch[1], p_pl[0] + 16 * sc, p_pl[1] + 6 * sc), radius=int(7 * sc), fill=top_c, outline=ink_rgb, width=max(1, int(2.4 * sc)))
        # Arms
        draw.line([pt("l_shoulder"), pt("l_elbow"), pt("l_wrist")], fill=skin_c, width=max(2, int(7 * sc)))
        draw.line([pt("r_shoulder"), pt("r_elbow"), pt("r_wrist")], fill=skin_c, width=max(2, int(7 * sc)))
        # Head
        hx, hy = pt("head")
        hr = 19 * sc
        draw.ellipse((hx - hr, hy - hr, hx + hr, hy + hr), fill=skin_c, outline=ink_rgb, width=max(1, int(2.6 * sc)))
        # Hair/cap
        draw.chord((hx - hr, hy - hr * 1.08, hx + hr, hy + hr * 0.2), start=180, end=360, fill=acc_c if spec.get("has_cap") else hex_to_rgb(spec.get("hair", "#222")), outline=ink_rgb, width=max(1, int(2 * sc)))
        # Eyes & mouth
        eh = max(1, int(2.4 * sc * (1.0 - pose.face.blink)))
        draw.ellipse((hx - 7 * sc, hy - 2 * sc - eh, hx - 3 * sc, hy - 2 * sc + eh), fill=ink_rgb)
        draw.ellipse((hx + 3 * sc, hy - 2 * sc - eh, hx + 7 * sc, hy - 2 * sc + eh), fill=ink_rgb)
        mo = max(1, int(2 + 6 * sc * pose.face.mouth_open))
        mw = max(3, int(6 * sc * pose.face.mouth_wide))
        draw.ellipse((hx - mw, hy + 6 * sc, hx + mw, hy + 6 * sc + mo), fill=ink_rgb)

    img = apply_finishing(
        img,
        grain=float(sp.get("grain", 0.03)),
        vignette=float(sp.get("vignette", 0.16)),
        scanlines=bool(sp.get("scanlines", False)),
        frame_idx=frame_idx,
    )
    if scene.get("card"):
        img = draw_overlay_card(img, scene["card"], pal["accent"])
    if scene.get("caption"):
        img, _ = draw_overlay_caption(img, scene["caption"], pal)
    return img
