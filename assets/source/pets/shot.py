"""blender -b --factory-startup --python shot.py -- jobs.json : pictures of meshes. job = dict(out, w, h, look, items=[(pkl, name, x, y, z, yaw)], eye, at, lens, clear)"""
import bpy, json, math, pickle, sys
import numpy as np
from mathutils import Vector
J = json.load(open(sys.argv[sys.argv.index('--') + 1])); C = {}; MT = {}
sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
sc.render.engine = [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items if 'EEVEE' in e.identifier][0]; sc.eevee.taa_render_samples = 32; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .60, .78, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
def lamp(kind, loc, e, col, size=5):
    d = bpy.data.lights.new('l', kind); d.energy = e; d.color = col; o = bpy.data.objects.new('l', d); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if kind == 'SUN': d.angle = .3
lamp('SUN', (-3, -6, 7), 2.7, (1, .95, .88)); lamp('SUN', (6, 4, 4), 2.2, (.75, .82, 1)); lamp('SUN', (5, -5, 1), .6, (1, .8, .9))
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
def mat(pic, metal, rough):
    k = (pic, metal, rough)
    if k not in MT:
        m = bpy.data.materials.new(pic[-30:]); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(pic, check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .15; MT[k] = m
    return MT[k]
def mesh(pkl, name):
    if pkl not in C: C[pkl] = pickle.load(open(pkl, 'rb'))
    if (pkl, name) not in C:
        m = C[pkl][name]; me = bpy.data.meshes.new(name); V = m['pos'] + m['c']; me.from_pydata([(x, z, y) for x, y, z in V.tolist()], [], m['idx'][:, ::-1].tolist()); u = me.uv_layers.new(); u.data.foreach_set('uv', m['uv'][m['idx'][:, ::-1].reshape(-1)].reshape(-1)); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices([(x, z, y) for x, y, z in m['nrm'].tolist()]); C[(pkl, name)] = me
    return C[(pkl, name)]
for j in J:
    obs = []
    for pkl, name, x, y, z, yaw, *look in j['items']:
        me = mesh(pkl, name); o = bpy.data.objects.new(name, me.copy()); sc.collection.objects.link(o); L = look[0] if look else j.get('look', 'Normal'); o.data.materials.append(mat(j['tex'] % L, .55 if L == 'Golden' else 0, .28 if L != 'Normal' else .45)); o.location = (x, z, y); o.rotation_euler = (0, 0, -math.radians(yaw)); obs.append(o)
    if not j.get('clear'):
        g = bpy.data.meshes.new('g'); g.from_pydata([(-99, -99, 0), (99, -99, 0), (99, 99, 0), (-99, 99, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('g', g); sc.collection.objects.link(o); obs.append(o)
    e, a = Vector((j['eye'][0], j['eye'][2], j['eye'][1])), Vector((j['at'][0], j['at'][2], j['at'][1])); cam.location = e; cam.rotation_euler = (a - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = j.get('lens', 50); sc.render.resolution_x, sc.render.resolution_y = j['w'], j['h']; sc.render.film_transparent = bool(j.get('clear')); sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = j['out']; bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in obs]
