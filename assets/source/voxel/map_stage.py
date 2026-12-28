# blender -b --python map_stage.py -- Moment:A10[:dist[:lens[:sx,sy,sz]]] ...  -> out/s_<Moment>_<A10>.png
import sys,os,json,math; sys.path.insert(0,os.getcwd()); import render as r, bpy, numpy as np
from mathutils import Matrix, Vector
sc=r.city(); PL=json.load(open('out/plan.json')); R=r.load(); B=r.B; O=os.path.join(os.getcwd(),'out')
def rot(rx,ry,rz): return (Matrix.Rotation(math.radians(ry),3,'Y')@Matrix.Rotation(math.radians(rx),3,'X')@Matrix.Rotation(math.radians(rz),3,'Z'))
sc.render.resolution_x,sc.render.resolution_y=960,540
BB=Matrix(B)
CARD='card' in sys.argv; sc.eevee.taa_render_samples=32 if CARD else 16
if CARD: sc.render.resolution_x=sc.render.resolution_y=512
bg=sc.world.node_tree.nodes['Background']; bg.inputs['Color'].default_value=(.30,.62,1,1); bg.inputs['Strength'].default_value=.8 # SKY
for job in sys.argv[sys.argv.index('--')+1:]:
    if job=='card': continue
    f=job.split(':'); id,k=f[0],f[1]; pl=PL[id]; x0,y0,z0,yaw0=pl['at']; W=rot(0,yaw0,0); made=[]; pts=[]
    for a,(n,x,y,z,yaw,p,ro) in pl['t'][k].items():
        if y<-40 or n not in R: continue
        o=r.put(sc,R[n]); c=W@Vector((x,y,z))+Vector((x0,y0,z0)); Q=BB@(W@rot(p,yaw,ro))@BB.transposed(); o.matrix_world=Matrix.Translation(BB@c)@Q.to_4x4(); made.append(o)
        if a in pl['subjects']: pts.append((c,R[n]['size']))
    H=max((c.y+s[1] for c,s in pts),default=10)-y0; mid=sum((c for c,s in pts),Vector((0,0,0)))/max(1,len(pts)); mid.y=y0+H*.45
    span=max(H*1.5,max((max(s[0],s[2]) for c,s in pts),default=10),max(((c-mid).length*1.6 for c,s in pts),default=0)); d=float(f[2]) if len(f)>2 and f[2] else span*1.7+14
    side=[float(v) for v in f[4].split(',')] if len(f)>4 else (.35,.22,-1) if 'own' in pl else (.35,.22,1); e=mid+(W@Vector(side)).normalized()*d; e.y=max(e.y,y0+5)
    r.shoot(sc,O+('/c_%s.png'%id if CARD else '/s_%s_%s.png'%(id,k)),tuple(e),tuple(mid),float(f[3]) if len(f)>3 and f[3] else 34)
    for o in made: bpy.data.objects.remove(o)
