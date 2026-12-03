"""Find arm-abduction windows using actual triangle overlaps in the posed near mesh.
Directions are expressed in the pelvis's transverse plane and tracked continuously through each window.
"""
from pathlib import Path
import json,sys,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
g=gg.Glb(p/'work/grounded.glb');mesh=gg.load_meshes(g)[0]
def group(mask):
    tris=mesh.faces[mask[mesh.faces].all(1)];ix,inv=np.unique(tris,return_inverse=True)
    return ix,inv.reshape(-1,3).tolist()
body=group(mesh.weight(['B_*_UpperArm*','B_*_Forearm*','B_*_Finger*','B_*_Hand','B_*_Clavicle'])<.2)
hands={s:group(mesh.weight([f'B_{s}_Hand',f'B_{s}_Finger*',f'B_{s}_Forearm*'])>.65) for s in 'LR'}
out={}
for clip,a,start,end in g.clips():
    t=np.linspace(start,end,max(25,int(end*40)+1));w=g.pose(a,t);data={}
    for s,(ix,faces) in hands.items():
        h_i=g.names[f'B_{s}_Hand'];u_i=g.names[f'B_{s}_UpperArm']
        ax=[];angles=[];hits=[]
        for i,pose in enumerate(w):
            pts=mesh.posed(pose);body_pts=pts[body[0]];arm=pts[ix]
            S=pose[u_i,:3,3];lat=pose[g.names['B_L_Thigh'],:3,3]-pose[g.names['B_R_Thigh'],:3,3]
            lat=gg.unit(lat)*(1 if s=='L' else -1)
            axis=gg.unit(np.cross(arm.mean(0)-S,lat))
            ax.append(axis)
            if (arm.min(0)>body_pts.max(0)).any() or (body_pts.min(0)>arm.max(0)).any():
                angles.append(0);hits.append(0);continue
            tree=BVHTree.FromPolygons(body_pts.tolist(),body[1],all_triangles=True)
            def overlaps(v):return len(tree.overlap(BVHTree.FromPolygons(v.tolist(),faces,all_triangles=True)))
            count=overlaps(arm);hits.append(count)
            if count==0:angles.append(0);continue
            best=(count,0);d=arm-S
            for degrees in (2,4,6,9,12,16,20,25,30):
                ang=np.radians(degrees)
                v=S+d*np.cos(ang)+np.cross(axis,d)*np.sin(ang)+(d@axis)[:,None]*axis*(1-np.cos(ang))
                cnt=overlaps(v)
                if (cnt,degrees)<best:best=(cnt,degrees)
                if cnt==0:break
            angles.append(best[1])
        data[s]=dict(axis_zup=np.asarray(ax).tolist(),angle_deg=angles,overlap=hits)
    out[clip]=dict(t=t.tolist(),arms=data)
    (p/'work/arm-windows.json').write_text(json.dumps(out))
