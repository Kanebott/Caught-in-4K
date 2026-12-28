"""top_*.png -> the map picture: sea with depth and foam, clouds over the edge of the world, richer colour. Writes map_full.png and the four tiles C4K_Map_*.png (1024 each)."""
import numpy as np, random
from PIL import Image, ImageFilter, ImageDraw, ImageEnhance
T={k:Image.open('out/top_%s.png'%k).convert('RGBA') for k in ('nw','ne','sw','se')}; w,h=T['nw'].size; im=Image.new('RGBA',(2*w,2*h))
for k,p in dict(nw=(0,0),ne=(w,0),sw=(0,h),se=(w,h)).items(): im.paste(T[k],p)
W,H=im.size; a=np.asarray(im).astype(float); A=a[...,3]/255; rgb=a[...,:3]; X0,X1,Z0,Z1=-2430,2430,-1500,1800; u=W/(X1-X0)
zz=Z0+(np.arange(H)+.5)/u; sea=(rgb[...,2]>rgb[...,0]+70)&(abs(rgb[...,2]-203)<26)&(abs(rgb[...,0]-62)<26)&(zz[:,None]>940)&(A>.9)
def blur(m,r): return np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype('u1')).resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(r/4)).resize((W,H),Image.BICUBIC)).astype(float)/255
land=((A>.5)&~sea).astype(float); near=blur(land,70); foam=blur(land,7)
deep=np.array([28,104,168.]); shal=np.array([86,206,214.]); q=np.clip(near*2.2,0,1)[...,None]; water=deep*(1-q)+shal*q
rng=np.random.default_rng(3); n=np.asarray(Image.fromarray((rng.random((H//22,W//60))*255).astype('u1')).resize((W,H),Image.BICUBIC)).astype(float)/255; water=water*(1+.16*(n[...,None]-.5))
water=np.where(((foam>.10)&(foam<.2))[...,None],water*.35+255*.6,water); s=blur(sea.astype(float),3)[...,None]*sea[...,None]; rgb=rgb*(1-sea[...,None])+water*sea[...,None]
void=1-A; rgb=rgb*A[...,None]+np.array([150,196,226.])*void[...,None]
out=Image.fromarray(np.clip(rgb,0,255).astype('u1')); out=ImageEnhance.Color(out).enhance(1.22); out=ImageEnhance.Contrast(out).enhance(1.06); out=out.filter(ImageFilter.UnsharpMask(3,70,2))
# clouds along the edge
R=random.Random(5); shade=Image.new('RGBA',(W,H)); top=Image.new('RGBA',(W,H)); d1,d2=ImageDraw.Draw(shade),ImageDraw.Draw(top); lim=blur(void,10)
def puff(x,z,r):
    x,z=(x-X0)*u,(z-Z0)*u; r*=u
    for i in range(6): c=(x+R.uniform(-1.1,1.1)*r,z+R.uniform(-.45,.45)*r); q=r*R.uniform(.5,.85); d1.ellipse((c[0]-q+8,c[1]-q+18,c[0]+q+8,c[1]+q+18),fill=(60,96,140,255)); d2.ellipse((c[0]-q,c[1]-q,c[0]+q,c[1]+q),fill=(255,255,255,255))
def fill(x0,x1,z0,z1,step): 
    z=z0
    while z<=z1:
        x=x0
        while x<=x1: puff(x+R.uniform(-30,30),z+R.uniform(-20,20),R.uniform(70,115)); x+=step
        z+=step*.7
fill(-2430,-1500,-1500,-1030,95); fill(1500,2430,-1500,-1030,95); fill(-2430,2430,-1510,-1440,85); fill(-2430,2430,1770,1800,85); fill(-2440,-2370,-1000,1800,90); fill(2370,2440,-1000,1800,90)
for x0,x1,z0,z1 in ((-2430,-2372,-1500,1800),(2372,2430,-1500,1800),(-2430,2430,-1500,-1440),(-2430,2430,1772,1800),(-2430,-1480,-1500,-1040),(1480,2430,-1500,-1040)): d2.rectangle(((x0-X0)*u,(z0-Z0)*u,(x1-X0)*u,(z1-Z0)*u),fill=(255,255,255,255))
sh=shade.filter(ImageFilter.GaussianBlur(9)); sh.putalpha(sh.getchannel('A').point(lambda v:int(v*.45))); out=out.convert('RGBA'); out.alpha_composite(sh)
t=top.getchannel('A'); inner=np.asarray(t.filter(ImageFilter.GaussianBlur(26))).astype(float)/255; col=(np.array([196,216,238.])*(1-inner[...,None])+np.array([255,255,255.])*inner[...,None]); c=Image.fromarray(col.astype('u1')).convert('RGBA'); c.putalpha(t.filter(ImageFilter.GaussianBlur(1.5))); out.alpha_composite(c); out=out.convert('RGB')
out.save('out/map_full.png'); out.resize((1840,1248),Image.LANCZOS).save('out/map_small.png')
for i,k in enumerate(('NW','NE','SW','SE')): x,y=(i%2)*W//2,(i//2)*H//2; out.crop((x,y,x+W//2,y+H//2)).resize((1024,1024),Image.LANCZOS).save('out/C4K_Map_%s.png'%k,optimize=True)
# picture cards of the moments, 4 x 4 per sheet, and the module the map screen reads
import json, os
J=[l.split(':')[0] for l in open('map_cards.txt').read().split()]; ids=json.load(open('../map_ids.json')) if os.path.exists('../map_ids.json') else {}; cards=[]
for s in range(0,len(J),16):
    n='C4K_Cards_%d'%(s//16+1); im=Image.new('RGB',(1024,1024),(24,30,48))
    for i,k in enumerate(J[s:s+16]):
        q=Image.open('out/c_%s.png'%k).convert('RGB').resize((256,256),Image.LANCZOS); im.paste(ImageEnhance.Color(q).enhance(1.2),(i%4*256,i//4*256)); cards.append((k,ids.get(n,0),i%4*256,i//4*256))
    im.save('out/%s.png'%n,optimize=True)
open('../../MapArt.luau','w',encoding='utf8',newline='\n').write('\n'.join(['-- Owned by the art thread, written by assets/source/voxel/map_art.py. Pictures for the map screen; id 0 = not uploaded yet.','return {','\t-- north-west, north-east, south-west, south-east','\tTiles = { %s },'%', '.join(str(ids.get('C4K_Map_'+k,0)) for k in ('NW','NE','SW','SE')),'\t-- the piece of world the four tiles show together','\tWorld = { x0 = %d, x1 = %d, z0 = %d, z1 = %d },'%(X0,X1,Z0,Z1),'\tCards = {']+['\t\t%s = { sheet = %d, x = %d, y = %d, w = 256, h = 256 },'%c for c in cards]+['\t},','}','']))
