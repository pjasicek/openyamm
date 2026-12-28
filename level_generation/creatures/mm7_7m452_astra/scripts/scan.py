"""All clips of one model: arm spin, cloth jiggle, top hand speed. scan.py <glb>
Prints only what is suspicious plus one line per clip. Death and Dead: arm spin only as information."""
import sys; from pathlib import Path; sys.path.insert(0,str(Path(__file__).resolve().parent))
from fk import *
g=G('',sys.argv[1]); lab=Path(sys.argv[1]).stem
rot=lambda M:M[:,:3,:3]/np.linalg.norm(M[:,:3,:3],axis=1,keepdims=True)
def step(R,ax):
    o=[]
    for a,b,x in zip(R[:-1],R[1:],ax[:-1]):
        D=b@a.T; w=np.array([D[2,1]-D[1,2],D[0,2]-D[2,0],D[1,0]-D[0,1]])/2; s=np.linalg.norm(w); a_=np.degrees(np.arctan2(s,(np.trace(D)-1)/2)); w=w/(s+1e-9); o.append((a_*(w@x),a_*np.sqrt(max(0,1-(w@x)**2))))
    return np.array(o)
u=lambda v:v/np.linalg.norm(v,axis=-1,keepdims=True)
sk=g.j['skins'][0]; names=[g.n[k]['name'] for k in sk['joints']]
cloth=[n for n in names if any(k in n for k in('Skirt','Front','Apron','Vent','Lock','Tasset','Plate','Pauldron','Scabbard','Hair','Sack','Sheath'))]
for a in g.j['animations']:
    c=a['name']; t0,W0=g.world(c)
    if t0[-1]<.1: continue
    t=np.arange(0,t0[-1]+1e-4,1/30); idx=[int(np.abs(t0-x).argmin()) for x in t]; W={k:v[idx] for k,v in W0.items() if k}
    H=W['B_Head'][0,1,3]; out=[]
    for s in 'LR':
        sh,el,ha=[W[f'B_{s}_{k}'][:,:3,3] for k in('UpperArm','Forearm','Hand')]
        v=np.linalg.norm(np.diff(ha,axis=0),axis=1)*30/H
        q=step(rot(W[f'B_{s}_UpperArm']),u(el-sh)); f=step(rot(W[f'B_{s}_Forearm']),u(ha-el))
        # spin over 0.1 s: the fault the user saw was 74 degrees
        r3=lambda x:np.abs(np.convolve(x,np.ones(3),'valid'))
        k=r3(q[:,0]); w=np.convolve(q[:,1],np.ones(3),'valid'); i=int(k.argmax()); kf=r3(f[:,0]); j=int(kf.argmax())
        out.append(f'{s}: hand {v.max():.1f}/s, upper arm spin {k[i]:.0f} (swing {w[i]:.0f}) at {t[i+1]:.2f}, forearm {kf[j]:.0f} at {t[j+1]:.2f}'+(' <<SPIN' if k[i]>35 and k[i]>w[i] else ''))
    print(f'{lab} {c} {t[-1]:.2f}s | '+' | '.join(out))
    for n in cloth:
        p=g.n[g.par[g.name[n]]]['name']
        while p in cloth: p=g.n[g.par[g.name[p]]]['name']
        kids=g.n[g.name[n]].get('children') or []
        tip=np.array(g.n[kids[0]]['translation']) if kids and g.n[kids[0]].get('translation') else np.array([0,.12,0])
        P=(W[n]@np.r_[tip,1])[:,:3]; L=np.einsum('fji,fj->fi',rot(W[p]),P-W[p][:,:3,3])*1000; d=np.diff(L,axis=0); sp=np.linalg.norm(d,axis=1)
        dot=(d[1:]*d[:-1]).sum(1); rev=(dot<-.3*sp[1:]*sp[:-1])&(np.minimum(sp[1:],sp[:-1])>3)
        body=np.maximum.reduce([np.linalg.norm(np.diff(W[b][:,:3,3],axis=0),axis=1)*1000 for b in('B_Pelvis','B_Chest' if 'B_Chest' in W else 'B_Spine1','B_L_Calf','B_R_Calf','B_L_Hand','B_R_Hand')])
        alone=(sp>8)&(np.array([body[max(0,i-6):i+1].max() for i in range(len(body))])<8)
        pair=(rev[1:]&rev[:-1]).any() if len(rev)>1 else False
        if rev.sum()>=3 or pair or alone.any(): print(f'     cloth {n}: turns back {rev.sum()}x at {[round(float(t[i+1]),2) for i in np.where(rev)[0][:8]]}, top {sp.max():.0f} mm/frame, moves alone in {alone.sum()} frames')

