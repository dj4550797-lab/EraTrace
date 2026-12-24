"""Real Blender Eevee/Cycles and Manim Community runners + editable script generators.

Executes real local subprocess renders (`shell=False`) whenever Blender or Manim
is installed on the host, while staying strictly free and reporting honestly when absent.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from typing import Any, Dict, Optional


def generate_blender_script(
    out_py: str,
    title: str = "EraTrace Blender Scene",
    engine: str = "CYCLES",
    output_mp4: Optional[str] = None,
    width: int = 1280,
    height: int = 720,
    fps: int = 24,
    frames: int = 96,
    samples: int = 16,
) -> str:
    """Write a complete, physically-shaded, animated Blender Python scene (glass, brushed metal, studio lighting)."""
    os.makedirs(os.path.dirname(os.path.abspath(out_py)), exist_ok=True)
    target_out = os.path.abspath(output_mp4 or os.path.join(os.path.dirname(out_py), "eratrace_blender.mp4"))
    code = f'''# EraTrace Studio — Editable Blender Script ({title})
# Run: blender --background --python {os.path.basename(out_py)}
import math
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "{engine}"
if scene.render.engine == "CYCLES":
    scene.cycles.device = "CPU"
    scene.cycles.samples = {int(samples)}
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
scene.render.resolution_x = {int(width)}
scene.render.resolution_y = {int(height)}
scene.render.fps = {int(fps)}
scene.frame_start = 1
scene.frame_end = {int(frames)}
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.filepath = "{target_out}"
scene.view_settings.view_transform = "AgX" if "AgX" in [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items] else "Filmic"

# Rich studio gradient world
world = bpy.data.worlds.new("EraTraceWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.04, 0.06, 0.11, 1.0)
    bg.inputs[1].default_value = 0.7

# Glossy obsidian studio floor
bpy.ops.mesh.primitive_plane_add(size=28, location=(0, 0, 0))
floor = bpy.context.active_object
fmat = bpy.data.materials.new("ObsidianFloor")
fmat.use_nodes = True
fbsdf = fmat.node_tree.nodes["Principled BSDF"]
fbsdf.inputs["Base Color"].default_value = (0.03, 0.04, 0.06, 1.0)
fbsdf.inputs["Metallic"].default_value = 0.35
fbsdf.inputs["Roughness"].default_value = 0.18
floor.data.materials.append(fmat)

# Sculpted brushed-gold plinth ring
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.9, depth=0.22, location=(0, 0, 0.11))
plinth = bpy.context.active_object
bpy.ops.object.modifier_add(type="BEVEL")
plinth.modifiers["Bevel"].width = 0.04
plinth.modifiers["Bevel"].segments = 4
pmat = bpy.data.materials.new("DarkAnodized")
pmat.use_nodes = True
pbsdf = pmat.node_tree.nodes["Principled BSDF"]
pbsdf.inputs["Base Color"].default_value = (0.08, 0.11, 0.16, 1.0)
pbsdf.inputs["Metallic"].default_value = 0.88
pbsdf.inputs["Roughness"].default_value = 0.24
plinth.data.materials.append(pmat)

# Brushed gold hero torus knot / sculptural rings
gmat = bpy.data.materials.new("BrushedGold")
gmat.use_nodes = True
gbsdf = gmat.node_tree.nodes["Principled BSDF"]
gbsdf.inputs["Base Color"].default_value = (0.91, 0.69, 0.32, 1.0)
gbsdf.inputs["Metallic"].default_value = 1.0
gbsdf.inputs["Roughness"].default_value = 0.19

bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=28, major_radius=1.05, minor_radius=0.18, location=(0, 0, 1.35))
ring1 = bpy.context.active_object
bpy.ops.object.shade_smooth()
ring1.data.materials.append(gmat)

# Glowing cyan glass core sphere
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.62, location=(0, 0, 1.35))
core = bpy.context.active_object
bpy.ops.object.shade_smooth()
cmat = bpy.data.materials.new("CyanCore")
cmat.use_nodes = True
cbsdf = cmat.node_tree.nodes["Principled BSDF"]
cbsdf.inputs["Base Color"].default_value = (0.18, 0.78, 0.94, 1.0)
cbsdf.inputs["Roughness"].default_value = 0.08
if "Emission Color" in cbsdf.inputs:
    cbsdf.inputs["Emission Color"].default_value = (0.18, 0.78, 0.94, 1.0)
    cbsdf.inputs["Emission Strength"].default_value = 1.6
core.data.materials.append(cmat)

# Three-point studio area lighting
for name, loc, rot, color, energy, size in [
    ("KeyLight", (4.5, -3.8, 5.2), (0.85, 0.0, 0.85), (1.0, 0.89, 0.74), 260, 3.2),
    ("RimLight", (-4.2, 4.0, 3.8), (-0.95, 0.0, -0.75), (0.35, 0.78, 1.0), 310, 2.8),
    ("FillLight", (-4.5, -2.5, 2.6), (1.15, 0.0, -1.05), (0.78, 0.85, 1.0), 90, 4.0),
]:
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    lt = bpy.context.active_object
    lt.name = name
    lt.data.energy = energy
    lt.data.color = color
    lt.data.size = size

# Orbit camera rig (framed to show plinth, ring, core, and floor reflection)
bpy.ops.object.empty_add(location=(0, 0, 1.15))
pivot = bpy.context.active_object
bpy.ops.object.camera_add(location=(0, -7.8, 2.65), rotation=(1.39, 0, 0))
cam = bpy.context.active_object
cam.parent = pivot
scene.camera = cam

# Smooth animation keyframes
for f, ang, tilt in [(1, -0.65, 0.25), ({int(frames)//2}, 0.0, 1.15), ({int(frames)}, 0.85, 2.05)]:
    pivot.rotation_euler = (0, 0, ang)
    pivot.keyframe_insert("rotation_euler", frame=f)
    ring1.rotation_euler = (tilt, tilt * 0.65, ang * 1.4)
    ring1.keyframe_insert("rotation_euler", frame=f)

bpy.ops.render.render(animation=True)
print("ERATRACE_BLENDER_DONE:", "{target_out}")
'''
    with open(out_py, "w", encoding="utf-8") as fh:
        fh.write(code)
    return out_py


def run_blender_render(
    out_mp4: str,
    title: str = "EraTrace Cycles Studio",
    engine: str = "CYCLES",
    width: int = 960,
    height: int = 540,
    fps: int = 24,
    frames: int = 72,
    samples: int = 12,
    script_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Execute a real headless Blender render via subprocess (`shell=False`)."""
    blender = shutil.which("blender")
    if not blender:
        return {"ok": False, "error": "Blender is not installed locally."}
    py_path = script_path or (os.path.splitext(out_mp4)[0] + "_blender.py")
    generate_blender_script(py_path, title=title, engine=engine, output_mp4=out_mp4, width=width, height=height, fps=fps, frames=frames, samples=samples)
    cmd = [blender, "--background", "--python", py_path]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=600, shell=False)
    ok = res.returncode == 0 and os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 1000
    return {"ok": ok, "video": os.path.abspath(out_mp4), "script": os.path.abspath(py_path), "returncode": res.returncode, "log_tail": (res.stdout + res.stderr)[-400:]}


def generate_manim_script(out_py: str, title: str = "Fourier & Wave Harmonics") -> str:
    """Write a polished, real mathematical animation script for Manim Community."""
    os.makedirs(os.path.dirname(os.path.abspath(out_py)), exist_ok=True)
    code = f'''# EraTrace Studio — Editable Manim Community Script
# Run: manim -qm {os.path.basename(out_py)} EraTraceMathScene
import numpy as np
from manim import *

class EraTraceMathScene(Scene):
    def construct(self):
        self.camera.background_color = "#0b111e"
        badge = Text("ERATRACE  •  MANIM MATH ENGINE", font_size=20, color=TEAL_B).to_corner(UL, buff=0.45)
        heading = Text("{title}", font_size=38, weight=BOLD, color=WHITE).next_to(badge, DOWN, aligned_edge=LEFT, buff=0.18)
        axes = Axes(
            x_range=[-4.5, 4.5, 1],
            y_range=[-2.2, 2.2, 1],
            x_length=10.4,
            y_length=4.6,
            axis_config={{"color": GREY_B, "include_tip": True}},
        ).shift(DOWN * 0.55)
        x_lbl = Text("x", font_size=22, color=GREY_B).next_to(axes.x_axis.get_end(), RIGHT, buff=0.18)
        y_lbl = Text("f(x)", font_size=22, color=GREY_B).next_to(axes.y_axis.get_end(), UP, buff=0.18)
        grid_labels = VGroup(x_lbl, y_lbl)

        self.play(FadeIn(badge, shift=DOWN*0.2), Write(heading), run_time=1.0)
        self.play(Create(axes), FadeIn(grid_labels), run_time=1.3)

        w1 = axes.plot(lambda x: np.sin(x), color=BLUE_C, stroke_width=4)
        w2 = axes.plot(lambda x: np.sin(x) + 0.5 * np.sin(3 * x), color=GOLD_C, stroke_width=4)
        w3 = axes.plot(lambda x: np.sin(x) + 0.5 * np.sin(3 * x) + 0.3 * np.sin(5 * x), color=TEAL_A, stroke_width=5)

        lbl1 = Text("f₁(x) = sin(x)", color=BLUE_C, font_size=26, weight=BOLD).to_corner(UR, buff=0.55)
        lbl2 = Text("f₃(x) = sin(x) + ½ sin(3x)", color=GOLD_C, font_size=26, weight=BOLD).to_corner(UR, buff=0.55)
        lbl3 = Text("f₅(x) = Σ (1/k) sin(kx), k=1,3,5", color=TEAL_A, font_size=24, weight=BOLD).to_corner(UR, buff=0.55)

        self.play(Create(w1), Write(lbl1), run_time=1.8)
        self.wait(0.6)
        self.play(Transform(w1, w2), Transform(lbl1, lbl2), run_time=1.8)
        self.wait(0.6)
        self.play(Transform(w1, w3), Transform(lbl1, lbl3), run_time=1.8)
        self.wait(1.4)
'''
    with open(out_py, "w", encoding="utf-8") as fh:
        fh.write(code)
    return out_py


def run_manim_render(
    out_mp4: str,
    title: str = "Harmonic Wave Synthesis",
    quality: str = "h",  # l=480p, m=720p, h=1080p
    script_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Execute a real Manim Community render via subprocess (`shell=False`)."""
    manim = shutil.which("manim")
    if not manim:
        return {"ok": False, "error": "Manim Community is not installed locally."}
    work_dir = os.path.dirname(os.path.abspath(out_mp4))
    os.makedirs(work_dir, exist_ok=True)
    py_path = script_path or os.path.join(work_dir, "eratrace_manim.py")
    generate_manim_script(py_path, title=title)
    cmd = [manim, f"-q{quality}", "--media_dir", os.path.join(work_dir, "_manim_media"), "-o", os.path.basename(out_mp4), py_path, "EraTraceMathScene"]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=300, shell=False)
    found = None
    media_root = os.path.join(work_dir, "_manim_media", "videos")
    if os.path.isdir(media_root):
        for root, _, files in os.walk(media_root):
            if os.path.basename(out_mp4) in files:
                found = os.path.join(root, os.path.basename(out_mp4))
                break
    if found and os.path.exists(found):
        shutil.copy2(found, out_mp4)
    ok = res.returncode == 0 and os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 1000
    return {"ok": ok, "video": os.path.abspath(out_mp4), "script": os.path.abspath(py_path), "returncode": res.returncode, "log_tail": (res.stdout + res.stderr)[-400:]}


def adapter_status() -> dict:
    return {
        "blender_installed": bool(shutil.which("blender")),
        "manim_installed": bool(shutil.which("manim")),
    }
