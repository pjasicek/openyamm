"""Exact BVH for the folded shell at each resolution, half frames including the held corpse."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from crest import *
shells=[]
for k,t in np.load(P/'work/shells.npz').items():
    sub,ix=np.unique(t,return_inverse=True)
    f=ix.reshape(-1,3).tolist()
    shells.append((sub,f,list(map(set,f))))
hits={}
for name in json.loads((W/'clips.json').read_text()):
    bad=[[] for _ in shells]
    for k,g in enumerate(np.load(W/(name+'_bake.npy'))):
        for lv,(sub,f,faces) in enumerate(shells):
            m=np.einsum('nk,nkij->nij',jw[sub],g[jj[sub],:3])
            x=np.einsum('nij,nj->ni',m,T[sub])
            tree=mesh(x*.001,f)
            for i,j in tree.overlap(tree):
                if i<j and faces[i].isdisjoint(faces[j]):
                    bad[lv].append([k,i,j])
    hits[name]=bad
    print(name,[len(b) for b in bad],flush=True)
(P/'review'/('s6' if 's6' in sys.argv else 's4b' if 's4b' in sys.argv else 's4')/'hem.json').write_text(json.dumps(hits))
assert not any(any(row) for row in hits.values())
