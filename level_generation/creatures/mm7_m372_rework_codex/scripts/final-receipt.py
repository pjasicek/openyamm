"""Close the private review against its actual files and the original family rows."""
from pathlib import Path
import hashlib, json, subprocess, yaml
p=Path(__file__).resolve().parents[1]
repo=p.parents[2]
g=p/'review/gates'
def sha(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()
def load(f):
    return json.loads(f.read_text())
stage=load(g/'stage.json')
src=p/'export/mm7_m372.glb'; dt=p/'work/runtime_root/worlds/mm7/models/mm7_m372.glb'
assert sha(src)==stage['source'] and sha(dt)==stage['desktop']
orig=p/'work/before_rework'
hashlist=orig/'hashes.txt';assert len(hashlist.read_text().splitlines())==14
subprocess.run(['sha256sum','--quiet','-c',hashlist],cwd=repo,check=True)
for world in ('mm7','xeen'):
    snapshot=yaml.safe_load((orig/(world+'_actors.yml')).read_text())
    ids={r['descriptor'] for r in snapshot}
    data=yaml.safe_load((repo/f'assets_dev/worlds/{world}/models/actors.yml').read_text())
    if isinstance(data,dict):data=data['actors']
    assert [r for r in data if r.get('descriptor') in ids]==snapshot
stage_files=['sole-continuity.json','contracts.json','game-provenance.json','gaze.json','arm-locations.json','blender-inputs.json','viewer-check.json','before-lod.tsv','revised-lod.tsv','before481-surfaces.json','revised-surfaces.json','dense.json','stage.json','all-levels.json','revised-arms.json','before-arms.json','texture.json','revised-shadow.json','before-shadow.json','winding.log','paint_proof.json','mm7_actor_validation.log','xeen_actor_validation.log','every_binding.log','xeen-world.log']
checks=[g/f for f in stage_files]
blender=load(g/'blender-inputs.json');assert blender['revised']==sha(src) and blender['before']==sha(orig/'mm7_m372.glb')
for name in ['contracts','game-provenance','arm-locations']:
    assert load(g/(name+'.json'))['source']==sha(src)
b=load(g/'viewer-check.json');assert b['switched']==81 and not b['failed'] and not b['consoleErrors']
qa=load(g/'game-provenance.json');assert len(qa['tours'])==12
capture=load(p/'review/matched/capture.json');assert capture['source']==stage['source'] and not capture['errors']
for i in range(376,385):
    tags={r['tag'] for r in capture['poses'] if r['descriptor']==i}
    assert {'standing','walking','attack_melee','attack_ranged','hit','jog','fidget','death','dead','face','distance'}<=tags
proofs=[*checks,src,dt,p/'export/mm7_m372.blend',p/'export/fitted-keys.npz',p/'export/revision1-fit.npz',p/'review/revision1/jog_receipt.json',p/'review/revision1/jog_bound.mp4',p/'review/revision1/jog_native.mp4',p/'review/matched/capture.json',p/'review/control/raw_walk.png',p/'review/gates/trace/summary.json',*sorted((p/'review/walk').glob('*.mp4')),*sorted((p/'review/walk').glob('*.json')),*sorted((p/'review').glob('*.jpg')),*sorted((p/'review/levels').glob('*.jpg')),*(p/'review/matched').glob('*.png'),*(p/'review/levels').glob('*/mm7_m372/*.png')]
for f in proofs:assert f.is_file() and f.stat().st_size>0,f
entry=dict(source=sha(src),desktop=sha(dt),editable_blend=sha(p/'export/mm7_m372.blend'),new_paid_jobs=0,credits=0,decision='Private final validation complete; see review/installed/assets.json for promotion status',original_files_reverified=14,original_actor_rows_reverified=10,compared_poses=len(capture['poses']),tours=len(qa['tours']),screenshots=sum(t['image_count'] for t in qa['tours'].values()),hashes={str(f.relative_to(p)):sha(f) for f in sorted(set(proofs))})
(g/'final.json').write_text(json.dumps(entry,indent=2)+'\n')
