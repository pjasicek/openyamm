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
assert [(r[20],r[21],r[23]) for r in data]==[(n,'Phys','Arrow') for n in ('10','15','25')]
m=Model(h);assert len(m.clips)==10
save(ROOT/'review/protection.json',dict(candidate=sha(EXPORT),sword=sha(SWORD),production=prod,target_rows_sha256=sha(BEFORE/'actors_entries.yml'),affected=affected,images=imhash(h),identical_streams=streams,monster_records=data,rows=old))
from extract_rez import read_rez_entries
from copy import deepcopy
archive=json.loads((ROOT/'work/donor.json').read_text());rez=REPO/archive['archive']
entry,=[e for e in read_rez_entries(rez) if e.path==archive['entry']]
with rez.open('rb') as f:
    f.seek(entry.offset);extracted=hashlib.sha256(f.read(entry.size)).hexdigest()
assert extracted==archive['sha256']==sha(ROOT/'work/LoMM_GOBLIN.abc')
stage=ROOT/'work/stage';rel=Path('worlds/mm7/models');receipts={};textures={}
for side in ('before','candidate'):
    receipt=json.loads((stage/side/'receipt.json').read_text());root=stage/'roots-mounted'/side
    assert sha(root/rel/'actors.yml')==receipt['manifest']
    expected=deepcopy(old)
    if side=='candidate':
        for row in expected:row['animation']['upper_body_root']='B_Spine1'
        assert expected==yaml.safe_load((ROOT/'integration/mm7-fit-actors.yml').read_text())
    target={a['descriptor']:a for a in expected}
    staged=(root/rel/'actors.yml').read_text()
    assert [r for r in yaml.safe_load(staged)['actors'] if r['descriptor'] in target]==expected
    if side=='candidate':
        for name in target:
            pos=staged.index('- descriptor: '+name+'\n');end=staged.find('\n- descriptor:',pos+1)
            block=staged[pos:end];assert block.count('upper_body_root: B_Spine1\n')==1
            staged=staged[:pos]+block.replace('upper_body_root: B_Spine1\n','upper_body_root: B_Spine\n')+staged[end:]
    assert hashlib.sha256(staged.encode()).hexdigest()==receipt.get('input_manifest',receipt['manifest'])
    assert expected==receipt['rows']
    assert all(sha(Path(file))==digest for file,digest in receipt['hashes'].items())
    textures[side]={}
    for path in (stage/side/'cooked'/rel/'textures').iterdir():
        digest=sha(path);assert digest==sha(root/rel/'textures'/path.name)==sha(live/rel/'textures'/path.name)
        textures[side][path.name]=digest
    for name in [BODY.name,SWORD.name]:
        frozen=(BEFORE/'runtime'/name) if side=='before' or name==SWORD.name else (stage/side/'cooked'/rel/name)
        assert sha(root/rel/name)==sha(frozen)
    receipts[side]={'mount':str(root),'manifest_sha256':receipt['manifest'],'receipt_sha256':sha(stage/side/'receipt.json'),
        'source_body':sha(stage/side/'source'/rel/BODY.name),'desktop_body':sha(root/rel/BODY.name),
        'source_sword':sha(stage/side/'source'/rel/SWORD.name),'desktop_sword':sha(root/rel/SWORD.name)}
assert textures['before']==textures['candidate']
save(ROOT/'review/checksums.json',dict(archive=archive['archive'],entry=entry.path,offset=entry.offset,bytes=entry.size,
    archive_entry_sha256=extracted,protected_production=prod,backup_rows_sha256=sha(BEFORE/'actors_entries.yml'),
    fit_rows_sha256=sha(ROOT/'integration/mm7-fit-actors.yml'),mounted=receipts,sidecars=textures['candidate']))
