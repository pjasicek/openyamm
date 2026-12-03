"""Cross-check each engine run against the exact GLB and external images in its asset root."""
from pathlib import Path
import hashlib,json,re,struct,sys
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
review=P/'review'
hashes=json.loads((review/'contracts.json').read_text())['hashes']
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def doc(p):
    data=p.read_bytes()
    return json.loads(data[20:20+struct.unpack_from('<I',data,12)[0]])
rel=Path('worlds/mm6/models/mm6_bh.glb')
binary=repo/'build/game/openyamm'
assert sha(binary)==hashes['binary']
roots={}
for name in ['before','after','xeen_cast_fixture']:
    root=P/'work/roots'/name
    version='before' if name=='before' else 'after'
    approved=P/'work/before_rework/runtime' if version=='before' else P/'work/cooked'/rel.parent
    model=root/rel; d=doc(model)
    cook=sha(model); assert cook==hashes['runtime_before' if version=='before' else 'runtime_candidate']
    assert d['asset']['extras']['openyamm_cooked']['source_sha256']==hashes['source' if version=='before' else 'candidate']
    images={}
    for im in d['images']:
        external=Path(im['uri'])
        h=sha(model.parent/external)
        assert h==sha(approved/external);images[str(external)]=h
    assert len(images)==12
    ident={}
    for w,mp in [('mm6','oute3'),('xeen','xeen_x1')]:
        for suffix in ['odm','scene.yml']:
            path=Path(f'worlds/{w}/maps/{mp}.{suffix}');ident[str(path)]=sha(root/path)
            assert ident[str(path)]==sha(repo/'assets_dev'/path)
    binding_files={w:sha(root/f'worlds/{w}/models/actors.yml') for w in ['mm6','xeen']}
    roots[name]=dict(path=str(root),runtime=cook,source=d['asset']['extras']['openyamm_cooked']['source_sha256'],
                     external_images=images,unchanged_map_files=ident,binding_files=binding_files)
assert roots['after']['binding_files']==roots['xeen_cast_fixture']['binding_files']
binary_record=dict(path=str(binary),sha256=hashes['binary'])
tested=[]
for log,expected in [('validate_mm6','0 refused'),('validate_xeen','0 refused'),('shared_regression','passed=1 failed=0'),
       ('combat_mm6','Scenario passed'),('combat_xeen','Scenario passed'),('combat_xeen_cast_fixture','Scenario passed'),
       ('native_dispel','Scenario passed'),('death_mm6','Scenario passed'),('death_xeen','Scenario passed')]:
    p=review/f'logs/{log}.log';data=p.read_text();assert expected in data
    root='xeen_cast_fixture' if log.endswith('fixture') else 'after'
    impacts={m:sorted(set(re.findall(r'monster='+m+r' [^\n]*event=impact detail="([^"]+)',data))) for m in set(re.findall(r'monster=(\d+) [^\n]*event=impact',data))}
    tested.append(dict(test=log,tool=binary_record,root=roots[root]['path'],cook=roots[root]['runtime'],result=data.splitlines()[-1],log=str(p.relative_to(P)),impacts=impacts))
p=review/'logs/xeen_world.log';assert '0 differ, 0 stale' in p.read_text()
gen=P/'work/xeen_check/tools/xeen/build_world.py'
assert sha(gen)==sha(repo/'tools/xeen/build_world.py') and (P/'work/xeen_check/assets_dev').resolve()==Path(roots['after']['path'])
tested.append(dict(test='Xeen world dry run',tool=dict(path=str(gen),sha256=sha(gen)),python=dict(path=sys.executable,sha256=sha(Path(sys.executable))),root=roots['after']['path'],cook=roots['after']['runtime'],result=p.read_text().splitlines()[-1],log=str(p.relative_to(P))))
for p in sorted((review/'game').rglob('*run.json')):
    j=json.loads(p.read_text());root=Path(j['assets']).name
    assert j['binary_sha256']==hashes['binary'] and j['assets']==roots[root]['path'] and j['exit_code']==0
    tested.append(dict(test=str(p.parent.relative_to(review/'game'))+' '+p.stem,tool=binary_record,root=j['assets'],cook=roots[root]['runtime'],result='exit 0',run=str(p.relative_to(P)),map=j['loaded_map']))
lease=json.loads((repo/'output/creature_3d_locks/mm6_bh.json').read_text())
assert lease['owner']=='a15-flying-eye-20261202'
out=dict(hashes=hashes,roots=roots,tests=tested,credits_spent=0,lease_owner=lease['owner'])
(review/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
print(f'{len(roots)} complete private cooks, {len(tested)} test/run receipts, source and map checks passed')
