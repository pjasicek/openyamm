"""Verify the reviewed file, viewer copies, checks and private game tours."""
from pathlib import Path
import hashlib,json,re,sys
from PIL import Image
P=Path(__file__).resolve().parents[1]
R=P/'review'
s=R/'s4'
def load(name):return json.loads((s/(name+'.json')).read_text())
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
run=sys.argv[1]
revision=sys.argv[2] if len(sys.argv)>2 else 's4'
assert revision in ('s4','s4b','s4c')
delivery=R/revision
cook=P.parents[2]/'output/mm7_m406_candidate'/('cook_'+run)
model=P/'export/mm7_m406_astra.glb'
assert sha(model)==sha(cook/'source/worlds/mm7/models/mm7_m406.glb')
for line in (cook/'installed.sha256').read_text().splitlines():
    digest,path=line.split(maxsplit=1)
    assert sha(Path(path))==digest
assert sha(P/'work/before_install/mm7_m406_sword.glb')==sha(P.parents[2]/'assets_source/worlds/mm7/models/mm7_m406_sword.glb')
files={}
tours=[('',3),('_lod1',3),('_lod2',3),('_lod3',3),('_look',4),('_fight',36)]
if revision=='s4c':
    tours=[('',3),('_lod1',3),('_look',4),('_portrait',3)]
    export=json.loads((delivery/'export.json').read_text())
    assert export['replaced']==6 and export['identical']==2810
    assert export['source']==sha(P/'work/s4b/reviewed.glb')
    from export4b import read_glb, payload, stage, dst, maps
    doc,blob=read_glb(model)
    original,old=read_glb(P/'work/s4b/reviewed.glb')
    for image in doc['images']:
        stem,_,level=image['name'].partition('_LOD')
        folder=stage/('lod'+level) if level else dst
        view=image['bufferView']
        data=payload(blob,doc['bufferViews'][view])
        assert data==(folder/(stem+'.png')).read_bytes()
        assert (stem in maps)==(data!=payload(old,original['bufferViews'][view]))
    samples=json.loads((delivery/'measurements.json').read_text())
    ratios=[eye['ratio'] for shot in samples.values() for tier in shot.values() for eye in tier['s4c']]
    assert len(ratios)==44 and max(ratios)<=1.35
    assert all(max(r['linear_Y_error'],r['sRGB_error'],r['change_from_s4b'])<.03
               for i in (1,2,3) for r in json.loads((delivery/f'means{i}.json').read_text()).values())
if revision!='s4':
    tours.append(('_clear',3))
    assert sha(model)==json.loads((delivery/'export.json').read_text())['sha256']
for suffix,count in tours:
    folder=R/'ingame'/(run+suffix)
    paths=sorted(p for p in folder.glob('*.png') if not p.stem.endswith('_crops'))
    assert len(paths)==count and f'exit 0, {count} pictures' in folder.with_suffix('.out').read_text()
    log=(folder/'game.log').read_text(errors='replace')
    assert not re.search(r'model.*(?:refus|fail|error)|\berror\b',log,re.I)
    for pic in paths:
        with Image.open(pic) as im:
            assert im.size==(1600,900)
            im.verify()
    files[folder.name]=count
v=json.loads((delivery/'viewer.json').read_text())
assert v['ready']=='true' and v['switched']==160 and not v['consoleErrors'] and not v['failed']
manifest=json.loads((R/'viewer/manifest.json').read_text())
assert manifest['revision']=='Astra '+revision.capitalize()
assert len(manifest['models'])==16 and set(manifest['clips'])==set(load('clips'))
for record in manifest['models']:
    key=record['id']
    assert sha(R/'viewer'/(key+'.glb'))==record['sha256']
    tier='shadow' if key.startswith('shadow') else record['palette']
    assert sha(R/'viewer'/f'sword_{tier}_lod{key[-1]}.glb')==record['sword_sha256']
assert 'PASSED' in (s/'gait.txt').read_text() and 'GRIPAUDIT PASS' in (s/'grip.txt').read_text()
assert len(load('floor'))==3 and not any(r['problems'] for r in load('floor'))
reimport=json.loads((delivery/'reimport.json').read_text()) if revision=='s4c' else load('reimport')
assert sum(c['keys'] for c in reimport.values())==690
assert all(c['max_error_mm']<.006 for c in reimport.values())
record=dict(file=model.name,sha256=sha(model),bytes=model.stat().st_size,captures=files,viewer_switches=v['switched'])
if revision=='s4c':
    record.update(eye_samples=len(ratios),max_bright_decile_ratio=max(ratios),
                  max_reimport_mm=max(c['max_error_mm'] for c in reimport.values()))
print(record)
(delivery/'receipt.json').write_text(json.dumps(record,indent=2)+'\n')

for doc in (P/'NOTES.md',R/f'STAGE{revision[1:].upper()}_REPORT.md'):
    for path in re.findall(r'\]\(([^)]+)\)',doc.read_text()):
        assert (doc.parent/path).exists(),path
