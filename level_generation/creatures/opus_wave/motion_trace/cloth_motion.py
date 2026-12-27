import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from fk import *
np.set_printoptions(precision=0,suppress=True,linewidth=220)
def skinned(g,clip,times=None):
    j=g.j; t,W=g.world(clip); sk=j['skins'][0]; ib=g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float); names=[g.n[k]['name'] for k in sk['joints']]
    grid=np.arange(0,t[-1]+1e-4,1/30); idx=[int(np.abs(t-x).argmin()) for x in grid]
    J=np.stack([W[n][idx]@ib[k] for k,n in enumerate(names)],1)
    main=next(m for m in j['meshes'] if (m.get('extras') or {}).get('openyamm_lods')); P=[];JJ=[];WW=[]
    for p in main['primitives']:
        a=p['attributes']; P.append(g.acc(a['POSITION'])); JJ.append(g.acc(a['JOINTS_0'])); WW.append(g.acc(a['WEIGHTS_0']))
    P,JJ,WW=np.concatenate(P).astype(float),np.concatenate(JJ).astype(int),np.concatenate(WW).astype(float); WW/=WW.sum(1,keepdims=True)
    H=np.c_[P,np.ones(len(P))]
    out=np.stack([np.einsum('vk,vkij,vj->vi',WW,J[f][JJ],H)[:,:3] for f in range(len(grid))])
    dom=np.array(names)[JJ[np.arange(len(P)),WW.argmax(1)]]
    base=J  # joint matrices
    return grid,out,dom,W,idx
def local(V,W,idx,k):
    M=W[k][idx]; R=M[:,:3,:3]/np.linalg.norm(M[:,:3,:3],axis=1,keepdims=True); return np.einsum('fji,fvj->fvi',R,V-M[:,None,:3,3])
def report(m,clip,sel,base,ref,lab):
    g=G(m); t,V,dom,W,idx=skinned(g,clip); s=np.array([bool(sel(d)) for d in dom]); L=local(V[:,s],W,idx,base)*1000
    d=np.diff(L,axis=0); sp=np.linalg.norm(d,axis=2); dot=(d[1:]*d[:-1]).sum(2); rev=((dot<-.3*sp[1:]*sp[:-1])&(np.minimum(sp[1:],sp[:-1])>4)).mean(1)*100
    r=[np.linalg.norm(np.diff((W[k][idx][:,:3,3]),axis=0),axis=1)*1000 for k in ref]
    print(f'== {m} {clip} {lab}: {s.sum()} vertices, mm per 1/30 s; ref = {ref}'); print('t     median  95%  max | reversing % |',ref)
    for i in range(len(sp)): print(f'{t[i+1]:.3f} {np.median(sp[i]):6.1f} {np.percentile(sp[i],95):6.1f} {sp[i].max():6.1f} | {rev[i-1] if i else 0:4.0f} | '+' '.join(f'{x[i]:.0f}' for x in r))
report('mm7_m174','Attack',lambda d:d.startswith('MantleR'),'B_Chest',['B_R_Hand','B_R_Forearm'],'right sleeve')
for c in ('Walking','Running'): report('mm7_m174',c,lambda d:d.startswith('Skirt'),'B_Pelvis',['B_R_Calf','B_L_Calf'],'skirt')
for c in ('Attack','Walk2'): report('mm6_mfp',c,lambda d:d.startswith('B_Skirt'),'B_Pelvis',['B_Pelvis','B_R_Calf','B_L_Calf'],'skirt')
