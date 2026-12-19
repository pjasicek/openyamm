"""Temporary section armature. Discard all controls on exit, including the cloth guides."""
import bpy,sys,json
from math import radians,atan2,cos,sin
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parents[1]
w=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'dru1_astra.blend'))
ob=bpy.data.objects['Druidess']
section=json.loads((w/'sections.json').read_text())
d=np.load(w/'surface.npz')
V,T,G=d['v'],d['tri'],d['tag']
O=Vector((0.,0.,0.))
X,Y,Z=[Vector(a) for a in np.eye(3)]
def rot(axis,angle):return Quaternion(axis,radians(angle))
rig=bpy.data.objects.new('Fit',bpy.data.armatures.new('Sections'))
bpy.context.scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
def part(*labels):return set(np.unique(T[np.isin(G,labels)]).tolist())
def control(name,indices,p=O):
    b=rig.data.edit_bones.new(name)
    b.head=p
    b.tail=b.head+Y*.05
    ob.vertex_groups.new(name=name).add(list(indices),1.,'REPLACE')
def weight(name,i,x):
    if x>0:ob.vertex_groups[name].add([i],float(x),'REPLACE')
def move(name,q=Quaternion(),offset=O):
    b=rig.pose.bones[name]
    b.rotation_quaternion=q
    b.location=offset

hood=set(range(int(T[G=='Hood'].min()),int(T[G=='Roll'].max())+1))
cape=set(np.ravel(section['Cloak']).tolist()+np.ravel(section['returns']).tolist())
panel=set(np.ravel(section['Panel']).tolist())
locks=part('Hair')-set(range(section['head']))
skull=set(range(section['head']))|{i for i in hood if V[i,2]>=1.451}
head=Vector((0,-.01,1.466))
control('Head',skull,head)
control('Base',[])
for i in part('Neck')-skull:
    t=np.clip((V[i,2]-1.395)/.053,0,1)
    weight('Head',i,t)
    weight('Base',i,1-t)
control('Drape',[],head)
outer={r[j] for r in section['Hood'][0][7:] for j in range(4)}
control('Turnback',[],head)
for i in hood-skull:
    t=np.clip((V[i,2]-1.359)/.092,0,1)**1.85
    weight('Head',i,t)
    if i in (section['Hood'][0][-1][0],section['Hood'][1][-1][0],max(hood)-11):
        weight('Turnback',i,1-t)
    elif i in outer:weight('Drape',i,1-t)
    else:weight('Base',i,1-t)
control('Curl',[],head)
for i in locks:
    t=np.clip((V[i,2]-1.339)/.112,0,1)
    t=t**3.25
    weight('Head',i,t)
    u=(1-t)*np.clip((V[i,2]-1.339)/.054,0,1)*np.clip((1.451-V[i,2])/.054,0,1)
    weight('Curl',i,u)
    weight('Base',i,1-t-u)
for k,s in enumerate((1,-1)):
    a=section['arms'][k]
    ids={i for i in part('Arm','Hand','Nail','Bracer','Armlet','Scroll','Gold')
         if s*V[i,0]>.135 and i not in cape}
    root=Vector((s*.15,.006,1.322))
    for j in range(5):control(f'A{s}.{j}',a[j],root)
    ids-=set(i for row in a[:5] for i in row)
    control(f'A{s}.5',ids,root)
    hip=Vector((s*.077,.0,.936))
    knee=Vector((s*.094,-.004,.551))
    control(f'H{s}',[],hip)
    control(f'K{s}',[],knee)
    control(f'Foot{s}',[],Vector((s*.115,.023,.129)))
    for i in part('Leg','Boot','Cuff','Sole','Heel','Stud','Bodice'):
        x,y,z=V[i]
        if x*s<=0 or z>1.015:continue
        thigh=np.clip((1.015-z)/.156,0,1)*np.clip(abs(x)/.048,0,1)
        shin=np.clip((.631-z)/.169,0,1)
        weight(f'H{s}',i,thigh*(1-shin))
        foot=np.clip((.19-z)/.079,0,1)
        weight(f'K{s}',i,shin-foot)
        weight(f'Foot{s}',i,foot)
        weight('Base',i,(1-thigh)*(1-shin))
for j,row in enumerate(zip(*section['Panel'])):control(f'P{j}',row[0]+row[1],Vector((0,-.132,.998)))
for j,row in enumerate(zip(*section['Cloak'])):
    if j:
        control(f'C{j}',[],Vector((0,.12,1.045)))
        control(f'D{j}',[],Vector((0,.12,1.045)))
        for r in row:
            for i in r:
                t=np.clip((abs(V[i,0])-.10)/.05,0,1)
                weight(f'C{j}',i,1-t)
                weight(f'D{j}',i,t)
for group in section['rails']:
    for rail in group:
        for j,i in enumerate(rail[1::2],1):
            t=.14 if j==5 else .5
            weight(f'D{j}',i,1-t)
            weight(f'D{j+1}',i,t)
for rail in section['returns']:
    for k,j in zip(rail,[1,2,3,3,4,4]):
        control(f'Fold{k}',[k])
# Split the collar left and right, so the high side can follow the lifted hood.
for sign in (-1,1):
    control(f'Nape{sign}',[],head)
    control(f'Lip{sign}',[],head)
for row in section['Cloak']:
    for j,i in enumerate(row[0]):
        w0=max(0,min(1,(1-abs(j/10-1))*1.27))
        for sign in (-1,1):
            t=np.clip(.5+sign*(j-10)/15,0,1)
            weight(f'Nape{sign}',i,w0*t)
            weight(f'Lip{sign}',i,(1-w0)*t)
bpy.ops.object.mode_set(mode='OBJECT')
mod=ob.modifiers.new('Fit','ARMATURE')
mod.object=rig
mod.use_deform_preserve_volume=True
report={}
def trial(name,reach=None,yaw=0,pitch=0,legs=((0,0),(0,0))):
    for b in rig.pose.bones:
        b.location=O
        b.rotation_quaternion=Quaternion()
    if reach is not None:
        clavicle={0:0,70:10,150:28}[reach]
        for s in (1,-1):
            # Drop out of the A stance and lift in the sagittal plane, retaining a little abduction.
            elbow=Vector(V[section['arms'][0 if s==1 else 1][12]].mean(0))
            arm=elbow-Vector((s*.15,.006,1.322))
            u=radians(reach)
            target=Vector((s*(.22 if reach else .124),-sin(u),-cos(u))).normalized()
            q=arm.rotation_difference(target)
            clav=rot(Y,-s*clavicle)
            lift=clav@Vector((s*.106,0,0))-Vector((s*.106,0,0))
            delta=lift+Vector((s*(.084 if reach>100 else .044 if reach else .015),-.095 if reach>100 else -.069 if reach else -.006,.008 if reach else 0))
            for j,f in enumerate([.04,.21,.49,.76,.95,1]):
                move(f'A{s}.{j}',Quaternion().slerp(clav,min(1,f*3)).slerp(q,f),f*delta+(1-f)*lift*min(1,f*3))
        for j in range(2,6):
            move(f'D{j}',offset=Vector((0,.040 if reach>100 else .004 if reach else 0,0)))
        if reach:
            for rail in section['returns']:
                for k,amount in zip(rail,[0,0,.8,1,1,1]):
                    move(f'Fold{k}',offset=(Vector((0,.048,.028)) if reach>100 else Vector((0,.009,.009)))*amount)
    for s,(lift,flex) in zip((1,-1),legs):
        q=rot(X,-lift)
        move(f'H{s}',q)
        v=Vector((s*.017,-.004,-.385))
        shin=q@rot(X,flex)
        slide=q@v-v+q@Vector((0,-.013,-.012))*(flex/90)
        move(f'K{s}',shin,slide)
        ankle=Vector((s*.021,.027,-.422))
        move(f'Foot{s}',shin@rot(X,58 if name=='kneel' else 0),slide+shin@ankle-ankle)
    forward=max(0,*[a for a,b in legs])
    back=max(0,*[b-a for a,b in legs])
    for j in range(7):
        move(f'P{j}',rot(X,-forward*min(1.03,.94+j*.1)),Vector((0,-.00028*forward*min(1,j)-max(0,forward-45)*.00068,max(0,forward-45)*.00064)))
    if back:
        for j in range(6,10):
            for key in ('C','D'):
                move(f'{key}{j}',rot(X,min(80,back)*[.73,.99,1.,1.][j-6]),Vector((0,.032,0)))
    if reach==150:
        move('Head',offset=Vector((0,.02,.014)))
    if yaw or pitch:
        q=rot(Z,yaw)@rot(X,pitch)
        # Keep the axis through the upper cervical joint and leave the hood's tail on the nape.
        offset=rot(Z,yaw)@Vector((0,-.00055*pitch-.011,.00110*abs(pitch)+.00045*abs(yaw)))
        if pitch==-35:move('Curl',offset=Vector((0,-.016,0)))
        if yaw>0 and pitch>=0:
            move('Curl',offset=Vector((0,0,.015)))
            offset+=Vector((0,.014 if yaw==60 else 0,.009 if yaw==45 else 0))
        if yaw==60 and pitch==35:move('Drape',offset=Vector((-.005,0,0)))
        if yaw>0 and pitch>0:move('Turnback',offset=Vector((-.005,-.012,0)))
        move('Head',q,offset)

    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([p.co[:] for p in mesh.vertices])
    if name=='kneel':v[:,2]-=v[:,2].min()
    tree=BVHTree.FromPolygons(v,T,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(T[i]).isdisjoint(T[j])]
    groups=Counter('/'.join([G[i],G[j]]) for i,j in hits)
    print(name,len(hits),groups.most_common(10))
    if hits: print('at',[(T[i].tolist(),T[j].tolist(),(v[T[i]].mean(0)*1000).round().astype(int).tolist()) for i,j in hits[:2]])
    result=dict(pairs=len(hits),contacts=groups)
    for label,group in [('head',skull|{i for i in locks if V[i,2]>=1.451}),('tips',{i for i in locks if V[i,2]<1.339}),('belt',set(np.ravel(section['belt'])))]:
        ix=np.array(sorted(group))
        if label=='head':
            a,b=[x[ix]-x[ix].mean(0) for x in (v,V)]
            u,_,vt=np.linalg.svd(a.T@b)
            result['rigid_error_mm']=np.linalg.norm(a@u@vt-b,axis=1).max()*1000
        else:result[label+'_motion_mm']=np.linalg.norm(v[ix]-V[ix]-(v[section['belt'][0][0]]-V[section['belt'][0][0]] if name=='kneel' else 0),axis=1).max()*1000
    if name=='kneel':
        result['knee_floor_mm']=v[list(part('Leg')),2].min()*1000
    if reach is not None:
        elbow=v[section['arms'][0][12]].mean(0)
        vec=elbow-[.15,.006,1.322]-np.array(delta)*[-1,1,1]
        result['clavicle_deg']=clavicle
        result['reach_deg']=np.degrees(atan2(-vec[1],-vec[2]))
    if name in ('step','panel'):
        test=panel if name=='panel' else cape
        limbs=BVHTree.FromPolygons(v,[t for t,g in zip(T,G) if g in ('Leg','Boot','Sole','Heel','Cuff')],all_triangles=True)
        result['layer_mm']=min(limbs.find_nearest(v[k])[3]*1000 for k in test)
    report[name]=result
    np.save(w/(name+'.npy'),v)

for angle in (0,70,150):trial('arms'+str(angle),reach=angle)
trial('lift',legs=((60,0),(0,0)))
trial('knee',legs=((0,90),(0,0)))
trial('kneel',legs=((0,90),(0,90)))
trial('step',legs=((0,0),(-35,0)))
trial('panel',legs=((45,0),(0,0)))
for y in (-45,0,45):
    for p in (-20,0,20):
        if y or p:trial(f'head{y}_{p}',yaw=y,pitch=p)
for y in (-60,0,60):
    for p in (-35,0,35):
        if y or p:trial(f'head{y}_{p}',yaw=y,pitch=p)
(w/'trials.json').write_text(json.dumps(report,indent=2,default=float))
