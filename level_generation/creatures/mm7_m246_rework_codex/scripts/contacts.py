"""Dense BVH triangle tests of actual skinned meshes and the attached prop. All outputs stay in this project."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared/gates'))
import run_gates as gg
side=sys.argv[sys.argv.index('--')+1]
folder=p/('work/before_rework' if side=='before' else 'export')
path=folder/'mm7_m246.glb';g=gg.Glb(path);sword=gg.Glb(folder/'mm7_m246_sword.glb')
ms=gg.load_meshes(g);ss=gg.load_meshes(sword);report={}
def select_component(m,coord):
    return m.components==m.components[np.linalg.norm(m.vertices-coord,axis=1).argmin()]
def subset(face,mask):
    return face[mask[face].all(1)]
def overlap(pts,faces,other,faces2):
    if not len(faces) or not len(faces2):return ()
    # Restrict the large body's triangle AABBs to the small feature's swept box before constructing either tree.
    a=pts[faces];b=other[faces2];lo=b.min((0,1));hi=b.max((0,1))
    take=((a.min(1)<=hi)&(a.max(1)>=lo)).all(1)
    if not take.any():return ()
    ia,inv=np.unique(faces[take],return_inverse=True)
    t1=BVHTree.FromPolygons(pts[ia].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
    ib,inv=np.unique(faces2,return_inverse=True)
    t2=BVHTree.FromPolygons(other[ib].tolist(),inv.reshape(-1,3).tolist(),all_triangles=True)
    return t1.overlap(t2)
def add(rec,key,t,n):
    if n==0:return
    q=rec.setdefault(key,dict(samples=0,peak_pairs=0,first_s=t))
    q['samples']+=1;q['last_s']=t
    if n>q['peak_pairs']:q.update(peak_pairs=n,peak_s=t)
for lod,(m,sw) in enumerate(zip(ms[:4],ss)):
    m.find_components();labels,counts=np.unique(m.components,return_counts=True)
    skin=m.components==labels[counts.argmax()];face=m.faces;v=m.vertices
    arm={s:m.weight([f'B_{s}_*Arm*',f'B_{s}_Forearm*',f'B_{s}_Finger*',f'B_{s}_Hand',f'B_{s}_Clavicle'])>.2 for s in 'LR'}
    hand={s:m.weight([f'B_{s}_Hand',f'B_{s}_Finger*'])>.5 for s in 'LR'}
    fore={s:m.weight([f'B_{s}_Forearm*'])>.5 for s in 'LR'}
    crest=select_component(m,[0,1.699,-.12]);boots=m.weight(['B_*_Foot','B_*_Toe*'])>.5
    head=(m.weight(['B_Head','B_Neck'])>.65)&~crest
    left=hand['L'];right=hand['R'];legs=m.weight(['B_*_Thigh','B_*_Calf'])>.5
    groups=dict(torso=subset(face,skin&~(arm['L']|arm['R']|legs|head|boots)),legs=subset(face,legs),boots=subset(face,boots),
        head=subset(face,head),plume=subset(face,crest),right_hand=subset(face,right),left_hand=subset(face,left),
        right_bracer=subset(face,fore['R']),left_forearm=subset(face,fore['L']))
    torso=groups['torso'];core=subset(face,skin);vest=select_component(m,[-.04,1.08,-.13])
    groups['back']=subset(face,(skin|vest)&(v[:,2]<.02)&(v[:,1]>.95)&(v[:,1]<1.40))
    groups['plume_tip']=subset(face,crest&(v[:,1]<1.38))
    swv=sw.vertices;sf=sw.faces
    # The blade is a separate connected piece; guard and grip share the area immediately above the palm.
    sw.find_components();blade=sw.components==sw.components[swv[:,1].argmax()]
    guard=(~blade)&(swv[:,1]>.035)
    props={'blade':subset(sf,blade),'guard':subset(sf,guard)}
    shell=subset(face,skin&~arm['R'])
    for c,anim,start,end in g.clips():
        keys=np.unique(np.concatenate([g.accessor(s['input']).ravel() for s in anim['samplers']]))
        t=np.unique(np.r_[keys,(keys[1:]+keys[:-1])/2,np.linspace(start,end,481),np.arange(26,31.01,.5)/30 if c=='Death' else []])
        poses=g.pose(anim,t);rec={};legacy=[];bear={}
        for tm,pose in zip(t,poses):
            xyz=m.posed(pose);M=pose[g.names['Sword']];sp=gg.transform(M@np.linalg.inv(gg.C),sw.rest)
            for pn,pf in props.items():
                intersections=overlap(xyz,face,sp,pf)
                if intersections:
                    for region,bf in groups.items():
                        if region in ('back','plume_tip'):continue
                        add(rec,pn+' / '+region,float(tm),len(overlap(xyz,bf,sp,pf)))
                    add(rec,pn+' / any',float(tm),len(intersections))
            for a,b in [('left_hand','torso'),('right_hand','torso'),('right_bracer','torso'),('left_forearm','torso'),
                        ('right_bracer','legs'),('left_forearm','legs'),('left_hand','legs'),('right_hand','legs'),('left_hand','head'),('right_hand','head'),
                        ('boots','right_hand'),('boots','left_hand'),('plume_tip','back')]:
                add(rec,a+' / '+b,float(tm),len(overlap(xyz,groups[a],xyz,groups[b])))
            if c=='Death' and lod==0 and 26/30-1e-6<=tm<=31/30+1e-6:
                tree=BVHTree.FromPolygons(xyz.tolist(),shell.tolist(),all_triangles=True)
                rays=gg.transform(M,np.c_[np.zeros(45),np.linspace(.06,.95,45),np.zeros(45)])
                for n,q in enumerate(rays):
                    close,norm,face_i,gap=tree.find_nearest(Vector(q),.06)
                    if close is not None and (Vector(q)-close).dot(norm)<-.7*gap:
                        legacy.append((gap*1000,float(tm),n,float(np.linspace(.06,.95,45)[n])))
        row=dict(samples=len(t),overlap=rec,blade_faces=len(props['blade']),guard_faces=len(props['guard']))
        if legacy:row['legacy_open_shell_worst_mm_s_sample_dist']=max(legacy)
        report.setdefault(c,[]).append(row)
        (p/'review'/side/'triangles.json').write_text(json.dumps(dict(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),clips=report),indent=2))
        print(lod,c,rec,flush=True)
