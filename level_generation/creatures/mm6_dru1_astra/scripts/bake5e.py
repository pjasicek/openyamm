"""Bake the finished face and hair separately. Coordinates in bind-space millimetres."""
from seams5d import mapped_normal,v5
from build5c import *

stage=w/'s5e'
review=out/'s5e'
v6=target.with_name(P.name+'_v6.glb')
result=stage/'candidate.glb'
original='f23b4ac29790f6621394a60a999568fc33726123b796b9541bb933a93f00b771'

def project_uv(points,hair):
    x,y,z=points.T
    if hair:return np.c_[192+.36*x,128-.44*(z-1480)]
    return np.c_[64+.56*x,86-.56*(z-1550)]

def surface(g,hair):
    p,a,t=raw(g,0,1)
    ids=np.load(bs/'level0.npz')['head']
    t=t[np.isin(ids,hairids).all(1)==hair]
    pos=blender(a['POSITION'])*1000
    uv=a['TEXCOORD_0']
    # Four samples in each direction per texel, from the frontmost surface of this material.
    factor=4
    width,height=128*factor,256*factor
    screen=(project_uv(pos,hair)-[128*hair,0])*factor
    tri=np.c_[screen,2+pos[:,1]*.001][t]
    ids=buffer(tri,np.repeat(np.arange(1,len(t)+1)[:,None],3,1),width,height).astype(int)-1
    y,x=np.where(ids>=0)
    f=t[ids[y,x]]
    q=screen[f]
    c=np.einsum('ij,ijk->ik',np.c_[x,y]+.5-q[:,0],np.linalg.inv(q[:,1:]-q[:,:1]))
    bary=np.c_[1-c.sum(1),c]
    def interp(field):return np.einsum('ij,ijk->ik',bary,field[f])
    coords=interp(uv)
    def fetch(im):return sample([im],coords,np.zeros(len(y)))
    rgb,orm,nm=[np.asarray(img(g,i))[:,:,:3] for i in material_maps(g,p)]
    colour=fetch(linear(rgb.astype(float)/255))
    normal=unit(interp(blender(a['NORMAL'])))
    strength=g.json['materials'][p['material']]['normalTexture'].get('scale',1.)
    mapped=mapped_normal(pos[f],uv[f],normal,fetch(nm)[:,:2]/127.5-1,strength)
    # Extend clean skin through the former bridge, then pad each half independently.
    valid=np.zeros(ids.shape,bool)
    valid[y,x]=True
    points=interp(pos)
    if hair:
        keep=(srgb(colour[:,0])*255<143)&(points[:,1]<0)
    else:
        span=np.interp(points[:,2],[1380,1448,1470,1490,1520,1540,1565,1585,1600],
                       [35,24,33,43,51,50,45,38,19])
        keep=(abs(points[:,0])<span)&(points[:,1]<-15)
        keep&=(points[:,2]<1570)|(colour[:,0]>.53)
    valid[y[~keep],x[~keep]]=False
    near=tuple(nd.distance_transform_edt(~valid,return_distances=False,return_indices=True))
    def field(values):
        panel=np.zeros((*ids.shape,values.shape[1]))
        panel[y,x]=values
        return panel[near]
    def resolve(values):
        return field(values).reshape(256,factor,128,factor,-1).mean((1,3))
    # Depth is sampled before dilation to keep the true silhouette of the nose.
    depth=np.zeros(ids.shape)
    depth[y,x]=points[:,1]
    return depth,resolve(colour),resolve(fetch(orm)),unit(resolve(normal)),unit(resolve(mapped))

def lookup(image,points,hair=False):
    uv=project_uv(points,hair)-[128*hair,0]
    coord=(uv*(len(image)/256)-.5).T[::-1]
    if image.ndim==2:return nd.map_coordinates(image,coord,order=1,mode='nearest')
    return np.stack([nd.map_coordinates(ch,coord,order=1,mode='nearest') for ch in image.transpose(2,0,1)],1)

def maps(src,l):
    _,face,skin,n,m=src[0]
    _,hair,locks,hn,hm=src[1]
    j,i=np.indices(face.shape[:2])
    x=abs((i+.5-64)/.56)
    z=1550-(j+.5-86)/.56
    # Deepen the socket and arch across the footprint of a distant pixel.
    eye=np.exp(-.5*((x-28)/15)**2-.5*((z-1549)/9)**2)
    mouth=np.exp(-.5*(x/19)**2-.5*((z-1482)/5.5)**2)
    ink=srgb(face)*255
    ink*=1-(eye*(.025 if l==2 else .075)+mouth*.03)[:,:,None]
    # Let the outer brow taper before its colour reaches the padding.
    tips=smooth((x-42)/9)*smooth((z-1545)/10)*smooth((1581-z)/11)
    ink+=tips[:,:,None]*([226,160,119]-ink)
    # Recover the cheek midtones that would otherwise merge with the orbit at the last two mips.
    cheek=np.exp(-.5*((x-28)/15)**2-.5*((z-1513)/11)**2)
    ink+=cheek[:,:,None]*(3 if l==2 else 11)
    # A narrow highlight along the inside curls keeps them distinct from the dark hood at distance.
    hx=abs((i+.5-64)/.36)
    hz=1480-(j+.5-128)/.44
    inner=smooth((88-hx)/30)*smooth((1643-hz)/45)*smooth((hz-1410)/50)
    hair=hair*(1+inner[:,:,None]*(.19 if l==2 else .53))
    # Shade the forehead back under the hair and round the temples into the sides.
    margin=np.maximum(smooth((z-1565)/40),smooth((x-32)/28))
    ink*=1-margin[:,:,None]*(.035 if l==2 else .10)
    # Carry the fine normal field into the new frontal tangent frame.
    def relief(n,m):
        base=unit(nd.gaussian_filter(n,(3.,3.,0)))
        residual=nd.gaussian_filter(m,(.7,.7,0))-base
        return residual[:,:,[0,2]]
    xy=np.concatenate([relief(n,m)*.68,relief(hn,hm)*.36],axis=1).clip(-.48,.48)
    scale=1 if l==3 else 1.305
    xy/=scale
    nm=np.dstack([xy,np.sqrt(1-(xy**2).sum(2))])
    return np.hstack([ink,255*srgb(hair)]),np.hstack([skin,locks]),127.5*(nm+1)
