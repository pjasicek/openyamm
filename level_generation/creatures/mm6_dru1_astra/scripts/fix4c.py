"""Two local changes to the verified v2 export. Keep the rig and animation payload intact."""
from pixels4c import *
import io,hashlib
v2sha='e083ad964bf59521cb0423c41b8d03079a8b4b5d980470a453a0d87746ead4c5'

def chart(uv,size):
    # Recover the UV surface point and its triangle, also for the nearest empty gutter texels.
    shape=(size,size) if np.isscalar(size) else size
    owner=np.full(shape,-1,int)
    weights=np.zeros((*shape,3))
    for j,f in enumerate(uv):
        (x0,y0),(x1,y1)=np.floor(f.min(0)).astype(int),np.ceil(f.max(0)).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        ab=(np.stack([x,y],-1)+.5-f[0])@np.linalg.inv(f[1:]-f[0])
        b=np.concatenate([1-ab.sum(2,keepdims=True),ab],2)
        ok=(b>=-1e-6).all(2)
        owner[y[ok],x[ok]]=j
        weights[y[ok],x[ok]]=b[ok]
    return owner,weights

def hairline(g,level):
    pr=g.json['meshes'][level]['primitives'][1]
    a,t,v=geometry(g,pr)
    ref=g.json['materials'][pr['material']]['pbrMetallicRoughness']['baseColorTexture']['index']
    original=np.array(img(g,ref))
    size=len(original)
    uv=a['TEXCOORD_0'][t].astype(float)*size
    xyz=fit['v'][v[t]]*1000
    owner,weights=chart(uv,size)
    dist,(r,c)=nd.distance_transform_edt(owner<0,return_indices=True)
    near=owner[r,c]
    pts=np.einsum('ijk,ijkl->ijl',weights[r,c],xyz[near])
    # Draw a single continuous hairline across the UV split through the brow.
    # Average coverage within each texel, including where the part crosses a large triangle.
    x,y,z=pts.transpose(2,0,1)
    zone=(abs(x)<65)&(y<-43)&(z>1567)&(z<1615)&(dist<=3)
    at=near[zone]
    basis=np.linalg.inv(uv[at,1:]-uv[at,:1])@(xyz[at,1:]-xyz[at,:1])
    q=np.stack(np.nonzero(zone)[::-1],1)+.5
    center=xyz[at,0]+np.einsum('ik,ikj->ij',q-uv[at,0],basis)
    def coverage(pt):
        X,Y,Z=pt.T
        peak=np.interp(abs(X),[0,19,29,39,47,54,60],[1594,1601,1601,1595,1585,1565,1538])
        return np.clip(.5+(Z-peak)/(7 if level==3 else 4),0,1)
    steps=np.arange(-3,4)/7
    amount=np.mean([coverage(center+i*basis[:,0]+j*basis[:,1]) for i in steps for j in steps],0)
    # The roots are darker than the strands above them.
    skin=np.array([222.,158.,116.])
    brown=np.array([86.,58.,43.])
    rgb=original.copy()
    blend=np.clip((1615-z[zone])/14,0,1)*np.clip((65-abs(x[zone]))/15,0,1)*np.clip((z[zone]-1567)/9,0,1)
    rgb[zone]=np.rint(original[zone]+blend[:,None]*(skin+(brown-skin)*amount[:,None]-original[zone]))
    assert np.array_equal(rgb[~zone],original[~zone])
    print('head',level,'changed',np.any(rgb!=original,axis=2).sum())
    return ref,rgb

def brow_normals(a,t,ids):
    # The slender centre triangle inherited a reversed split normal during reduction.
    # Join it to the other two forehead triangles at its root and at the part.
    n=a['NORMAL'].copy()
    for dest,src in [(326,36),(0,2)]:
        assert ids[dest]==ids[src]
        n[dest]=n[src]
    return n
