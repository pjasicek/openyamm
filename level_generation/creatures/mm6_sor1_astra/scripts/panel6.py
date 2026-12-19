"""Sorcerer under-robe. Work in the same mm coordinates and joint order as the baked robe."""
from review4 import *
run=work/'s6'
dest=P/'review/s6'
before=Glb(run/'before.glb')
rows=[list(range(7))]*3+[[0,2,3,6]]
outer,inner,bands=map(lambda k:np.array(s[k]),('outer','inner','bands'))

def source(level):
    a,t,mat=meshes(before,level)[0]
    dist,j=cKDTree(V).query(a['POSITION']@C.T*1000)
    assert dist.max()<.001
    return j[t]

def hidden(f):
    # Triangle indices are in the original welded rig. Keep boots, hands, bands and all visible cloth.
    leg=np.isin(f,np.r_[np.arange(s['legStart'],s['legEnd']),np.array(s['chest'][8:]).ravel()]).all(1)
    h=V[f,2].min(1)
    if len(f)<1500:return leg&(h>165)
    if len(f)<3000:return leg&((h>400)|np.isin(f,[2863,2856]).any(1)&(h>250))
    right=np.isin(f,np.arange(2816,2873)).all(1)
    return leg&((h>760)|(right&(h>340)))

def panel(level):
    fit=json.loads((P/'scripts/folds6.json').read_text())['3' if level==3 else '0']
    x,k=zip(*fit['vertices'])
    w=np.zeros((len(x),110))
    for i,inf in enumerate(k):
        for j,value in inf.items():w[i,int(j)]=value
    return np.array(x),w,np.array(fit['triangles'],dtype='i')

def new_xyz(x,w,G):
    j=np.argsort(-w,1)[:,:4]
    a=np.take_along_axis(w,j,1)
    assert np.allclose(a.sum(1),1)
    return np.einsum('nk,fknij,nj->fni',a,G[:,j.T,:3],np.c_[x,np.ones(len(x))])

def baked():
    return np.vstack([load_clip(role) for role in clips])

def existing(G):
    path=run/'posed.npy'
    if not path.exists():
        np.save(path,np.stack([skinning(g) for g in G]).astype('f'))
    return np.load(path,mmap_mode='r')
