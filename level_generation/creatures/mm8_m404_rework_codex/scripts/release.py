"""Measure the two hands against the reduced physical shaft across the release, then check the held corpse."""
from common import *
sys.path[:0]=[str(SHARED),str(SHARED/'gates')]
from detached_parts_audit import closest_on_triangles
import run_gates as gg
out={}
sword=gg.load_meshes(gg.Glb(SWORD))
for side,path in [('before',BODY),('after',EXPORT)]:
    g=gg.Glb(path);meshes=gg.load_meshes(g)[:4];records={}
    for name in ['Death','Dead']:
        a=next(a for a in g.doc['animations'] if a['name']==name)
        times=np.array([0,.085,.10,.104167,.13,.175,.25,.325,.35,.365,.4,.45,.55,.7,.875,1.05,1.25,1.4] if name=='Death' else [0,.066,.133333])
        poses=g.pose(a,times);samp=[]
        for t,pose in zip(times,poses):
            row=dict(seconds=t,lods=[]);node=pose[g.names['Socket_Sword']]@np.linalg.inv(gg.C)
            for level,(mesh,sw) in enumerate(zip(meshes,sword)):
                pts=mesh.posed(pose);blade=gg.transform(node,sw.rest);face=sw.rest[sw.faces];f=sw.faces[(face[:,:,2].min(1)>-.175)&(face[:,:,2].max(1)<.151)&(abs(face[:,:,0]).max(1)<.049)]
                tri=blade[f];v={}
                for hand in 'LR':
                    sel=mesh.weight([f'B_{hand}_Hand',f'B_{hand}_Finger*'])>.5
                    vs=np.unique(pts[sel].round(7),axis=0);best=10
                    for part in np.array_split(vs,max(1,len(vs)//65)):
                        pp=np.repeat(part,len(tri),axis=0);ref=np.tile(tri,(len(part),1,1))
                        contact,_=closest_on_triangles(pp,*ref.transpose(1,0,2));best=min(best,np.linalg.norm(contact-pp,axis=1).min())
                    v[hand]=round(float(best*1000),4)
                row['lods'].append(dict(hand_surface_gap_mm=v,sword_floor_mm=blade[:,2].min()*1000))
            samp.append(row)
        records[name]=samp
    out[side]=records
save(ROOT/'review/release.json',out)
# Measure the raised h16 guard and lateral tail counter-swing in the corresponding moving poses.
extra={}
for side,path in [('before',BODY),('after',EXPORT)]:
    g=gg.Glb(path);mesh=gg.load_meshes(g)[0];row={}
    for name in ['Walking','Jog','Sprint']:
        a=next(a for a in g.doc['animations'] if a['name']==name)
        end=max(g.accessor(s['input']).max() for s in a['samplers']);tt=np.linspace(0,end,481);poses=g.pose(a,tt)
        node=poses[:,g.names['Socket_Sword']]@np.linalg.inv(gg.C)
        blade=node[:,:3,2];elev=np.rad2deg(np.arcsin(unit(blade)[:,2]))
        ang=[];knees={};claws={}
        for s in 'LR':
            thigh,calf,foot=[poses[:,g.names[f'B_{s}_{n}'],:3,3] for n in ('Thigh','Calf','Foot')]
            ang.append(np.rad2deg(np.arccos(np.clip((unit(thigh-calf)*unit(foot-calf)).sum(1),-1,1))))
            knees[s]=mesh.weight([f'B_{s}_Calf',f'B_{s}_Thigh'])>.5;knees[s]&=(mesh.rest[:,2]>.53)&(mesh.rest[:,2]<.67)
            claws[s]=np.array([poses[:,g.names[f'B_{s}_Toe0'],0,3],poses[:,g.names[f'B_{s}_Toe0'],1,3]]).T
        from scipy.spatial import cKDTree
        gap=min(cKDTree(x[knees['L']]).query(x[knees['R']])[0].min() for x in map(mesh.posed,poses))
        tail=poses[:,g.names['Tail6'],0,3];hips=poses[:,g.names['B_Pelvis'],0,3]
        row[name]=dict(blade_elevation_min_median_max=np.percentile(elev,[0,50,100]),knee_surface_vertex_gap_mm=gap*1000,
                       knee_interior_angle_minmax=[np.percentile(k,[0,100]) for k in ang],
                       lateral_hips_tail_correlation=np.corrcoef(hips,tail)[0,1],tail_relative_to_pelvis_excursion_mm=np.ptp(tail-hips)*1000)
    extra[side]=row
save(ROOT/'review/guard-and-tail.json',extra)
