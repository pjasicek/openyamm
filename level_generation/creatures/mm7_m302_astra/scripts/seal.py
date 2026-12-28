"""Only seal the candidate actually sent through the private cook and gate suite."""
from pathlib import Path
from palettes import ramps
import hashlib,json,struct
p=Path(__file__).resolve().parents[1]
out=p/'ready'
body='mm7_m302.glb'
club='mm7_m302_club.glb'
models='worlds/mm7/models'
raw=(out/body).read_bytes()
assert raw==(p/'export'/body).read_bytes()==(p/'work/cand/source'/models/body).read_bytes()
assert (out/club).read_bytes()==(p.parents[2]/'assets_source'/models/club).read_bytes()
g=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]])
key='KHR_materials_variants'
assert [r['name'] for r in g['extensions'][key]['variants']]==['m302_'+x+str(i) for x in 'abc' for i in [1,2,3]]
assert len(g['images'])==32 and len(g['meshes'])==8
expected=ramps()
assert expected==json.loads((p/'textures/m302_ramps.json').read_text())['skins']
for level in g['meshes'][:4]:
    assert len(level['primitives'])==2
    for prim in level['primitives']:
        maps=prim['extensions'][key]['mappings']
        assert sorted(m['variants'] for m in maps)==[[i] for i in range(9)]
        materials=[g['materials'][m['material']] for m in maps]
        assert len({m['pbrMetallicRoughness']['baseColorTexture']['index'] for m in materials})==1
        assert len({m['extras']['openyamm_region_mask']['index'] for m in materials})==1
        assert len({json.dumps(m['extras']['openyamm_region_ramps']) for m in materials})==9
        for mapping,material in zip(maps,materials):
            skin=g['extensions'][key]['variants'][mapping['variants'][0]]['name']
            assert material['extras']['openyamm_region_ramps']==expected[skin]
        print(level['name'],materials[0]['name'].split('_')[0],'9/9 pairs match native palettes')
files=[body,club,'mm7.rows.yml','rise_of_baa.rows.yml','actors_rows.patch']
(out/'sha256.txt').write_text(''.join(f'{hashlib.sha256((out/s).read_bytes()).hexdigest()}  {s}\n' for s in files))
