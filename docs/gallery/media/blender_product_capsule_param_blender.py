# EraTrace Parameterized Blender 4.0 Scene (product_capsule / cyber_neon / dolly_in)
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
scene.frame_end = 48
scene.render.image_settings.file_format = "FFMPEG"
scene.render.ffmpeg.format = "MPEG4"
scene.render.ffmpeg.codec = "H264"
scene.render.ffmpeg.constant_rate_factor = "HIGH"
scene.render.filepath = "/home/antigravity/dj4550797-lab/EraTrace/docs/gallery/media/blender_product_capsule.mp4"
vitems = [i.identifier for i in scene.view_settings.bl_rna.properties["view_transform"].enum_items]
scene.view_settings.view_transform = "AgX" if "AgX" in vitems else "Filmic"

world = bpy.data.worlds.new("ETWorld")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background")
if bg:
    bg.inputs[0].default_value = (0.02, 0.02, 0.06, 1.0)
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
subject = "product_capsule"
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

for name, loc, rot, color, energy, size in [('Key', (4.0, -3.2, 4.2), (0.9, 0, 0.8), (0.18, 0.85, 1.0), 340, 2.8), ('Rim', (-4.2, 3.5, 3.4), (-0.95, 0, -0.78), (1.0, 0.18, 0.62), 360, 2.6), ('Fill', (0.0, -4.8, 1.8), (1.28, 0, 0.0), (0.55, 0.35, 1.0), 90, 4.2)]:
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

for f, ang, rx, cy, cz in [(1, -0.25, 0.0, -9.2, 2.65), (24, -0.05, 0.0, -7.2, 2.25), (48, 0.15, 0.0, -5.8, 1.95)]:
    pivot.rotation_euler = (rx, 0, ang)
    pivot.keyframe_insert("rotation_euler", frame=f)
    cam.location = (0, cy, cz)
    cam.keyframe_insert("location", frame=f)
    if subject == "kinetic_rings" and hero_objs:
        hero_objs[0].rotation_euler = (f * 0.04, f * 0.025, ang)
        hero_objs[0].keyframe_insert("rotation_euler", frame=f)

bpy.ops.render.render(animation=True)
print("ERATRACE_BLENDER_DONE:", "/home/antigravity/dj4550797-lab/EraTrace/docs/gallery/media/blender_product_capsule.mp4")
