"""Fit the short return arc against hand-into-sword surfaces as well as sword-into-hand and arm-into-body."""
from pathlib import Path
import numpy as np,sys,json,subprocess,os,shutil
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
work=p/'work/correction1';cfg=json.loads((p/'gates-after.json').read_text())
swords=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))
obs=[gg.Surface(m,np.ones(len(m.rest),bool)).build(m.rest) for m in swords]
option=json.loads((work/'retreat-choice.json').read_text())['selected']['settings']
env=dict(os.environ,A9_GUARD_ARC=json.dumps(json.loads((work/'guard-choice.json').read_text())['selected']),A9_ELBOW_HINGE='1')
env.update(dict(zip(('A9_RETURN_L','A9_TURN_L','A9_RETURN_R','A9_TURN_R','A9_ELBOW_SWIVEL','A9_RELEASE_L','A9_RELEASE_R'),map(str,option))))
def build(trial):
    end,turn,curl,local,delta=trial
    options=dict(A9_RETURN_L=str(end),A9_TURN_L=str(turn),A9_CURL_START=str(curl),A9_LOCAL_CURL=str(local),A9_LEFT_WINDOW='[0.122,0.138]',A9_LEFT_BYPASS=json.dumps(delta))
    subprocess.run(['/usr/bin/python3',str(p/'scripts/unhook.py')],env={**env,**options},check=True)
results=[]
trials=[(.156,.124,.14,1,[dx,0,0]) for dx in (-.004,-.006,-.008,-.010,-.014,-.003)]
trials.extend((.156,.124,.14,1,[dx,dy,0]) for dx in (-.006,-.009,-.012) for dy in (-.002,.002,-.004,.004))
for trial in trials:
    build(trial);rig=gg.Glb(work/'unhook.glb');anim=next(a for n,a,_,_ in rig.clips() if n=='Death')
    t=np.unique(np.r_[np.arange(.116,.18,.0005),np.arange(.182,.24,.0035)]);W=rig.pose(anim,t);best=np.zeros(4);pairs=0;opening_pairs=0;worst_times=[None]*4;last_pair=None
    for level,m in enumerate(gg.load_meshes(rig)):
        gg.configure_mesh(m,cfg,gg.Report(cfg));s=swords[level%4];solid=obs[level%4]
        region=m.regions['hand_L'];hand=gg.Surface(m,region);tri,b,_,_=gg.grip_points(m,'L',cfg)
        cleared=False
        for tt,w in zip(t,W):
            q=m.posed(w);local=gg.transform(gg.C@np.linalg.inv(w[rig.names['Socket_Sword']]),q)
            h=hand.build(local);pp=h.tree.overlap(solid.tree)
            if pp:
                if cleared or tt>=.124:pairs+=len(pp);last_pair=[level,float(tt)]
                else:opening_pairs+=len(pp)
                v=np.unique(np.einsum('bc,fcj->fbj',b,local[tri]).reshape(-1,3),axis=0)
                a,_=gg.penetration(solid,v);c,_=gg.penetration(h,s.rest)
            else:a=c=0.;cleared=True
            le,_=gg.penetration(m.surfaces['L'].build(q),q[m.contact_samples['L']])
            ri,_=gg.penetration(m.surfaces['R'].build(q),q[m.contact_samples['R']])
            for axis,value in enumerate((a,c,le,ri)):
                if value>best[axis]:worst_times[axis]=[level,float(tt)]
            best=np.maximum(best,[a,c,le,ri])
        if level==0 and (pairs or max(best)>1.65):break
    rec=dict(trial=trial,max_mm=best.tolist(),pairs=pairs,continuous_opening_pairs=opening_pairs,last_level=level,worst_times=worst_times,last_pair=last_pair);results.append(rec);print(rec,flush=True)
    if level==7 and pairs==0 and max(best)<.2:break
    if len(results)>=4 and any(r['last_level']==7 and r['pairs']==0 and max(r['max_mm'])<1.65 for r in results):break
winner=min(results,key=lambda r:(r['last_level']<7,r['pairs']>0,max(r['max_mm']),r['pairs']))
if winner!=results[-1]:build(winner['trial'])
(work/'return-clearance.json').write_text(json.dumps(dict(window_s=[.122,.138],selected=winner,trials=results),indent=2))
assert winner['last_level']==7 and max(winner['max_mm'])<2. and winner['pairs']==0,winner
shutil.copyfile(work/'unhook.glb',work/'physical-final.glb')
