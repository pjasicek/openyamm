"""Mask the actual skin triangles. wax_probe.py uses a warm human skin threshold which misses grey-green faces."""
from pose import *
from surface_view import pixels
from bake import lookup
from scipy.ndimage import gaussian_filter,label as components
assert final
for prim in body.j['meshes'][0]['primitives']:
    m=body.j['materials'][prim['material']]
    name=m['name'][:-2]
    base=pixels(body,m['pbrMetallicRoughness']['baseColorTexture']['index']).astype('f')
    tex=body.acc(prim['attributes']['TEXCOORD_0'])
    tri=body.acc(prim['indices']).reshape(-1,3)
    y,x,fi,b=lookup(tex[tri],len(base))
    fid=np.load(P/'work/frozen'/(name+'.npz'))['fid']
    lab=np.load(P/'work/surface0.npz')['labels'][fid[fi]]
    lum=base@np.array([.299,.587,.114],'f')
    blur=gaussian_filter(lum,3)
    for area in ['Skull Ear Lips','Ribs Throat Tendon','LWrist LPalm LDigit','RWrist RPalm RDigit']:
        k=np.isin(lab,area.split())
        if not k.any():continue
        L=lum[y[k],x[k]]
        fine=abs(blur[y[k],x[k]]-L)
        flat=np.zeros(lum.shape,bool);flat[y[k],x[k]]=fine<1
        islands,n=components(flat)
        largest=np.bincount(islands.ravel())[1:].max()
        print(area,len(L),'texels, luma mean/sd/p05/p95/fine',np.round([L.mean(),L.std(),*np.percentile(L,[5,95]),fine.mean()],2),'largest flat component',largest)
        assert L.std()>10 and fine.mean()>1 and largest<.02*len(L)
    mask=pixels(body,m['extras']['openyamm_region_mask']['index'])
    cloth=np.isin(lab,'Skirt Wrap LCuff RCuff LTails RTails LSleeve RSleeve LInside RInside Lining'.split())
    assert np.array_equal(mask[y,x]>127,cloth)
    print(name,'mask errors 0 /',len(x))
for g in [body,knife]:
    for mesh in g.j['meshes']:
        for pr in mesh['primitives']:
            a=pr['attributes']
            n=g.acc(a['NORMAL'])
            assert np.isfinite(n).all() and np.allclose(np.linalg.norm(n,axis=1),1,atol=.00001)
            if 'WEIGHTS_0' in a:
                weights=g.acc(a['WEIGHTS_0'])
                assert (weights>=0).all() and np.allclose(weights.sum(1),1,atol=.00001)
            if 'TEXCOORD_0' in a:
                uv=g.acc(a['TEXCOORD_0'])
                assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
                mat=g.j['materials'][pr['material']]
                assert mat['pbrMetallicRoughness']['metallicFactor']==0
    print(g.j['meshes'][0]['name'],'normal lengths, skin weights, UV bounds, metallic factor ok')
