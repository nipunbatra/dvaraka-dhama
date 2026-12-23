"""Blender contact sheet from npz (or the final GLB).
blender -b --factory-startup -P render_sheet.py -- out.png --dir npzdir --views 0,40,90,180 --lod 0 [--crop y0,y1] [--swing deg] names..."""
import bpy, sys, math, argparse, os
import numpy as np
from mathutils import Matrix, Vector
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('names', nargs='+')
ap.add_argument('--dir', default='assets_raw/creatures_npz')
ap.add_argument('--views', default='0,40,90,180'); ap.add_argument('--lod', default='0')
ap.add_argument('--crop', default=None, help='y0,y1 fraction of height'); ap.add_argument('--px', type=int, default=420)
ap.add_argument('--swing', type=float, default=None); ap.add_argument('--samples', type=int, default=48)
ap.add_argument('--tint', default=None); ap.add_argument('--gap', type=float, default=1.08); ap.add_argument('--mode', default='color')
ap.add_argument('--grid', action='store_true'); ap.add_argument('--pitch', type=float, default=5); ap.add_argument('--rows', type=int, default=0); ap.add_argument('--wire', action='store_true')
a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
views = [float(v) for v in a.views.split(',')]
lods = [int(x) for x in a.lod.split(',')]
TINTS = [(.62, .10, .06), (.05, .16, .42), (.75, .42, .06), (.06, .28, .16), (.42, .08, .26), (.80, .76, .66), (.55, .20, .04)]


def material(metal):
    m = bpy.data.materials.new('metal' if metal else 'body'); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    nt.links.new(at.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = .32 if metal else .72
    b.inputs['Metallic'].default_value = 1.0 if metal else 0
    return m


M = [material(0), material(1)]


def swing(v, l, deg):
    out = v.copy()
    for part, sgn in ((1, 1), (2, -1), (3, -1), (4, 1), (8, -1), (9, 1), (5, .35), (6, .6), (7, .6)):
        m = l[:, 0] == part
        if not m.any(): continue
        ang = math.radians(deg) * sgn * l[m, 1]
        y, z = v[m, 1] - l[m, 2], v[m, 2] - l[m, 3]
        out[m, 1] = l[m, 2] + y * np.cos(ang) - z * np.sin(ang)
        out[m, 2] = l[m, 3] + y * np.sin(ang) + z * np.cos(ang)
    for part, sgn in ((10, 1), (11, -1)):
        m = l[:, 0] == part
        if not m.any(): continue
        ang = math.radians(deg) * sgn * l[m, 1]
        y, x = v[m, 1] - l[m, 2], v[m, 0]
        out[m, 1] = l[m, 2] + y * np.cos(ang) + x * np.sin(ang)
        out[m, 0] = x * np.cos(ang) - y * np.sin(ang)
    return out


def mesh(name, lod, ti):
    d = np.load(os.path.join(a.dir, name + '.npz'))
    v, f, n, c, t, m, l, ao = (d[k + str(lod)] for k in ('v', 'f', 'n', 'c', 't', 'm', 'l', 'ao'))
    if a.swing is not None: v = swing(v, l, a.swing)
    me = bpy.data.meshes.new(name)
    q = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    me.from_pydata([], [], []); me.vertices.add(len(q)); me.vertices.foreach_set('co', q.ravel())
    me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel().astype(np.int32))
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3)); me.polygons.foreach_set('loop_total', np.full(len(f), 3))
    mi = (m[f].mean(1) > .5).astype(np.int32)
    me.materials.append(M[0]); me.materials.append(M[1]); me.polygons.foreach_set('material_index', mi)
    me.update(); me.validate()
    me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if a.swing is None:
        nn = np.stack([n[:, 0], -n[:, 2], n[:, 1]], 1); me.normals_split_custom_set_from_vertices(nn)
    col = c.copy()
    if a.tint: col = col * (1 - t[:, None]) + col * np.array(TINTS[ti % len(TINTS)])[None] * t[:, None]
    if a.mode == 'ao': col = np.repeat(ao[:, None], 3, 1)
    elif a.mode == 'limb':
        pal = np.array([[.5, .5, .5], [1, .1, .1], [.1, .2, 1], [1, .6, 0], [0, .8, .8], [.2, .8, .2], [.8, .2, .8], [.9, .9, .1], [1, .4, .5], [.4, .5, 1], [1, 0, .5], [.1, .9, .5]])
        col = pal[0] * (1 - l[:, 1:2]) + pal[l[:, 0].astype(int)] * l[:, 1:2]
    else: col = col * (.35 + .65 * ao[:, None])
    at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set('color', np.concatenate([col, np.ones((len(col), 1))], 1).astype(np.float32).ravel())
    return me, v


items = []
for i, nm in enumerate(a.names):
    for lo in lods:
        me, v = mesh(nm, lo, i)
        items.append((me, v))
rad = max(np.abs(v[:, [0, 2]]).max() for _, v in items)
if a.crop:
    y0, y1 = [float(x) for x in a.crop.split(',')]
    H = max(v[:, 1].max() for _, v in items); y0 *= H; y1 *= H
    cw = (y1 - y0) * 1.0
else:
    y0, y1 = min(v[:, 1].min() for _, v in items) - .02, max(v[:, 1].max() for _, v in items) + .02
    cw = max(2 * max(max(np.abs(v[:, 0] * math.cos(math.radians(g)) + v[:, 2] * math.sin(math.radians(g))).max() for g in views) for _, v in items) * a.gap, .2)
if len(items) == 1 and not a.crop and len(views) > 2 and a.rows == 0 and a.grid: pass
ncol = len(views) * (a.rows or 1); nrow = math.ceil(len(items) / (a.rows or 1))
ch = y1 - y0
W, Hh = ncol * a.px, int(nrow * a.px * ch / cw)
sc.render.resolution_x, sc.render.resolution_y = int(W), Hh
# render each cell as its own scene layer: place far apart
SP = rad * 6 + 2
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 3.6; sun.angle = math.radians(2.5); sun.color = (1, .93, .82)
so = bpy.data.objects.new('s', sun); so.rotation_euler = (math.radians(48), 0, math.radians(38)); sc.collection.objects.link(so)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .74, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .36, .29, 1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
try:
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for dv in p.devices: dv.use = dv.type != 'CPU'
    sc.cycles.device = 'GPU'
except Exception as e: print('cpu', e)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .1
if a.wire:
    fs = None
# ortho camera looking along +Y (Blender) with slight pitch, every cell is an instance shifted in X, Z shifted by rows in depth-free manner
pitch = math.radians(a.pitch)
co.rotation_euler = (math.pi / 2 - pitch, 0, 0)
right = Vector((1, 0, 0)); up = Vector((0, math.sin(pitch), math.cos(pitch))); fwd = Vector((0, math.cos(pitch), -math.sin(pitch)))
cam.ortho_scale = max(ncol * cw, nrow * ch)
if W >= Hh: cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = ncol * cw
else: cam.sensor_fit = 'VERTICAL'; cam.ortho_scale = nrow * ch
cam.clip_end = 1000
import tempfile
if a.crop or nrow > 1 or True:
    # render rows separately and stitch, so ground planes and shadows stay clean
    sc.render.resolution_y = int(a.px * ch / cw)
    if W >= sc.render.resolution_y: cam.sensor_fit = 'HORIZONTAL'; cam.ortho_scale = ncol * cw
    else: cam.sensor_fit = 'VERTICAL'; cam.ortho_scale = ch
    rows = []
    for r in range(nrow):
        obs = []
        for ci in range(a.rows or 1):
            k = r * (a.rows or 1) + ci
            if k >= len(items): break
            me, v = items[k]
            for vi, g in enumerate(views):
                ob = bpy.data.objects.new('o', me); sc.collection.objects.link(ob); obs.append(ob)
                X = (ci * len(views) + vi - (ncol - 1) / 2) * cw
                Y = 0
                ob.matrix_world = Matrix.Translation((X, 0, 0)) @ Matrix.Rotation(math.radians(-g), 4, 'Z')
                if a.wire:
                    md = ob.modifiers.new('w', 'WIREFRAME'); md.thickness = .0015; md.use_replace = False
        pm = bpy.data.meshes.new('p'); s = ncol * cw + 20
        gz = -.002 if min(v[:, 1].min() for _, v in items) > -.05 else min(v[:, 1].min() for _, v in items) - .3
        pm.from_pydata([(-s, -s, gz), (s, -s, gz), (s, s, gz), (-s, s, gz)], [], [(0, 1, 2, 3)]); pm.materials.append(gm)
        po = bpy.data.objects.new('p', pm); sc.collection.objects.link(po); obs.append(po)
        co.location = Vector((0, 0, (y0 + y1) / 2)) - fwd * 60
        fp = a.out + f'.row{r}.png'; sc.render.filepath = fp
        bpy.ops.render.render(write_still=True); rows.append(fp)
        for o in obs: bpy.data.objects.remove(o)
    ims = []
    for fp in rows:
        im = bpy.data.images.load(fp); im.colorspace_settings.name = 'Non-Color'; wv, hv = im.size
        ar = np.empty(wv * hv * 4, np.float32); im.pixels.foreach_get(ar); ims.append(ar.reshape(hv, wv, 4))
    full = np.concatenate(ims[::-1], 0)
    oi = bpy.data.images.new('o', full.shape[1], full.shape[0]); oi.colorspace_settings.name = 'Non-Color'; oi.pixels.foreach_set(full.ravel()); oi.filepath_raw = a.out; oi.file_format = 'PNG'; oi.save()
    for fp in rows: os.unlink(fp)
print('SHEET', a.out, full.shape)
