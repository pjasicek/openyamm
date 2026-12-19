"""Depth test the actual connecting triangles against the dressed guard at every half frame."""
import clay, strips, json,sys
import numpy as np
from clay import work, P,unit
d=np.load(work/'hem.npz')
tri=d['tri']
mark=d['strip']
out=P/'review/s4'
assert mark.sum()==78
def visibility(q,angle):
    angle=np.radians(angle)
    eye=np.array([3*np.sin(angle),-3*np.cos(angle),1.55])
    at=np.array([0,0,.92])
    back=unit(eye-at)
    u=unit(np.cross([0,0,1],back))
    x,y,z=((q-eye)@np.stack([u,np.cross(back,u),-back],1)).T
    # Crop the 4K full-height frame around the hem. Interpolate reciprocal depth.
    focal=4096/(2*np.tan(np.radians(26)))
    screen=np.stack([x*focal/z+480,300-y*focal/z,-1/z],axis=-1)[tri]
    code=np.broadcast_to(np.arange(1,len(tri)+1)[:,None],tri.shape)
    points=np.ascontiguousarray(np.dstack((screen,code)),np.float32)
    image=np.zeros((800,960),np.float32)
    depth=np.ones_like(image)
    clay.clay(960,800,image.ctypes.data,depth.ctypes.data,len(points),points.ctypes.data)
    idx=np.rint(image).astype(int)-1
    assert (idx>=0).any() and not mark[-1]
    ids,n=np.unique(idx[mark[idx]],return_counts=True)
    return dict(zip(ids.tolist(),n.tolist()))
def counts():
    results={}
    for role in ['Standing','Walk2']:
        q=np.load(work/f'raised/{role}.npy')/1000
        output=results[role]={'samples':len(q)}
        for angle in [0,90,180,45,-45,-90,135,-135]:
            checks=[visibility(v,angle) for v in q]
            worst=max(checks,key=lambda x:sum(x.values()))
            output[str(angle)]=sum(map(lambda row:sum(row.values()),checks))
            if worst:print(role,angle,checks.index(worst)/2,worst,tri[list(worst)].tolist(),flush=True)
    print(results)
    (out/'strip.json').write_text(json.dumps(results,indent=2))
    assert all(n==0 for r in results.values() for k,n in r.items() if k!='samples')
def fall():
    strips.folder=out
    clay.tri=np.vstack((tri,clay.weapon+len(d['v'])))
    labels=np.r_[d['tag'],np.full(len(clay.weapon),'Steel')]
    clay.tone=np.array([clay.shades.get(k,.42) for k in labels])
    clay.tone[:len(tri)][mark]=.08
    _,groups=np.unique(labels,return_inverse=True)
    clay.corners=np.unique(clay.tri+groups[:,None]*100000,return_inverse=True)[1].reshape(clay.tri.shape)
    def pose(k,f):
        q=np.load(work/f'raised/{k}.npy',mmap_mode='r')
        p=np.load(work/f'{k}_prop.npy',mmap_mode='r')
        return np.vstack((q[round(f*2)],p[round(f*2)]))/1000
    strips.pose=pose
    if 'roll' in sys.argv:
        strips.samples.update(Attack=[0,4,6,8,10.5,22],Attack2=[0,2.5,4,7.5,12.5,26],
                              Death=[0,13,16,19,25,35])
        for role in ['Standing','Fidget','Attack','Attack2','Hit','Death']:
            strips.strip(role)
    else:strips.corpses()
if 'fall' in sys.argv or 'roll' in sys.argv:fall()
else:counts()
