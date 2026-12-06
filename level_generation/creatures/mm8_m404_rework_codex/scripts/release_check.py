"""Dense bidirectional physical hand/weapon release and floor witnesses in the unchanged sword frame."""
from pathlib import Path
import numpy as np,sys,json
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
cfg=json.loads((p/'gates.json').read_text())
sw=gg.load_meshes(gg.Glb(p/'work/before_rework/mm8_m404_sword.glb'))
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for version,path in [('live','work/before_rework'),('previous','work/review1_before/export'),('revised','export'),('trial','work/correction1')]:
    if args and version not in args:continue
    rig=gg.Glb(p/path/('unhook.glb' if version=='trial' else 'mm8_m404.glb'))
    a=next(a for n,a,_,_ in rig.clips() if n=='Death')
    t=np.unique(np.r_[np.linspace(.098,.16,125),np.linspace(.162,.24,40),np.linspace(.345,.415,71),np.linspace(.417,.49,38),[.1,.104166666667,.35]])
    w=rig.pose(a,t);so=gg.C@np.linalg.inv(w[:,rig.names['Socket_Sword']]);rows={}
    for mi,m in enumerate(gg.load_meshes(rig)):
        l=mi%4;s=sw[l];solid=gg.Surface(s,np.ones(len(s.rest),bool)).build(s.rest)
        for side in 'LR':
            mask=m.select({'weights':[f'B_{side}_Hand*',f'B_{side}_Finger*'],'weight_min':.3})
            m.regions['hand_'+side]=mask
            surface=gg.Surface(m,mask);tri,bary,_,_=gg.grip_points(m,side,cfg)
            face=m.faces[mask[m.faces].all(1)];out=[]
            for ti,pose,frame in zip(t,w,so):
                if (ti<.28)!=(side=='L'):continue
                q=gg.transform(frame,m.posed(pose));surf=surface.build(q)
                dh,_=surf.signed(s.rest)
                points=np.unique(np.einsum('bc,tcj->tbj',bary,q[tri]).reshape(-1,3),axis=0)
                ds,_=solid.signed(points);pairs=surf.tree.overlap(solid.tree)
                out.append([float(ti),float(max(0,-dh.min())*1000),float(max(0,-ds.min())*1000),len(pairs)])
            rows[m.label+' '+side]=out
    (p/f'review/correction1/release-{version}.json').write_text(json.dumps(dict(source=rig.sha256,columns=['seconds','sword_into_hand_mm','hand_into_sword_mm','intersecting_triangle_pairs'],rows=rows)))
    print(version,flush=True)
