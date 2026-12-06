from common import *
import yaml
before=OLD.parent;bas=json.loads((P/'work/baseline.json').read_text())
lease=json.loads((P/'work/lease.json').read_text())
assert lease==json.loads((REPO/'output/creature_3d_locks/mm6_spi1.json').read_text()) and lease['identity']=='mm6:spi1' and Path(lease['project'])==P
hashes=json.loads((before/'hashes.json').read_text())
for rel,digest in hashes.items():
    f=REPO/rel;backup=OLD if rel.startswith('assets_source/') else before/'runtime'/f.relative_to(REPO/'assets_dev/worlds/mm6/models')
    assert sha(f)==sha(backup)==digest
for n,d in bas['donors'].items():assert sha(P/f'work/{n}.abc')==d['sha256']
bound={}
for path in sorted((REPO/'assets_dev/worlds').glob('*/models/actors.yml')):
    rows=yaml.safe_load(path.read_text())['actors']
    found=[r for r in rows if r.get('model')=='worlds/mm6/models/mm6_spi1.glb' or any(a.get('model')=='worlds/mm6/models/mm6_spi1.glb' for a in r.get('attachments',[]))]
    if found:bound[str(path.relative_to(REPO))]=found
assert list(bound.values())==[yaml.safe_load((before/'actors.yml').read_text())]
table=(REPO/'assets_dev/engine/data_tables/monster_data.txt').read_text().splitlines()
labels=[line.split('\t')[:3] for line in table if line.startswith(('634\t','635\t','636\t'))]
assert [r[2] for r in labels]==[r['descriptor'] for r in next(iter(bound.values()))]
save(P/'review/baseline-verification.json',dict(lease={k:lease[k] for k in ['identity','project','owner','claimed_at']},installed_and_backup=hashes,bindings_sha256=sha(before/'actors.yml'),
    consumers=list(bound),rows=labels,donor_sha256={k:v['sha256'] for k,v in bas['donors'].items()}))

masters=P.parent/'mm6_spi1_claude/references_hd'
native=P.parent/'mm6_spi1'
sources=[*sorted(masters.glob('0[0-4]_*.png')),masters/'native_palettes.png',native/'inventory.json',
         *sorted((native/'native').glob('*.png')),*sorted((native/'native_variants').glob('*.png')),
         *sorted((native/'masks_2x').glob('*.png'))]
assert len(list(masters.glob('0[0-4]_*.png')))==5
save(P/'review/reference-sha256.json',{str(f.relative_to(P.parent)):sha(f) for f in sources})
