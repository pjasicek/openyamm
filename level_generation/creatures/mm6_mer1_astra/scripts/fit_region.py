"""Keep the connected patches of MPFB exposed above the coat and beyond the cuffs."""
import json
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from fit_hand import hands
def regions(P,src,names,p,h,t,weights,mask,portrait):
    out={'bones':{}}
    def store(key,v,selection,groups):
        use=mask&selection
        f=src['faces']
        f=f[use[f].all(1)]
        a,b=f.ravel(),np.roll(f,1,1).ravel()
        conn=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(p),)*2)
        _,groups_idx=connected_components(conn,directed=False)
        biggest=np.bincount(groups_idx).argmax()
        f=f[groups_idx[f[:,0]]==biggest]
        idx,mapping=np.unique(f,return_inverse=True)
        ff=[list(dict.fromkeys(row)) for row in mapping.reshape(-1,4).tolist()]
        w=[{k:float(w[i]) for k,w in groups.items() if w[i]>1e-5} for i in idx]
        assert min(map(len,w))
        xyz=v[idx]
        if key.endswith('Palm'):
            # Relax the webbing from the metacarpal into the first thumb joint.
            adj=conn.tocsr()[idx][:,idx]
            u=xyz[:,1]+93
            factor=.71*np.exp(-((xyz[:,2]-843)/32)**2-((u+25)/23)**2)
            for _ in range(8):
                avg=(adj @ xyz)/adj.sum(axis=1).A
                xyz+=(avg-xyz)*factor[:,None]
        else:
            adj=conn.tocsr()[idx][:,idx]
            x,y,z=xyz.T
            factor=.68*np.exp(-((z-1560)/55)**2)
            factor*=1-np.exp(-(x/26)**4-((z-1570)/33)**4)
            factor*=np.clip((1609-z)/22,0,1)*np.clip((100-abs(x))/18,0,1)
            for _ in range(7):xyz+=((adj @ xyz)/adj.sum(axis=1).A-xyz)*factor[:,None]
        print(key,len(xyz),len(ff),xyz.min(0).round(1),xyz.max(0).round(1))
        out[key]=[xyz.tolist(),ff,w]
    hands(p,h,t,names,weights,out,store)
    portrait(store,out)
    (P/'work/fitted.json').write_text(json.dumps(out))
