"""Shared inspection of the v5 head and its desktop cook. Coordinates in millimetres."""
from graft5c import *

stage=w/'s5d'
review=out/'s5d'
v5=target.with_name(P.name+'_v5.glb')
result=stage/'candidate.glb'
original='605a792a50f85773330bf152c7e57dd0eeecc5b4c11d91d772a42839a3936911'

def desktop(key):
    return stage/key/'cooked/worlds/mm6/models/mm6_dru1.glb'

def maps(path,g,p):
    def texture(i):
        image=g.json['images'][g.json['textures'][i]['source']]
        if 'uri' in image:return decode(path.parent/image['uri'])[0]
        return np.array(img(g,i))[:,:,:3].copy()
    c,o,n=material_maps(g,p)
    return texture(c),texture(o) if path==v5 else None,texture(n)

def edges(t,it):
    # Both sides of every geometric edge in the same order, including chart splits.
    def corners(f):
        return np.stack((f.ravel(),np.roll(f,-1,1).ravel()),1)
    pairs=corners(t)
    _,start,count=np.unique(np.sort(pairs,1),axis=0,return_inverse=True,return_counts=True)
    order=start.ravel().argsort()
    ix=order[np.repeat(count==2,count)].reshape(-1,2)
    assert (pairs[ix[:,0]]==pairs[ix[:,1],::-1]).all()
    out=corners(it)[ix]
    out[:,1]=out[:,1,::-1]
    return out,ix//3

class Head:
    def __init__(self,g,path,l):
        self.l=l
        self.pr,self.a,self.it=raw(g,l,1)
        self.rgb,self.orm,self.nm=maps(path,g,self.pr)
        self.side=len(self.rgb)
        self.uv=self.a['TEXCOORD_0'].astype(float)*self.side
        self.xyz=blender(self.a['POSITION'])*1000
        self.n=blender(self.a['NORMAL'])
        saved=np.load(bs/f'level{l}.npz')
        self.v=saved['v']
        # Keep the original indexing even where an adjusted point approaches a hidden surface.
        source=v5 if path==result else desktop('old') if path==desktop('new') else path
        bind=self.xyz
        if source!=path:
            _,attrs,indices=raw(Glb(source),l,1)
            assert np.array_equal(self.it,indices) and np.array_equal(self.a['TEXCOORD_0'],attrs['TEXCOORD_0'])
            bind=blender(attrs['POSITION'])*1000
        self.ids=cKDTree(self.v).query(bind)[1]
        self.t=self.ids[self.it]
        assert np.max(norm(self.v[self.ids]-self.xyz,axis=1))<1
        self.hair=np.isin(self.ids,hairids)
        self.bridge=(self.t>=offset).any(1)&(self.t<offset).any(1)
        self.e,self.f=edges(self.t,self.it)

    def cut(self):
        return (abs(np.diff(self.uv[self.e],axis=1))>1.e-4).any((1,2,3))

def mapped_normal(pos,uv,n,xy,strength):
    # Match the derivative frame and normal strength in fs_model.sc.
    p,q=(pos[:,1:]-pos[:,:1]).transpose(1,0,2)
    a=np.cross(n,p)
    b=np.cross(q,n)
    du,dv=(uv[:,1:]-uv[:,:1]).transpose(2,0,1)
    tangent=b*du[:,:1]+a*du[:,1:]
    bitangent=b*dv[:,:1]+a*dv[:,1:]
    length=np.maximum(norm(tangent,axis=1),norm(bitangent,axis=1))
    scale=np.sign((p*b).sum(1))*strength/np.maximum(length,1.e-10)
    z=np.sqrt(np.maximum(0,1-(xy**2).sum(1)))
    return unit((tangent*xy[:,:1]-bitangent*xy[:,1:])*scale[:,None]+n*z[:,None])
