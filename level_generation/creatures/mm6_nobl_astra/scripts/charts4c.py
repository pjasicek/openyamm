"""Fit UVs to the locked atlases. Rank nearby charts by correspondence to the authored surface."""
from cut4c import *
from scipy.spatial import cKDTree
from functools import lru_cache

def unit(p):
    return p/np.maximum(np.linalg.norm(p,axis=-1,keepdims=True),1e-12)

def geometry(tri):
    n=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
    return tri.mean(1),unit(n),np.linalg.norm(n,axis=1)

def bary(n):
    # Centroids of the n² equal-area subtriangles.
    u=np.array([(i+h,j+h) for h in (1/3,2/3) for i in range(n) for j in range(n) if i+j+2*h<n])/n
    return np.column_stack([1-u.sum(1),u])

def sample(im,xy):
    p=(xy*len(im)-.5).clip(0,len(im)-1.001)
    i=p.astype('i')
    x,y=i[...,0],i[...,1]
    a,b=((p-i)[...,j,None].astype('f') for j in range(2))
    return (im[y,x]*(1-a)+im[y,x+1]*a)*(1-b)+(im[y+1,x]*(1-a)+im[y+1,x+1]*a)*b

@lru_cache(None)
def atlas(level,i):
    pr=base.json['meshes'][level]['primitives'][i]
    mat=base.json['materials'][pr['material']]
    rgb=np.array(get_image(base,mat['pbrMetallicRoughness']['baseColorTexture']).convert('RGB'))
    if i:mask=np.zeros((len(rgb),len(rgb),4),np.uint8)
    else:mask=np.array(get_image(base,mat['extras']['openyamm_region_mask']).resize((len(rgb),len(rgb)),Image.Resampling.NEAREST))
    return np.dstack((rgb,mask))

regions=tags.copy()
for name,group in dict(Gloves=['Hand','Cuff'],Shoe=['Boot','Shoe','Sole'],Leather=['Scabbard','Belt'],
                       Face=['Face','Neck','Lip'],Eyes=['Eye','Iris','Pupil','Brow','Lash']).items():
    regions[np.isin(tags,group)]=name
regions[(tags=='Gold')&head]='Trim'
regions[(tags=='Return')&(part==10)]='Cape'
regions[(tags=='Return')&(part==11)]='Mantle'
regions[(tags=='Return')&np.isin(part,[8,9])]='Panel'
# The broad back faces were labelled Lining at authoring. They have the same tint but darker light.
tint={'Cape':0,'Mantle':0,'Tunic':1,'Panel':1,'Sash':2,'Gem':3}
ramps=[base.json['materials'][j]['extras']['openyamm_region_ramps'] for j in range(3)]

def select(level,i,f):
    idx=np.flatnonzero((f[:,0]>=0)&(head==i))
    tri=v[f[idx]]
    centre,n,area=geometry(tri)
    ref=v[t]
    mid,axis,_=geometry(ref)
    # Match the requested garment, side and normal before looking up any paint.
    points=bary(4)@tri
    expected=np.zeros((*points.shape[:2],7),'f')
    refs=np.empty((len(idx),3,3))
    for k in np.unique(tags[idx]):
        sel=tags[idx]==k
        pool=np.where((tags==k)&(head==i))[0]
        q=points[sel]
        a=np.broadcast_to(n[sel,None],q.shape)
        weight=12 if i else 24
        tree=cKDTree(np.c_[mid[pool],axis[pool]*weight])
        ids=pool[tree.query(np.concatenate([q,a*weight],-1))[1]]
        origin=ref[ids]
        w=(q-origin[:,:,0])[:,:,None]@np.linalg.pinv(origin[:,:,1:]-origin[:,:,:1])
        b=np.concatenate([1-w.sum(-1,keepdims=True),w],-1).clip(0,1)
        dst=((b/b.sum(-1,keepdims=True))@uv[ids]).squeeze(2)
        expected[sel]=sample(atlas(0,i),dst)
        # Match authored split normals at surviving vertices when available.
        ids=pool[tree.query(np.concatenate([tri[sel],a[:,:3]*weight],-1))[1]]
        j=np.linalg.norm(ref[ids]-tri[sel,:,None],axis=-1).argmin(-1)
        refs[sel]=norm[ids,j]@C.T
    # Reuse the same authored normal on matching sides of a UV seam.
    corners=t.ravel()
    query=cKDTree(np.c_[v[corners],norm.reshape(-1,3)@C.T*2])
    _,match=query.query(np.concatenate([tri,refs*2],axis=2))
    refs=norm.reshape(-1,3)[match]@C.T
    wrong=(refs*n[:,None]).sum(2)<-.1
    refs[wrong]=np.broadcast_to(n[:,None],refs.shape)[wrong]
    return idx,tri,centre,n,area,expected,unit(refs)@C

def candidates(level,i,tri,centre,n,idx):
    # Original endpoints within one UV island stay exact. Extend only in that island's tangent plane.
    pr=base.json['meshes'][level if level>1 else 0]['primitives'][i]
    f=base.accessor(pr['indices']).astype(int).reshape(-1,3)
    p=base.accessor(pr['attributes']['POSITION'])@C.T*1000
    q=base.accessor(pr['attributes']['TEXCOORD_0']).astype(float)
    ref=p[f]
    mid,axis,_=geometry(ref)
    tree=cKDTree(np.c_[mid,axis*(12 if i else 25)])
    ids=tree.query(np.c_[centre,n*(12 if i else 25)],k=12)[1]
    if level==1:
        ids=np.column_stack([np.cumsum(head==i)[idx]-1,ids])
    # Each matching island may have several hard-normal splits.
    _,inverse=np.unique(q,axis=0,return_inverse=True)
    a=inverse.ravel()[f]
    _,chart=connected_components(coo_matrix((np.ones(a.size),(a.ravel(),np.roll(a,1,1).ravel()))),directed=False)
    chart=chart[inverse.ravel()]
    locator=cKDTree(np.c_[p,10000*chart])
    jac=np.linalg.pinv(ref[:,1:]-ref[:,:1])@(q[f[:,1:]]-q[f[:,:1]])
    raw=q[f[ids,0]][:,:,None]+(tri[:,None]-ref[ids,:,:][:,:,:1])@jac[ids]
    block=chart[f[ids,0]]
    distance,j=locator.query(np.concatenate([np.broadcast_to(tri[:,None],raw.shape[:-1]+(3,)),
                                            np.broadcast_to(block[:,:,None,None]*10000,raw.shape[:-1]+(1,))],axis=3))
    exact=distance<.01
    raw[exact]=q[j[exact]]
    direct=q[f[ids]]
    # A triangle crossing a chart end can use a smaller footprint around the same location.
    centreUV=direct.mean(2,keepdims=True)
    opts=[raw,centreUV+(raw-centreUV)*.72,centreUV+(raw-centreUV)*.4,direct,
          np.roll(direct,1,axis=2),np.roll(direct,2,axis=2),centreUV+(raw-centreUV)*.14]
    return np.concatenate(opts,axis=1),exact.sum(2)
