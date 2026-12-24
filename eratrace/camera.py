"""Cinematography camera engine with 24 explicit programmatic camera moves.

Computes deterministic transform matrices (cx, cy, zoom, rot_deg, tilt, blur_x,
shake_x, shake_y, depth_shift) plus safe-frame bounds and clipping checks.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List, Tuple


CAMERA_MOVES: Dict[str, str] = {
    "SnapZoom": "Fast eased punch-in with micro-settle for reveals or punchlines.",
    "OverheadDive": "Top-down descent establishing geography then locking onto subject.",
    "Follow": "Smooth trailing camera tracking subject velocity.",
    "DollyOut": "Steady pullback expanding the surrounding world.",
    "CloseUp": "Tight character face/prop framing with subtle organic drift.",
    "DollyIn": "Deliberate slow push toward subject for suspense or realization.",
    "RisingSpiral": "Ascending helical reveal conveying monumental scale.",
    "GroundSkim": "Low floor-level sweeping glide emphasizing foreground texture.",
    "CounterMotion": "Camera glides opposite subject motion to amplify parallax.",
    "FPV": "Forward-leaning banking glide for chases and immersion.",
    "PendulumSwing": "Gentle arc sway around pivot for dread or contemplation.",
    "Crane": "Vertical boom lift with subtle horizon tilt.",
    "Pan": "Horizontal sweep connecting two landmarks or characters.",
    "PushIn": "Subtle focal zoom toward eye line for key dialogue or facts.",
    "OTS": "Over-the-shoulder dialogue framing holding foreground anchor.",
    "WhipPan": "High-velocity lateral pan with horizontal motion smear.",
    "SideTracking": "Parallel lateral follow matching side-view locomotion.",
    "SCurveTracking": "Smooth bezier S-curve touring winding streets or timelines.",
    "LowAngle": "Upward heroic/imposing framing lifting horizon low.",
    "POV": "First-person subjective eye height with subtle step bob.",
    "PushOut": "Gentle release pullback closing a beat or chapter.",
    "ReverseTracking": "Moving backward ahead of an advancing walking character.",
    "TwoShot": "Balanced two-character frame for dialogue or prop hand-offs.",
    "CraneOut": "High-back sweeping finale pullback revealing full environment.",
}


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def ease_out_expo(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 if t >= 1.0 else 1.0 - 2.0 ** (-10.0 * t)


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def ease_in_quad(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t


@dataclass
class CameraState:
    move: str
    cx: float = 0.0        # normalized offset in [-0.4, 0.4]
    cy: float = 0.0        # normalized offset in [-0.4, 0.4]
    zoom: float = 1.0      # scale factor (>= 0.85)
    rot_deg: float = 0.0   # roll in degrees
    horizon_offset: float = 0.0  # normalized vertical horizon shift
    smear_px: float = 0.0  # directional motion blur hint
    parallax: float = 0.0  # normalized parallax offset for layered scenes
    fov_deg: float = 50.0  # virtual FOV for 3D projection engines


def evaluate_camera(move: str, t: float, intensity: float = 1.0) -> CameraState:
    """Evaluate camera state for move at normalized time t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    k = max(0.1, min(2.0, float(intensity)))
    e = ease_in_out_cubic(t)
    name = move if move in CAMERA_MOVES else "DollyIn"

    if name == "SnapZoom":
        p = ease_out_back(min(1.0, t * 2.2))
        return CameraState(name, zoom=1.0 + 0.36 * k * p, fov_deg=50 - 14 * p)
    if name == "OverheadDive":
        return CameraState(name, cy=-0.16 * (1 - e) * k, zoom=0.95 + 0.32 * k * e, horizon_offset=0.18 * (1 - e))
    if name == "Follow":
        return CameraState(name, cx=-0.06 * k + 0.12 * k * e, zoom=1.05 + 0.05 * math.sin(t * math.pi), parallax=0.18 * k * e)
    if name == "DollyOut":
        return CameraState(name, zoom=1.28 - 0.28 * k * e, cy=0.02 * (1 - e), fov_deg=44 + 14 * e)
    if name == "CloseUp":
        return CameraState(name, cy=-0.07 * k, zoom=1.34 + 0.06 * k * math.sin(t * math.pi), fov_deg=36)
    if name == "DollyIn":
        return CameraState(name, zoom=1.0 + 0.24 * k * e, cy=-0.02 * e, fov_deg=52 - 12 * e)
    if name == "RisingSpiral":
        ang = t * math.pi * 1.4
        return CameraState(
            name,
            cx=0.06 * k * math.sin(ang),
            cy=0.08 * k * (0.5 - e),
            zoom=1.22 - 0.20 * e,
            rot_deg=2.2 * k * math.sin(ang),
            parallax=0.22 * k * math.cos(ang),
        )
    if name == "GroundSkim":
        return CameraState(name, cx=-0.08 * k + 0.16 * k * e, cy=0.12 * k, zoom=1.12 + 0.06 * e, horizon_offset=-0.10 * k, parallax=0.25 * k * e)
    if name == "CounterMotion":
        return CameraState(name, cx=0.10 * k - 0.20 * k * e, zoom=1.08 + 0.05 * math.sin(t * math.pi), parallax=-0.30 * k * e)
    if name == "FPV":
        return CameraState(
            name,
            cx=0.05 * k * math.sin(t * math.pi * 2),
            cy=0.02 * math.sin(t * math.pi * 4),
            zoom=1.04 + 0.22 * k * ease_in_quad(t),
            rot_deg=4.2 * k * math.sin(t * math.pi * 2),
            fov_deg=66 - 8 * e,
        )
    if name == "PendulumSwing":
        sw = math.sin(t * math.pi * 2)
        return CameraState(name, cx=0.07 * k * sw, rot_deg=3.0 * k * sw, zoom=1.06)
    if name == "Crane":
        return CameraState(name, cy=0.10 * k - 0.20 * k * e, zoom=1.06 + 0.08 * e, horizon_offset=0.12 * k * (e - 0.5))
    if name == "Pan":
        return CameraState(name, cx=-0.13 * k + 0.26 * k * e, zoom=1.14, parallax=0.28 * k * (e - 0.5))
    if name == "PushIn":
        return CameraState(name, zoom=1.04 + 0.18 * k * ease_out_expo(t), cy=-0.03 * e)
    if name == "OTS":
        return CameraState(name, cx=0.07 * k, cy=-0.04 * k, zoom=1.22 + 0.04 * e, fov_deg=42)
    if name == "WhipPan":
        vel = math.sin(t * math.pi)
        return CameraState(name, cx=-0.22 * k + 0.44 * k * ease_out_expo(t), zoom=1.18, smear_px=24.0 * k * (vel ** 2), parallax=0.42 * k * e)
    if name == "SideTracking":
        return CameraState(name, cx=-0.10 * k + 0.20 * k * t, zoom=1.08, parallax=0.35 * k * t)
    if name == "SCurveTracking":
        s_x = 0.10 * k * math.sin(t * math.pi * 2)
        s_y = -0.05 * k * math.cos(t * math.pi)
        return CameraState(name, cx=s_x, cy=s_y, zoom=1.12 + 0.08 * e, parallax=0.24 * k * math.sin(t * math.pi * 2))
    if name == "LowAngle":
        return CameraState(name, cy=0.09 * k, zoom=1.12 + 0.05 * e, horizon_offset=-0.16 * k, fov_deg=58)
    if name == "POV":
        bob = abs(math.sin(t * math.pi * 4))
        return CameraState(name, cy=-0.025 * k * bob, zoom=1.05 + 0.12 * e, rot_deg=1.0 * math.sin(t * math.pi * 2), fov_deg=62)
    if name == "PushOut":
        return CameraState(name, zoom=1.18 - 0.18 * k * e, cy=0.02 * e)
    if name == "ReverseTracking":
        return CameraState(name, cx=0.04 * math.sin(t * math.pi * 2), zoom=1.14 - 0.08 * e, parallax=-0.20 * k * e)
    if name == "TwoShot":
        return CameraState(name, cx=0.0, cy=-0.01, zoom=1.02 + 0.05 * e, fov_deg=48)
    # CraneOut
    return CameraState(name, cy=-0.14 * k * e, zoom=1.24 - 0.28 * k * e, horizon_offset=0.14 * k * e, fov_deg=46 + 18 * e)


def check_camera_bounds(state: CameraState, subject_box: Tuple[float, float, float, float], width: int, height: int) -> Dict:
    """Verify subject bounding box (x0, y0, x1, y1 in [0,1]) stays safely unclipped."""
    x0, y0, x1, y1 = subject_box
    cx_off = state.cx
    cy_off = state.cy
    z = max(0.5, state.zoom)

    def proj(x: float, y: float) -> Tuple[float, float]:
        return ((x - 0.5 - cx_off) * z + 0.5, (y - 0.5 - cy_off) * z + 0.5)

    px0, py0 = proj(x0, y0)
    px1, py1 = proj(x1, y1)
    clipped_edges: List[str] = []
    if px0 < -0.02:
        clipped_edges.append("left")
    if px1 > 1.02:
        clipped_edges.append("right")
    if py0 < -0.02:
        clipped_edges.append("top")
    if py1 > 1.02:
        clipped_edges.append("bottom")

    return {
        "move": state.move,
        "projected_box": (round(px0, 3), round(py0, 3), round(px1, 3), round(py1, 3)),
        "pixel_box": (int(px0 * width), int(py0 * height), int(px1 * width), int(py1 * height)),
        "clipped": bool(clipped_edges),
        "clipped_edges": clipped_edges,
    }
