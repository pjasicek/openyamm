"""Verify every protected material and mesh stream against the immutable source and every installed target row."""
from common import *
import yaml
def contents(g,im):
    v=g.json['bufferViews'][im['bufferView']];start=v.get('byteOffset',0)
    return hashlib.sha256(g.bin[start:start+v['byteLength']]).hexdigest()
g,h=Glb(BODY),Glb(EXPORT);live=REPO/'assets_dev';src=REPO/'assets_source'
prod={}
for line in (BEFORE/'hashes.txt').read_text().splitlines():
    digest,file=line.split();f=REPO/file
    backup=BEFORE/('runtime' if file.startswith('assets_dev') else '.')/f.name
    assert sha(f)==sha(backup)==digest,file
    prod[file]=digest
old=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
man=live/'worlds/mm7/models/actors.yml';allrows=yaml.safe_load(man.read_text())['actors']
assert old==[r for r in allrows if r['model'].endswith('/mm7_m246.glb')]
assert old==yaml.safe_load((ROOT/'integration/mm7-actors.yml').read_text())
affected=sorted(str(p.relative_to(live)) for p in (live/'worlds').glob('*/models/actors.yml') if 'mm7_m246' in p.read_text())
assert affected==['worlds/mm7/models/actors.yml'];assert sha(SWORD)==sha(ROOT/'export'/SWORD.name)
def imhash(g):return {im['name']:contents(g,im) for im in g.json['images']}
assert imhash(g)==imhash(h)
for k in ('materials','textures','samplers','extensions'):
    assert g.json.get(k)==h.json.get(k),k
streams={}
for a,b in zip(g.json['meshes'],h.json['meshes'],strict=True):
    assert a['name']==b['name'] and a.get('extras')==b.get('extras')
    for u,v in zip(a['primitives'],b['primitives'],strict=True):
        assert u['attributes'].keys()==v['attributes'].keys() and u.get('material')==v.get('material') and u.get('extensions')==v.get('extensions')
        hashes={}
        for k,idx in dict(u['attributes'],indices=u['indices']).items():
            data=g.accessor(idx);test=h.accessor(v['indices'] if k=='indices' else v['attributes'][k])
            assert np.array_equal(data,test),(a['name'],k);hashes[k]=hashlib.sha256(data.tobytes()).hexdigest()
        streams[a['name']]=hashes
strings=(live/'engine/data_tables/monster_data.txt').read_text().splitlines();data=[s.split('\t') for s in strings if s.startswith(('271\t','272\t','273\t'))]
assert [(r[19],r[20],r[22]) for r in data]==[(n,'Phys','Arrow') for n in ('10','15','25')]
m=Model(h);assert len(m.clips)==10
save(ROOT/'review/protection.json',dict(candidate=sha(EXPORT),sword=sha(SWORD),production=prod,target_rows_sha256=sha(BEFORE/'actors_entries.yml'),affected=affected,images=imhash(h),identical_streams=streams,monster_records=data,rows=old))
