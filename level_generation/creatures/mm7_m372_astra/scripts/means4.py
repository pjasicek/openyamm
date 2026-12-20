"""Audit material regions in the actual GLB. Equal-area quadrature, weighted by bind surface area."""
from level_view import *
from dyes import tint

regions=['Fixed','Gown','Veil','Hair','Beads']
def footprint(l):
    samples=[]
    for i,p in enumerate(doc['meshes'][l]['primitives']):
        tri=glb.accessor(p['indices']).astype(int).reshape(-1,3)
        v=glb.accessor(p['attributes']['POSITION'])[tri]
        st=glb.accessor(p['attributes']['TEXCOORD_0'])[tri]
        a,b,c=v.transpose(1,0,2)
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)
        # Centroids of the triangles after a regular 8x8 subdivision.
        y,x=np.mgrid[0:8,0:8].reshape(2,-1)
        k=x+y>=8
        u,w=np.where(k,8-x-1/3,x+1/3)/8,np.where(k,8-y-1/3,y+1/3)/8
        q=np.einsum('tcj,kc->tkj',st,np.c_[1-u-w,u,w]).reshape(-1,2)
        base,mask=embedded(l,i)
        x,y=np.floor(q*base.size).astype(int).T
        pixels=y*base.width+x
        weights=np.bincount(pixels,weights=np.repeat(area,64))
        ids=np.flatnonzero(weights)
        samples.append((np.asarray(base).reshape(-1,3)[ids],np.asarray(mask).reshape(-1,4)[ids],weights[ids]))
    return tuple(np.vstack(x) if i<2 else np.concatenate(x) for i,x in enumerate(zip(*samples)))

def measure(l):
    pixels,mask,area=footprint(l)
    region=np.where(mask.max(1)>=128,1+mask.argmax(1),0)
    result=[]
    for tier in range(6):
        ramps=material(l,0,tier)['extras']['openyamm_region_ramps']
        assert ramps==material(l,1,tier)['extras']['openyamm_region_ramps']
        rgb=tint(pixels,mask,ramps)
        result.append([np.average(rgb[region==i],weights=area[region==i],axis=0) for i in range(5)])
    return np.array(result)

if __name__=='__main__':
    means=np.array([measure(l) for l in range(4)])
    pct=100*(means/means[0]-1)
    for k,label in enumerate(regions):
        print(label,means[0,0,k].round(1),np.abs(pct[:,:,k]).max((1,2)).round(2),pct[3,0,k].round(2))
    (r4/'means.json').write_text(json.dumps(dict(looks=looks,regions=regions,means=means.round(5).tolist(),
        error_pct=pct.round(5).tolist()),indent=2)+'\n')
    assert abs(pct).max()<=3
