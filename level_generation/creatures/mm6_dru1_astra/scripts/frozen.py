"""Read the accepted skeleton and animation samples, including the fitted weight solution."""
from review import *
from scipy.spatial.transform import Rotation
from numpy.linalg import norm
from sheets import Model,Glb
d=np.load(w/'motion.npz')
names=d['names'].tolist()
idx=names.index
W,H,par=[d[key] for key in ('weights','H','parents')]
roles={k[:-1]:(None,None,(len(d[k])-1)//2) for k in d if k.endswith('X')}
I=np.eye(3)
section=json.loads((w/'sections.json').read_text())
def part(*tags):return np.unique(T[np.isin(G,tags)])
def skin(p,r,ids=slice(None)):
    w=W[ids]
    a=(w@r.reshape(len(H),9)).reshape(-1,3,3)
    return (a@V[ids,:,None])[:,:,0]+w@(p-(r@H[:,:,None])[:,:,0])
