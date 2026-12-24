"""2D Skeletal Rigging, 2-Bone Analytic Inverse Kinematics, Actions, Emotions & Physics.

Ensures consistent limb bone lengths, zero NaN poses, expressive facial rigs,
viseme lip-sync, and damped secondary motion for scarves/hair/tails.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

Point = Tuple[float, float]


@dataclass
class CharacterSpec:
    char_id: str
    name: str
    skin: str = "#f0c8a0"
    hair: str = "#231b1a"
    top: str = "#e85d3f"
    bottom: str = "#243b53"
    accent: str = "#f7b538"
    shoe: str = "#1b2430"
    outline: str = "#161922"
    height_scale: float = 1.0
    head_ratio: float = 0.24
    has_scarf: bool = False
    has_glasses: bool = False
    has_cap: bool = False
    hair_style: str = "short"  # short, bob, bun, spiky, curly, bald
    style_variant: str = "cartoon"  # cartoon, stickman, papercut, ink, anime, horror, pixel


def solve_two_bone_ik(
    root: Point,
    target: Point,
    len1: float,
    len2: float,
    bend_dir: float = 1.0,
) -> Tuple[Point, Point]:
    """Analytic 2-bone inverse kinematics using law of cosines with strict clamping."""
    dx = target[0] - root[0]
    dy = target[1] - root[1]
    dist = math.hypot(dx, dy)
    min_reach = max(1e-4, abs(len1 - len2) + 1e-4)
    max_reach = max(min_reach, (len1 + len2) - 1e-4)

    if dist < 1e-6:
        dx, dy, dist = 0.0, min_reach, min_reach
    clamped = max(min_reach, min(max_reach, dist))

    base_angle = math.atan2(dy, dx)
    cos_a = (len1 * len1 + clamped * clamped - len2 * len2) / (2.0 * len1 * clamped)
    cos_a = max(-1.0, min(1.0, cos_a))
    angle_a = math.acos(cos_a)

    joint_angle = base_angle + (1.0 if bend_dir >= 0 else -1.0) * angle_a
    mid = (
        root[0] + len1 * math.cos(joint_angle),
        root[1] + len1 * math.sin(joint_angle),
    )
    end = (
        root[0] + clamped * math.cos(base_angle),
        root[1] + clamped * math.sin(base_angle),
    )
    return mid, end


@dataclass
class FacialRig:
    emotion: str = "neutral"
    blink: float = 0.0        # 0 = open, 1 = closed
    mouth_open: float = 0.0   # 0..1
    mouth_wide: float = 0.5   # 0..1 (narrow/ooh -> wide/smile)
    gaze_x: float = 0.0       # -1..1
    gaze_y: float = 0.0       # -1..1
    brow_tilt: float = 0.0    # -1 angry .. +1 sad/worried
    brow_raise: float = 0.0   # -1..+1


def compute_facial_rig(
    emotion: str,
    t_sec: float,
    lip_open: float = 0.0,
    lip_wide: float = 0.5,
    seed: int = 0,
) -> FacialRig:
    """Compute facial parameters including natural periodic blinking."""
    em = emotion.lower().strip()
    brow_tilt, brow_raise, base_wide = {
        "happy": (0.15, 0.35, 0.85),
        "curious": (0.28, 0.55, 0.50),
        "sad": (0.75, -0.15, 0.25),
        "surprised": (0.0, 0.90, 0.35),
        "angry": (-0.85, -0.35, 0.30),
        "scared": (0.85, 0.70, 0.28),
        "determined": (-0.45, -0.10, 0.45),
    }.get(em, (0.0, 0.0, 0.55))

    # Deterministic natural blink every ~3.4 seconds
    period = 3.4 + (seed % 5) * 0.31
    phase = (t_sec + seed * 0.73) % period
    blink = 0.0
    if phase < 0.14:
        blink = math.sin((phase / 0.14) * math.pi)

    mouth_open = max(0.0, min(1.0, lip_open))
    mouth_wide = max(0.1, min(1.0, 0.5 * base_wide + 0.5 * lip_wide))
    return FacialRig(
        emotion=em if em else "neutral",
        blink=blink,
        mouth_open=mouth_open,
        mouth_wide=mouth_wide,
        gaze_x=0.12 * math.sin(t_sec * 0.9 + seed),
        gaze_y=0.05 * math.cos(t_sec * 0.6 + seed),
        brow_tilt=brow_tilt,
        brow_raise=brow_raise,
    )


@dataclass
class Pose:
    joints: Dict[str, Point]
    bone_lengths: Dict[str, float]
    squash_x: float = 1.0
    squash_y: float = 1.0
    facing: int = 1
    face: FacialRig = field(default_factory=FacialRig)
    scarf_trail: List[Point] = field(default_factory=list)


def solve_pose(
    action: str,
    t_sec: float,
    scale: float = 1.0,
    facing: int = 1,
    emotion: str = "neutral",
    lip_open: float = 0.0,
    lip_wide: float = 0.5,
    wind: float = 0.3,
    seed: int = 0,
) -> Pose:
    """Compute a full articulated 2D pose in local coordinates (origin = ground center)."""
    s = max(0.25, float(scale))
    f = 1 if facing >= 0 else -1
    act = (action or "idle").lower().strip()

    upper_arm = 30.0 * s
    lower_arm = 27.0 * s
    upper_leg = 36.0 * s
    lower_leg = 34.0 * s
    spine_len = 46.0 * s
    neck_len = 11.0 * s

    hip_y = -(upper_leg + lower_leg) * 0.96
    torso_lean = 0.0
    squash_x, squash_y = 1.0, 1.0

    # Default foot targets on ground (y = 0)
    l_foot = (-10.0 * s, 0.0)
    r_foot = (10.0 * s, 0.0)
    # Default relaxed hand targets
    l_hand_rel = (-22.0 * s, 14.0 * s)
    r_hand_rel = (22.0 * s, 14.0 * s)

    if act == "walk":
        cyc = t_sec * 2.0 * math.pi * 1.45
        stride = 26.0 * s
        lift = 14.0 * s
        hip_y += -abs(math.sin(cyc)) * 6.0 * s
        torso_lean = 0.08 * f
        l_foot = (f * stride * math.sin(cyc), -max(0.0, math.cos(cyc)) * lift)
        r_foot = (f * stride * math.sin(cyc + math.pi), -max(0.0, math.cos(cyc + math.pi)) * lift)
        l_hand_rel = (f * -20.0 * s * math.sin(cyc), 12.0 * s - abs(math.sin(cyc)) * 6.0 * s)
        r_hand_rel = (f * 20.0 * s * math.sin(cyc), 12.0 * s - abs(math.sin(cyc)) * 6.0 * s)
    elif act == "run":
        cyc = t_sec * 2.0 * math.pi * 2.6
        stride = 38.0 * s
        lift = 24.0 * s
        hip_y += -abs(math.sin(cyc)) * 11.0 * s - 4.0 * s
        torso_lean = 0.24 * f
        l_foot = (f * stride * math.sin(cyc), -max(0.0, math.cos(cyc)) * lift)
        r_foot = (f * stride * math.sin(cyc + math.pi), -max(0.0, math.cos(cyc + math.pi)) * lift)
        l_hand_rel = (f * -28.0 * s * math.sin(cyc) + f * 6 * s, -4.0 * s)
        r_hand_rel = (f * 28.0 * s * math.sin(cyc) + f * 6 * s, -4.0 * s)
    elif act == "wave":
        hip_y += math.sin(t_sec * 2.2) * 2.0 * s
        r_hand_rel = (f * (32.0 + 10.0 * math.sin(t_sec * 9.0)) * s, -40.0 * s + 5.0 * math.cos(t_sec * 9.0) * s)
        l_hand_rel = (-f * 18.0 * s, 14.0 * s)
    elif act == "point":
        torso_lean = 0.09 * f
        r_hand_rel = (f * 48.0 * s, -12.0 * s + 3.0 * math.sin(t_sec * 2.5) * s)
        l_hand_rel = (-f * 16.0 * s, 16.0 * s)
    elif act == "talk":
        beat = math.sin(t_sec * 5.2 + seed) * (0.35 + 0.65 * lip_open)
        hip_y += math.sin(t_sec * 2.8) * 1.8 * s
        r_hand_rel = (f * (24.0 + 11.0 * beat) * s, -8.0 * s - 12.0 * abs(beat) * s)
        l_hand_rel = (-f * (18.0 + 6.0 * math.cos(t_sec * 4.1)) * s, 2.0 * s - 6.0 * abs(beat) * s)
    elif act in ("hold", "give"):
        ext = 0.65 if act == "hold" else (0.75 + 0.25 * math.sin(min(math.pi, t_sec * 2.2)))
        r_hand_rel = (f * 42.0 * ext * s, -4.0 * s)
        l_hand_rel = (f * 26.0 * ext * s, 0.0 * s)
    elif act == "take":
        r_hand_rel = (f * 30.0 * s, -6.0 * s)
        l_hand_rel = (f * 18.0 * s, 4.0 * s)
    elif act == "jump":
        phase = t_sec % 1.4
        if phase < 0.25:  # anticipation crouch
            p = phase / 0.25
            hip_y += 16.0 * s * p
            squash_x, squash_y = 1.0 + 0.14 * p, 1.0 - 0.14 * p
            l_hand_rel = (-f * 20.0 * s, 16.0 * s)
            r_hand_rel = (f * 20.0 * s, 16.0 * s)
        elif phase < 0.95:  # airtime arc
            u = (phase - 0.25) / 0.70
            arc = 4.0 * u * (1.0 - u)
            hip_y -= 62.0 * s * arc
            squash_x, squash_y = 0.92, 1.08
            l_foot = (-14.0 * s, -38.0 * s * arc)
            r_foot = (14.0 * s, -30.0 * s * arc)
            l_hand_rel = (-f * 28.0 * s, -36.0 * s)
            r_hand_rel = (f * 28.0 * s, -36.0 * s)
        else:  # landing squash & recover
            u = (phase - 0.95) / 0.45
            sq = math.sin(u * math.pi)
            hip_y += 10.0 * s * sq
            squash_x, squash_y = 1.0 + 0.12 * sq, 1.0 - 0.12 * sq
    elif act == "react":
        recoil = math.sin(min(math.pi, t_sec * 4.5))
        torso_lean = -0.18 * f * recoil
        hip_y -= 4.0 * s * recoil
        l_hand_rel = (-f * 28.0 * s, -22.0 * s * recoil)
        r_hand_rel = (f * 28.0 * s, -26.0 * s * recoil)
    elif act in ("sit", "kneel"):
        hip_y = -(upper_leg * 0.45 + lower_leg * 0.45)
        l_foot = (f * 24.0 * s, 0.0)
        r_foot = (f * 10.0 * s, 0.0)
        r_hand_rel = (f * 20.0 * s, 8.0 * s)
        l_hand_rel = (-f * 14.0 * s, 10.0 * s)
    else:  # idle breathing
        breath = math.sin(t_sec * 2.1 + seed)
        hip_y += breath * 2.2 * s
        l_hand_rel = (-19.0 * s, 14.0 * s + breath * 2.0 * s)
        r_hand_rel = (19.0 * s, 14.0 * s + breath * 2.0 * s)

    pelvis: Point = (0.0, hip_y)
    chest: Point = (
        pelvis[0] + math.sin(torso_lean) * spine_len,
        pelvis[1] - math.cos(torso_lean) * spine_len,
    )
    neck: Point = (
        chest[0] + math.sin(torso_lean * 0.6) * neck_len,
        chest[1] - math.cos(torso_lean * 0.6) * neck_len,
    )
    head: Point = (neck[0], neck[1] - 18.0 * s)

    l_shoulder: Point = (chest[0] - 11.0 * s, chest[1] + 5.0 * s)
    r_shoulder: Point = (chest[0] + 11.0 * s, chest[1] + 5.0 * s)
    l_hip: Point = (pelvis[0] - 8.0 * s, pelvis[1])
    r_hip: Point = (pelvis[0] + 8.0 * s, pelvis[1])

    l_hand_target = (chest[0] + l_hand_rel[0], chest[1] + l_hand_rel[1])
    r_hand_target = (chest[0] + r_hand_rel[0], chest[1] + r_hand_rel[1])

    l_elbow, l_wrist = solve_two_bone_ik(l_shoulder, l_hand_target, upper_arm, lower_arm, bend_dir=-f)
    r_elbow, r_wrist = solve_two_bone_ik(r_shoulder, r_hand_target, upper_arm, lower_arm, bend_dir=f)
    l_knee, l_ankle = solve_two_bone_ik(l_hip, l_foot, upper_leg, lower_leg, bend_dir=f)
    r_knee, r_ankle = solve_two_bone_ik(r_hip, r_foot, upper_leg, lower_leg, bend_dir=f)

    # Secondary spring-like scarf ribbon gently draping behind neck
    scarf_trail: List[Point] = [(neck[0], neck[1] + 4.0 * s)]
    for i in range(1, 5):
        u = i / 4.0
        sway = math.sin(t_sec * 4.2 - i * 0.8 + seed) * (2.5 + 2.2 * wind) * s * u
        scarf_trail.append(
            (
                neck[0] - f * (5.5 * i + 5.0 * wind * i) * s,
                neck[1] + (4.0 + 7.5 * i) * s + sway,
            )
        )

    joints = {
        "pelvis": pelvis,
        "chest": chest,
        "neck": neck,
        "head": head,
        "l_shoulder": l_shoulder,
        "r_shoulder": r_shoulder,
        "l_elbow": l_elbow,
        "r_elbow": r_elbow,
        "l_wrist": l_wrist,
        "r_wrist": r_wrist,
        "l_hip": l_hip,
        "r_hip": r_hip,
        "l_knee": l_knee,
        "r_knee": r_knee,
        "l_ankle": l_ankle,
        "r_ankle": r_ankle,
    }
    bone_lengths = {
        "upper_arm": upper_arm,
        "lower_arm": lower_arm,
        "upper_leg": upper_leg,
        "lower_leg": lower_leg,
    }
    face = compute_facial_rig(emotion, t_sec, lip_open=lip_open, lip_wide=lip_wide, seed=seed)
    return Pose(
        joints=joints,
        bone_lengths=bone_lengths,
        squash_x=squash_x,
        squash_y=squash_y,
        facing=f,
        face=face,
        scarf_trail=scarf_trail,
    )


def verify_pose_invariants(pose: Pose, tolerance: float = 0.015) -> Dict:
    """Check finite coordinates and limb bone length preservation."""
    issues: List[str] = []
    for jname, (jx, jy) in pose.joints.items():
        if not (math.isfinite(jx) and math.isfinite(jy)):
            issues.append(f"non-finite joint {jname}")

    pairs = [
        ("l_shoulder", "l_elbow", "upper_arm"),
        ("l_elbow", "l_wrist", "lower_arm"),
        ("r_shoulder", "r_elbow", "upper_arm"),
        ("r_elbow", "r_wrist", "lower_arm"),
        ("l_hip", "l_knee", "upper_leg"),
        ("l_knee", "l_ankle", "lower_leg"),
        ("r_hip", "r_knee", "upper_leg"),
        ("r_knee", "r_ankle", "lower_leg"),
    ]
    max_err = 0.0
    for a, b, lname in pairs:
        ax, ay = pose.joints[a]
        bx, by = pose.joints[b]
        actual = math.hypot(bx - ax, by - ay)
        expected = pose.bone_lengths[lname]
        err = abs(actual - expected) / max(1e-6, expected)
        max_err = max(max_err, err)
        if err > tolerance:
            issues.append(f"limb {a}->{b} stretched/compressed by {err:.4f}")

    return {"ok": len(issues) == 0, "max_bone_error_ratio": round(max_err, 6), "issues": issues}
