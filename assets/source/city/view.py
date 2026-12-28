"""blender -b --factory-startup --python view.py -- out/x.pkl out.png eye at lens W H [golden] : shows a scene list [(mesh, surface, colour, T(3x4))] with the real pictures"""
import bpy, sys, os, pickle, math
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); B = np.array(((-1., 0, 0), (0, 0, 1), (0, 1, 0))); A = sys.argv[sys.argv.index('--') + 1:]
def lin(h): return tuple((((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
def img(p, data=False): im = bpy.data.images.load(p, check_existing=True); im.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return im
MATS = {}
def material(tile, col):
    k = (tile, col)
    if k in MATS: return MATS[k]
    m = bpy.data.materials.new('%s_%s' % k); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; MATS[k] = m
    def pic(n, data=False): t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(os.path.join(HERE, 'out', 'tex', 'C4K_City_%s.png' % n), data); return t
    if tile == 'Glass': p.inputs['Base Color'].default_value = lin(col); p.inputs['Roughness'].default_value = .06; p.inputs['Specular IOR Level'].default_value = .9; p.inputs['Coat Weight'].default_value = .6; return m
    if tile == 'Lit': c = pic('Room_C'); nt.links.new(c.outputs[0], p.inputs['Base Color']); nt.links.new(c.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.5; p.inputs['Roughness'].default_value = .15; return m
    if tile == 'Red': col = 'ff3a24'; tile = 'Neon'
    if tile == 'Neon': p.inputs['Base Color'].default_value = lin(col); p.inputs['Emission Color'].default_value = lin(col); p.inputs['Emission Strength'].default_value = 3; return m
    if tile == 'Flat': p.inputs['Base Color'].default_value = lin(col); p.inputs['Roughness'].default_value = .8; return m
    c = pic(tile if tile == 'Pal' else tile + '_C'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(c.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = lin(col); nt.links.new(mx.outputs[2], p.inputs['Base Color'])
    if tile == 'Pal': c.interpolation = 'Closest'; p.inputs['Roughness'].default_value = .55
    elif tile in ('Leaf', 'Needle'): nt.links.new(c.outputs[1], p.inputs['Alpha']); m.surface_render_method = 'DITHERED'; p.inputs['Roughness'].default_value = .7
    else:
        n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value = 1; nt.links.new(pic(tile + '_N', True).outputs[0], n.inputs[1]); nt.links.new(n.outputs[0], p.inputs['Normal']); nt.links.new(pic(tile + '_R', True).outputs[0], p.inputs['Roughness'])
    return m
DATA = {}
def mesh(r):
    if r['name'] not in DATA:
        me = bpy.data.meshes.new(r['name'])
        if r['name'].endswith(('_Leaf', '_Needle')): p, i = r['pos'], r['idx']; g = np.cross(p[i[:, 1]] - p[i[:, 0]], p[i[:, 2]] - p[i[:, 0]]); r = dict(r, idx=i[(g * r['nrm'][i].sum(1)).sum(1) > 0])      # Blender shows both sides by itself
        me.from_pydata((r['pos'] @ B.T).tolist(), [], r['idx'].tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', r['uv'][r['idx'].ravel()].ravel()); me.normals_split_custom_set((r['nrm'] @ B.T)[r['idx'].ravel()].tolist()); DATA[r['name']] = me
    return DATA[r['name']]
def main():
    S = pickle.load(open(A[0], 'rb')); sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(sc.objects)]
    if A[0].endswith('scene.pkl') or 'items' in S:
        for r, tile, col, R, t in S['items']:
            me = mesh(r); o = bpy.data.objects.new(r['name'], me); 
            if not me.materials: me.materials.append(None)
            o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = material(tile, col); M = B @ np.asarray(R) @ B.T; q = np.asarray(R) @ np.array(r['c']) + np.array(t); o.matrix_world = Matrix.Translation(B @ q) @ Matrix(M.tolist()).to_4x4(); sc.collection.objects.link(o)
        for x, y, z, reach in S.get('lights', []): L = bpy.data.lights.new('P', 'POINT'); L.energy = 260; L.color = (1, .72, .42); L.shadow_soft_size = .3; o = bpy.data.objects.new('P', L); o.location = B @ np.array((x, y, z)); sc.collection.objects.link(o)
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 32; sc.eevee.use_raytracing = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = os.path.join(HERE, 'out', 'tex', 'sky.png'); golden = 'noon' not in A
    r = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); e = r.color_ramp.elements
    for p, c in ((.0, 'c98f7a'), (.06, 'e8b093'), (.22, 'c9a3b8'), (.55, '8e90c0'), (1., '5d74b4')): q = e.new(p); q.color = lin(c)
    e.remove(e[0]) if e[0].position == 0 and len(e) > 5 else None; bg.inputs[1].default_value = .95
    s = bpy.data.lights.new('Sun', 'SUN'); s.energy = 3.4; s.color = (1, .78, .55); s.angle = .02; o = bpy.data.objects.new('Sun', s); o.rotation_euler = Vector(B @ np.array((.55, -.42, .62))).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    V = [float(v) for v in A[2].split(',')], [float(v) for v in A[3].split(',')]; cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam; a, b = Vector(B @ np.array(V[0])), Vector(B @ np.array(V[1])); cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = float(A[4]); cam.data.clip_end = 6000
    sc.render.resolution_x, sc.render.resolution_y = int(A[5]), int(A[6]); sc.render.filepath = os.path.abspath(A[1]); bpy.ops.render.render(write_still=True)
main()
