"""Pictures of the smooth meshes in Blender. Roblox (x, y, z) -> Blender (-x, z, y), like assets/source/voxel/render.py."""
import bpy, math, os, sys
import numpy as np
from mathutils import Matrix, Vector
import geo
HERE = os.path.dirname(os.path.abspath(__file__)); B = np.array(((-1., 0, 0), (0, 0, 1), (0, 1, 0)))
def lin(h): return tuple((((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
def palette():
    im = bpy.data.images.get('C4K_Palette')
    if im: bpy.data.images.remove(im)
    n = 64; im = bpy.data.images.new('C4K_Palette', n, n); px = np.ones((n, n, 4), 'f4')
    for i, k in enumerate(geo.NAMES): u, r = i % 8, i // 8; px[n - (r + 1) * 8:n - r * 8, u * 8:(u + 1) * 8] = [int(geo.PAL[k][j:j + 2], 16) / 255 for j in (0, 2, 4)] + [1]
    im.pixels.foreach_set(px.ravel()); im.update(); return im
def mat(key, col=None, tex=None, rough=.35, tr=0, coat=0, metal=0):
    """tex over colour, like SurfaceAppearance overlay"""
    m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = .04; p.inputs['Metallic'].default_value = metal; c = lin(col or 'ffffff')
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = tex; t.interpolation = 'Closest' if tex.name.startswith('C4K_Palette') else 'Linear'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = c; nt.links.new(t.outputs['Color'], x.inputs[7]); nt.links.new(t.outputs['Alpha'], x.inputs[0]); nt.links.new(x.outputs[2], p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value = c
    if tr: p.inputs['Alpha'].default_value = 1 - tr; m.surface_render_method = 'BLENDED'
    return m
DATA = {}
def data(r):
    if r['name'] in DATA: return DATA[r['name']]
    me = bpy.data.meshes.new(r['name']); P = r['pos'] @ B.T; I = r['idx']; me.from_pydata(P.tolist(), [], I.tolist()); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', r['uv'][I.ravel()].ravel()); me.normals_split_custom_set((r['nrm'] @ B.T)[I.ravel()].tolist()); DATA[r['name']] = me; return me
def put(sc, r, m, pos, R=None, size=None):
    me = data(r).copy(); me.materials.clear(); me.materials.append(m); o = bpy.data.objects.new(r['name'], me); sc.collection.objects.link(o); s = np.array(size if size is not None else r['s']) / np.maximum(np.array(r['s']), 1e-6); R = np.eye(3) if R is None else np.asarray(R); M = B @ R @ np.diag(s) @ B.T; M4 = np.eye(4); M4[:3, :3] = M; M4[:3, 3] = B @ np.asarray(pos, float); o.matrix_world = Matrix(M4.tolist()); return o
def studio(name='C4K Meshes', ground='8b919c', res=(1800, 1000), sky=(.62, .74, .92)):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    for o in list(sc.collection.all_objects): bpy.data.objects.remove(o)
    for m in [m for m in bpy.data.materials if m.name.startswith('Q_')]: bpy.data.materials.remove(m)
    for m in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(m)
    DATA.clear()
    if bpy.context.window: bpy.context.window.scene = sc
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 32; w = bpy.data.worlds.get('C4K_Mesh') or bpy.data.worlds.new('C4K_Mesh'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputWorld'); bg = nt.nodes.new('ShaderNodeBackground'); r = nt.nodes.new('ShaderNodeValToRGB'); t = nt.nodes.new('ShaderNodeTexCoord'); s = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(t.outputs['Generated'], s.inputs[0]); nt.links.new(s.outputs['Z'], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], o.inputs[0]); bg.inputs[1].default_value = .75
    e = r.color_ramp.elements; e[0].position = .0; e[0].color = (.30, .33, .38, 1); e[1].position = 1; e[1].color = (.25, .48, .95, 1); q = e.new(.03); q.color = (.95, .97, 1, 1); q = e.new(.35); q.color = (.55, .74, 1, 1)
    for n, en, rr in (('Sun', 2.6, (48, 6, -34)), ('Fill', .5, (62, 0, 150))): L = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); L.data.energy = en; L.rotation_euler = [math.radians(a) for a in rr]; L.data.angle = .03; L.data.use_shadow = n == 'Sun'; sc.collection.objects.link(L)
    me = bpy.data.meshes.new('G'); h = 600; me.from_pydata([(-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mat('Q_ground', ground, rough=.8)); sc.collection.objects.link(bpy.data.objects.new('G', me)); return sc
def shoot(sc, path, eye, at, lens=50):
    cam = sc.camera or bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); 
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam; e, a = Vector(B @ np.array(eye, float)), Vector(B @ np.array(at, float)); cam.location = e; cam.rotation_euler = (a - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.clip_end = 3000; sc.render.filepath = path; bpy.ops.render.render(write_still=True, scene=sc.name)
def car(sc, c, M, W, colour, x=0, z=0, yaw=0, y=0):
    """c = info, M = {Paint, Trim, Glass}, W = wheels by style"""
    R = geo.rot(0, yaw, 0); pal = bpy.data.images.get('C4K_Palette') or palette(); T = lambda p: R @ np.array(p, float) + (x, y, z)
    for k, m in (('Paint', mat('Q_p' + colour, colour, rough=.3, coat=.8)), ('Trim', mat('Q_trim', None, pal, .4)), ('Glass', mat('Q_glass', '101820', rough=.05, tr=.42))): put(sc, M[k], m, T(M[k]['c']), R)
    for i, w in enumerate(c['wheels']): r = W[c['rim']]; put(sc, r, mat('Q_trim', None, pal, .4), T(w), R @ (np.eye(3) if i % 2 == 0 else geo.rot(0, 180, 0)), (c['tw'], 2 * c['R'], 2 * c['R']))
