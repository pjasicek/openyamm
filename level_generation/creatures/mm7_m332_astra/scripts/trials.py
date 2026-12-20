"""Disposable section armature. No pose controls survive in the model."""
import sys,json
from math import radians,cos,sin
from collections import Counter
from pathlib import Path
import bpy
import numpy as np
from mathutils import Quaternion,Vector
from mathutils.bvhtree import BVHTree
work=Path(__file__).resolve().parents[1]/'work'
bpy.ops.wm.open_mainfile(filepath=str(work/'mm7_m332_astra.blend'))
ob=bpy.context.active_object
section=json.loads((work/'sections.json').read_text())
surface=np.load(work/'surface.npz')
rest=surface['v']
tri=surface['tri']
parts=surface['tags']
groups={name:set(tri[parts==name].flatten().tolist()) for name in set(parts)}
rig=bpy.data.objects.new('Fit',bpy.data.armatures.new('Sections'))
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
controls={}
def control(name,indices):
    indices=list(map(int,indices))
    if not indices:return
    b=rig.data.edit_bones.new(name)
    b.head=(0,0,0)
    b.tail=(0,.01,0)
    ob.vertex_groups.new(name=name).add(indices,1.,'REPLACE')
    controls[name]=indices
fixed=set(range(section['head']))
face=set().union(*(groups[tag] for tag in ['Face','Ear','Lip','Brow','Eye','Hair','Lash','Limbus','Iris','Pupil']))
control('head',fixed)
for j,row in enumerate(section['neck'][:-1]):control(f'neck{j}',row)
for j,row in enumerate(section['tail']):control(f'tail{j}',row)
for s,(start,end,rows) in zip((1,-1),section['arms']):
    for j in range(5):control(f'cap{s}.{j}',rows[j])
    control(f'arm{s}',range(rows[5][0],end))
bpy.ops.object.mode_set(mode='OBJECT')
ob.modifiers.new('Temporary fit','ARMATURE').object=rig
identity=Quaternion()
zero=Vector()
def turn(name,q,pivot=zero,move=zero):
    if name not in controls:return
    b=rig.pose.bones[name]
    b.rotation_quaternion=q
    b.location=(pivot-q@pivot+move)/1000


def arm(s,angle):
    pivot=Vector((s*177,8,1374))
    q=Quaternion((0,1,0),radians(-s*(angle-24)))
    raise_by=max(0,angle-40)
    delta=Vector((s*(11+raise_by*.15+1.23*max(0,23-angle)),-raise_by*.1,raise_by*.68))
    for j,f in enumerate([.03,.08,.28,.59,.84]):
        turn(f'cap{s}.{j}',identity.slerp(q,f),pivot,delta*f)
    turn(f'arm{s}',q,pivot,delta)

def neck(yaw,pitch,drape):
    pivot=Vector((0,-7,1549))
    def rotate(f):
        return Quaternion((0,0,1),radians(yaw*f))@Quaternion((1,0,0),radians(pitch*f))
    lift=Vector((0,-.17*max(0,pitch),5+abs(pitch)*.64+max(0,pitch)*.26))
    turn('head',rotate(1),pivot,lift)
    for j,f in enumerate([.8,.53,.26]):turn(f'neck{j}',rotate(f),pivot,lift*f)
    tie=Vector((0,88,1592))
    travel=pivot+rotate(1)@(tie-pivot)+lift-tie
    for i in range(len(section['tail'])):
        if not drape or i<4:
            turn(f'tail{i}',rotate(1),pivot,lift)
        else:
            t=min(1.,(i-3)/4)
            fall=Quaternion((0,0,1),radians(yaw*(1-.65*t)))@Quaternion((1,0,0),radians(7))
            turn(f'tail{i}',rotate(1).slerp(fall,t),tie,travel+Vector((0,(27+2.03*max(0,-pitch)+1.2*max(0,pitch))*min(1,(i-3)/3)-max(0,i-7)*7,0)))

edges=np.array([list(e.vertices) for e in ob.data.edges])
src,dst=np.vstack([edges,edges[:,::-1]]).T
def relax(v,indices,n,f=.4):
    mask=np.isin(src,list(indices))
    a,b=src[mask],dst[mask]
    k=np.unique(a)
    counts=np.bincount(a,minlength=len(v))[k,None]
    for j in range(n):
        pos=np.zeros_like(v)
        np.add.at(pos,a,v[b])
        v[k]+=(pos[k]/counts-v[k])*f


def intersections(v):
    tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]

def evaluated():
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    return 1000*np.array([p.co[:] for p in mesh.vertices])

def pose(name):
    for bone in rig.pose.bones:
        bone.location=zero
        bone.rotation_quaternion=identity
    report={}
    if name.startswith('look'):
        yaw,pitch=map(int,name.split('_')[1:])
        neck(yaw,pitch,False)
        v=evaluated()
        report['rigid_tail_hits']=sum('Tail' in (parts[i],parts[j]) for i,j in intersections(v))
        if report['rigid_tail_hits'] or pitch>0:
            neck(yaw,pitch,True)
            v=evaluated()
        free=(groups['Neck']-face)-set(section['neck'][-1])
        relax(v,free,9,.36)
        p=rest[sorted(face)]
        q=v[sorted(face)]
        p=p-p.mean(0)
        q=q-q.mean(0)
        u,_,vt=np.linalg.svd(p.T@q)
        report['rigid_mm']=round(float(np.linalg.norm(p@u@vt-q,axis=1).max()),5)
    else:
        angle=dict(hang=6,stand=11,level=90,raised=145)[name]
        for s in (1,-1):arm(s,angle)
        v=evaluated()
        free=set()
        for side,(_,_,rows),hole in zip((1,-1),section['arms'],section['armholes']):
            cap=sum(rows[:5],[])
            free.update(cap+hole)
            if angle>40:
                amount=angle-40
                v[hole,2]+=.51*amount
                for j in range(4):v[rows[j],2]+=amount*[.57,.54,.35,.15][j]
            relax(v,hole+cap,5 if angle<40 else 9,.26)
        report['upper_arm_deg']=angle
        if name=='stand':
            v[:,0]-=np.sign(v[:,0])*np.clip((730-v[:,2])/600,0,1)*37
    report['raw_hits']=len(intersections(v))
    for _ in range(10):
        stuck={k for i,j in intersections(v) for k in (*tri[i],*tri[j]) if k in free}
        if not stuck:break
        relax(v,(set(dst[np.isin(src,list(stuck))])|stuck)&free,3,.36)
    hits=intersections(v)
    if hits:
        for a,b in set((parts[i],parts[j]) for i,j in hits):
            i,j=next((i,j) for i,j in hits if parts[i]==a and parts[j]==b)
            print(a,b,tri[i],tri[j],np.round(v[tri[i]].mean(0)))
    a,b,c=v[tri].transpose(1,0,2)
    area=np.linalg.norm(np.cross(a-b,a-c),axis=1)*.5
    report.update(intersections=len(hits),min_mm2=round(float(area.min()),5),
                  floor_mm=float(v[:,2].min()),top_mm=float(v[:,2].max()))
    print(name,report,flush=True)
    return v,report

poses={}
report={}
for name in ['hang','stand','level','raised']+[f'look_{y}_{p}' for y in (60,-60) for p in (0,-35,35)]:
    poses[name],report[name]=pose(name)
np.savez(work/'poses.npz',**poses)
(work/'trial.json').write_text(json.dumps(report,indent=2))
