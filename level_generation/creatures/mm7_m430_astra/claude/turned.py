"""share of each cuff and sleeve tail that faces against its own skinned normals (the game draws it dark); over 10 % = the cuff is folded over"""
import sys;sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra/claude')
from posed import *
p=Pose(0);b=p.v.copy();f=p.f
nrm=np.load(P/'work/claude/mesh0.npz')['n']
for clip in CLIPS:
    p.v=b;_,g=p.clip(clip);n=len(p.W['CuffR']);p.v=b+.001*nrm;_,h=p.clip(clip);p.v=b;out=[]
    for l in ('LCuff','RCuff','LTails','RTails'):
        c=f[p.m==l];r=[]
        for fr in range(n):
            v=g(fr);a=np.cross(v[c[:,1]]-v[c[:,0]],v[c[:,2]]-v[c[:,0]]);A_=np.linalg.norm(a,axis=1);N=(h(fr)-v)[c].mean(1);r.append(100*A_[(N*a).sum(1)<0].sum()/A_.sum())
        r=np.array(r);k=np.flatnonzero(r>10);out.append('%s max %.0f%% at %d, over 10%%: %d%s'%(l,r.max(),r.argmax(),len(k),' (%d-%d)'%(k[0],k[-1]) if len(k) else ''))
    print(clip,n,' | '.join(out),flush=True)
