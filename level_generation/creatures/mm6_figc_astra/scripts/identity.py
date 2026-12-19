"""Compare against installed 4b, allowing only padded shoulder steel in the nine body maps."""
import io
from functools import cache
import numpy as np
from scipy import ndimage as nd
from PIL import Image
from shoulder import near,baseline
import hashlib, json, sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import read_glb

source=P.parents[2]/'assets_source/worlds/mm6/models/mm6_figc.glb'
target=P/'export/mm6_figc_astra.glb'
archive=baseline/'export/mm6_figc_astra.glb'
allowed={f'figc_{kind}':0 for kind in ('basecolor','normal','orm')}
for level in (2,3):
    for kind in ('basecolor','normal','mr'):
        allowed[f'FighterChain_A_lod{level}_{kind}']=level

@cache
def limits(level,size):
    if level:
        folder=Path('work/final')/P.name/'filtered_r35_20'
        a=np.load(baseline/folder/f'lod{level}.npz')
        b=np.load(P/folder/f'lod{level}.npz')
        assert set(a.files)==set(b.files) and all(np.array_equal(a[k],b[k]) for k in a)
        mask=np.asarray(Image.open(baseline/folder/f'lod{level}_p0_mask.png'))
        data=np.load(P/f'work/plate_{level}.npz')
        steel,covered=data['steel'],data['covered']
        assert not mask[steel].any()
    else:
        steel,covered=near(size)
    assert steel.shape==(size,size) and steel.any() and covered[steel].all()
    ij=tuple(nd.distance_transform_edt(~covered,return_indices=True,return_distances=False))
    return steel[ij],covered,ij

def verify_image(name,old,new):
    a=np.asarray(Image.open(io.BytesIO(old)))
    b=np.asarray(Image.open(io.BytesIO(new)))
    assert a.shape==b.shape and a.dtype==b.dtype
    changed=(a!=b).any(axis=2)
    total=int(changed.sum())
    surface=0
    if name in allowed:
        valid,covered,ij=limits(allowed[name],len(a))
        assert total>0 and not changed[~valid].any(),name
        assert np.array_equal(a,a[ij]) and np.array_equal(b,b[ij]),name
        surface=int(changed[covered].sum())
    else:
        assert old==new,name
    pct=100*total/changed.size
    print(f'{name:38} {total:6} / {changed.size:7}  {pct:8.4f}%   surface {surface}  gutter {total-surface}')
    return dict(texels=changed.size,changed=total,surface=surface,gutter=total-surface,percent=pct,outside=0)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def compare():
    assert archive.read_bytes()==source.read_bytes()
    old,a=read_glb(source)
    new,b=read_glb(target)
    result=dict(installed=digest(source),candidate=digest(target))
    assert result['candidate']!=result['installed']
    for doc in (old,new):
        doc['buffers'][0].pop('byteLength')
    images={im['bufferView']:im['name'] for im in old['images']}
    assert len(images)==24 and set(allowed)<=set(images.values())
    result['maps']={}
    views=old.pop('bufferViews')
    output=new.pop('bufferViews')
    assert len(views)==len(output)
    assert old==new,[k for k in set(old)|set(new) if old.get(k)!=new.get(k)]
    frozen=hashlib.sha256()
    count=0
    for i,(v,w) in enumerate(zip(views,output)):
        u,t=v.pop('byteOffset',0),w.pop('byteOffset',0)
        if i in images:
            name=images[i]
            raw=a[u:u+v.pop('byteLength')]
            other=b[t:t+w.pop('byteLength')]
            assert v==w,i
            result['maps'][name]=verify_image(name,raw,other)
            continue
        assert v==w,i
        size=v['byteLength']
        raw=a[u:u+size]
        assert len(raw)==size and raw==b[t:t+size],i
        count+=size
        frozen.update(raw)
    assert not any(acc['bufferView'] in images for acc in old['accessors'])
    result.update(meshes=len(old['meshes']),joints=len(old['skins'][0]['joints']),clips=len(old['animations']),
                  accessors=len(old['accessors']),views=len(views)-len(images),bytes=count,sha256=frozen.hexdigest())
    assert result['meshes']==8 and result['clips']==10 and result['joints']==93
    print('PASS byte for byte against installed source, geometry, normals, UVs, skin, nodes, ramps and all clips')
    print({k:v for k,v in result.items() if k!='maps'})
    (P/'review/s4c/identity.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':compare()
