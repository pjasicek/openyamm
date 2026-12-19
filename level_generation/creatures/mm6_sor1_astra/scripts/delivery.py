"""Bind the local review to these two exact GLBs and retain the existing paint receipts."""
from pathlib import Path
import hashlib,json,re
from PIL import Image
P=Path(__file__).resolve().parents[1]
review=P/'review'
out=review/'s4'
def load(name):return json.loads((out/name).read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
glbs={}
for stem,data in load('inventory.json').items():
    path=P/f'export/{stem}_astra.glb'
    assert data['sha256']==sha(path)==load('contracts.json')[stem]['After']['sha256']
    assert data['bytes']==path.stat().st_size
    assert 'inverted closed parts: 0' in (out/(path.name+'.winding.txt')).read_text()
    glbs[str(path.relative_to(P))]=sha(path)
assert len(glbs)==2
assert not any(load('turns_safe.json').values()) and any(load('turns.json').values())
assert len(load('wings.json'))==10 and len(load('hem.json'))==10
assert all(not any(row) for row in load('hem.json').values())
assert all(max(v[k]['max_channel_pct'] for v in load('means.json').values())<=3 for k in ['2','3'])
assert len(load('shadow.json')['pairs'])==10
assert 'PASSED' in (out/'gait.txt').read_text() and 'FAIL' not in (out/'wrist.txt').read_text()
assert len(load('floor.json'))==3 and not any(x['problems'] for x in load('floor.json'))
assert sum(v['keys'] for v in load('reimport.json').values())==870
assert len(load('gate.json')['clips'])==10
viewer=load('viewer.log')
assert viewer['switched']==160 and not viewer['failed'] and not viewer['consoleErrors']
manifest=load('../viewer/manifest.json')
assert len(manifest['models'])==16 and len(manifest['clips'])==10
for model in manifest['models']:
    for k in ['url','staff']:
        file,version=model[k].split('?v=')
        assert sha(review/'viewer'/file).startswith(version)
for name in ['head_06','head_07','head_08','head_09','head_10','head_distance','lineup','hands','staff','trim','raw_final']:
    assert sha(out/(name+'.png'))==sha(review/'s3'/(name+'.png'))
for path in out.glob('*.png'):
    with Image.open(path) as im:im.verify()
report=review/'STAGE4_REPORT.md'
for note in [report,out/'changes.md']:
    for link in re.findall(r'\]\(([^)]+)\)',note.read_text()):
        assert (note.parent/link).is_file(),link
progress=P/'creature_3d_progress.json'
doc=json.loads(progress.read_text())
assert doc['creature_3d_identity']=='mm6:sor1_astra' and len(doc['meshy']['jobs'])==2
doc['stage4']=dict(status='awaiting lead review',report='review/STAGE4_REPORT.md',binding='review/ACTORS_ROWS.yml',
    viewer='review/viewer/index.html',sha256=glbs,installed=False,artistic_acceptance='pending')
progress.write_text(json.dumps(doc,indent=2,ensure_ascii=False)+'\n')
print('Verified',len(glbs),'deliverables,',len(list(out.glob("*.png"))),'images and',viewer['switched'],'viewer switches')
