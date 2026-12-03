"""Measure small bilateral scapular translations while the hands settle in front of the chest."""
from pathlib import Path
import numpy as np,sys,json,subprocess,shutil
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
src=P/'export/mm6_hrp.glb';m=Model(Glb(src));names=[n['name'] for n in m.glb.json['nodes']];clip=m.clips['Death'];report=P/'review/motion/arms.json';r=json.loads(report.read_bytes())
def quality(rows):return max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for v in rows.values())
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
base=quality(r['clips']['Death']);notes=[];winner=None;best=base
t=76/48;w=m.world(m.sample('Death',float(t)))
centers=[np.mean([w[names.index(s+'Finger'+str(d)+'b'),:3,3] for d in range(5)],axis=0) for s in 'LR']
vec=centers[0]-centers[1];vec/=np.linalg.norm(vec)
axes=[vec,*np.eye(3),-np.eye(3)[0],-np.eye(3)[1],-np.eye(3)[2]]
trials=[(dist,a) for dist in (.024,.04,.055) for a in range(len(axes))]
for dist,ax in trials:
    if best<.35:break
    g=Glb(src);an=g.json['animations'][clip];time_input=an['samplers'][0]['input'];ts=g.accessor(time_input).ravel()
    env=smooth((ts-t+.15)/.085)*smooth((t+.15-ts)/.085)
    for s,sign in [('L',1),('R',-1)]:
        j=names.index(s+'Shoulder');pa=m.parent[j]
        sam=next((an['samplers'][ch['sampler']] for ch in an['channels'] if ch['target']==dict(node=j,path='translation')),None)
        assert not sam or sam['input']==time_input
        offset=g.accessor(sam['output']) if sam else np.repeat(m.rest[j][0][None],len(ts),axis=0)
        delta=(w[pa,:3,:3].T@axes[ax])*dist*sign
        output=g.append_accessor(offset+env[:,None]*delta,'VEC3')
        if sam:sam['output']=output
        else:
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=j,path='translation')))
            an['samplers'].append(dict(input=time_input,output=output,interpolation='LINEAR'))
    out=P/'work/shoulder-settle.glb';out_report=P/'work/shoulder-settle.json';g.write(out)
    subprocess.run([sys.executable,P/'scripts/arm_hand_gate.py',out,out_report,'--side','L=L','--side','R=R','--forearm','ForeArm','--arm-names','Shoulder,Arm,Hand,Finger','--exact','--clips','Death'],stdout=subprocess.DEVNULL,check=True)
    tested=json.loads(out_report.read_bytes())['clips']['Death'];cost=quality(tested);notes.append([dist,ax,cost])
    if cost<best:
        best=cost;winner=tested;shutil.copyfile(out,P/'work/shoulder-settle-pick.glb')
if winner is not None:
    shutil.copyfile(P/'work/shoulder-settle-pick.glb',src);r['clips']['Death']=winner;report.write_text(json.dumps(r,indent=2))
(P/'work/logs/selected-arm.json').write_text(json.dumps(dict(baseline_cm=base,final_cm=best,trials=notes),indent=2))
