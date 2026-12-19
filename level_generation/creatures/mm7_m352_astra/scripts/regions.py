"""Three tint channels in RGB. A zero mask preserves the base material."""
from clay import *
import sys,json
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import write_mask
from scipy.ndimage import distance_transform_edt
data=np.load(work/'bound.npz')
tex=P/'textures'
tex.mkdir(exist_ok=True)
colours=np.array([(230,209,176),(32,176,154),(235,133,61),(153,111,219)],np.uint8)
names=['Unchanged','Tunic','Hair','Beard and brows']
tags=data['tag']
h=data['v'][tri,2].mean(1)
ids=np.zeros(len(tri),np.uint8)
ids[np.isin(tags,['Tunic','Collar','Sleeve','Cuff','Binding','Skirt'])]=1
# Lining also names the shoe opening. Only the hem returns and cuffs are dyed.
ids[(tags=='Lining')&(h>.6)]=1
ids[np.isin(tags,['Hair','Forelock'])]=2
ids[np.isin(tags,['Beard','Brow'])]=3
assert np.array_equal(data['tri'],tri) and not np.any(data['head']&(ids==1))
assert np.count_nonzero((tags=='Lining')&(ids==1))==74+140
assert np.count_nonzero((tags=='Brow')&(ids==3))==24
assert not ids[np.isin(tags,'Nail Brass Belt Strap Hole Steel Face Lip Neck Arm Hand Trousers Ear Shoe Sole Turn'.split())].any()
def raster(uv,width,height):
    # Positive Blender UV triangles. Preserve a unique face at each covered texel.
    face=np.full((height,width),-1,dtype='i')
    for i,(a,b,c) in enumerate(uv*[width,height]):
        x0,y0=np.floor(np.minimum(np.minimum(a,b),c)).astype(int)
        x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)
        y,x=np.mgrid[y0:y1,x0:x1]
        r=(np.stack([x,y],-1)+.5-a)@np.linalg.inv(np.stack([b-a,c-a]))
        ok=(r>=0).all(-1)&(r.sum(-1)<=1)
        face[height-1-y[ok],x[ok]]=i
    return face


def masks():
    details={}
    for part in ('head','body'):
        sel=data['head']==(part=='head')
        src=np.load(work/f'{part}_uv.npz')
        assert np.array_equal(np.where(sel)[0],src['which'])
        face=raster(src['uv'],4096,4096)
        paint=ids[sel][face]
        details[part]={name:int((ids[sel]==i).sum()) for i,name in enumerate(names)}
        valid=face>=0
        # Extend the closest real triangle into each island's gutter before filtering.
        near=distance_transform_edt(~valid,return_distances=False,return_indices=True)
        paint=paint[near[0],near[1]]
        assert (paint[valid]==ids[sel][face[valid]]).all()
        file=tex/f'm352_{part}_region_mask.png'
        write_mask([paint==i for i in [1,2,3]],file,1024 if part=='head' else 2048)
        m=np.asarray(Image.open(file))
        assert not m[:,:,3].any() and m[:,:,:3].sum(2).max()<=256
        if part=='head':assert not m[:,:,0].any() and m[:,:,1].any() and m[:,:,2].any()
        else:assert m[:,:,0].any() and not m[:,:,1:3].any()
        print(part,details[part],file)
    (folder/'regions.json').write_text(json.dumps(details,indent=2))
if __name__=='__main__':masks()
