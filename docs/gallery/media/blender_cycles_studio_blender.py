# EraTrace Studio — Editable Blender Script (EraTrace Cycles Studio)
# Run: blender --background --python blender_cycles_studio_blender.py
import math
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
if scene.render.engine == "CYCLES":
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.use_denoising = False
scene.render.resolution_x = 960
scene.render.resolution_y = 540
scene.render.fps = 12
scene.frame_start = 1
scene.frame_end = 60
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.filepath = "/home/antigravity/dj4550797-lab/EraTrace/docs/gallery/media/blender_cycles_studio.mp4"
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

# Orbit camera rig
bpy.ops.object.empty_add(location=(0, 0, 1.25))
pivot = bpy.context.active_object
bpy.ops.object.camera_add(location=(0, -6.2, 2.25), rotation=(1.36, 0, 0))
cam = bpy.context.active_object
cam.parent = pivot
scene.camera = cam

# Smooth animation keyframes
for f, ang, tilt in [(1, -0.65, 0.25), (30, 0.0, 1.15), (60, 0.85, 2.05)]:
    pivot.rotation_euler = (0, 0, ang)
    pivot.keyframe_insert("rotation_euler", frame=f)
    ring1.rotation_euler = (tilt, tilt * 0.65, ang * 1.4)
    ring1.keyframe_insert("rotation_euler", frame=f)

bpy.ops.render.render(animation=True)
print("ERATRACE_BLENDER_DONE:", "/home/antigravity/dj4550797-lab/EraTrace/docs/gallery/media/blender_cycles_studio.mp4")
