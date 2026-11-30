"""Test Blender (Cycles CPU) : une graine germe dans la terre, macro réaliste.  python germ.py START END OUTDIR [samples]"""
import bpy, math, random, sys
a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; SAMP = int(sys.argv[4]) if len(sys.argv) > 4 else 24
FPS = 12; N = 8 * FPS
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = SAMP; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"
sc.cycles.max_bounces = 4; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.render.threads = 2
sc.render.resolution_x, sc.render.resolution_y = 540, 960; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, N
sc.render.image_settings.file_format = "PNG"; sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = -0.4
def mat(name, col, rough=0.8, sss=0.0, spec=0.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough
    if sss: p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (0.01, 0.02, 0.005)
    return m
def bump(m, scale, strength):
    t = m.node_tree; n = t.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 10
    bm = t.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = strength
    t.links.new(n.outputs["Fac"], bm.inputs["Height"]); t.links.new(bm.outputs["Normal"], t.nodes["Principled BSDF"].inputs["Normal"])
# terre
bpy.ops.mesh.primitive_plane_add(size=0.5); soil = bpy.context.object; sm = soil.modifiers.new("s", "SUBSURF"); sm.subdivision_type = "SIMPLE"; sm.levels = 7; sm.render_levels = 7
tex = bpy.data.textures.new("c", "CLOUDS"); tex.noise_scale = 0.03; d = soil.modifiers.new("d", "DISPLACE"); d.texture = tex; d.strength = 0.012; d.mid_level = 0.45
ms = mat("soil", (0.07, 0.04, 0.025), 0.95); bump(ms, 900, 0.8); soil.data.materials.append(ms)
random.seed(4)
for i in range(70):
    r = random.uniform(0.0015, 0.005); bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2, location=(random.uniform(-.14, .14), random.uniform(-.14, .14), random.uniform(0, .004)))
    o = bpy.context.object; o.scale = (1, random.uniform(.7, 1), random.uniform(.5, .8)); bpy.ops.object.shade_smooth()
    o.data.materials.append(mat("p%d" % i, (random.uniform(.12, .3),) * 3 if False else (random.uniform(.15, .28), random.uniform(.1, .2), random.uniform(.06, .12)), 0.7))
# graine
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24, location=(0, 0, 0.0035)); seed = bpy.context.object; seed.scale = (0.012, 0.0072, 0.0068); seed.rotation_euler = (0, 0.15, 0.3)
bpy.ops.object.shade_smooth(); mseed = mat("seed", (0.45, 0.26, 0.11), 0.45, 0.1); bump(mseed, 400, 0.4); seed.data.materials.append(mseed)
for f, s in ((1, 1.0), (30, 1.0), (50, 1.18)): seed.scale = (0.012 * s, 0.0072 * s, 0.0068 * s); seed.keyframe_insert("scale", frame=f)
# tige
cu = bpy.data.curves.new("stem", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
pts = [(0.006, 0, 0.007), (0.003, 0.002, 0.03), (-0.004, 0.001, 0.058)]
for p, c in zip(sp.bezier_points, pts): p.co = c; p.handle_left_type = p.handle_right_type = "AUTO"
cu.bevel_depth = 0.0013; cu.bevel_resolution = 4; cu.use_fill_caps = True; stem = bpy.data.objects.new("stem", cu); sc.collection.objects.link(stem)
stem.data.materials.append(mat("stem", (0.55, 0.72, 0.25), 0.5, 0.25)); cu.bevel_factor_end = 0.0
for f, v in ((38, 0.0), (82, 1.0)): cu.bevel_factor_end = v; cu.keyframe_insert("bevel_factor_end", frame=f)
# feuilles
ml = mat("leaf", (0.18, 0.5, 0.12), 0.45, 0.3); bump(ml, 600, 0.3)
for sd in (-1, 1):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=32, ring_count=16, location=(-0.004, 0.001, 0.058)); lf = bpy.context.object; bpy.ops.object.shade_smooth(); lf.data.materials.append(ml)
    for f, sc_, rz in ((78, 0.0001, 0.0), (96, 1.0, 1.0)):
        lf.scale = (0.012 * sc_ + 1e-6, 0.0045 * sc_ + 1e-6, 0.0012 * sc_ + 1e-6); lf.rotation_euler = (0, -sd * math.radians(70 - 45 * rz), 0); lf.location = (-0.004 + sd * 0.006 * sc_, 0.001, 0.058 + 0.001 * sc_)
        lf.keyframe_insert("scale", frame=f); lf.keyframe_insert("rotation_euler", frame=f); lf.keyframe_insert("location", frame=f)
# goutte d'eau
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.006, segments=32, ring_count=16, location=(-0.016, -0.012, 0.0035)); dr = bpy.context.object; dr.scale = (1, 1, 0.8); bpy.ops.object.shade_smooth()
gm = bpy.data.materials.new("water"); gm.use_nodes = True; g = gm.node_tree.nodes["Principled BSDF"]; g.inputs["Transmission Weight"].default_value = 1.0; g.inputs["Roughness"].default_value = 0.02; g.inputs["IOR"].default_value = 1.33; dr.data.materials.append(gm)
# lumière
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bgn = w.node_tree.nodes["Background"]; bgn.inputs["Color"].default_value = (0.35, 0.45, 0.6, 1); bgn.inputs["Strength"].default_value = 0.18
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 2.6; sun.color = (1.0, 0.82, 0.6); sun.angle = math.radians(2); so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(70), 0, math.radians(35))
rim = bpy.data.lights.new("rim", "AREA"); rim.energy = 1.2; rim.size = 0.15; rim.color = (0.7, 0.85, 1.0); ro = bpy.data.objects.new("rim", rim); sc.collection.objects.link(ro); ro.location = (-0.08, 0.1, 0.07); ro.rotation_euler = (math.radians(120), 0, math.radians(-150))
# caméra macro + profondeur de champ
cam = bpy.data.cameras.new("cam"); cam.lens = 70; cam.sensor_width = 36; cam.dof.use_dof = True; cam.dof.aperture_fstop = 4.0
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
tgt = bpy.data.objects.new("t", None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 0.012); cam.dof.focus_object = tgt
c = co.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
for f, (x, y, z), tz in ((1, (0.06, -0.26, 0.05), 0.008), (N, (0.0, -0.21, 0.085), 0.038)):
    co.location = (x, y, z); co.keyframe_insert("location", frame=f); tgt.location = (0, 0, tz); tgt.keyframe_insert("location", frame=f)
import os; os.makedirs(out, exist_ok=True)
for f in range(a, b + 1):
    sc.frame_set(f); sc.render.filepath = f"{out}/frame_{f:04d}.png"; bpy.ops.render.render(write_still=True)
