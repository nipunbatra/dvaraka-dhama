"""Contact sheets of assets_raw/nature.glb with the painted textures bound by material name (development aid).

    Blender -b --factory-startup -P blender/nature_preview.py -- --glb X --out DIR --shot name:node[,node..]:dist:height:az [...]
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
argv = sys.argv[sys.argv.index("--") + 1:]


def opt(k, d=None):
    return argv[argv.index(k) + 1] if k in argv else d


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=opt("--glb", os.path.join(ROOT, "assets_raw", "nature.glb")))
objs = {o.name: o for o in sc.objects if o.type == "MESH"}


def material(m, kind):
    nt = m.node_tree if m.node_tree else None
    if nt is None:
        m.use_nodes = True; nt = m.node_tree
    nt.nodes.clear()
    N = nt.nodes.new
    L = nt.links.new
    out = N("ShaderNodeOutputMaterial"); b = N("ShaderNodeBsdfPrincipled")
    tx = N("ShaderNodeTexImage"); tx.image = bpy.data.images.load(os.path.join(ROOT, "public/textures", kind + "_color.webp"), check_existing=True)
    nx = N("ShaderNodeTexImage"); nx.image = bpy.data.images.load(os.path.join(ROOT, "public/textures", kind + "_normal.webp"), check_existing=True); nx.image.colorspace_settings.name = "Non-Color"
    nm = N("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = .55 if kind == "foliage" else 1
    vc = N("ShaderNodeVertexColor"); vc.layer_name = "Color" if any("Color" in o.data.color_attributes for o in objs.values()) else ""
    sp = N("ShaderNodeSeparateColor"); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
    L(vc.outputs[0], sp.inputs[0]); L(tx.outputs[0], mx.inputs[6]); L(sp.outputs[0], mx.inputs[7])
    L(mx.outputs[2], b.inputs["Base Color"])
    L(nx.outputs[0], nm.inputs["Color"]); 
    # like the app: do not flip bent normals on back faces
    ge = N("ShaderNodeNewGeometry"); sg = N("ShaderNodeMath"); sg.operation = "MULTIPLY_ADD"; sg.inputs[1].default_value = -2; sg.inputs[2].default_value = 1
    vm = N("ShaderNodeVectorMath"); vm.operation = "SCALE"
    L(ge.outputs["Backfacing"], sg.inputs[0]); L(nm.outputs[0], vm.inputs[0]); L(sg.outputs[0], vm.inputs["Scale"]); L((vm if "--flip" not in argv else nm).outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = .62 if kind == "foliage" else .9
    b.inputs["Specular IOR Level"].default_value = .35
    if kind == "foliage":
        gt = N("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = .45
        L(tx.outputs[1], gt.inputs[0])
        tr = N("ShaderNodeBsdfTranslucent"); ms = N("ShaderNodeMixShader"); ms.inputs[0].default_value = .22
        L(mx.outputs[2], tr.inputs["Color"]); L(b.outputs[0], ms.inputs[1]); L(tr.outputs[0], ms.inputs[2])
        tp = N("ShaderNodeBsdfTransparent"); m2 = N("ShaderNodeMixShader")
        L(gt.outputs[0], m2.inputs[0]); L(tp.outputs[0], m2.inputs[1]); L(ms.outputs[0], m2.inputs[2]); L(m2.outputs[0], out.inputs[0])
        m.surface_render_method = "DITHERED"
    else:
        L(b.outputs[0], out.inputs[0])


for m in bpy.data.materials:
    if m.name.split(".")[0] in ("foliage", "bark"):
        material(m, m.name.split(".")[0])

gm = bpy.data.materials.new("ground"); gm.use_nodes = True
gm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.30, .27, .20, 1) if "--water" not in argv else (.02, .05, .06, 1)
gm.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 1.0 if "--water" not in argv else .08
bpy.ops.mesh.primitive_plane_add(size=600); bpy.context.object.data.materials.append(gm); bpy.context.object.location.z = -.02 if "--water" not in argv else 0
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 4.6; sun.angle = .012; sun.color = (1, .93, .82)
so = bpy.data.objects.new("sun", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(48), 0, math.radians(float(opt("--sunaz", "-38"))))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]
g = w.node_tree.nodes.new("ShaderNodeTexGradient"); tc = w.node_tree.nodes.new("ShaderNodeTexCoord"); mp = w.node_tree.nodes.new("ShaderNodeMapping"); cr = w.node_tree.nodes.new("ShaderNodeValToRGB")
mp.inputs["Rotation"].default_value = (0, math.radians(90), 0)
w.node_tree.links.new(tc.outputs["Generated"], mp.inputs[0]); w.node_tree.links.new(mp.outputs[0], g.inputs[0]); w.node_tree.links.new(g.outputs[0], cr.inputs[0]); w.node_tree.links.new(cr.outputs[0], bg.inputs[0])
cr.color_ramp.elements[0].color = (.72, .80, .88, 1); cr.color_ramp.elements[1].color = (.20, .40, .78, 1)
bg.inputs[1].default_value = .85
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = .35
sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in opt("--res", "900x900").split("x"))
if opt("--engine", "cycles") == "cycles":
    sc.render.engine = "CYCLES"
    p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "METAL"; p.get_devices()
    for d in p.devices:
        d.use = True
    sc.cycles.device = "GPU"; sc.cycles.samples = int(opt("--spp", "48")); sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 48; sc.cycles.max_bounces = 5
else:
    sc.render.engine = "BLENDER_EEVEE"
cam = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
cam.lens = float(opt("--lens", "50")); cam.clip_end = 2000
out = opt("--out", "/tmp")
i = argv.index("--shot") + 1
for s in argv[i:]:
    name, nodes, dist, look, az, camz = (s.split(":") + ["", "", "", "", ""])[:6]
    for o in objs.values():
        o.hide_render = True
    x = 0
    for n in nodes.split(","):
        nm_, _, off = n.partition("@")
        o = objs[nm_]; o.hide_render = False
        ox, _, oy = off.partition("/")
        o.location = (float(ox or 0), float(oy or 0), 0)
    a = math.radians(float(az or 20)); d = float(dist); z = float(look)
    co.location = (math.sin(a) * d, -math.cos(a) * d, float(camz) if camz else max(1.65, z * .75))
    co.rotation_euler = (Vector((0, 0, z)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = os.path.join(out, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("SHOT", name, flush=True)
