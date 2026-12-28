"""Does the string of the bow pass through arm, bracer, hand, chest, head or leg? Edges of the string against their triangles, every frame of every clip."""
import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/cr')
from view import *
M=Model(face=False); c=np.load(P/'work/cr/clips.npz')
sf=M.f[M.m==[m for m in set(M.m) if 'string' in m.lower()][0]]; sv=np.unique(sf)
def run(k,fr):
    v,_=M.pose(c[k+'|R'][fr],c[k+'|p'][fr],1.); S=v[sv]; e=sorted(((float(np.linalg.norm(a-b)),i,j) for i,a in enumerate(S) for j,b in enumerate(S) if i<j))[-1]
    # nearest string triangles' edges against guard and arm triangles
    out=[]
    F=M.f[np.isin(M.p[M.f[:,0]],['Mail.L','Arm.L','Mail.R','Arm.R','Chest','Head','Hand.L','Leg.L','Leg.R'])]
    T=v[F]; lab=M.p[F[:,0]]
    E_=np.unique(np.sort(np.vstack([sf[:,[0,1]],sf[:,[1,2]],sf[:,[2,0]]]),1),axis=0)
    for a,b in E_:
        o,d=v[a],v[b]-v[a]; e1,e2=T[:,1]-T[:,0],T[:,2]-T[:,0]; h=np.cross(d,e2); dt=(e1*h).sum(1); ok=np.abs(dt)>1e-14; s=o-T[:,0]; u=np.where(ok,(s*h).sum(1)/np.where(ok,dt,1),-1); q=np.cross(s,e1); w=np.where(ok,(q@d)/np.where(ok,dt,1),-1); t=np.where(ok,(e2*q).sum(1)/np.where(ok,dt,1),-1); hit=ok&(u>=0)&(w>=0)&(u+w<=1)&(t>=0)&(t<=1)
        for i in np.nonzero(hit)[0]: out.append((str(lab[i]),(o+d*t[i]).round(3).tolist()))
    return out
for k in ('Standing', 'Walking', 'Running', 'Hit', 'Fidget', 'Attack', 'Death', 'Dead'):
    bad = sorted({(fr, l) for fr in range(len(c[k + '|p'])) for l, x in run(k, fr)}); print(k, 'string cuts', bad if bad else 'nothing')
