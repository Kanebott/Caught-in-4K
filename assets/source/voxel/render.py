"""Runs inside Blender (blender_mcp): draws models from out/models.json with the stud texture. Roblox (x, y, z) -> Blender (x, -z, y)... front (-Z) faces +Y mirrored-free."""
import bpy, bmesh, json, math, os
import numpy as np
from mathutils import Matrix, Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out')
B = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))                  # proper rotation: x -> -x, z -> y, y -> z (front -Z looks to -Y, at the camera)
CUBE = [(-.5, -.5, -.5), (.5, -.5, -.5), (.5, .5, -.5), (-.5, .5, -.5), (-.5, -.5, .5), (.5, -.5, .5), (.5, .5, .5), (-.5, .5, .5)]
FACES = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (2, 3, 7, 6), (1, 2, 6, 5), (0, 4, 7, 3)]


def lin(h): return tuple((((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)


def srgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (1,)       # bmesh byte colours are already sRGB


SURF = dict(Grass=('noise', .9, .3), LeafyGrass=('noise', 1.6, .4), Ground=('noise', .6, .3), Sand=('noise', .25, .14), Snow=('noise', .2, .08), Rock=('noise', .5, .35), Slate=('noise', .7, .3), Sandstone=('noise', .35, .28), Basalt=('noise', .6, .3), Asphalt=('noise', 3, .16), Concrete=('noise', .5, .12), Pavement=('brick', .3, .12), Plaster=('noise', .8, .08), Brick=('brick', .7, .3), Cobblestone=('brick', .6, .35), Wood=('row', .5, .2), WoodPlanks=('row', .5, .25), RoofShingles=('brick', .8, .3), ClayRoofTiles=('brick', .8, .3), CeramicTiles=('brick', .5, .12))
def material(kind, tile, tr=0):
    n = 'C4K_%s_%g_%g' % (kind, tile if kind in ('P', 'S', 'N', 'G') else 0, tr); m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; P = nt.nodes['Principled BSDF']; P.inputs['Roughness'].default_value = .5 if kind == 'P' else .3
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'; out = vc.outputs['Color']
    if kind.startswith('T:'):                                     # picture over the part colour, like SurfaceAppearance in overlay mode
        tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(os.path.join(HERE, '..', 'mesh', 'out', 'tex', kind[2:] + '.png'), check_existing=True); tx.interpolation = 'Closest' if kind == 'T:Palette' else 'Linear'
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; nt.links.new(tx.outputs['Alpha'], mx.inputs['Factor']); nt.links.new(out, mx.inputs[6]); nt.links.new(tx.outputs['Color'], mx.inputs[7]); out = mx.outputs[2]; P.inputs['Roughness'].default_value = .55
    if kind == 'C': P.inputs['Coat Weight'].default_value = .8; P.inputs['Coat Roughness'].default_value = .05
    P.inputs['Roughness'].default_value = .35 if kind in ('S', 'N', 'G', 'Ice', 'Metal', 'DiamondPlate') else P.inputs['Roughness'].default_value if kind[:2] == 'T:' or kind == 'C' else .85
    if kind in SURF:                                              # stand-ins for the Roblox materials: only for our own pictures
        how, sc, amt = SURF[kind]; ge = nt.nodes.new('ShaderNodeNewGeometry'); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        if how == 'noise':
            t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; t.inputs['Detail'].default_value = 4; nt.links.new(ge.outputs['Position'], t.inputs['Vector']); f = t.outputs['Fac']
        else:                                                     # courses: rows by height, or by width on flat faces
            sp = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(ge.outputs['Position'], sp.inputs[0]); ad = nt.nodes.new('ShaderNodeMath'); nt.links.new(sp.outputs[0], ad.inputs[0]); nt.links.new(sp.outputs[1], ad.inputs[1]); cb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(ad.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[2], cb.inputs[1])
            t = nt.nodes.new('ShaderNodeTexBrick'); t.inputs['Scale'].default_value = sc; t.inputs['Mortar Size'].default_value = .03; t.inputs['Color1'].default_value = (1, 1, 1, 1); t.inputs['Color2'].default_value = (.6, .6, .6, 1); t.inputs['Mortar'].default_value = (.1, .1, .1, 1); t.inputs['Row Height'].default_value = .5 if how == 'brick' else .3; t.inputs['Brick Width'].default_value = 1 if how == 'brick' else 6; nt.links.new(cb.outputs[0], t.inputs['Vector']); f = t.outputs['Color']
        r = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(f, r.inputs[0]); r.inputs[1].default_value, r.inputs[2].default_value = (.3, .7) if how == 'noise' else (0, 1); r.inputs[3].default_value = 1 - amt; r.inputs[4].default_value = 1 + amt * .35
        nt.links.new(out, mx.inputs[6]); nt.links.new(r.outputs[0], mx.inputs[7]); out = mx.outputs[2]
    nt.links.new(out, P.inputs['Base Color'])
    if kind == 'N': nt.links.new(vc.outputs['Color'], P.inputs['Emission Color']); P.inputs['Emission Strength'].default_value = 1.3
    if tr: P.inputs['Alpha'].default_value = 1 - tr; m.surface_render_method = 'BLENDED'
    return m


BV = [(.5 * math.sin(a) * math.cos(b), .5 * math.cos(a), .5 * math.sin(a) * math.sin(b)) for a in [math.pi * i / 8 for i in range(9)] for b in [math.tau * j / 14 for j in range(14)]]; BF = [(i * 14 + j, i * 14 + (j + 1) % 14, (i + 1) * 14 + (j + 1) % 14, (i + 1) * 14 + j) for i in range(8) for j in range(14)]
GLYPH = {}
def words(bm, p, cl, uv, mats):
    """sign lettering as real letter meshes"""
    t = p['text'][0]
    if t not in GLYPH:
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.offset = .02; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get()
        me = o.evaluated_get(dg).to_mesh(); GLYPH[t] = ([tuple(v.co) for v in me.vertices], [tuple(f.vertices) for f in me.polygons]); bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    V, F = GLYPH[t]
    if not V: return
    x0, x1 = min(v[0] for v in V), max(v[0] for v in V); y0, y1 = min(v[1] for v in V), max(v[1] for v in V); k = min(p['s'][0] / (x1 - x0), p['s'][1] / (y1 - y0)) * .92; R = B @ Matrix(p['R']); c = B @ Vector(p['c'])
    key = ('N', 0); col = srgb(p['col'])
    if key not in mats: mats.append(key)
    vs = [bm.verts.new(R @ Vector((-(v[0] - (x0 + x1) / 2) * k, (v[1] - (y0 + y1) / 2) * k, -.04)) + c) for v in V]
    for f in F:
        try: fc = bm.faces.new([vs[i] for i in f])
        except ValueError: continue
        fc.material_index = mats.index(key)
        for l in fc.loops: l[cl] = col


BIG = {}
def big():
    if not BIG:
        import pickle
        for w in ('people', 'cars'): BIG.update(pickle.load(open(os.path.join(HERE, '..', 'mesh', 'out', w + '.pkl'), 'rb'))['mesh'])
    return BIG
CACHE = {}
def mesh(rec, key=None):
    key = key or rec['name']
    if key in CACHE: return CACHE[key]
    bm = bmesh.new(); cl = bm.loops.layers.color.new('Col'); uv = bm.loops.layers.uv.new('UVMap'); mats = []; NR = []; tile = 8. if rec['stud'] == 'big' else 4.
    seg = 16; CV = [(sx, .5 * math.cos(math.tau * i / seg), .5 * math.sin(math.tau * i / seg)) for sx in (-.5, .5) for i in range(seg)]
    CF = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(reversed(range(seg))), tuple(range(seg, 2 * seg))]
    for p in sorted(rec['parts'], key=lambda p: 'mesh' in p):
        if 'text' in p: words(bm, p, cl, uv, mats); continue
        if 'mesh' in p:
            q = big()[p['mesh']]; g = np.array(p['s']) / np.maximum(q['s'], 1e-6); T = np.array(B) @ np.array(p['R']); X = (q['pos'] * g) @ T.T + np.array(B) @ np.array(p['c']); Q = q['nrm'] / np.maximum(g, 1e-6) @ T.T; Q /= np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9)
            k = ('T:' + p['tex'] if p.get('tex') else 'C' if p.get('shine') else p['mat'], p['tr']); col = srgb(p['col']); vs = [bm.verts.new(v) for v in X.tolist()]
            if k not in mats: mats.append(k)
            m = mats.index(k)
            for t in q['idx'].tolist():
                fc = bm.faces.new([vs[i] for i in t]); fc.material_index = m; fc.smooth = True
                for l, i in zip(fc.loops, t): l[cl] = col; l[uv].uv = q['uv'][i]; NR.append(Q[i])
            continue
        R = B @ Matrix(p['R']); c = B @ Vector(p['c']); s = p['s']; V, F = (CV, CF) if p['shape'] == 'cyl' else (CUBE, FACES)
        vs = [bm.verts.new(R @ Vector([v[i] * s[i] for i in range(3)]) + c) for v in (V if p['shape'] != 'ball' else BV)]; F = BF if p['shape'] == 'ball' else F; V = BV if p['shape'] == 'ball' else V; k = (p['mat'], p['tr']); col = srgb(p['col'])
        if k not in mats: mats.append(k)
        for f in F:
            fc = bm.faces.new([vs[i] for i in f]); fc.material_index = mats.index(k)
            pts = [V[i] for i in f]; ax = min(range(3), key=lambda a: max(q[a] for q in pts) - min(q[a] for q in pts)); a, b = [i for i in range(3) if i != ax]
            for l, q in zip(fc.loops, pts): l[cl] = col; l[uv].uv = (q[a] * s[a] / tile + (.5 / tile) * (round(s[a]) % 2), q[b] * s[b] / tile + (.5 / tile) * (round(s[b]) % 2))
    me = bpy.data.meshes.new(key); bm.to_mesh(me); bm.free()
    if NR: N = np.zeros((len(me.loops), 3), 'f4'); me.corner_normals.foreach_get('vector', N.ravel()); N[len(N) - len(NR):] = NR; me.normals_split_custom_set(N.tolist())
    for k in mats: me.materials.append(material(k[0], tile, k[1]))
    CACHE[key] = me; return me


def scene(name='Caught in 4K', keep=False):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    if not keep:
        for o in list(sc.collection.all_objects): bpy.data.objects.remove(o)
    if bpy.context.window: bpy.context.window.scene = sc
    return sc


def put(sc, rec, x=0, z=0, yaw=0, y=0, scale=1, key=None):
    o = bpy.data.objects.new(rec['name'], mesh(rec, key)); sc.collection.objects.link(o)
    o.location = B @ Vector((x, y, z)); o.rotation_euler = (0, 0, math.radians(yaw)); o.scale = (scale,) * 3; return o


def stage(sc, ground='7fc46a', size=4000, sky=(.42, .62, .92), sun=2.6, res=(1600, 900), samples=32):
    sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x, sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = samples
    w = sc.world or bpy.data.worlds.new('C4K'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (*sky, 1); bg.inputs['Strength'].default_value = .5
    for n, e, r in (('Sun', sun, (42, 8, -32)), ('Fill', .5, (60, 0, 140))):
        L = bpy.data.objects.new(n, bpy.data.lights.new(n, 'SUN')); L.data.energy = e; L.rotation_euler = [math.radians(a) for a in r]; L.data.angle = .02; L.data.use_shadow = n == 'Sun'; sc.collection.objects.link(L)
        if n == 'Sun': L.data.color = (1, .95, .86)
    if ground:
        me = bpy.data.meshes.new('Ground'); h = size / 2; me.from_pydata([(-h, -h, -.02), (h, -h, -.02), (h, h, -.02), (-h, h, -.02)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new('Ground'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = lin(ground); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9
        me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('Ground', me))


def shoot(sc, path, eye, at, lens=50, ortho=None):
    """eye / at in Roblox coordinates"""
    cam = sc.camera or bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam; e, a = B @ Vector(eye), B @ Vector(at); cam.location = e; cam.rotation_euler = (a - e).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.clip_end = 8000
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    if ortho: cam.data.ortho_scale = ortho
    os.makedirs(os.path.dirname(path), exist_ok=True); sc.render.filepath = path; bpy.ops.render.render(write_still=True, scene=sc.name)


def load(): return {r['name']: r for r in json.load(open(os.path.join(OUT, 'models.json')))}


def lineup(names, path, gap=1.2, yaw=-22, ground='6fb35c', res=(1800, 640), pitch=9, sc_name='Caught in 4K', lens=70):
    R = load(); sc = scene(sc_name); stage(sc, ground, res=res); x = 0; H = 0
    for n in names:                                             # the camera looks along +Z at the fronts, so +x runs to the left: lay out right to left
        w = R[n]['size'][0]; w = max(w, R[n]['size'][2] * .6); x += w / 2; put(sc, R[n], -x, 0, yaw, key=n); x += w / 2 + gap; H = max(H, R[n]['size'][1])
    x -= gap; span = max(x * 1.06, H * 1.25 * res[0] / res[1]); d = span * lens / 36
    shoot(sc, path, (-x / 2, H * .5 + d * math.sin(math.radians(pitch)), -d * math.cos(math.radians(pitch))), (-x / 2, H * .47, 0), lens)


def city():
    """the whole map out of out/city.json, one scene; then call shoot() from anywhere"""
    R = load(); C = json.load(open(os.path.join(OUT, 'city.json'))); sc = scene('C4K City'); stage(sc, None, res=(1900, 1060), samples=16); T = {}
    g = dict(name='Slabs', stud='big', parts=[dict(c=[(a + b) / 2, (c + d) / 2, (e + f) / 2], s=[b - a, d - c, f - e], R=[[1, 0, 0], [0, 1, 0], [0, 0, 1]], col=col, mat=m, shape='box', tr=tr) for a, b, c, d, e, f, col, m, so, tr in C['raw'] if tr < 1] + [dict(c=[0, -5.2, 1400], s=[4900, .4, 860], R=[[1, 0, 0], [0, 1, 0], [0, 0, 1]], col='2f8fc0', mat='S', shape='box', tr=0)]); put(sc, g)
    for n, x, y, z, yaw, s, tint in C['put']:
        k = n
        if tint:
            k = n + json.dumps(tint, sort_keys=True)
            if k not in T: T[k] = dict(R[n], parts=[dict(p, col=tint.get(p['col'].lower(), p['col'])) for p in R[n]['parts']])
        o = put(sc, T.get(k, R[n]), x, z, yaw, y, s, key=k)
    return sc


def look(path, eye, at, lens=35, ortho=None, res=None):
    sc = bpy.data.scenes['C4K City']
    if res: sc.render.resolution_x, sc.render.resolution_y = res
    shoot(sc, path, eye, at, lens, ortho)
