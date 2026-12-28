"""Threads of the wool, one size over chest, shoulder, sleeve and skirt (final review 1, point 16). For every corner of the tunic's triangles the place on the cloth in millimetres: along the row from the middle of the front (or the outside of the sleeve), and up the panel.
The painted views give folds, wear and mottling; the threads themselves come from one painted swatch (references_repaint/wool_swatch.png) laid out with these numbers by compose2.py. -> work/uv2/weave.npz, work/uv2/sleeve.npy (which half of the tunic a vertex belongs to, for the paint sets)."""
from tx import *
parts=json.loads((P/'work/mesh.json').read_text())[1]; HEAD=('Face','Crop','Cap','LEye','REye'); q=np.load(P/'work/uv2/Body.npz'); off={}; o=0
for k,v,*_ in parts[:-1]:
    if k not in HEAD: off[k]=o; o+=len(v)
assert o==len(q['v']); V=q['v']*1000; f=q['f']; lab=q['lab']; ST=np.full((len(f),3,2),np.nan); S=np.zeros(len(V)); T_=np.zeros(len(V)); W=np.zeros(len(V)); seam=np.zeros(len(V),bool)
def lay(rows,mid,up):
    """rows: vertex numbers (r, c) with -1 for holes; column 0 is the start, column mid the seam where both halves meet; heights add up from row `up`"""
    R,Cn=rows.shape; h=np.zeros((R,Cn))
    for c in range(Cn):
        k=np.flatnonzero(rows[:,c]>=0); p=V[rows[k,c]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; h[:,c]=np.interp(np.arange(R),k,d); h[:,c]-=h[up,c]
    for r in range(R):
        for sg,cs in ((1,range(0,mid+1)),(-1,[(-c)%Cn for c in range(0,Cn-mid+1)])):
            cs=[c for c in cs if rows[r,c]>=0]; p=V[rows[r,cs]]; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))] if len(cs) else []
            for c,x in zip(cs,d):
                i=rows[r,c]; T_[i]=h[r,c]
                if c==mid: W[i]=x if sg>0 else W[i]; seam[i]=True; S[i]=max(S[i],x)
                else: S[i]=sg*x
grid_=[]; b=off['Doublet']; n0=1024-588 if (lab=='Doublet').any() else 0; k=0; g=np.full((16,28),-1)
for i in range(16):
    for j in range(28):
        if 9<i<12 and 5<j%14<9: continue
        g[i,j]=b+k; k+=1
assert k==n0; lay(g,14,0); z=np.zeros(len(V),int)
for a,s in ((0,-1),(1,1)): r=b+n0+294*a+np.arange(294).reshape(21,14); z[r]=s; lay(r,7,0)
np.save(P/'work/uv2/sleeve.npy',z); r=off['Robe']+np.arange(540).reshape(15,36); lay(r,18,0); skirt=np.isin(np.arange(len(V)),r)
use=(lab=='Doublet')|((lab=='Robe')&(f<off['Robe']+540).all(1))
for t in np.flatnonzero(use):
    s=S[f[t]].copy(); m=seam[f[t]]; o=s[~m]
    if m.any() and len(o) and o[abs(o).argmax()]<0: s[m]=-s[m]
    ST[t]=np.c_[s,T_[f[t]]]
np.savez(P/'work/uv2/weave.npz',st=ST.astype('f4')); e=lambda a,b_:np.linalg.norm(V[f[use][:,a]]-V[f[use][:,b_]],axis=1); d=lambda a,b_:np.linalg.norm(ST[use][:,a]-ST[use][:,b_],axis=1); r=np.concatenate([d(a,b_)/np.maximum(e(a,b_),1) for a,b_ in((0,1),(1,2),(2,0))]); print('cloth length against true length, p5 p50 p95',np.percentile(r,[5,50,95]).round(2))
