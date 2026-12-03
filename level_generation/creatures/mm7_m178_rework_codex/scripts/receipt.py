"""Cross-check all deliverables, archived source and exact desktop against the final mounted revision."""
from common import *
import re,urllib.request
import yaml
review=ROOT/'review';c=json.loads((review/'after/cook.json').read_text());h=sha(EXPORT)
def read(p):return json.loads((ROOT/p).read_text())
contract=read('review/contract.json');gates=read('review/after/body-gates/gates.json')
assert contract['models']['after']['sha']==h==c['source']==gates['assets'][0]['sha256']==read('review/final-material-receipt.json')['output']
assert all(sha(REPO/rel)==digest for rel,digest in contract['production'].items())
assert sha(BODY)==contract['production']['assets_source/worlds/mm7/models/mm7_m178.glb']
assert sha(BEFORE/'runtime'/BODY.name)==contract['production']['assets_dev/worlds/mm7/models/mm7_m178.glb']
assert c['rows']==yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
assert len(c['textures'])==16
package=ROOT/'export/desktop/worlds/mm7/models'
assert sha(package/BODY.name)==c['body']
assert {p.name:sha(p) for p in (package/'textures').glob('*.oytex')}==c['textures']
assert '276 descriptors on 71 models, 0 refused' in (review/'after/validator.log').read_text()
assert '647 descriptors on 185 models, 0 failed' in (review/'after/regression.log').read_text()
assert 'passed=1 failed=0' in (review/'after/regression.log').read_text()
for which in ('after','before'):
    target=read('review/'+which+'/cook.json')['body']
    for place in ('out','in','charge','combat','gait'):
        q=review/'game'/which/place;assert json.loads((q/'receipt.json').read_text())['sha256']==target
        assert 'Lua failed' not in (q/'engine.log').read_text()
    assert (review/'game'/which/'charge/tour.yml').read_text().count('[[Standing]]')==7
    ov=read(f'review/{which}/overlaps.json');ds=read(f'review/{which}/dense.json')
    assert set(ov)==set(ds)==set(contract['models']['after']['clips']) and all(len(k)==8 for k in ov.values())
    assert all(v['samples']>480 and len(v['lods'])==8 for v in ds.values())
for t in range(220,223):
    log=(review/'game/after/combat/engine.log').read_text()
    for ability in ('attack1','spell1',*(('spell2',) if t>220 else ())):
        assert re.search(fr'monster={t} .*?event=impact detail="{ability} ',log),(t,ability)
assert read('review/game/after/pursuit/receipt.json')['sha256']==c['body']
assert len(read('review/rendered-tiers.json'))==12
assert set(read('review/logs/viewer-check.json')['failed'])==set() and not read('review/logs/viewer-check.json')['consoleErrors']
assert h[:12] in read('review/viewer/manifest.json')['models'][0]['after']
url=read('review/logs/viewer-check.json')['url'];assert urllib.request.urlopen(url,timeout=10).status==200
for doc in (ROOT/'REPORT.md',ROOT/'README.md',review/'MEASUREMENTS.md'):
    for path in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        if path.startswith(('http://','https://','#')):continue
        assert (doc.parent/path.split('#')[0]).exists(),(doc,path)
assert len((ROOT/'REPORT.md').read_text().split())<300
media={p:sha(review/p) for p in ('motion.mp4','lods.jpg','game.jpg','sizes.jpg','palms.jpg','fire.jpg','details.jpg','playback-frames.jpg')}
save(review/'handoff.json',dict(decision='hold for rework',source=h,desktop=c['body'],backup_hashes=contract['production'],actors_yml_sha256=sha(REPO/'assets_dev/worlds/mm7/models/actors.yml'),binding_snapshot_sha256=sha(BEFORE/'actors_entries.yml'),donor_raw=sha(REPO/'mm9/extracted/MODELS/MODELS/STAGE1DEMON.abc'),donor_true=sha(DONOR),viewer=url,gate_counts=gates['counts'],credits=0,media=media))
p=ROOT/'creature_3d_progress.json';d=json.loads(p.read_text());assert d['creature_3d_identity']=='mm7:m178' and not d['meshy']['jobs']
d['private_review']=dict(decision='hold for rework',source_sha256=h,desktop_sha256=c['body'],credits_debited=0,report='REPORT.md',receipt='review/handoff.json')
save(p,d)
