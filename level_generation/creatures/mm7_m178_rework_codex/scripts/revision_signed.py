"""Re-evaluate each common signed contact alarm against its actual skinned vertex and nearest welded triangle."""
from pathlib import Path
import numpy as np,sys,json
p=Path(__file__).resolve().parents[1];sys.path.insert(0,str(p.parent/'claude_shared/gates'));import run_gates as gg
V=p/'review/revision1';files={'parent':p/'work/review1-before/source/mm7_m178.glb','revision':p/'export/mm7_m178.glb'}
reports={'parent':p/'work/review1-before/gates.json','revision':p/'review/after/body-gates/gates.json'}
rows={k:json.loads(r.read_text())['gates'] for k,r in reports.items()}
out=[]
for label,path in files.items():
    rig=gg.Glb(path);cfg=json.loads((V/'parent-gate-config.json').read_text());meshes={m.label.split('/')[-1]:m for m in gg.load_meshes(rig)}
    for mesh in meshes.values():gg.configure_mesh(mesh,cfg,gg.Report(cfg))
    checks={(r['clip'],r['lod'],r['region'],r['time_s']) for records in rows.values() for r in records if r['gate']=='arm_body_penetration_mm' and r['status']=='FAIL'}
    for clip,lod,side,t in sorted(checks):
        mesh=meshes[lod.split('/')[-1]];anim=next(a for n,a,_,_ in rig.clips() if n==clip)
        pose=rig.pose(anim,np.array([t]))[0];pts=mesh.posed(pose);target=mesh.surfaces[side].build(pts)
        indices=np.flatnonzero(mesh.contact_samples[side]);v=pts[indices];dist,face=target.signed(v)
        finite=np.isfinite(dist)
        if not finite.any():
            out.append(dict(model=label,clip=clip,lod=lod,side=side,s=t,penetration_mm=0,outside_aabb=True));continue
        k=np.argmin(dist);vid=indices[k];fid=face[k];tri=mesh.weld_first[target.faces[fid]]
        bone=lambda idx:mesh.bone_names[mesh.joints[idx,mesh.weights[idx].argmax()]]
        out.append(dict(model=label,clip=clip,lod=lod,side=side,s=t,penetration_mm=max(0,-dist[k]*1000),nearest_signed_mm=dist[k]*1000,
                        vertex=int(vid),bone=bone(vid),triangle=tri.tolist(),triangle_bones=[bone(j) for j in tri],vertex_xyz_zup=pts[vid].tolist()))
(V/'signed.json').write_text(json.dumps(out,indent=2))
