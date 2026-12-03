"""Simulate the two world-space rotation shares used by ActorModelAim, including the fitted intermediate neck."""
from common import *
sys.path.insert(0,str(SHARED/'gates'))
import run_gates as gg
gates=[gg.Glb(path) for path in (BODY,EXPORT)]
base=[gg.load_meshes(g)[0] for g in gates]
result={}
for yaw,pitch in [(25,15),(-25,15),(25,-15),(-25,-15),(25,0),(0,15)]:
    rot=R.from_euler('z',yaw,degrees=True)*R.from_euler('y',-pitch,degrees=True);half=R.from_rotvec(.5*rot.as_rotvec()).as_matrix()
    records=[]
    for g,mesh in zip(gates,base):
        a=next(a for a in g.doc['animations'] if a['name']=='Standing')
        pose=g.pose(a,np.array([0.,.6,1.3,1.95]));initial=pose.copy()
        for bone in ('B_Neck','B_Head'):
            n=g.names[bone];desc=[n]
            for i in desc:desc.extend(g.nodes[i].get('children',[]))
            for w in pose:
                pivot=w[n,:3,3].copy();w[desc,:3,3]=(w[desc,:3,3]-pivot)@half.T+pivot
                w[desc,:3,:3]=half@w[desc,:3,:3]
        q=g.names['B_Head'];delta=pose[:,q,:3,:3]@np.linalg.inv(initial[:,q,:3,:3])
        err=(R.from_matrix(delta)*rot.inv()).magnitude();assert err.max()<1e-6
        for name in ('B_Spine','B_R_Hand','Socket_Sword'):assert np.array_equal(pose[:,g.names[name]],initial[:,g.names[name]])
        regions={'snout':mesh.rest[:,2]>1.62,'crest':mesh.rest[:,2]>1.86}
        regions['snout']&=mesh.rest[:,1]<-.114
        samples={}
        for name,ids in regions.items():
            assert ids.any()
            samples[name]=max(np.linalg.norm(mm.posed(w)[ids].mean(0)-mm.posed(p)[ids].mean(0))*1000 for mm,w,p in [(mesh,w,p) for w,p in zip(pose,initial)])
        records.append(dict(max_angle_error_deg=np.rad2deg(err).max(),centroid_motion_mm=samples))
    result[f'{yaw},{pitch}']=records
save(ROOT/'review/look.json',result)
