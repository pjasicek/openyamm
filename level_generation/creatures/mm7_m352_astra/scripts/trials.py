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
bpy.ops.wm.open_mainfile(filepath=str(work/'mm7_m352_astra.blend'))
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
face=set().union(*(groups[tag] for tag in ['Face','Ear','Beard','Lip','Brow','Eye','Forelock']))
fall=groups['Hair']-face
fixed=set(range(section['head']))
for k in range(1,17):
    ids=[i for i in fall if round(np.clip((1512-rest[i,2])/112,0,1)*16)==k and (rest[i,1]>8 or rest[i,2]<1480)]
    fixed.difference_update(ids)
    control(f'locks{k}',ids)
control('head',fixed)
for j,row in enumerate(section['neck'][:-1]):control(f'neck{j}',row)
for s in [1,-1]:
    offset=0 if s==1 else size
    sleeve=section['sleeve']
    first=sleeve[0][0]
    for j in range(5):control(f'cap{s}.{j}',[i+offset for i in sleeve[j]])
    control(f'cuff{s}',range(sleeve[5][0]+offset,sleeve[-1][-1]+1+offset))
    control(f'lower{s}',range(sleeve[-1][-1]+1+offset,first+size+offset))
for j in range(13):
    leg=[i for i in range(section['head'],start) if rest[i,2]<735 and
         i in groups['Trousers']|groups['Shoe']|groups['Sole']|groups['Turn']|groups['Lining']
         and rest[i,0]>0 and round(np.clip((565-rest[i,2])/130,0,1)*12)==j]
    control(f'knee{j}',leg)
bpy.ops.object.mode_set(mode='OBJECT')
ob.modifiers.new('Temporary fit','ARMATURE').object=rig
identity=Quaternion()
zero=Vector()
def turn(name,q,pivot=zero,move=zero):
    if name not in controls:return
    b=rig.pose.bones[name]
    b.rotation_quaternion=q
    b.location=(pivot-q@pivot+move)/1000

def arm(s,direction,bend=0,shift=(0,0,0),aim=None):
    shoulder=Vector((s*181,16,1281))
    elbow=Vector((s*270,22,1053))
    axis=(elbow-shoulder).normalized()
    q=axis.rotation_difference(Vector(direction).normalized())
    delta=Vector(shift)
    elbow2=shoulder+q@(elbow-shoulder)+delta
    fore=q@Quaternion((1,0,0),radians(-bend))
    if aim is not None:
        fore=Vector((s*86,-33,-144)).rotation_difference(Vector(aim)-elbow2)
    for j,f in enumerate([.13,.37,.64,.89,1.]):
        turn(f'cap{s}.{j}',identity.slerp(q,f),shoulder,delta*f)
    turn(f'cuff{s}',q.slerp(fore,1 if bend else .86),elbow,elbow2-elbow)
    turn(f'lower{s}',fore,elbow,elbow2-elbow)
def neck(yaw,pitch):
    origin=Vector((0,-4,1489))
    def rotate(f):
        return Quaternion((0,0,1),radians(yaw*f))@Quaternion((1,0,0),radians(pitch*f))
    lift=Vector((0,-.52*max(0,pitch),9+abs(pitch)*.78+max(0,pitch)*.57))
    turn('head',rotate(1),origin,lift)
    for j,f in enumerate([.71,.36]):turn(f'neck{j}',rotate(f),origin,lift*f)
    for i in range(1,17):
        t=i/16
        f=1-t*t*(3-2*t)
        turn(f'locks{i}',rotate(f),origin,lift*f+Vector((0,10,7))*sin(t*3.14159))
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

def elbow_curve(s,v):
    # A bent sleeve has room on the outside of the elbow and gathers on the inside.
    offset=size if s<0 else 0
    rings=[np.array(row)+offset for row in section['sleeve']]
    sh=Vector((s*181,16,1281))
    pivot=Vector((s*270,22,1053))
    q=(pivot-sh).normalized().rotation_difference(Vector((s*.34,0,-.94)).normalized())
    end=sh+q@(pivot-sh)+Vector((s*36,0,0))
    def frame(angle):
        return q@Quaternion((.921,0,s*.39),radians(-angle))
    axis=Vector((s*.39,0,-.921))
    def curve(t):
        # Integrate the bend so the outside contour stays round.
        result=end-axis*134
        for a in range(t):result+=frame(a+.5)@axis*1.78
        return result
    for j,angle in [(3,6),(4,31),(5,57),(6,76),(7,79),(8,105),(9,105),(10,78),(11,58),(12,42)]:
        row=rings[j]
        center=rest[row].mean(0)
        rot=np.array(frame(angle).to_matrix())
        v[row]=(rest[row]-center)@rot.T+curve(angle)
    # Brass keeps its own shape as the band wraps around the bend.
    brass=np.arange(rings[6][-1]+1,rings[7][0])
    a,b=[rest[rings[j]].mean(0) for j in (5,6)]
    for k in brass:
        t=np.clip((rest[k]-a)@(b-a)/np.dot(b-a,b-a),0,1)
        alpha=57+19*t
        center=curve(int(alpha))+frame(alpha)@axis*(1.78*(alpha%1))
        v[k]=(rest[k]-a-t*(b-a))@np.array(frame(alpha).to_matrix()).T+center
    arm=np.arange(rings[12][-1]+1,rings[12][-1]+1+12*5+32)
    wrist=rest[arm[-16:]].mean(0)
    target=curve(105)+frame(110)@axis*71
    new_hand=np.array(frame(110).to_matrix())
    hand=np.arange(arm[-1]+1,start+offset+size)
    v[hand]=(rest[hand]-wrist)@new_hand.T+target
    for j,(angle,extra) in enumerate([(55,0),(66,0),(80,0),(94,0),(104,11),(108,39),(110,71)]):
        row=np.split(arm,[12,24,36,48,60,76])[j]
        v[row]=(rest[row]-rest[row].mean(0))@np.array(frame(angle).to_matrix()).T+curve(min(105,angle))+frame(angle)@axis*extra

def correct(name,v):
    if name.startswith('look'):
        # Distribute twist through the throat, with the face, beard and ear roots locked.
        flexible=(groups['Neck']-face)-set(section['neck'][-1])
        relax(v,flexible,15,.38)
        # The short under-jaw loops turn with the chin. Blend out below the jaw.
        if name.endswith('_35'):
            head=rig.pose.bones['head'].matrix
            for i in flexible:
                if i>=section['head'] or rest[i,1]>-8:continue
                q=head@Vector(rest[i]/1000)
                v[i]=v[i]*.24+np.array(q)*760
        moving={i for i in fall if rest[i,2]<1518 and rest[i,1]>6}
        relax(v,moving,5,.36)
        return
    if name=='flex':
        knee=[i for i in groups['Trousers'] if rest[i,0]>0 and 407<rest[i,2]<598]
        relax(v,knee,6,.37)
    for side,s in enumerate([1,-1]):
        cap=[i for j in range(5) for i in controls[f'cap{s}.{j}']]
        hole=section['armholes'][side]
        if name=='flex':elbow_curve(s,v)
        if name=='stand':
            # Spread the soft elbow bend through the sleeve.
            relax(v,cap[48:]+section['armholes'][side],3,.23)
        if name=='overhead':
            v[hole,2]+=43
            v[hole,0]+=s*12
            relax(v,[i for i in groups["Tunic"] if s*rest[i,0]>84 and rest[i,2]>1150],4,.31)
            for j in range(4):
                row=controls[f'cap{s}.{j}']
                v[row,2]+=[57,47,30,10][j]
        if name in ('forward','reach'):
            v[hole,1]-=25 if name=='forward' else 39
            v[hole,0]+=s*11
            if name=='reach':
                v[cap,0]+=s*17
                v[cap,1]-=32
                v[hole,0]+=s*12
                # Shorten the hidden elbow return as the sleeve gathers on the forearm.
                offset=side*size
                rows=[np.array(r)+offset for r in section['sleeve']]
                a,b,c=rows[-3:]
                first=np.arange(c[-1]+1,c[-1]+13)
                center=v[a].mean(0)
                v[c]=.5*(v[c]+v[first])
                v[b]=v[b]*.6+center*.4
        if name not in ('stand','hang'):
            relax(v,hole+cap,10 if name=='reach' else 12 if name=='forward' else 5,.36)
            if name=='reach':
                # Spread the compressed axilla over the first three sleeve rings.
                for j,dx in enumerate([8,17,26,22,10]):
                    row=controls[f'cap{s}.{j}']
                    for n,k in enumerate(row):
                        weight=max(0,-cos(2*3.14159265*n/len(row)))**2
                        v[k,0]+=s*dx*weight
                        v[k,2]+=weight*(j-2)*3
                relax(v,cap,3,.27)
        else:
            for j,dx in enumerate([11,22,32,20]):
                row=controls[f'cap{s}.{j}']
                v[row,0]-=s*dx*np.clip((s*v[row,0]-190)/50,0,1)
            relax(v,hole+cap[:48],4,.27)

def pose(name):
    for bone in rig.pose.bones:
        bone.location=zero
        bone.rotation_quaternion=identity
    if name.startswith('look'):
        yaw,pitch=map(int,name.split('_')[1:])
        neck(yaw,pitch)
    else:
        for s in (1,-1):
            if name=='hang':arm(s,(s*.08,0,-1),shift=(s*31,0,0))
            if name=='stand':arm(s,(s*.22,-.03,-1),28,shift=(s*19,0,0))
            if name=='forward':arm(s,(s*.21,-.866,-.5),shift=(s*22,-19,6))
            if name=='level':arm(s,(s,0,0),shift=(s*16,0,15))
            if name=='overhead':arm(s,(s*.21,-.06,1),shift=(s*16,0,72))
            if name=='reach':
                if s==1:arm(s,(-.08,-.64,-.82),shift=(19,-96,-19),aim=(31,-300,907))
                else:arm(s,(.18,-.78,-.60),shift=(11,-119,0),aim=(109,-383,1000))
            if name=='flex':arm(s,(s*.34,0,-.94),110,(s*36,0,0))
        if name=='flex':
            for j in range(13):
                turn(f'knee{j}',Quaternion((1,0,0),radians(100*j/12)),Vector((109,13,500)))
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=1000*np.array([p.co[:] for p in mesh.vertices])
    correct(name,v)
    # Unfold only the small triangles caught in the compressed side of a joint.
    if name.startswith('look') or name in ('reach','stand'):
        free=(groups['Neck']|fall)-face if name.startswith('look') else (groups['Sleeve']|groups['Tunic']|groups['Lining']|groups['Arm'])-groups['Brass']
        for _ in range(12):
            tree=BVHTree.FromPolygons(v,tri,all_triangles=True)
            stuck={k for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j]) for k in (*tri[i],*tri[j]) if k in free}
            if not stuck:break
            patch=(set(dst[np.isin(src,list(stuck))])|stuck)&free
            relax(v,patch,3,.4)
    gap=None
    if name=='reach':
        hand=[i for i in groups['Hand'] if rest[i,0]<0]
        tree=BVHTree.FromPolygons(v,tri[(parts=='Cuff')&(rest[tri[:,0],0]>0)],all_triangles=True)
        gap=min(tree.find_nearest(v[k])[3] for k in hand)
    if name=='stand':
        # Static spacing check against sa0. Bring both ankles under their respective hips.
        v[:,0]-=np.sign(v[:,0])*np.clip((715-v[:,2])/590,0,1)*41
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
    if gap is not None:result['hand_cuff_mm']=gap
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
for name in ['hang','stand','forward','level','overhead','reach','flex']+[
        f'look_{y}_{p}' for y in (60,-60) for p in (0,-35,35)]:
    poses[name],report[name]=pose(name)
np.savez(work/'poses.npz',**poses)
(work/'trial.json').write_text(json.dumps(report,indent=2))
