"""Optional Blender Eevee/Cycles and Manim Community scene adapters.

Never fakes rendering when Blender or Manim is absent; generates clean editable
scripts and reports exact install/render instructions honestly.
"""

from __future__ import annotations

import os
import shutil


def generate_blender_script(out_py: str, title: str = "EraTrace Blender Scene", engine: str = "BLENDER_EEVEE_NEXT") -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_py)), exist_ok=True)
    code = f'''# Editable EraTrace Blender script ({title}) — run with: blender --background --python {os.path.basename(out_py)}
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "{engine}"
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.render.fps = 24
scene.frame_start = 1
scene.frame_end = 120

# Sun light + studio ground + beveled centerpiece monolith
bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=1.2, location=(0, 0, 1.2))
bpy.ops.object.light_add(type="SUN", location=(6, -6, 10))
bpy.ops.object.camera_add(location=(0, -7.5, 2.8), rotation=(1.25, 0, 0))
scene.camera = bpy.context.object
scene.render.filepath = "//eratrace_blender_out.mp4"
scene.render.image_settings.file_format = "FFMPEG"
print("EraTrace Blender template ready:", "{title}")
'''
    with open(out_py, "w", encoding="utf-8") as fh:
        fh.write(code)
    return out_py


def generate_manim_script(out_py: str, title: str = "EraTrace Math Scene") -> str:
    os.makedirs(os.path.dirname(os.path.abspath(out_py)), exist_ok=True)
    code = f'''# Editable EraTrace Manim Community script — run with: manim -pql {os.path.basename(out_py)} EraTraceDemo
from manim import *

class EraTraceDemo(Scene):
    def construct(self):
        heading = Text("{title}", font_size=40, color=GOLD)
        axes = Axes(x_range=[-4, 4, 1], y_range=[-2, 2, 1], tips=True)
        curve = axes.plot(lambda x: np.sin(x) * np.exp(-0.12 * x**2), color=TEAL)
        self.play(Write(heading))
        self.play(heading.animate.to_edge(UP))
        self.play(Create(axes), Create(curve), run_time=2.5)
        self.wait(1)
'''
    with open(out_py, "w", encoding="utf-8") as fh:
        fh.write(code)
    return out_py


def adapter_status() -> dict:
    return {
        "blender_installed": bool(shutil.which("blender")),
        "manim_installed": bool(shutil.which("manim")),
    }
