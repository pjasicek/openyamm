"""Separate the two sets of fingertips while the arms settle across the folded body."""
from pathlib import Path
import numpy as np,sys,json,subprocess,shutil
from scipy.spatial.transform import Rotation as R
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
from glb import Glb as Edited
src=P/'export/mm6_hrp.glb';m=Model(Glb(src));names=[n['name'] for n in m.glb.json['nodes']];r=json.loads((P/'review/motion/arms.json').read_text())
def quality(rows):
    return max(max(v['hand_in_body_cm'],v['forearm_in_body_cm']) for v in rows.values())
def smooth(x):
    x=np.clip(x,0,1);return x*x*(3-2*x)
base=quality(r['clips']['Death']);notes=[];winner=None
if base>.35:
    t=76/48;w=m.world(m.sample('Death',float(t)));center={s:np.mean([w[names.index(s+'Finger'+str(d)+'b'),:3,3] for d in range(5)],axis=0) for s in 'LR'}
    out=P/'work/wrist-trial.glb';log=P/'work/wrist-trial.json';best=base
    for degree,extra in [(8,0),(15,0),(22,0),(32,0),(12,1),(24,1),(19,-1),(30,-1),(42,0),(50,1)]:
        g=Edited(src);anim=g.doc['animations'][m.clips['Death']]
        for side,other,sign in [('L','R',1),('R','L',-1)]:
            j=names.index(side+'Hand');parent=m.parent[j];lever=center[side]-w[j,:3,3];away=center[side]-center[other]
            away/=max(np.linalg.norm(away),1e-8);away[1]+=sign*.7*extra
            axis=np.cross(lever,away);axis/=max(np.linalg.norm(axis),1e-8)
            sam=next(anim['samplers'][c['sampler']] for c in anim['channels'] if c['target']==dict(node=j,path='rotation'))
            ts=g.accessor(sam['input']).ravel();keys=g.accessor(sam['output']);u=smooth((ts-t+.165)/.12)*smooth((t+.175-ts)/.13)
            q=(R.from_rotvec(u[:,None]*(w[parent,:3,:3].T@axis)*np.radians(degree))*R.from_quat(keys)).as_quat()
            q[(q*keys).sum(1)<0]*=-1;q[u==0]=keys[u==0];g.set_accessor(sam['output'],q)
        g.save(out)
        cmd=[sys.executable,P/'scripts/arm_hand_gate.py',out,log,'--side','L=L','--side','R=R','--forearm','ForeArm','--arm-names','Shoulder,Arm,Hand,Finger','--exact','--clips','Death']
        subprocess.run(cmd,stdout=subprocess.DEVNULL,check=True)
        result=json.loads(log.read_text())['clips']['Death'];cost=quality(result);notes.append([degree,extra,cost])
        if cost<best:
            best=cost;winner=result;shutil.copyfile(out,P/'work/wrist-pick.glb')
        if best<.35:break
    if winner is not None:
        shutil.copyfile(P/'work/wrist-pick.glb',src);r['clips']['Death']=winner;r['glb']=str(src)
        (P/'review/motion/arms.json').write_text(json.dumps(r,indent=2))
(P/'work/logs/wrist-settle.json').write_text(json.dumps(dict(baseline_cm=base,trials=notes,picked=(quality(winner) if winner else None)),indent=2))
