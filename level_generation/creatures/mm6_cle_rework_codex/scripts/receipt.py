"""Tie the handoff to the actual exporter, game installation, artwork and independent check results."""
from pathlib import Path
import collections
import hashlib
import re
import shutil
import json
import yaml
p=Path(__file__).resolve().parents[1]
repo=p.parents[2]
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f): return json.loads(f.read_text())
baseline=read(p/'work/inputs.json')
for rel,digest in baseline['sha256'].items():assert sha(repo/rel)==digest,rel
hashes={str(f.relative_to(p)):sha(f) for base in (p/'work/before_rework',p/'export',p/'work/cooked/worlds/mm6/models') for f in base.iterdir() if f.is_file()}
assert hashes['export/mm6_cle_staff.glb']==hashes['work/before_rework/mm6_cle_staff.glb']
assert hashes['work/cooked/worlds/mm6/models/mm6_cle_staff.glb']==baseline['sha256']['assets_dev/worlds/mm6/models/mm6_cle_staff.glb']
checked=read(p/'work/checks/gates_final/gates.json')
for a in checked['assets']:assert sha(Path(a['path']))==a['sha256']
assert checked['assets'][0]['sha256']==read(p/'work/checks/summary.json')['sha256']
before=yaml.safe_load((p/'work/before_rework/actors.yml').read_text())['actors']
after=yaml.safe_load((p/'export/actors.yml').read_text())['actors']
assert len(before)==len(after)==3
for b,a in zip(before,after):
    a['animation'].pop('stride_length');a['animation'].pop('run_stride_length')
    b['animation'].pop('stride_length');b['animation'].pop('run_stride_length')
    assert a==b
game=p/'review/game/verified'
for line in (game/'cooked.sha256').read_text().splitlines():
    digest,f=line.split(maxsplit=1);assert sha(Path(f))==digest
    assert sha(p/'work/cooked/worlds/mm6/models'/Path(f).name)==digest
for name,count in [('mm6_cleric_actor',6),('mm6_mm7_mm8_actor_models_build_every_binding',1)]:
    assert f'Regression suite summary: passed={count} failed=0' in (game/(name+'.log')).read_text()
shots=read(p/'review/shots/captures.json');view=json.loads((p/'work/viewer_check.log').read_text())
assert read(p/'review/shots/sources.json')['candidate']==checked['assets'][0]['sha256']
assert len(shots)==45 and view['switched']==33 and not view['failed'] and not view['consoleErrors']
assert len(set((s['tier'],s['file']) for s in shots))==45
for s in shots:assert (p/'review/shots'/s['file']).stat().st_size>5000 and all(s['staff'])
for place in ('exterior','interior'):
    cameras=[]
    for art in ('model','before','sprite'):
        label=place+'_'+art
        assert (game/label/'clerics_abc.png').stat().st_size>5000
        source=Path(re.search(r'^Run record: (.+)$',(game/(label+'.log')).read_text(),re.M)[1])
        dest=game/label/'run.json'
        if source.exists():shutil.copyfile(source,dest)
        record=read(dest)
        assert Path(record['run_directory'])==source.parent and record['status']=='completed' and record['exit_code']==0
        assert record['loaded_map']==('oute3.odm' if place=='exterior' else '6d19.blv')
        assert Path(record['assets']).name==('preview_assets' if art=='model' else 'control_assets')
        cameras.append(record['loaded_camera'])
    assert cameras[0]==cameras[1]==cameras[2],cameras
gates=collections.defaultdict(collections.Counter)
for r in checked['gates']:gates[r['gate']][r['status']]+=1
report=dict(sha256=hashes,shared_gate_status=checked['status'],shared_gate_counts=checked['counts'],checks_by_gate=gates,
            shared_gate_runner_sha256=checked['runner_sha256'],paired_captures=len(shots),viewer_switches=view['switched'],
            cleric_regressions=6,whole_binding_regression=1,credits_spent=0,meshy_jobs=[],
            control='archived native indexed BMPs and original actor body in a private cloned asset root')
(p/'work/checks/receipt.json').write_text(json.dumps(report,indent=2))
print('Checked model, binding, game and review evidence against the selected source.')
