from pathlib import Path
import numpy as np
from collections import Counter
P=Path(__file__).resolve().parents[1]
g=dict(np.load(P/'work/rig.npz'))
V,T=g['v'],g['f']
mat=g['mats'][g['mat']]
tags=g['parts'][g['part']]
def groups():
    # Keep every joined surface intact. In particular never cut at ankles or armholes.
    lab=np.arange(len(V))
    while True:
        prev=lab.copy()
        np.minimum.at(lab,T,lab[T].min(1)[:,None])
        lab=lab[lab]
        if np.array_equal(prev,lab):break
    return np.unique(lab[T[:,0]],return_inverse=True)[1]
groups_=groups()
if __name__=='__main__':
    for i in np.unique(groups_):
        ids=groups_==i
        vs=np.unique(T[ids])
        print(i,ids.sum(),Counter(mat[ids].tolist()).most_common(1)[0][0],Counter(tags[vs].tolist()).most_common(1)[0][0],(V[vs].mean(0)*1000).round().astype(int))
