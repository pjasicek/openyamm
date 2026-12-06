"""Choose the earliest smooth return to the native free arm that clears the chest, opposite hand and fixed sword."""
from pathlib import Path
import numpy as np,json,sys,subprocess,os,shutil
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
work=p/'work/correction1';cfg=json.loads((p/'gates-after.json').read_text())
arc=json.loads((work/'guard-choice.json').read_text())['selected'];swords=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))
obs=[BVHTree.FromPolygons(m.rest.tolist(),m.faces.tolist(),all_triangles=True) for m in swords]
options=[(.156,.124,.456,.394,swivel) for swivel in (0,-15,15,-32,32,-55,55,-78,78)]
options.extend((.168,.136,.456,.394,swivel) for swivel in (-30,30))
def build(option):
    env=dict(os.environ,A9_GUARD_ARC=json.dumps(arc),A9_ELBOW_HINGE='1',A9_ELBOW_SWIVEL=str(option[4]), A9_RELEASE_L=str(option[5] if len(option)>5 else .045), A9_RELEASE_R=str(option[6] if len(option)>6 else .024))
    env.update(dict(zip(('A9_RETURN_L','A9_TURN_L','A9_RETURN_R','A9_TURN_R'),map(str,option))))
    subprocess.run(['/usr/bin/python3',str(p/'scripts/unhook.py')],env=env,check=True)
results=[]
for option in options:
    build(option);rig=gg.Glb(work/'unhook.glb');meshes=gg.load_meshes(rig)
    anim=next(a for n,a,_,_ in rig.clips() if n=='Death')
    t=np.unique(np.r_[np.arange(.10,.241,.0035),np.arange(.35,.461,.0035),np.arange(5,23)/48]);W=rig.pose(anim,t)
    bt=gg.sample_grid(0,1.4,48);report=gg.Report(cfg)
    gg.bone_gates(rig,rig.pose(anim,bt),bt,'Death',cfg,report,cfg['props'])
    flags=[r for r in report.rows.values() if r['status']=='FAIL']
    measures={'arm_L':0.,'arm_R':0.,'prop_L':0.,'prop_R':0.};witness={}
    maxpairs=0
    for level in [0,1,3]:
        m=meshes[level];gg.configure_mesh(m,cfg,gg.Report(cfg))
        surfaces={s:gg.Surface(m,m.regions['hand_'+s]) for s in 'LR'}
        for tt,w in zip(t,W):
            q=m.posed(w);shaft=gg.transform(w[rig.names['Socket_Sword']]@np.linalg.inv(gg.C),swords[level].rest)
            for s in 'LR':
                surf=m.surfaces[s].build(q);pts=q[m.contact_samples[s]]
                depth,ix=gg.penetration(surf,pts);key='arm_'+s
                if depth>measures[key]:
                    measures[key]=depth
                    si=np.flatnonzero(m.contact_samples[s])[ix];target=surf.tree.find_nearest(pts[ix])[2]
                    obst=m.weld_first[surf.faces[target]]
                    names=[m.bone_names[m.joints[i,m.weights[i].argmax()]] for i in obst]
                    witness[key]=[float(tt),m.label,m.bone_names[m.joints[si,m.weights[si].argmax()]],names]
                if (s=='L' and tt<=.10) or (s=='R' and tt<=.35):continue
                h=surfaces[s].build(q);v,_=gg.penetration(h,shaft);key='prop_'+s
                if v>measures[key]:measures[key]=v;witness[key]=[float(tt),m.label]
                if (s=='L' and tt>.144) or (s=='R' and tt>.385):
                    local=gg.transform(gg.C@np.linalg.inv(w[rig.names['Socket_Sword']]),q)
                    tree=surfaces[s].build(local).tree
                    pairs=len(tree.overlap(obs[level]));maxpairs=max(maxpairs,pairs)
    peak=max(measures.values())
    angle_excess=sum(max(0,(r['worst']-r['threshold'])/max(1,r['threshold'])) for r in flags)
    score=8*max(0,peak-1.6)+.25*peak+.009*maxpairs+.18*angle_excess+.045*len(flags)
    results.append(dict(settings=option,signed_max_mm=measures,witness=witness,late_max_triangle_pairs=maxpairs,angles=[(r['gate'],r['region'],r['worst']) for r in flags],score=score))
    print(option,measures,maxpairs,flush=True)
    if len(results)==11:
        elbow=min(results,key=lambda r:r['score'])['settings'][4]
        options.extend((.156,.124,.456,.394,elbow,l,r) for l,r in [(.05,.032),(.052,.035),(.053,.038),(.05,.040)])
    if len(results)>=12 and peak<1 and maxpairs==0 and not flags:break
best=min(results,key=lambda x:x['score'])
if best!=results[-1]:build(best['settings'])
(work/'retreat-choice.json').write_text(json.dumps(dict(selected=best,trials=results),indent=2))
shutil.copyfile(work/'unhook.glb',p/'export/mm8_m404.glb')
