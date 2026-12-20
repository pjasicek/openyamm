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
bpy.ops.wm.open_mainfile(filepath=str(work/'mm7_m362_astra.blend'))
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
start=section['arms']
size=(len(rest)-start)//2
face=set(range(section['head']))
control('head',face)
for j,row in enumerate(section['neck'][:-1]):control(f'neck{j}',row)
sword=range(section['sword'],start)
control('hanger',sword)
sleeve=section['sleeve']
leg=groups['Trousers']|groups['Shoe']|groups['Turn']|groups['Sole']|groups['Boot']
for s in (1,-1):
    offset=0 if s==1 else size
    for j in range(12):control(f'row{s}.{j}',np.array(sleeve[j])+offset)
    control(f'fore{s}',range(sleeve[12][0]+offset,start+size+offset))
    for j in range(9):
        control(f'leg{s}.{j}',[i for i in leg if s*rest[i,0]>0 and rest[i,2]<870 and
             round(np.clip((694-rest[i,2])/145,0,1)*8)==j])
bpy.ops.object.mode_set(mode='OBJECT')
ob.modifiers.new('Temporary fit','ARMATURE').object=rig
identity=Quaternion()
zero=Vector()
def turn(name,q,pivot=zero,move=zero):
    if name not in controls:return
    b=rig.pose.bones[name]
    b.rotation_quaternion=q
    b.location=(pivot-q@pivot+move)/1000


def arm(name,s,direction,shift=(0,0,0),bend=0):
    shoulder=Vector((s*206,12,1352))
    elbow=Vector((s*285,29,1137))
    wrist=Vector((s*381,8,971))
    axis=(elbow-shoulder).normalized()
    q=axis.rotation_difference(Vector(direction).normalized())
    delta=Vector(shift)
    elbow2=shoulder+q@(elbow-shoulder)+delta
    fore=q@Quaternion((.937,0,.35*s),radians(-bend))
    if name=='flex':
        toward=q@axis
        hinge=Vector((.937,0,.35*s))
        hinge-=toward*toward.dot(hinge)
        target=Quaternion(hinge.normalized(),radians(-bend))@toward
        fore=(wrist-elbow).rotation_difference(target)
        assert abs((fore@(wrist-elbow)).angle(toward)-radians(110))<.001
    if name=='reach' and s==1:
        target=Vector((281,-62,1136))
        fore=(wrist-elbow).rotation_difference(target-elbow2)
    for j in range(12):
        f=[.06,.15,.25,.37,.48,.65,.82,.97,1,1,1,1][j]
        b=[0,0,0,0,0,0,.04,.22,.52,.79,.96,1][j]
        # Share the turn across both sides of the elbow and allow the loose linen to fall.
        sag=(0 if name in ('stand','hang') else 5 if name=='level' else 16)*sin(max(0,(j-4))*3.14159/7)
        rot=identity.slerp(q,f).slerp(fore,b)
        move=delta*f+Vector((0,0,-sag))
        if j<7:turn(f'row{s}.{j}',rot,shoulder,move)
        else:turn(f'row{s}.{j}',rot,elbow,elbow2-elbow+move-delta)
    turn(f'fore{s}',fore,elbow,elbow2-elbow)
def neck(yaw,pitch):
    origin=Vector((0,-25,1504))
    def rotate(f):
        return Quaternion((0,0,1),radians(yaw*f))@Quaternion((1,0,0),radians(pitch*f))
    lift=Vector((0,-.35*max(0,pitch),9+abs(pitch)*.98+max(0,-pitch)*.32))
    if pitch<0:lift+=Vector((0,8,7))
    turn('head',rotate(1),origin,lift)
    for j,f in enumerate([.70,.34]):turn(f'neck{j}',rotate(f),origin,lift*f)
# Shape corrections on the posed surface. Relax the same topological loops as the controls.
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


def correct(name,v):
    if name.startswith('look'):
        if name.endswith('_-35'):
            for j,h in enumerate([1487,1476]):
                for i in section['neck'][j]:
                    v[i,2]=h
            return
        relax(v,groups['Neck']-face-set(section['neck'][-1]),6,.33)
        return
    for side,s in enumerate((1,-1)):
        hole=section['armholes'][side]
        rows=[controls[f'row{s}.{j}'] for j in range(12)]
        if name=='overhead':
            # Fan the roll gradually from the armhole onto the lifted upper arm.
            for j in range(1,8):
                r=rows[j]
                u=2*np.pi*np.arange(len(r))/len(r)
                if j<5:
                    u=2*np.pi*np.array([0,.5,1,2,2.5,3,4,4.5,5,6,7,8,9,10,11,11.5,12,13,13.5,14,15,15.5])/16
                width=[0,68,71,73,71,68,71,83][j]
                x=[0,224,233,238,241,245,251,260][j]
                z=[0,1408,1437,1463,1489,1517,1555,1593][j]
                v[r]=np.column_stack((s*(x-width*np.cos(u)),11+width*np.sin(u),z+20*np.cos(u)))
            v[hole,2]+=68
            v[hole,0]+=s*12
            relax(v,[i for i in groups["Tunic"] if s*rest[i,0]>100 and rest[i,2]>1190],4,.31)
        if name in ('forward','reach'):
            v[hole,1]+=(-22 if name=='forward' else 16*s)
            v[hole,0]+=s*8
        relax(v,hole+sum(rows[:6],[]),6 if name in ('level','forward','overhead') else 3,.32)
        if name in ('flex','reach'):
            relax(v,sum(rows[5:11],[]),6,.32)
    if name=='flex':
        relax(v,[i for i in leg if 537<rest[i,2]<710 and rest[i,0]>0],6,.36)
    if name in ('stand','stride','hang','reach'):
        k=list(leg)
        v[k,0]-=np.sign(rest[k,0])*np.clip((855-rest[k,2])/710,0,1)*78
    if name=='stride':
        for s in (1,-1):
            ids=[i for i in leg if rest[i,0]*s>0]
            v[ids,2]-=v[ids,2].min()
        for i in groups['Skirt']|groups['Lining']|groups['Binding']|groups['Facing']:
            if 830<rest[i,2]<1044 and i<section["sword"]:
                v[i,1]-=32*np.clip(rest[i,0]/110,-1,1)*np.clip((1044-rest[i,2])/180,0,1)

def pose(name):
    for bone in rig.pose.bones:
        bone.location=zero
        bone.rotation_quaternion=identity
    if name.startswith('look'):
        yaw,pitch=map(int,name.split('_')[1:])
        neck(yaw,pitch)
    else:
        for s in (1,-1):
            if name in ('hang','stand') or name=='reach' and s<0:
                arm(name,s,(s*.145,0,-1),shift=(s*24,0,0),bend=10 if name=='stand' else 0)
            if name=='stride':arm(name,s,(s*.22,s*.37,-.92),shift=(s*24,0,0),bend=12)
            if name=='forward':arm(name,s,(s*.22,-.866,-.5),shift=(s*29,-20,4))
            if name=='level':arm(name,s,(s,0,0),shift=(s*31,0,18))
            if name=='overhead':arm(name,s,(s*.21,-.06,1),shift=(s*13,0,97))
            if name=='reach' and s>0:arm(name,s,(.42,.51,-.82),shift=(23,21,0))
            if name=='flex':arm(name,s,(s*.46,0,-.94),shift=(s*34,0,0),bend=110)
            for j in range(9):
                if name=='flex' and s>0:
                    turn(f'leg{s}.{j}',Quaternion((1,0,0),radians(100*j/8)),Vector((130,-20,596)))
                if name=='stride':
                    turn(f'leg{s}.{j}',Quaternion((1,0,0),radians(-s*19)),Vector((s*85,-10,912)))
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=1000*np.array([p.co[:] for p in mesh.vertices])
    correct(name,v)

    if name.startswith('look'):
        free=groups['Neck']-face-set(section['neck'][-1])
    else:
        free=(groups['Sleeve']|groups['Roll']|groups['Stripe']|groups['Tunic']|groups['Trousers'])-groups['Brass']
    for _ in range(12):
        tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
        stuck={k for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j]) for k in (*tri[i],*tri[j]) if k in free}
        if not stuck:break
        patch=(set(dst[np.isin(src,list(stuck))])|stuck)&free
        relax(v,patch,3,.4)
    tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]
    if hits:
        for p,q in set((parts[i],parts[j]) for i,j in hits):
            i,j=next((i,j) for i,j in hits if parts[i]==p and parts[j]==q)
            print(p,q,tri[i],tri[j],np.round(v[tri[i]].mean(0)))
        print(name,Counter((str(parts[i]),str(parts[j])) for i,j in hits).most_common(8),
              [(tuple(v[tri[i]].mean(0).round().tolist())) for i,j in hits[:2]])
    a,b,c=v[tri].transpose(1,0,2)
    area=np.linalg.norm(np.cross(a-b,a-c),axis=1)*.5
    width=np.ptp(v[list(groups['Sleeve']),0])
    result=dict(intersections=len(hits),min_mm2=round(float(area.min()),5),sleeve_width_mm=round(float(width),1))
    blade=BVHTree.FromPolygons(v,tri[np.isin(tri[:,0],sword)],all_triangles=True)
    for label,idx in [('hand',groups['Hand']|groups['Nail']),('leg',leg),('skirt',groups['Skirt'])]:
        result[label+'_mm']=round(min(blade.find_nearest(v[k])[3] for k in idx if rest[k,0]>0),3)
    if name.startswith('look'):
        points=sorted(face)
        q=v[points]-v[points].mean(0)
        p=rest[points]-rest[points].mean(0)
        u,_,vt=np.linalg.svd(p.T@q)
        result['rigid_mm']=round(float(np.linalg.norm(p@u@vt-q,axis=1).max()),5)
    print(name,result,flush=True)
    return v,result
poses={}
report={}
for name in ['hang','stand','forward','level','overhead','reach','flex','stride']+[
        f'look_{y}_{p}' for y in (60,-60) for p in (0,-35,35)]:
    poses[name],report[name]=pose(name)
np.savez(work/'poses.npz',**poses)
(work/'trial.json').write_text(json.dumps(report,indent=2))
