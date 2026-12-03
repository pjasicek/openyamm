"""Keep the already measured shoulder solution if a later wrist change worsened opposite-hand clearance."""
from pathlib import Path
import sys,json,shutil,subprocess
from glb import Glb
P=Path(__file__).resolve().parents[1]
src=P/'export/mm6_hrp.glb';g=Glb(src);old=Glb(P/'work/pre-exact-arm.glb');out=P/'work/shoulder-pass2-recovered.glb'
def channel(g,bone):
    index=next(i for i,n in enumerate(g.doc['nodes']) if n['name']==bone)
    an=next(a for a in g.doc['animations'] if a['name']=='Death')
    return next(an['samplers'][ch['sampler']]['output'] for ch in an['channels'] if ch['target']==dict(node=index,path='rotation'))
for bone in ('RArm','RHand','LHand'):
    idx=channel(g,bone);g.set_accessor(idx,old.accessor(channel(old,bone)))
g.save(out);trial=P/'work/pass2-recovered.json'
subprocess.run([sys.executable,P/'scripts/arm_hand_gate.py',out,trial,'--side','L=L','--side','R=R','--forearm','ForeArm','--arm-names','Shoulder,Arm,Hand,Finger','--exact','--clips','Death'],stdout=subprocess.DEVNULL,check=True)
report=P/'review/motion/arms.json';row=json.loads(report.read_bytes());proposed=json.loads(trial.read_bytes())['clips']['Death']
quality=lambda rows:max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for v in rows.values())
if quality(proposed)<quality(row['clips']['Death']):
    shutil.copyfile(out,src);row['clips']['Death']=proposed;report.write_text(json.dumps(row,indent=2))
(P/'work/logs/hand-result.json').write_text(json.dumps(dict(final_cm=quality(row['clips']['Death']),trial_cm=quality(proposed))))
