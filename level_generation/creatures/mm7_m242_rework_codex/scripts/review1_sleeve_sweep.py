from pathlib import Path
import numpy as np,sys,json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(p/'scripts'),str(p.parent/'claude_shared/floor')]
from glb_pose import Glb,Model
from sleeve import patch
g=Glb(p/'work/chart-trial/mm7_m242.glb');m=Model(g)
jn=np.array([g.json['nodes'][i]['name'] for i in m.joints]);out={}
for mi in (1,2,3):
    q=g.json['meshes'][mi]['primitives'][0];a=q['attributes'];rest=g.accessor(a['POSITION']);f=g.accessor(q['indices']).astype(int).reshape(-1,3)
    weights=g.accessor(a['WEIGHTS_0']);ids=g.accessor(a['JOINTS_0']).astype(int);dom=jn[ids[np.arange(len(ids)),weights.argmax(1)]]
    # The upper drape on both sides uses the same cloth components and basis as the real contact check.
    _,ik=np.unique(rest.round(5),axis=0,return_inverse=True);par=np.arange(max(ik)+1)
    def root(i):
        while par[i]!=i:par[i]=par[par[i]];i=par[i]
        return i
    for i,j,k in ik[f]:par[root(i)]=root(k);par[root(j)]=root(k)
    group=np.array([root(i) for i in ik]);cdom=dom.copy()
    for k in np.unique(group):
        sel=group==k;keys,count=np.unique(dom[sel],return_counts=True);cdom[sel]=keys[count.argmax()]
    cloth=np.array([n.startswith(('Robe','B_Spine','B_Neck','B_Pelvis','B_Head')) for n in cdom])
    mult=patch(rest,cloth);dx=-np.sign(rest[:,0])*mult;dz=-mult
    plan=[(0,0),(.008,.010),(.016,.020),(.025,.025),(.035,.035),(.050,.050),(.065,.065),
          (.010,.035),(.015,.055),(.035,.015),(.055,.025),(.025,.075),(.055,.075),(.075,.035)]
    count=np.zeros((len(plan),3));targets=set()
    for s in 'R':
        arm=np.array([n.startswith(f'B_{s}_') for n in cdom]);fore=np.array([n.startswith(f'B_{s}_') and not 'UpperArm' in n and not 'Clavicle' in n for n in cdom])
        fprobe=f[fore[f[:,0]]];ft=f[~arm[f[:,0]]]
        # Only the nearby cape surfaces change; static rib/skull hits would still be counted.
        for clip in m.clips:
            for t in np.linspace(0,m.clip_times(clip)[-1],1 if clip=='Dead' else round(m.clip_times(clip)[-1]*48)+1):
                w=m.world(m.sample(clip,t));pal=w[m.joints]@m.inverse_binds
                M=np.einsum('vk,vkij->vij',weights,pal[ids]);v=np.einsum('vij,vj->vi',M,np.c_[rest,np.ones(len(rest))])[:,:3]
                vx=M[:,:3,0]*dx[:,None];vz=M[:,:3,2]*dz[:,None]
                tree=BVHTree.FromPolygons(v.tolist(),fprobe.tolist(),all_triangles=True)
                window=v[fprobe].reshape(-1,3)
                narrow=((v[ft].max(1)>=window.min(0)-.12)&(v[ft].min(1)<=window.max(0)+.12)).all(1)
                local=ft[narrow]
                near,small=np.unique(local,return_inverse=True);small=small.reshape(-1,3).tolist()
                for k,(x,z) in enumerate(plan):
                    test=BVHTree.FromPolygons((v[near]+vx[near]*x+vz[near]*z).tolist(),small,all_triangles=True)
                    pairs=tree.overlap(test)
                    if k==0:
                        for _,j in pairs:
                            for q in local[j]: targets.add((str(cdom[q]),*rest[q].round(3).tolist(),round(float(mult[q]),3)))
                    hits=len(pairs);count[k]+=[hits>0,hits,0];count[k,2]=max(count[k,2],hits)
    (p/f'work/chart-trial/sleeve-targets{mi}.json').write_text(json.dumps(sorted(targets)))
    out[mi]=[[*k,*v.tolist()] for k,v in zip(plan,count)]
(p/'work/chart-trial/sleeve-sweep.json').write_text(json.dumps(out))
