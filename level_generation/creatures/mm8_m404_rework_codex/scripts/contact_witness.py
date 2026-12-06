"""Measure both sides of each physical claw/shaft contact and retain posed triangles and exact nearest pairs."""
from pathlib import Path
import numpy as np,json,sys,hashlib
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
cfg=json.loads((p/'gates.json').read_text())
out=p/'review/correction1';work=p/'work/correction1'
sources={'live':p/'work/before_rework/mm8_m404.glb','previous':p/'work/review1_before/export/mm8_m404.glb','revised':p/'export/mm8_m404.glb'}
sm=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))
def getrows(f):return json.loads(f.read_text())['gates']
gates=[getrows(f) for f in [p/'review/before/body-gates/gates.json',p/'work/review1_before/review/after/body-gates/gates.json',p/'review/after/body-gates/gates.json']]
for version,file in sources.items():
    rig=gg.Glb(file);rr={}
    for mi,mesh in enumerate(gg.load_meshes(rig)):
        lod=mi%4;s=sm[lod];section=mesh.label.split('/')[-1]
        solid=gg.Surface(s,np.ones(len(s.rest),bool)).build(s.rest)
        shaft=gg.Surface(s,s.select(cfg['props'][0]['hands'][0]['surface'])).build(s.rest)
        for side in 'LR':
            n=f'B_{side}_';mesh.regions['hand_'+side]=mesh.select({'weights':[n+'Hand*',n+'Finger*'],'weight_min':.3})
            tris,bary,groups,_=gg.grip_points(mesh,side,cfg)
            groupnames=['palm','thumb','index','middle','outer']
            hand=gg.Surface(mesh,mesh.regions['hand_'+side])
            cases={'hold':('Standing',2.),'guard':('Sprint',.25),'backswing':('Attack',.104167),'strike':('Attack',.718),
                   'index-between-keys':('Attack',.5375),'palm-between-keys':('Attack',.6625),'left-return':('Death',.133),'releaseL':('Death',.104167),'releaseR':('Death',.365)}
            for label,rows in zip(['live','previous','revised'],gates):
                for gate,short in [('grip_gap_mm','gap'),('grip_penetration_mm','depth')]:
                    worst=max((r for r in rows if r['gate']==gate and r['lod']==mesh.label and r['region'].startswith('sword '+side)),key=lambda r:r['worst'])
                    cases[label+'-'+short]=(worst['clip'],worst['time_s'])
            for label in ('live','previous','revised'):
                release=json.loads((out/f'release-{label}.json').read_text())['rows'][mesh.label+' '+side]
                valid=[v for v in release if v[0]>(.10 if side=='L' else .35)+1e-8]
                cases[label+'-release']=('Death',max(valid,key=lambda v:max(v[1],v[2]))[0])
            for tag,(clip,t) in cases.items():
                a=next(a for a in rig.doc['animations'] if a['name']==clip)
                w=rig.pose(a,np.array([t]))[0];frame=gg.C@np.linalg.inv(w[rig.names['Socket_Sword']])
                q=gg.transform(frame,mesh.posed(w));points=np.einsum('bc,tcj->tbj',bary,q[tris]).reshape(-1,3)
                unique,inv=np.unique(points,axis=0,return_inverse=True)
                hh=[shaft.tree.find_nearest(Vector(pt)) for pt in unique]
                ds=np.array([v[3] for v in hh]);qq=np.array([v[0][:] for v in hh])
                pairs=[];gap={}
                for name,gr in zip(groupnames,groups):
                    ix=np.unique(inv[gr]);k=ix[ds[ix].argmin()];pairs.append([unique[k],qq[k]])
                    gap[name]=float(ds[k]*1000)
                sd,faces_in_sword=solid.signed(unique);k=sd.argmin();depth=float(max(0,-sd[k])*1000)
                pairs.append([unique[k],np.array(solid.tree.find_nearest(Vector(unique[k]))[0])] if depth else np.full((2,3),np.nan))
                hb=hand.build(q);back,_=hb.signed(s.rest);depth_back=float(max(0,-back.min())*1000)
                bk=back.argmin()
                pairs.append([s.rest[bk],np.array(hb.tree.find_nearest(Vector(s.rest[bk]))[0])] if depth_back else np.full((2,3),np.nan))
                overlap=hb.tree.overlap(solid.tree);sf=np.array([v[1] for v in overlap],int)
                z=solid.points[solid.faces[sf],2].mean(1)
                key=f'{section}-{side}-{tag}'
                rr[key]=dict(clip=clip,time_s=t,gap_mm=gap,claw_into_sword_mm=depth,sword_into_claw_mm=depth_back,
                             shaft_witnesses_socket_m={n:np.asarray(pair).tolist() for n,pair in zip(groupnames,pairs[:5])},
                             deepest_hand_point=unique[k].tolist() if depth else None,nearest_sword_face=int(faces_in_sword[k]) if depth else None,
                             deepest_sword_vertex=int(bk) if depth_back else None,
                             shaft_pommel_pairs=int((z<.145).sum()),guard_pairs=int(((z>=.145)&(z<.27)).sum()),blade_pairs=int((z>=.27).sum()))
                np.savez_compressed(work/f'{version}-{key}.npz',hand=q[tris],sword=s.rest[s.faces],pairs=np.array(pairs),center=q[tris].reshape(-1,3).mean(0))
    (out/f'witness-{version}.json').write_text(json.dumps(dict(source=rig.sha256,rows=rr),indent=2))
    print(version,len(rr),flush=True)
