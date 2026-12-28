# plan.py -> out/plan.json : where every actor of every new moment is at any quarter second (same sampling as MomentPath)
import sys,json,io,contextlib; sys.path.insert(0,'.')
import moments, re, insane_plan
M=moments.load(); mk={}
s=open('../../models/City.luau',encoding='utf8').read()
import layout
with contextlib.redirect_stdout(io.StringIO()): layout.build()
for m in layout.MARK: mk[m[0]]=m[1:]
def keys(m,a,e):
    k=[list(x)+[0]*(7-len(x)) for x in m['actors'][a]]; x=m['endings'][e].get(a) if e else None
    if x:
        while len(k)>1 and k[-1][0]>=m['payoff']: k.pop()
        if k[-1][0]<m['payoff']: k.append([m['payoff']]+k[-1][1:])
        k+= [list(q)+[0]*(7-len(q)) for q in x]
    return k
def samp(k,t):
    p=k[0]; n=None
    for q in k:
        if q[0]>=t: n=q; break
        p=q
    n=n or p; d=n[0]-p[0]; u=min(1,max(0,(t-p[0])/d)) if d>0 else 1
    return [p[i]+(n[i]-p[i])*u for i in range(1,7)]
out={}
if __name__=='__main__':
    models={o['name'] for o in json.load(open('out/models.json'))}
    for id,m in M.items():
        if not m.get('wild') and not m.get('site'): continue
        if m.get('share'): x,y,z,yaw=mk['Moment_'+m['share']][:4]
        elif m.get('site'): x,z=layout.SPOTS[m['district']][m['site']-1]; y=layout.height(x,z); yaw=0
        elif 'Moment_'+id in mk: x,y,z,yaw=mk['Moment_'+id][:4]
        else: print('no place',id); continue
        o=dict(at=[x,y,z,yaw],subjects=m['subjects'],t={}); o.update(own=1) if id in insane_plan.SPOT else None
        for e in ('A','B'):
            for i in range(0,45):
                t=i/2; o['t']['%s%g'%(e,t)]={a:[id+'_'+a if id+'_'+a in models else a]+samp(keys(m,a,e if t>=m['payoff'] else None),t) for a in m['actors']}
        miss={v[0] for v in o['t']['A0'].values() if v[0] not in models}
        if miss: print(id,'no model',miss)
        out[id]=o
    json.dump(out,open('out/plan.json','w')); print(len(out))
