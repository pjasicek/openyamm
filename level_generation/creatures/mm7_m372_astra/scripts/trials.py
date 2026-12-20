"""Disposable section armature, adapted from the druidess. No action datablocks or saved rig."""
import bpy,sys,json
from math import radians,cos,sin,pi
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
import numpy as np
from pathlib import Path
from collections import Counter

P=Path(__file__).resolve().parents[1]
w=P/'work'
bpy.ops.wm.open_mainfile(filepath=str(w/'mm7_m372_astra.blend'))
ob=bpy.data.objects['M372']
section=json.loads((w/'sections.json').read_text())
d=np.load(w/'surface.npz')
V,T,G=d['v'],d['tri'],d['tag']
assert np.max(abs(np.array([p.co[:] for p in ob.data.vertices])*1000-V))<.001
assert not bpy.data.armatures and not ob.data.uv_layers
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
    b.head=p/1000
    b.tail=b.head+Y*.05
    ob.vertex_groups.new(name=name).add(list(indices),1.,'REPLACE')
def weight(name,i,x):
    if x>0:ob.vertex_groups[name].add([i],float(x),'REPLACE')
def move(name,q=Quaternion(),offset=O):
    b=rig.pose.bones[name]
    b.rotation_quaternion=q
    b.location=offset/1000
def clamp(x):return min(1.,max(0.,x))
pivot=Vector((0,-5,1526))
hood=section['hood']
skull=set(range(section['head']))|part('Bead')|{i for i in part('Gold') if V[i,2]>1440}
skull.update(hood[0]+hood[1])
control('Head',skull,pivot)
control('Base',[])
control('Nape',[],pivot)
for i in part('Neck')-skull:
    t=clamp((V[i,2]-1429)/48)
    weight('Head',i,t)
    weight('Base',i,1-t)
for j,r in enumerate(hood[2:],2):
    for k,i in enumerate(r):
        front=(1-cos(k*2*pi/len(r)))/2
        f=clamp((V[i,2]-1418)/116)
        if j<7:f=max(f,(1-(j-1)/7)*front)
        if j>=19:
            outer=hood[{19:6,20:4,21:2}[j]]
            u=V[outer[round(len(outer)*k/len(r))%len(outer)],2]
            f=max(clamp((u-1418)/116),{19:.14,20:.57,21:.86}[j]*front)
        weight('Head',i,f*f)
        weight('Nape',i,2*f*(1-f))
        weight('Base',i,(1-f)**2)
mirror=dict(zip(section['arm'],section['mirror']))
sides=(1,-1)
def side(ids,s):return ids if s==1 else [mirror[i] for i in ids]
def shoulder(s):return Vector((s*157,8,1354))
def elbow(s):return Vector((s*235,20,1168))
def wrist(s):return Vector((s*319,-28,982))
def hip(s):return Vector((s*72,0,935))
def knee(s):return Vector((s*111,-13,541))
for h,s in enumerate(sides):
    for j,r in enumerate(section['upper'][1:],1):
        control(f'Arm{s}.{j}',side(r,s),shoulder(s))
    control(f'Lower{s}',side([i for i in section['arm'] if i>=section['forearm']],s),elbow(s))
    control(f'Hip{s}',[],hip(s))
    control(f'Knee{s}',[],knee(s))
    for i in section['legs'][h]:
        f=clamp((600-V[i,2])/120)
        blend=clamp((880-V[i,2])/125)
        weight('Base',i,1-blend)
        weight(f'Hip{s}',i,blend-f)
        weight(f'Knee{s}',i,f)
control('Front',[])
control('Back',[])
control('Open',[])
for r in section['skirt']+section['lining']:
    for i in r:
        x,y,z=V[i]
        t=clamp((980-z)/585)
        a=clamp(abs(y)/max(1,np.hypot(x,y))/.82)
        weight('Front' if y<0 else 'Back',i,t*a)
        weight('Open',i,t*(1-a))
        weight('Base',i,1-t)
bpy.ops.object.mode_set(mode='OBJECT')
mod=ob.modifiers.new('Fit','ARMATURE')
mod.object=rig
mod.use_deform_preserve_volume=True
report={}

def arms(name,s):
    root,el=shoulder(s),elbow(s)
    first,second=el-root,wrist(s)-el
    side=Vector((s,0,0))
    direction,lift,moveout={
        'hang':((.315,-.27,-1),0,3),'forward':((.21,-.866,-.5),9,15),
        'wide':((1,0,0),14,15),'overhead':((.40,-.34,1),28,31),
        'hips':((.82,.33,-.60),3,5),'elbow':((.42,0,-1),0,16)}[name]
    dest=Vector((direction[0]*s,*direction[1:])).normalized()
    q=first.rotation_difference(dest)
    clav=rot(Y,-s*lift)
    delta=clav@(side*110)-side*110+side*moveout
    if name in ('forward','overhead'):delta.y-=26
    elbow_delta=q@first-first+delta
    for j,f in enumerate((.05,.20,.43,.70,.90,.98,1.),1):
        move(f'Arm{s}.{j}',Quaternion().slerp(clav,min(1,f*3)).slerp(q,f),min(1,f*2)*delta)
    if name=='hips':aim=Vector((s*216,-125,1072))-el-elbow_delta
    elif name=='elbow':aim=rot(dest.cross(-Y),110)@dest
    elif name=='hang':aim=Vector((s*.18,-.34,-1))
    else:aim=dest
    lower=second.rotation_difference(aim)
    pose_data[s]=(dest,aim.normalized(),el+elbow_delta,lower,q)
    move(f'Lower{s}',lower,elbow_delta)

pose_data={}

def drape(v,name,s):
    # Rehang the two fabric layers from the posed elbow ring to a gravity-aligned aperture.
    upper,axis,origin,q,upperQ=pose_data[s]
    down=Vector((s*.32,.18,-1))
    if name=='hang':down=Vector((s*-.18,1,-1))
    if name=='elbow':down=Vector((s*.38,.1,-1))
    if name=='hips':down=Vector((s*1,.1,-.72))
    wide=s*axis.cross(down).normalized()
    low=s*wide.cross(axis)
    normal=(upper+axis).normalized()
    # Parallel transport the section through the elbow bend to avoid a twist in the underarm.
    transverse=normal.rotation_difference(axis).inverted()@wide
    base=upperQ@Vector((s*.92,0,.39))
    angle=base.angle(transverse)
    if base.cross(transverse).dot(normal)<0:angle=-angle
    bend=upper.angle(axis)
    for j in [5,6,7]:
        rail=side(section['upper'][j],s)
        centre=Vector(v[rail].mean(0))
        f=(j-4)/3
        turn=upper.rotation_difference(normal)
        qrot=Quaternion(normal,angle*f)@Quaternion().slerp(turn,f)
        if bend>1.5:
            # Round the inner elbow over three sections, keeping the return above the arm.
            for k,i in enumerate(rail):
                a=k*2*pi/len(rail)
                up=Quaternion().slerp(turn,f)@upper
                u=Quaternion().slerp(turn,f)@(turn.inverted()@transverse)
                b=s*u.cross(up)
                c=origin-upper*(7-j)*37+(axis-upper)*(9*f*f)
                v[i]=c+(u*cos(a)+b*sin(a))*(52-6*f)
        else:
            for k in rail:v[k]=qrot@(Vector(v[k])-centre)+centre
    start=side(section['bell'][0],s)
    # Fit the hidden lining back to the arm just below the point of the elbow.
    # Continue the section roll through the concealed upper forearm.
    for j in range(3):
        r=side([i+14*j for i in range(section['forearm'],section['forearm']+14)],s)
        for k,i in enumerate(r):
            a=2*pi*k/len(r)
            radius=(31,30,26)[j]
            station=origin+axis*((58,110,137) if bend>1.5 else (20,61,125))[j]
            v[i]=station+radius*(wide*cos(a)+low*sin(a))
    last=side(list(range(section['forearm']+42,section['palm'])),s)
    # Distribute axial roll into the forearm, leaving the wrist ring in the hand frame.
    target=Vector(v[last[0]])-Vector(v[last].mean(0))
    twist=wide.angle(target)
    if wide.cross(target).dot(axis)<0:twist=-twist
    for j in (1,2):
        r=side([i+14*j for i in range(section['forearm'],section['forearm']+14)],s)
        centre=Vector(v[r].mean(0))
        for i in r:v[i]=centre+Quaternion(axis,twist*(j/3))@(Vector(v[i])-centre)
    for j,r in enumerate(section['bell'][1:],1):
        frac=(.33,.68,1,1,1,1,1,.52,0)[j-1]
        radius=(1,1,1,.985,.945,.9,.86,.86,.86)[j-1]
        inset=(0,0,0,8,11,8,0,0,0)[j-1]
        for k,i in enumerate(side(r,s)):
            a=2*pi*k/len(r)
            b=sin(a)
            x=cos(a)*(1-.32*b)
            radial=wide*x+low*b
            # The point hangs from the outer corner when the arm is overhead.
            fall=Vector((s*14,9,-363))
            if name=='overhead':fall=Vector((s*238,80,-272))
            if name=='hips':fall=Vector((s*151,28,-339))
            if name=='hang':fall=Vector((s*35,-60,-470))
            fold=(0 if name=='elbow' else 6*cos(4*a+.56)+2*sin(3*a))
            lip=origin+axis*(130+inset)+radial*((84+fold)*radius)+fall*(.5+.5*radius*b)
            j0=k*len(start)/len(r)
            p0=Vector(v[start[int(j0)]])
            p1=Vector(v[start[(int(j0)+1)%len(start)]])
            anchor=p0.lerp(p1,j0%1)
            if j>=7:
                anchor=origin+(wide*cos(a)+low*b)*(38 if bend>1.5 else 47)+axis*(65 if bend>1.5 else 11)
            v[i]=anchor.lerp(lip,frac)+sin(pi*frac)*radial*(9+fold if j<7 else 3)
            if j==8 and bend>1.5:
                v[i]=anchor.lerp(lip,.46)+sin(pi*.46)*radial*2
    # Shoulder height and hip poses use the same fitted wrist and hand mesh.
    if name=='hips':
        palm=side([i for i in section['arm'] if i>=section['palm']],s)
        wristc=Vector(v[palm[:16]].mean(0))
        # The right fingers rest against the raised cord end. The left can turn all the way to the gown.
        curl=rot(Z,8.4 if s<0 else -18)@rot(Y,s*22)
        for i in palm:v[i]=curl@(Vector(v[i])-wristc)+wristc

def settle(v,tension,lining):
    def neighbour(ids,q,n):
        t=np.arange(n)*len(ids)/n
        i=t.astype(int)
        row=q[ids]
        return row[i]+(t-i)[:,None]*(row[(i+1)%len(ids)]-row[i])

    ix=hood[0]+hood[1]
    u,_,vt=np.linalg.svd((V[ix]-V[ix].mean(0)).T@(v[ix]-v[ix].mean(0)))
    for j in [2,3,4,21]:
        r=hood[j]
        f={2:.60,3:.36,4:.16,21:1}[j]
        v[r]+=f*((V[r]-V[ix].mean(0))@(u@vt)+v[ix].mean(0)-v[r])
    # Relax the bias of the outer seam and keep the return under the hood through the turn.
    for _ in range(6):
        q=v.copy()
        for j in [3,4,5,6,7]:
            r=hood[j]
            a=np.asarray(r)
            adj=(q[np.roll(a,1)]+q[np.roll(a,-1)])/2
            mid=(neighbour(hood[j+1],q,len(a))+neighbour(hood[j-1],q,len(a)))/2
            target=.45*adj+.55*mid
            local=tension*(1-.59*np.clip((V[r,2]-1465)/50,0,1))
            v[r]+=local[:,None]*(target-v[r])

    shell=T[np.isin(G,['Veil','Roll'])]
    tree=BVHTree.FromPolygons(v,shell,all_triangles=True)
    for _ in range(4):
        q=v.copy()
        for j in [19,20]:
            r=hood[j]
            a=np.asarray(r)
            mid=(neighbour(hood[j+1],q,len(a))+neighbour(hood[j-1],q,len(a)))/2
            adj=(q[np.roll(a,1)]+q[np.roll(a,-1)])/2
            v[r]+=lining*(.6*mid+.4*adj-v[r])
            for i in r:
                p,n,_,_=tree.find_nearest(v[i])
                gap=(Vector(v[i])-p).dot(n)
                if gap>-14:v[i]-=np.array(n)*(gap+14)

    # Draw the inner fold away from the back of the roll.
    v[hood[21]]+=.075*(v[hood[21]].mean(0)-v[hood[21]])

def pose(name,yaw=0,pitch=0):
    pose_data.clear()
    for b in rig.pose.bones:
        b.location=O
        b.rotation_quaternion=Quaternion()
    if name in ('hang','forward','wide','overhead','hips','elbow'):
        for s in sides:arms(name,s)
    if name in ('stride','knee','hang'):
        for s in sides:
            if name=='hang':
                q=rot(Y,s*3.35)
                bend=0
            elif name=='knee':
                q=rot(X,-32 if s==1 else 0)
                bend=100 if s==1 else 0
            else:
                q=rot(X,-25 if s==1 else 19)
                bend=6
            move(f'Hip{s}',q)
            leg=knee(s)-hip(s)
            move(f'Knee{s}',q@rot(X,bend),q@leg-leg)
        if name=='stride':
            move('Front',offset=Vector((0,-327,93)))
            move('Back',offset=Vector((0,318,90)))
            move('Open',offset=Vector((0,0,75)))
        if name=='knee':
            move('Front',offset=Vector((0,-397,97)))
            move('Back',offset=Vector((0,329,66)))
    if yaw or pitch:
        q=rot(Z,yaw)@rot(X,-pitch)
        rise=max(0,-pitch)*.87
        slide=rot(Z,yaw)@Vector((0,-.08*abs(yaw)-rise*1.82,rise))
        move('Head',q,slide)
        move('Nape',Quaternion().slerp(q,.44),slide*.4)
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([p.co[:] for p in mesh.vertices])*1000
    if name in ('hang','stride'):
        for leg in section['legs']:
            # Bring the standing feet together with the soles flat. Keep toe-off in stride.
            if name=='hang':
                weights=np.clip((291-V[leg,2])/164,0,1)
                v[leg,2]+=weights*(V[leg,2]-v[leg,2])
            else:v[leg,2]-=min(0,v[leg,2].min())*np.clip((455-V[leg,2])/200,0,1)
    for s in pose_data:drape(v,name,s)
    if yaw or pitch:settle(v,.49,.33)
    tree=BVHTree.FromPolygons(v,T,all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(T[i]).isdisjoint(T[j])]
    groups=Counter('/'.join(sorted((G[i],G[j]))) for i,j in hits)
    ix=sorted(skull)
    a,b=[x[ix]-x[ix].mean(0) for x in (v,V)]
    u,_,vt=np.linalg.svd(a.T@b)
    rigid=np.linalg.norm(a@u@vt-b,axis=1).max()
    report[name]=dict(contacts=groups,rigid_error_mm=float(rigid))
    np.save(w/(name+'.npy'),v)
    np.save(w/(name+'_hits.npy'),hits)
    print(name,round(rigid,5),[(k,n) for k,n in groups.items() if not any(t in k for t in ('Gold','Bead','Cord','Necklace'))])
for name in ['hang','forward','wide','overhead','hips','elbow','stride','knee']:pose(name)
for y in (-60,0,60):
    for a in (-35,0,35):
        if y or a:pose(f'look{y}_{a}',y,a)
(w/'trials.json').write_text(json.dumps(report,indent=2))
