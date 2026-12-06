"""Load every skin influence in a colour or shadow primitive, including far-level JOINTS_1."""
import numpy as np
from common import Glb,Model
class Surface:
    def __init__(self,g,pr):
        a=pr['attributes']
        self.two_sided=g.json['materials'][pr['material']].get('doubleSided',False)
        self.xyz=g.accessor(a['POSITION']).astype(float)
        self.tri=g.accessor(pr['indices']).astype('i').reshape(-1,3)
        self.uv=g.accessor(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else np.zeros((len(self.xyz),2))
        self.j=np.hstack([g.accessor(a[name]).astype(int) for name in ['JOINTS_0','JOINTS_1'] if name in a])
        self.w=np.hstack([g.accessor(a[name]) for name in ['WEIGHTS_0','WEIGHTS_1'] if name in a])
        self.w=self.w/self.w.sum(1,keepdims=True)
        self.h=np.c_[self.xyz,np.ones(len(self.xyz))]
        self.used=np.unique(self.tri)
    def skin(self,palette):
        return np.einsum('nk,nkij,nj->ni',self.w,palette[self.j,:,:][:,:,:3],self.h)
def surfaces(m):
    return [Surface(m.glb,mesh['primitives'][0]) for mesh in m.glb.json['meshes']]
def palette(m,c,t):return m.world(m.sample(c,t))[m.joints]@m.inverse_binds
