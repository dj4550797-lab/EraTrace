"""Parameterized Blender 4.0 Cycles/Eevee CGI scene builder & headless runner.

Replaces hardcoded demo scenes with configurable subjects, lighting rigs, camera
choreography, and materials — always compatible with Ubuntu Blender 4.0 headless CPU.
"""

from __future__ import annotations

import os
import shutil
import subprocess
from typing import Any, Dict, Optional

SUBJECTS = ("product_capsule", "monolith_glass", "kinetic_rings", "architectural_blocks")
LIGHTING_RIGS = ("studio_warm_rim", "cyber_neon", "daylight_soft")
CAMERA_MOVES = ("orbit", "dolly_in", "crane_up")


def generate_parameterized_blender_script(
    out_py: str,
    output_mp4: str,
    *,
    subject: str = "product_capsule",
    lighting: str = "studio_warm_rim",
    camera_move: str = "orbit",
    engine: str = "CYCLES",
    width: int = 960,
    height: int = 540,
    fps: int = 12,
    frames: int = 60,
    samples: int = 10,
) -> str:
    """Write a complete, reusable, physically-shaded animated Blender Python scene."""
    if subject not in SUBJECTS:
        subject = "product_capsule"
    if lighting not in LIGHTING_RIGS:
        lighting = "studio_warm_rim"
    if camera_move not in CAMERA_MOVES:
        camera_move = "orbit"

    os.makedirs(os.path.dirname(os.path.abspath(out_py)), exist_ok=True)
    target_mp4 = os.path.abspath(output_mp4)

    world_col = {
        "studio_warm_rim": "(0.03, 0.04, 0.07, 1.0)",
        "cyber_neon": "(0.02, 0.02, 0.06, 1.0)",
        "daylight_soft": "(0.42, 0.58, 0.80, 1.0)",
    }[lighting]
    lights_cfg = {
        "studio_warm_rim": [
            ("Key", (4.5, -3.6, 5.2), (0.85, 0, 0.85), (1.0, 0.88, 0.72), 280, 3.2),
            ("Rim", (-4.4, 3.8, 3.8), (-0.95, 0, -0.75), (0.38, 0.78, 1.0), 310, 2.8),
            ("Fill", (-4.5, -2.5, 2.4), (1.15, 0, -1.05), (0.80, 0.86, 1.0), 95, 4.0),
        ],
        "cyber_neon": [
            ("Key", (4.0, -3.2, 4.2), (0.90, 0, 0.80), (0.18, 0.85, 1.0), 340, 2.8),
            ("Rim", (-4.2, 3.5, 3.4), (-0.95, 0, -0.78), (1.0, 0.18, 0.62), 360, 2.6),
            ("Fill", (0.0, -4.8, 1.8), (1.28, 0, 0.0), (0.55, 0.35, 1.0), 90, 4.2),
        ],
        "daylight_soft": [
            ("Sun", (5.5, -4.2, 7.5), (0.72, 0, 0.78), (1.0, 0.96, 0.90), 360, 5.5),
            ("Sky", (-5.0, 3.8, 5.2), (-0.82, 0, -0.75), (0.72, 0.86, 1.0), 190, 6.0),
            ("Bounce", (0.0, -3.5, 1.6), (1.35, 0, 0.0), (0.92, 0.88, 0.82), 85, 5.0),
        ],
    }[lighting]

    cam_keyframes = {
        "orbit": f"[(1, -0.75, 0.0, -7.8, 2.55), ({max(2, frames//2)}, 0.0, 0.0, -7.6, 2.45), ({frames}, 0.85, 0.0, -7.8, 2.55)]",
        "dolly_in": f"[(1, -0.25, 0.0, -9.2, 2.65), ({max(2, frames//2)}, -0.05, 0.0, -7.2, 2.25), ({frames}, 0.15, 0.0, -5.8, 1.95)]",
        "crane_up": f"[(1, -0.35, 0.0, -7.6, 1.15), ({max(2, frames//2)}, 0.0, 0.0, -7.8, 2.35), ({frames}, 0.35, 0.0, -8.2, 3.85)]",
    }[camera_move]

    code = f'''# EraTrace Parameterized Blender 4.0 Scene ({subject} / {lighting} / {camera_move})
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
scene.render.filepath = "{target_mp4}"
vitems = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
scene.view_settings.view_transform = "AgX" if "AgX" in vitems else "Filmic"

world = bpy.data.worlds.new("ETWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = {world_col}
    bg.inputs[1].default_value = 0.72

def make_mat(name, color, metallic=0.0, rough=0.35, emit=None, emit_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if emit is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emit
        bsdf.inputs["Emission Strength"].default_value = emit_str
    return m

# Studio floor + stepped dark plinth
bpy.ops.mesh.primitive_plane_add(size=32, location=(0, 0, 0))
floor = bpy.context.active_object
floor.data.materials.append(make_mat("FloorMat", (0.04, 0.05, 0.08, 1.0), 0.35, 0.22))

bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.95, depth=0.22, location=(0, 0, 0.11))
plinth = bpy.context.active_object
plinth.data.materials.append(make_mat("PlinthMat", (0.09, 0.11, 0.16, 1.0), 0.85, 0.26))

gold = make_mat("BrushedGold", (0.91, 0.70, 0.31, 1.0), 1.0, 0.18)
matte = make_mat("AnodizedSlate", (0.10, 0.12, 0.16, 1.0), 0.82, 0.28)
glow = make_mat("CoreGlow", (0.18, 0.82, 0.96, 1.0), 0.0, 0.08, emit=(0.18, 0.82, 0.96, 1.0), emit_str=2.2)

hero_objs = []
subject = "{subject}"
if subject == "product_capsule":
    # Sleek vertical audio/camera capsule with brushed gold accent bands
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.72, depth=1.95, location=(0, 0, 1.38))
    body = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    body.data.materials.append(matte)
    hero_objs.append(body)
    for z_ring in (0.72, 1.38, 2.04):
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=20, major_radius=0.74, minor_radius=0.055, location=(0, 0, z_ring))
        r = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        r.data.materials.append(gold)
        hero_objs.append(r)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.38, location=(0, -0.58, 1.62))
    lens = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    lens.data.materials.append(glow)
    hero_objs.append(lens)
elif subject == "monolith_glass":
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 1.45), scale=(1.1, 0.42, 2.4))
    mono = bpy.context.active_object
    mono.data.materials.append(glow)
    hero_objs.append(mono)
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=24, major_radius=1.25, minor_radius=0.09, location=(0, 0, 1.45))
    halo = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    halo.data.materials.append(gold)
    hero_objs.append(halo)
elif subject == "architectural_blocks":
    for idx, (loc, sc, m) in enumerate([
        ((-0.6, 0.0, 0.9), (1.1, 1.1, 1.6), matte),
        ((0.55, -0.25, 1.35), (0.9, 0.9, 2.5), gold),
        ((0.0, 0.45, 0.75), (1.8, 0.65, 1.25), glow),
    ]):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, scale=sc)
        ob = bpy.context.active_object
        ob.data.materials.append(m)
        hero_objs.append(ob)
else:
    bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=28, major_radius=1.08, minor_radius=0.16, location=(0, 0, 1.38))
    r1 = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    r1.data.materials.append(gold)
    hero_objs.append(r1)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=0.58, location=(0, 0, 1.38))
    c1 = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    c1.data.materials.append(glow)
    hero_objs.append(c1)

for name, loc, rot, color, energy, size in {lights_cfg}:
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    lt = bpy.context.active_object
    lt.name = name
    lt.data.energy = energy
    lt.data.color = color
    lt.data.size = size

bpy.ops.object.empty_add(location=(0, 0, 1.22))
pivot = bpy.context.active_object
bpy.ops.object.camera_add(location=(0, -7.8, 2.55), rotation=(1.39, 0, 0))
cam = bpy.context.active_object
cam.parent = pivot
scene.camera = cam

for f, ang, rx, cy, cz in {cam_keyframes}:
    pivot.rotation_euler = (rx, 0, ang)
    pivot.keyframe_insert("rotation_euler", frame=f)
    cam.location = (0, cy, cz)
    cam.keyframe_insert("location", frame=f)
    if subject == "kinetic_rings" and hero_objs:
        hero_objs[0].rotation_euler = (f * 0.04, f * 0.025, ang)
        hero_objs[0].keyframe_insert("rotation_euler", frame=f)

bpy.ops.render.render(animation=True)
print("ERATRACE_BLENDER_DONE:", "{target_mp4}")
'''
    with open(out_py, "w", encoding="utf-8") as fh:
        fh.write(code)
    return out_py


def run_parameterized_blender(
    out_mp4: str,
    *,
    subject: str = "product_capsule",
    lighting: str = "studio_warm_rim",
    camera_move: str = "orbit",
    width: int = 960,
    height: int = 540,
    fps: int = 12,
    frames: int = 60,
    samples: int = 10,
    script_path: Optional[str] = None,
) -> Dict[str, Any]:
    blender = shutil.which("blender")
    if not blender:
        return {"ok": False, "error": "Blender is not installed locally."}
    py_path = script_path or (os.path.splitext(out_mp4)[0] + "_param_blender.py")
    generate_parameterized_blender_script(
        py_path, out_mp4,
        subject=subject, lighting=lighting, camera_move=camera_move,
        width=width, height=height, fps=fps, frames=frames, samples=samples,
    )
    res = subprocess.run([blender, "--background", "--python", py_path], capture_output=True, text=True, timeout=600, shell=False)
    ok = res.returncode == 0 and os.path.exists(out_mp4) and os.path.getsize(out_mp4) > 1000
    return {"ok": ok, "video": os.path.abspath(out_mp4), "script": os.path.abspath(py_path), "returncode": res.returncode, "log_tail": (res.stdout + res.stderr)[-400:]}
