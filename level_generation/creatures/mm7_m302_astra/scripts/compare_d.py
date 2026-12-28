"""Only the beard binding and the beard and knit surfaces may differ from STOP C."""
from bake import *
import io
before=W/'ready_stop_c'
old=Glb(before/model.name)
new=Glb(P/'ready'/model.name)
for item in before.iterdir():
    if item.name not in (model.name,'sha256.txt'):
        assert item.read_bytes()==(P/'ready'/item.name).read_bytes()
for key in ('nodes','animations','skins','extensions','meshes'):
    assert old.d[key]==new.d[key],key
def same(i):
    assert np.array_equal(old.acc(i),new.acc(i)),i
for clip in old.d['animations']:
    for sam in clip['samplers']:
        same(sam['input'])
        same(sam['output'])
same(old.d['skins'][0]['inverseBindMatrices'])
print('Identical club, rows, patch, nodes, clips, skin, inverse binds and mesh references')
for a,b in zip(old.d['materials'],new.d['materials']):
    cloth=a['extras']['openyamm_region_ramps']
    cloth[0]=b['extras']['openyamm_region_ramps'][0]
    assert a==b
print('All 72 material descriptions unchanged except the cloth ramp')
def pixels(g,i):
    block=g.d['bufferViews'][g.d['images'][i]['bufferView']]
    start=block['byteOffset']
    return np.asarray(Image.open(io.BytesIO(g.B[start:start+block['byteLength']])))
for i,lod in enumerate(new.d['meshes']):
    if i:q=np.load(U/f'far{i}.npz')
    for h,prim in enumerate(lod['primitives']):
        same(prim['indices'])
        attrs=prim['attributes']
        if i<4:
            name=order[h]
            same(attrs['TEXCOORD_0'])
            tri,uv=frozen(name) if i==0 else (q[name],q[name+'_uv'])
            idx,face,_=raster(uv,[1024,1024,512,256][i])
            lab=tags[tri[face,0]]
            for m in range(4):
                k=i*8+4*h+m
                changed=(pixels(new,k)[idx]!=pixels(old,k)[idx]).any(1)
                other=np.unique(lab[changed & ~np.isin(lab,'beard hook shirt Lsleeve Rsleeve'.split())])
                assert len(other)==0,(i,name,m,other)
            print(lod['name'],name,'UVs and covered texels outside beard and knit unchanged')
        else:tri=q['f']
        source=np.empty(len(new.acc(attrs['POSITION'])),int)
        source[new.acc(prim['indices']).ravel()]=tri.ravel()
        rest=tags[source]!='beard'
        for key,acc in attrs.items():
            assert np.array_equal(old.acc(acc)[rest],new.acc(acc)[rest]),(i,h,key)
    print(lod['name'],'indices and all non-beard vertex data match')
