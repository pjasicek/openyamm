"""Triangle BVHs of non-adjacent surfaces, including the long digits and spiked tail, on every LOD."""
from pathlib import Path
import sys,json,numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
args=sys.argv[sys.argv.index('--')+1:];side=args[0]
file=Path(args[1]) if len(args)>1 else (p/'export' if side=='after' else p/'work/before_rework')/'mm7_m178.glb'
dest=Path(args[2]) if len(args)>2 else p/'review'/side/'overlaps.json'
trial='--trial' in args
g=gg.Glb(file)
report={}
def section(mesh,mask):
    faces=mesh.faces[mask[mesh.faces].all(1)];ix,inv=np.unique(faces,return_inverse=True)
    return ix,inv.reshape(-1,3).tolist()
pairs=[(s+k,reg) for s in 'LR' for k in ('claw','forearm') for reg in ('legs','feet','chest','head','tail')]
for name,animation,start,end in g.clips():
    name=animation['name']
    if '--attack-only' in args and name!='Attack':continue
    if trial and name not in ('Attack','Hit','Running','Jog','Walk2','Walking','Death','Dead'):continue
    samples=sorted(set(float(t) for a in animation['samplers'] for t in g.accessor(a['input']).ravel()))
    times=np.unique(np.r_[samples,np.linspace(0,max(samples),max(501,int(48*max(samples))+1)),.886 if name=='Attack' else 0])
    if trial:times=np.unique(np.r_[np.linspace(0,max(samples),141),[.886,.984,.997,1.005] if name=='Attack' else []])
    poses=g.pose(animation,times);entry=report[name]={}
    for mesh in gg.load_meshes(g)[:1 if trial else 8]:
        masks={'legs':['B_*_Thigh','B_*_Calf'],'feet':['B_*_Foot','B_*_Toe0'],'tail':['B_Tail*'],'head':['B_Head','Jaw'],'chest':['B_Spine*','B_Pelvis']}
        for s in 'LR':masks[s+'claw']=[f'B_{s}_Hand',f'B_{s}_Finger*'];masks[s+'forearm']=[f'B_{s}_Forearm*']
        sels={k:section(mesh,mesh.weight(patterns)>.65) for k,patterns in masks.items()}
        rec=entry[mesh.label]={}
        for t,pose in zip(times,poses):
            xyz=mesh.posed(pose); bv={};bounds={}
            for k,(ix,f) in sels.items():
                if len(ix):bounds[k]=(xyz[ix].min(0),xyz[ix].max(0))
            for a,b in pairs:
                if a not in bounds or b not in bounds:continue
                if (bounds[a][0]>bounds[b][1]).any() or (bounds[b][0]>bounds[a][1]).any():continue
                for n in (a,b):
                    if n not in bv:
                        ix,f=sels[n];bv[n]=BVHTree.FromPolygons(xyz[ix].tolist(),f,all_triangles=True)
                overlap=bv[a].overlap(bv[b]);count=len(overlap)
                if count:
                    d=rec.setdefault(a+' vs '+b,dict(first=float(t),last=0,samples=0,pairs=0));d['last']=float(t);d['samples']+=1
                    if count>d['pairs']:
                        ia,ib=overlap[0];va=sels[a][0][sels[a][1][ia]];vb=sels[b][0][sels[b][1][ib]]
                        from mathutils import Vector
                        depth=[(Vector(xyz[vi])-hit).dot(norm) for vi in va for hit,norm,_,_ in [bv[b].find_nearest(Vector(xyz[vi]))]]
                        d.update(pairs=count,time=float(t),example_tri_a=va.tolist(),example_tri_b=vb.tolist(),oriented_nearest_mm=[round(v*1000,3) for v in depth])
    dest.write_text(json.dumps(report,indent=2))
