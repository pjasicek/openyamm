"""Once, 27 December: carries the new undersides of plumes.py (they start at the widest section; the split of a lock lies on the ridge) into the finished files without new faces or UVs:
work/{rig,rig_full,form_sec}.npz, work/frozen/{rig,geo_Body}.npz and the manifest. A rebuild from form.py does not need it."""
from geo import *
import hashlib,json
W=P/'work'; Z=W/'frozen'; sec=dict(np.load(W/'form_sec.npz')); full=dict(np.load(W/'rig_full.npz',allow_pickle=True)); parts=[str(x) for x in full['parts']]; assert 'undersides' not in sec,'already done'
pairs=[]; done=np.zeros(len(full['v']),bool)
for n in ('Cap','Cuff.R','HipFur'):
    k=np.flatnonzero(full['part']==parts.index(n)); size=18 if n=='HipFur' else 15; assert len(k)%size==0
    for q in range(len(k)//size):
        i=k[q*size:(q+1)*size]
        for a,b in (((11,3),(12,5),(14,7)) if size==18 else ((10,3),(11,5))):
            pairs.append((i[a],i[b])); done[i[a]]=True; j=q*size; at=sec['at|'+n]; assert at[j+a,2]==1; at[j+a]=[*at[j+b,:2],1,at[j+a,3]]; sec[n][j+a]=sec[n][j+b]
a,b=np.array(pairs).T
def move(z): z['v'][a]=z['v'][b]; z['w'][a]=z['w'][b]; return z
rig=dict(np.load(W/'rig.npz',allow_pickle=True)); assert np.array_equal(rig['v'],np.load(Z/'rig.npz')['v'])
geo=dict(np.load(Z/'geo_Body.npz')); assert np.array_equal(geo['v'],rig['v']); move(full); move(rig); geo['v']=rig['v'].copy()
# normals of the moved faces alone, by the rule of uv.py
V,F,part=rig['v'],rig['f'],rig['part']; fnn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); fu=un(fnn); pid=np.unique(np.c_[np.round(V*2e4),part[:,None]],axis=0,return_inverse=True)[1].reshape(-1); at_=[[] for _ in range(pid.max()+1)]
for i in range(len(F)): [at_[pid[x]].append(i) for x in F[i]]
r=np.flatnonzero(done[geo['f']].any(1))
for t in r:
    n0=un(np.cross(V[geo['f'][t,1]]-V[geo['f'][t,0]],V[geo['f'][t,2]]-V[geo['f'][t,0]]))
    for c in range(3): q=np.array(at_[pid[geo['f'][t,c]]]); m=fnn[q[fu[q]@n0>.24]].sum(0); m=un(m) if np.linalg.norm(m)>0 else n0; geo['n'][t,c]=m if m@n0>.02 else n0
sec['undersides']=np.array(1); np.savez(W/'form_sec.npz',**sec); np.savez_compressed(W/'rig_full.npz',**full); np.savez_compressed(W/'rig.npz',**rig); np.savez_compressed(Z/'rig.npz',**rig); np.savez(Z/'geo_Body.npz',**geo)
M=json.loads((Z/'manifest.json').read_text())
for k in ('rig.npz','geo_Body.npz'): assert k in M; M[k]=hashlib.sha256((Z/k).read_bytes()).hexdigest()
(Z/'manifest.json').write_text(json.dumps(M,indent=2)); print('undersides moved',len(a),'vertices,',len(r),'faces with new normals')
