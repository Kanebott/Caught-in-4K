# blender -b --python map_top.py -- : the world from straight above, 2 x 2 tiles, north (-z) up
import sys,os; sys.path.insert(0,os.getcwd()); import render as r, bpy, math
from mathutils import Matrix, Vector
sc=r.city(); O=os.path.join(os.getcwd(),'out'); X0,X1,Z0,Z1=-2430,2430,-1500,1800      # square, centre (0, 91)
a=sys.argv[sys.argv.index('--')+1:]; res=int(a[0]) if a else 1024
sc.render.resolution_x=res; sc.render.resolution_y=round(res*(Z1-Z0)/(X1-X0)); sc.eevee.taa_render_samples=32
for o in sc.objects:
    if o.type=='LIGHT' and o.name.startswith('Sun'): o.rotation_euler=[math.radians(v) for v in (34,0,-40)]
cam=bpy.data.objects.new('Top',bpy.data.cameras.new('Top')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.clip_end=9000
w=sc.world.node_tree.nodes['Background']; sc.render.film_transparent=True
def tile(name,x0,x1,z0,z1):
    cam.data.ortho_scale=x1-x0; e=r.B@Vector(((x0+x1)/2,3000,(z0+z1)/2)); cam.location=e
    up=r.B@Vector((0,0,-1)); f=r.B@Vector((0,-1,0)); rt=f.cross(up); cam.matrix_world=Matrix(((rt.x,up.x,-f.x,e.x),(rt.y,up.y,-f.y,e.y),(rt.z,up.z,-f.z,e.z),(0,0,0,1)))
    sc.render.filepath=O+'/top_'+name+'.png'; bpy.ops.render.render(write_still=True,scene=sc.name)
if len(a)>1: tile('all',X0,X1,Z0,Z1)
else:
    mx,mz=(X0+X1)/2,(Z0+Z1)/2
    for n,q in dict(nw=(X0,mx,Z0,mz),ne=(mx,X1,Z0,mz),sw=(X0,mx,mz,Z1),se=(mx,X1,mz,Z1)).items(): tile(n,*q)
