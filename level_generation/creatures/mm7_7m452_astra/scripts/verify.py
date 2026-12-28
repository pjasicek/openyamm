"""Cross-check runtime payloads against the pre-freeze clips, paint, patches and game copies."""
import hashlib,sys,subprocess
from actor import *
from rows import patch
import json
from PIL import Image
checks=[]
assert final
D=P/'ready'
out=O/'checks'
old=G('',P/'export'/G0.name)
assert old.n==g.n and old.j['skins']==g.j['skins']
# The two body primitives use fewer accessors than the clay material groups.
for ref,anim in zip(old.j['animations'],g.j['animations'],strict=True):
    assert ref['name']==anim['name'] and ref['channels']==anim['channels']
    for a,b in zip(ref['samplers'],anim['samplers'],strict=True):
        assert a['interpolation']==b['interpolation']
        for channel in ['input','output']:
            assert np.array_equal(old.acc(a[channel]),g.acc(b[channel]))
assert np.array_equal(g.acc(0),old.acc(0))
for q in (g,bill):
    assert q.j['meshes'][0]['extras']==dict(openyamm_lods=[1,2,3],openyamm_shadow_lods=[4,5,6,7])
    for level in q.j['meshes'][:4]:
        for m in level['primitives']:
            z=q.acc(m['attributes']['TEXCOORD_0'])[q.acc(m['indices']).reshape(-1,3)]
            delta=z[:,1:].astype(float)-z[:,:1]
            areas=abs(np.linalg.det(delta))*.5
            assert np.min(areas)>0 and z.min()>=0 and z.max()<=1
            checks.append(f"{level['name']} {len(z)} UV triangles, min area {min(areas):.10g}")
            pbr=q.j['materials'][m['material']]['pbrMetallicRoughness']
            assert pbr['metallicFactor']==1 and pbr['roughnessFactor']==1
    for im in q.j['images']:
        v=q.j['bufferViews'][im['bufferView']]
        k=v.get('byteOffset',0)
        assert q.b[k:k+v['byteLength']]==(P/'textures'/(im['name']+'.png')).read_bytes()
    print(len(q.j['images']),'embedded maps equal to source')
for part in ['head','body','bill']:
    T=P/'textures'
    cls=np.asarray(Image.open(T/f'{part}_material_classes.png'))
    metal=np.asarray(Image.open(T/f'{part}_orm.png'))[:,:,2]
    for k in np.unique(cls[cls>0]):
        px=metal[cls==k]
        quant=np.percentile(px,[0,50,100])
        assert (quant[1]>0)==(k==9)
        checks.append(f'{part} class {k}, {len(px)} pixels, metal min median max {quant}')
a,_=patch(False)
b,_=patch(True)
dest=D/'actors_rows.patch'
assert a+b==dest.read_text()
subprocess.run(['git','-C',str(P.parents[2]),'apply','--check',str(dest)],check=True)
digest=lambda x:hashlib.sha256(x.read_bytes()).hexdigest()+'  '+x.name+'\n'
files=digest(G0)+digest(B0)
if 'game' in sys.argv:
    for name in ['new','newref','day','dungeon','shade','ai','baa','far']:
        assert (P/'work/film'/name/'glbs.txt').read_text()==files,name
        checks.append(f'{name} both GLBs match')
(D/'sha256.txt').write_text(files+digest(dest))
checks.append(files+digest(dest))
print(*checks,sep='\n')
if 'game' in sys.argv:(out/'payload.txt').write_text('\n'.join(checks))
