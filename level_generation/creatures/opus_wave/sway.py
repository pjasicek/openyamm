import json,struct,numpy as np,sys
from pathlib import Path
R=Path('/home/pjasicek/github/OpenYAMM'); C=R/'level_generation/creatures'
CT={5121:'u1',5123:'u2',5125:'u4',5126:'f4'}; N={'SCALAR':1,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    b=Path(p).read_bytes(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); bn=b[28+n:]
    def acc(i):
        a=d['accessors'][i]; v=d['bufferViews'][a['bufferView']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); k=N[a['type']]; return np.frombuffer(bn,CT[a['componentType']],a['count']*k,o).reshape(-1,k).astype(float)
    return d,acc
def q2m(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def pose(p,clip,ts=40):
    d,acc=load(p); nd=d['nodes']; par={c:i for i,n in enumerate(nd) for c in n.get('children',[])}
    a=next(a for a in d['animations'] if a['name']==clip); ch={}
    for c in a['channels']: s=a['samplers'][c['sampler']]; ch[(c['target']['node'],c['target']['path'])]=(acc(s['input'])[:,0],acc(s['output']))
    T=max(v[0][-1] for v in ch.values()); out=[]
    for t in np.linspace(0,T,ts+1):
        M={}
        def g(i):
            if i in M: return M[i]
            n=nd[i]; v={}
            for k,df in(('translation',[0,0,0]),('rotation',[0,0,0,1]),('scale',[1,1,1])):
                if (i,k) in ch:
                    x,y=ch[(i,k)]; j=np.clip(np.searchsorted(x,t)-1,0,max(len(x)-2,0)); 
                    if len(x)==1: val=y[0]
                    else:
                        f=np.clip((t-x[j])/(x[j+1]-x[j]),0,1); b2=y[j+1]*(-1 if k=='rotation' and y[j]@y[j+1]<0 else 1); val=y[j]*(1-f)+b2*f
                    if k=='rotation': val=val/np.linalg.norm(val)
                else: val=np.array(n.get(k,df),float)
                v[k]=val
            m=np.eye(4); m[:3,:3]=q2m(v['rotation'])*v['scale']; m[:3,3]=v['translation']
            M[i]=g(par[i])@m if i in par else m; return M[i]
        out.append({n.get('name'):g(i)[:3,3].copy() for i,n in enumerate(nd)}|{'_R'+str(n.get('name')):g(i)[:3,:3] for i,n in enumerate(nd) if n.get('name') in('B_Pelvis','B_Spine1','B_Spine2','B_Head')})
    return out,T
def rep(tag,p,clips):
    for c in clips:
        try: P,T=pose(p,c)
        except StopIteration: continue
        g=lambda n: np.array([f[n] for f in P]) if n in P[0] else None
        ln=lambda n: None if g(n) is None else round(float(np.ptp(g(n)[:,0]))*100,1)
        th=np.abs(g('B_L_Thigh')-g('B_R_Thigh'))[:,0].mean()*100; f=(g('B_L_Foot')-g('B_R_Foot'))[:,0]*100
        h=g('B_Head')-g('B_Pelvis'); roll=np.degrees(np.arctan2(h[:,0],h[:,1]))
        print(f'{tag:14}{c:9} T {T:.2f}  sideways travel cm: pelvis {ln("B_Pelvis")} head {ln("B_Head")} | trunk lean side deg {roll.min():.0f}..{roll.max():.0f} | hip joints apart {th:.1f} | feet apart sideways mean {f.mean():.0f} min {f.min():.0f} max {f.max():.0f} cm')
if __name__=='__main__':
    S=R/'assets_source/worlds'; b=lambda n,w: next(x for x in (C/f'{n}_opus/work/before_install').rglob(n+'.glb') if 'assets_source' in str(x) or 'source' in str(x.parent) or x.parent.name=='before_install')
    rep('goblin new',S/'mm7/models/mm7_m246.glb',['Standing','Walking','Jog','Sprint','Attack'])
    rep('goblin old',b('mm7_m246','mm7'),['Standing','Walking','Jog','Sprint','Attack'])
    for n,w,c in (('mm8_m412','mm8','Walking'),('mm7_m190','mm7','Walk2'),('mm8_lizardman_peasant','mm8','Walk'),('mm8_m620','mm8','Walking')): rep(n[-12:],S/w/'models'/(n+'.glb'),[c])
