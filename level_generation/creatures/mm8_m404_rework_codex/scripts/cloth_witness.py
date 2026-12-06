"""Locate actual garment/limb triangle intersections and show them on the tested skinned mesh."""
from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
cfg=json.loads((p/'gates.json').read_text());rv=p/'review/correction1';wk=p/'work/correction1';report={}
for ver,path in [('live','work/before_rework'),('previous','work/review1_before/export'),('revised','export')]:
    rig=gg.Glb(p/path/'mm8_m404.glb');meshes=gg.load_meshes(rig);rec={}
    for l,m in enumerate(meshes):
        for garment,role,when in [('mantle','Attack',.273),('loincloth','Jog',.102),('loincloth','Death',.75)]:
            region=cfg['regions'][garment]
            if ver=='revised':region=json.loads((wk/'cloth-regions.json').read_text()).get(m.label.split('/')[-1],{}).get(garment,region)
            cloth=m.select(region);limb=(m.weight(['B_*_UpperArm*','B_*_Forearm*','B_*_Hand','B_*_Finger*'] if garment=='mantle' else ['B_*_Thigh','B_*_Calf','*_HorseLink'])>.5)&~cloth
            ca=m.faces[cloth[m.faces].all(1)];lb=m.faces[limb[m.faces].all(1)]
            anim=next(v for v in rig.doc['animations'] if v['name']==role)
            q=m.posed(rig.pose(anim,np.array([when]))[0])
            def tree(f):return BVHTree.FromPolygons(q.tolist(),f.tolist(),all_triangles=True)
            pairs=tree(ca).overlap(tree(lb));li=sorted({b for a,b in pairs});ci=sorted({a for a,b in pairs})
            hist={}
            for face in lb[li]:
                bone=m.bone_names[np.bincount(m.joints[face].ravel(),m.weights[face].ravel(),minlength=len(m.bone_names)).argmax()]
                hist[bone]=hist.get(bone,0)+1
            key=f'{m.label.split("/")[-1]}-{role}'
            rec[key]=dict(seconds=when,garment=garment,triangle_pairs=len(pairs),limb_faces_by_dominant_bone=hist)
            if l in (0,3):np.savez_compressed(wk/f'cloth-{ver}-{key}.npz',garment=q[ca],limbs=q[lb],hit=ci)
    report[ver]=rec
(rv/'cloth-contacts.json').write_text(json.dumps(report,indent=2))
