"""Gates for the lighter levels and the shadow meshes, all frames of all clips. far_gate.py <glb> [out.tsv]
Pass or fail: weights and empty triangles; lowest point per body part in every clip (no more than 3 mm under the near model) and in Dead (not under -0.5 mm); rays that look
through the figure (at most 2 in 100,000). Only reported: open edges, normals, height, how far a shadow mesh stands out of its colour level (every 4th frame)."""
import sys,os,ctypes
GLB=sys.argv[1]; OUTF=sys.argv[2] if len(sys.argv)>2 else None; os.environ['MODEL']=GLB; sys.argv=sys.argv[:1]
from pathlib import Path
import numpy as np
H_=Path(__file__).resolve().parent; P=H_.parents[2]; W=P/'work/claude'; sys.path.insert(0,str(P/'scripts')); A=np.array
from fk import G
from multiprocessing import get_context
import importlib.util
sp_=importlib.util.spec_from_file_location('raster',H_/'fast.py'); fast=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(fast)
RAY=ctypes.CDLL(str(W/'lod/far_ray.so')); RAY.tree.restype=ctypes.c_void_p; ptr=lambda a: a.ctypes.data_as(ctypes.c_void_p)
g=G('',GLB); sk=g.j['skins'][0]; jn=[g.n[k]['name'] for k in sk['joints']]; ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
CLIPS=[a['name'] for a in g.j['animations']]; POSE={c:np.stack([w_[n] for n in jn],1)@ib for c in CLIPS for w_ in [g.world(c)[1]]}
def mesh(m):
    v=[];f=[];j=[];w=[];o=0
    for p in m['primitives']: a=p['attributes']; q=g.acc(a['POSITION']); v.append(q); f.append(g.acc(p['indices']).reshape(-1,3).astype(int)+o); j.append(g.acc(a['JOINTS_0']).astype(int)); w.append(g.acc(a['WEIGHTS_0']).astype(float)); o+=len(q)
    v,f,j,w=map(np.vstack,(v,f,j,w)); return dict(v=v.astype(float),f=f,j=j,w=w,n=np.vstack([g.acc(p['attributes']['NORMAL']) for p in m['primitives']]) if 'NORMAL' in m['primitives'][0]['attributes'] else None)
ME={m['name']:mesh(m) for m in g.j['meshes']}
def posed(m,c,i): M=POSE[c][i]; return np.einsum('vk,vkab,vb->va',m['w'],M[m['j']][:,:,:3],np.c_[m['v'],np.ones(len(m['v']))])
PARTS=dict(head=('B_Head','B_Neck'),back=('B_Spine2','B_Spine1','B_L_Clavicle','B_R_Clavicle'),loin=('B_Spine',),pelvis=('B_Pelvis',),heel_R=('B_R_Foot','B_R_Toe0'),heel_L=('B_L_Foot','B_L_Toe0'),leg_R=('B_R_Thigh','B_R_Calf'),leg_L=('B_L_Thigh','B_L_Calf'),arm_R=('B_R_UpperArm','B_R_Forearm'),arm_L=('B_L_UpperArm','B_L_Forearm'),hand_R=('B_R_Hand','B_R_Finger'),hand_L=('B_L_Hand','B_L_Finger'))
def group(m): top=A(jn)[m['j'][np.arange(len(m['j'])),m['w'].argmax(1)]]; return {n:np.any([(top==b) if b.startswith('B_') and 'Finger' not in b else np.char.startswith(top.astype(str),b) for b in q],axis=0) for n,q in PARTS.items()}
GR={n:group(m) for n,m in ME.items()}
DIRS=[(a_,e) for e in (-20,5,35) for a_ in range(0,360,45)]
def look(X,F,step=.007):
    """rays from outside: first a back face and no front face within 25 mm behind it = one looks through the figure"""
    t=np.ascontiguousarray(X[F].reshape(-1,9),'f4'); tree=ctypes.c_void_p(RAY.tree(len(F),ptr(t))); fn=np.cross(X[F[:,1]]-X[F[:,0]],X[F[:,2]]-X[F[:,0]]); n=0; bad=[]
    for az,el in DIRS:
        a_,e_=np.radians(az),np.radians(el); d=-np.array([np.sin(a_)*np.cos(e_),np.sin(e_),np.cos(a_)*np.cos(e_)]); r=np.array([np.cos(a_),0,-np.sin(a_)]); u=np.cross(r,d); c=(X.max(0)+X.min(0))/2; q=X-c; R_=np.abs(q@r).max(),np.abs(q@u).max(); gx,gy=np.meshgrid(np.arange(-R_[0],R_[0],step),np.arange(-R_[1],R_[1],step)); o=np.ascontiguousarray(c+gx.ravel()[:,None]*r+gy.ravel()[:,None]*u-d*3,'f4'); D_=np.ascontiguousarray(np.tile(d,(len(o),1)),'f4'); h=np.empty(len(o),'i4'); z=np.zeros((len(o),3),'f4'); tm=np.full(len(o),9.,'f4'); RAY.cast(tree,len(o),ptr(o),ptr(D_),ptr(tm),0,ptr(h),ptr(z)); hit=h>=0; n+=hit.sum(); back=np.flatnonzero(hit&((fn[np.maximum(h,0)]@d)>0))
        if len(back):
            o2=np.ascontiguousarray(o[back]+d*(z[back,2:3]-.001),'f4'); h2=np.empty(len(back),'i4'); z2=np.zeros((len(back),3),'f4'); t2=np.full(len(back),.026,'f4'); RAY.cast(tree,len(back),ptr(o2),ptr(np.ascontiguousarray(D_[back])),ptr(t2),1,ptr(h2),ptr(z2)); m=h2<0; bad+=[(az,el,(o[k]+d*z[k,2]).round(3).tolist()) for k in back[m]]
    RAY.drop(tree); return int(n),bad
def job(a):
    n,c,i,what=a; m=ME[n]; X=posed(m,c,i)
    if what=='low': return n,c,i,{k:float(X[q,1].min()*1000) if q.any() else 99. for k,q in GR[n].items()}
    if what=='see': return n,c,i,look(X,m['f'])
    if what=='shadow':          # how far the shadow stands out of the colour mesh of its level
        base='Goblin'+n[len('Goblin'):-len('_Shadow')]; Y=posed(ME[base],c,i); f=m['f']; b=np.random.default_rng(3).dirichlet((1,1,1),12); P_=np.einsum('sk,fkc->fsc',b,X[f]).reshape(-1,3); F=ME[base]['f']; d,h=fast.nearest(P_.astype('f4'),Y.astype('f4'),F,.12); q=Y[F[np.maximum(h,0)]]; nn=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); out=((P_-q[:,0])*nn).sum(1)>0; e=np.where(out,np.abs(d),0)*1000; return n,c,i,(float(np.percentile(e,99)),float(e.max()))
if __name__=='__main__':
    lv=[n for n in ME if n!='Goblin' and 'Shadow' not in n]; sh=[n for n in ME if 'Shadow' in n]; bad=[]; say=print
    for n,m in ME.items():
        key=np.unique(np.round(m['v'],6),axis=0,return_inverse=True)[1].reshape(-1); f=key[m['f']]; e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); _,cnt=np.unique(e,axis=0,return_counts=True); ar=np.linalg.norm(np.cross(m['v'][m['f'][:,1]]-m['v'][m['f'][:,0]],m['v'][m['f'][:,2]]-m['v'][m['f'][:,0]]),axis=1); fn=np.cross(m['v'][m['f'][:,1]]-m['v'][m['f'][:,0]],m['v'][m['f'][:,2]]-m['v'][m['f'][:,0]]); flip=0 if m['n'] is None else int(((m['n'][m['f']].mean(1)*fn).sum(1)<0).sum()); say(f"MESH {n:22s} triangles {len(f):6d} open edges {(cnt==1).sum():3d} shared by more than two {(cnt>2).sum():3d} zero area {(ar<1e-10).sum()} weights off {(abs(m['w'].sum(1)-1)>1e-3).sum()} zero normals {0 if m['n'] is None else int((np.linalg.norm(m['n'],axis=1)<.5).sum())} against its normal {flip}")
        if (abs(m['w'].sum(1)-1)>1e-3).any() or (ar<1e-10).any(): bad.append(n+' mesh')
    J=[(n,c,i,'low') for n in ME for c in CLIPS for i in range(len(POSE[c]))]+[(n,c,i,'see') for n in lv for c in CLIPS for i in range(len(POSE[c]))]+[(n,c,i,'shadow') for n in sh for c in CLIPS for i in range(0,len(POSE[c]),4)]
    with get_context('fork').Pool(int(os.environ.get('JOBS','10'))) as p: R_=p.map(job,J,chunksize=8)
    low={(n,c,i):r for (n,c,i,r),q in zip(R_,J) if q[3]=='low'}; lines=['Level\tclip\tlowest mm\tnear model mm\tpart\tframe']
    for n in lv+sh:
        for c in CLIPS:
            w=[(low[n,c,i][k],k,i,low['Goblin',c,i][k]) for i in range(len(POSE[c])) for k in PARTS]; v,k,i,v0=min(w); nearest=min(x[3] for x in w); lines.append(f'{n}\t{c}\t{v:.1f}\t{nearest:.1f}\t{k}\t{i}')
            if n in lv and v<min(nearest,0)-3: bad.append(f'{n} {c} {k} f{i} {v:.1f} mm under the floor (near {nearest:.1f})')
        d=low[n,'Dead',0]; say('DEAD',f'{n:20s}',' '.join(f'{k} {x:.1f}' for k,x in d.items()))
        if n in lv and min(d.values())<-.5: bad.append(n+' Dead under the floor')
    d=low['Goblin','Dead',0]; say('DEAD',f'{"near model":20s}',' '.join(f'{k} {x:.1f}' for k,x in d.items()))
    for n in lv:
        rays=sum(r[0] for (m,c,i,r),q in zip(R_,J) if q[3]=='see' and m==n); by={}
        for (m,c,i,r),q in zip(R_,J):
            if q[3]=='see' and m==n and r[1]: by.setdefault(c,[]).extend((i,)+x for x in r[1])
        say('SEE THROUGH',n,'rays',rays,'through',sum(map(len,by.values())),{c:(len(x),len({y[0] for y in x}),x[len(x)//2]) for c,x in by.items()}); lines.append(f'{n}\tlook through\t{sum(map(len,by.values()))} of {rays}')
        if sum(map(len,by.values()))>rays*2e-5: bad.append(n+' look through')
    for n in sh: x=[r for (m,c,i,r),q in zip(R_,J) if q[3]=='shadow' and m==n]; say('SHADOW OUTSIDE',n,'99 %% of points %.1f mm, worst %.1f mm'%(max(a[0] for a in x),max(a[1] for a in x)))
    H={n:posed(m,'Standing',0)[:,1].max()*1000 for n,m in ME.items()}; say('HEIGHT',{n:round(float(h),1) for n,h in H.items()})
    say('\n'.join(l for l in lines if 'look' not in l).expandtabs(14)); say('FAR GATE','PASSED' if not bad else 'FAILED: '+'; '.join(bad[:20]))
    if OUTF: Path(OUTF).write_text('\n'.join(lines)+'\n')
