"""Three tint channels in RGB. A zero mask preserves the base material."""
from clay import *
import sys,json
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import write_mask
data=np.load(work/'bound.npz')
tex=P/'textures'
tex.mkdir(exist_ok=True)
names=['Unchanged','Tunic','Hair','Brows']
tags=data['tag']
h=data['v'][tri,2].mean(1)
ids=np.zeros(len(tri),np.uint8)
ids[np.isin(tags,['Tunic','Stripe','Skirt','Lining'])]=1
# Lower hem and vents share the Binding tag with the boots, collar, placket and cuffs.
hem=(tags=='Binding')&(h>.80)&(h<.99)&(abs(data['v'][tri,0].mean(1))<.22)
ids[hem]=1
ids[tags=='Hair']=2
ids[tags=='Brow']=3
assert np.array_equal(data['tri'],tri) and not np.any(data['head']&(ids==1))
assert (ids==3).sum()==24 and hem.sum()==72
assert not ids[np.isin(tags,'Nail Brass Belt Lace Shirt Roll Facing Steel Face Lip Neck Hand Trousers Ear Shoe Sole Turn'.split())].any()
def masks():
    details={}
    for part in ('head','body'):
        sel=data['head']==(part=='head')
        src=np.load(work/f'{part}_uv.npz')
        assert np.array_equal(np.where(sel)[0],src['which'])
        from texels import sample
        face,_,valid=sample(part,4096)
        paint=ids[sel][face]
        details[part]={name:int((ids[sel]==i).sum()) for i,name in enumerate(names)}
        file=tex/f'm362_{part}_region_mask.png'
        write_mask([paint==i for i in [1,2,3]],file,1024 if part=='head' else 2048)
        m=np.asarray(Image.open(file))
        assert not m[:,:,3].any() and m[:,:,:3].sum(2).max()<=256
        if part=='head':assert not m[:,:,0].any() and m[:,:,1].any() and m[:,:,2].any()
        else:assert m[:,:,0].any() and not m[:,:,1:3].any()
        print(part,details[part],file)
    (folder/'regions.json').write_text(json.dumps(details,indent=2))
if __name__=='__main__':masks()
