"""Receipt, region and presentation checks. No remote calls."""
from pathlib import Path
import numpy as np,json,hashlib
from PIL import Image
p=Path(__file__).resolve().parents[1]
w=p/'work'
out=p/'review'
state=json.loads((p/'creature_3d_progress.json').read_text())
assert state['creature_3d_identity']=='mm6:dru1_astra'
assert set(state['meshy']['jobs'])=={'body','head'}
for job in state['meshy']['jobs'].values():
    assert job['status']=='SUCCEEDED' and job['consumed_credits']==10
    for f in [*job['inputs'],*job['downloads'].values()]:
        assert hashlib.sha256((p/f['path']).read_bytes()).hexdigest()==f['sha256']
base=np.load(w/'s3a/body_uv.npz')
now=np.load(w/'body_uv.npz')
for key in ['which','uv','tags','zone']:assert np.array_equal(now[key],base[key])
a=np.load(w/'s3a/motion.npz')
b=np.load(w/'motion.npz')
i=np.load(w/'s3a/surface.npz')['tri'][base['which']]
j=np.load(w/'surface.npz')['tri'][now['which']]
assert np.array_equal(a['weights'][i],b['weights'][j])
for relative,names in [('s2c','hairfront hair_guides look close busts head_pairs clay'),
                       ('s3b','locks parting raw_head face close busts look turntable_A turntable_B turntable_C chest belt panel hands boots cloak_back gold_2m sprites')]:
    for name in names.split():
        with Image.open(out/relative/f'{name}.png') as im:im.verify()
for f in (p/'textures').glob('dru1_*'):
    assert (out/'s3b'/f.name).read_bytes()==f.read_bytes()
for part in ['body','head']:
    m=json.loads((out/f's3b/{part}_quality.json').read_text())['materials'][0]
    assert m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
    assert json.loads((out/f's3b/{part}_overlap.json').read_text())['overlaps']==0
    print(part,m['atlas_pct'],m['stretch_p90'],m['fragment_surface_pct'])
print('Verified all uploaded files, downloads, body weights by face corner, frozen UVs, copied atlases and review sheets')

from frozen import Glb
model=Glb(w/'stage3_candidate.glb')
doc=model.json
ext='KHR_materials_variants'
assert len(doc['meshes'])==len(doc['skins'])==1 and doc['meshes'][0]['name']=='Druidess'
assert len(doc['skins'][0]['joints'])==110 and len(doc['animations'])==9
assert {'Socket_Palm_Left','Socket_Palm_Right'}<={n['name'] for n in doc['nodes']}
assert len(doc['images'])==len(doc['textures'])==7
for im in doc['images']:
    v=doc['bufferViews'][im['bufferView']]
    i=v.get('byteOffset',0)
    assert model.bin[i:i+v['byteLength']]==(p/'textures'/(im['name']+'.png')).read_bytes()
variants=[v['name'] for v in doc['extensions'][ext]['variants']]
config=json.loads((p/'textures/dru1_ramps.json').read_text())
assert variants==config['variants']==['dru1_a','dru1_b','dru1_c']
for part,prim in zip(['body','head'],doc['meshes'][0]['primitives'],strict=True):
    uv=np.load(w/f'{part}_uv.npz')['uv']
    i=model.accessor(prim['indices']).astype(int).reshape(-1,3)
    coords=model.accessor(prim['attributes']['TEXCOORD_0'])[i]
    assert np.allclose(uv,coords*[1,-1]+[0,1],atol=1.e-7)
    mapping={i:m['material'] for m in prim['extensions'][ext]['mappings'] for i in m['variants']}
    assert sorted(mapping)==[0,1,2] and mapping[0]==prim['material']
    for i,name in enumerate(variants):
        mat=doc['materials'][mapping[i]]
        assert mat['pbrMetallicRoughness']['metallicFactor']==0
        if part=='body':
            assert mat['name']==name
            assert mat['extras']['openyamm_region_ramps']==config['materials'][0]['ramps'][name]
            assert mat['extras']['openyamm_region_mask']=={'index':3}
        else:assert mat['name']=='Druidess_Head'
print('Verified candidate GLB, both UV sets, every embedded image and variant mapping')

spread=json.loads((out/'s3b/spread.json').read_text())
for name,lo,hi in [('scales',30,36),('thigh',5,9)]:
    assert lo<=spread[name]['model']['spread']<=hi
for name in ['boot','belt']:
    assert .78<=spread[name]['model']['saturation']<=.85
for name in ['scales','thigh','boot','belt']:
    ref,built=[spread[name][k]['box'] for k in ('master','model')]
    assert np.array_equal(np.subtract(ref[2:],ref[:2]),np.subtract(built[2:],built[:2]))
assert len(np.load(w/'surface.npz')['tri'])<=12300
print('Verified equal-size reference crops, spread and leather saturation')
