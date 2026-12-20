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
bpy.ops.wm.open_mainfile(filepath=str(work/'mm7_m342_astra.blend'))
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
size=section['arm_size']
rings=[np.array(r) for r in section['sleeve']]
face=set.union(*(groups[tag] for tag in ['Face','Ear','Lip','Brow','Eye','Lash','Hoop','Pupil','Iris']))
hair=groups['Hair']-face
fixed=set(range(section['head']))
for j in range(1,33):
    ids=[k for k in hair if round(np.clip((1503-rest[k,2])/177,0,1)*32)==j]
    fixed.difference_update(ids)
    control(f'locks{j}',ids)
control('head',fixed)
for j,row in enumerate(section['neck']):control(f'neck{j}',row)
legs=np.arange(*section['legs'])
for s in (1,-1):
    off=0 if s==1 else size
    for j,row in enumerate(rings[:11]):control(f'arm{s}.{j}',row+off)
    control(f'fore{s}',range(rings[11][0]+off,start+off+size))
    leg=legs[rest[legs,0]*s>0]
    control(f'leg{s}',leg[rest[leg,2]>=480])
    control(f'foot{s}',leg[rest[leg,2]<480])
control('knife',range(*section['dagger']))
bpy.ops.object.mode_set(mode='OBJECT')
ob.modifiers.new('Temporary fit','ARMATURE').object=rig
identity=Quaternion()
zero=Vector()
def turn(name,q,pivot=zero,move=zero):
    if name not in controls:return
    b=rig.pose.bones[name]
    b.rotation_quaternion=q
    b.location=(pivot-q@pivot+move)/1000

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


def arm(s,mode):
    shoulder=Vector((s*163,10,1334))
    elbow=Vector((s*274,9,1068))
    axis=(elbow-shoulder).normalized()
    directions={'Standing':(.235,0,-1),'Reach':(.13,-.866,-.5),'Level':(1,0,0),'Overhead':(.25,0,.968),
                'Elbow':(.4,-.14,-1),'Together':(.18,-.46,-1)}
    x,y,z=directions[mode]
    q=axis.rotation_difference(Vector((x*s,y,z)).normalized())
    delta=Vector({'Overhead':(s*46,0,35),'Level':(s*32,0,-5),'Reach':(s*39,-14,0),
                  'Together':(s*44,-8,0),'Elbow':(s*40,0,0)}.get(mode,(s*24,0,0)))
    end=shoulder+q@(elbow-shoulder)+delta
    fore=q.copy()
    if mode=='Elbow':fore=q@Quaternion((.922,0,s*.389),radians(-110))
    if mode=='Together':
        tip=Vector(rest[section['palm']+50+(size if s<0 else 0)])
        fore=(tip-elbow).rotation_difference(Vector((s*119,-260,1060))-end)
    for j,w in enumerate([.045,.22,.52,.78,1,1,1,1,1,1,1]):
        a=identity.slerp(q,w)
        shift=delta*w
        if j>=7:
            t=[.08,.27,.54,.79][j-7]
            a=q.slerp(fore,t)
            turn(f'arm{s}.{j}',a,elbow,end-elbow)
        else:turn(f'arm{s}.{j}',a,shoulder,shift)
    turn(f'fore{s}',fore,elbow,end-elbow)

def look(yaw,pitch):
    pivot=Vector((0,0,1519))
    def rot(f):
        return Quaternion((0,0,1),radians(yaw*f))@Quaternion((1,0,0),radians(pitch*f))
    lift=Vector((0,-.52*max(0,pitch),abs(pitch)*.93+max(0,pitch)*.14))
    turn('head',rot(1),pivot,lift)
    for j,w in enumerate((.84,.5,.16)):turn(f'neck{j}',rot(w),pivot,lift*w)
    for j in range(1,33):
        t=j/32
        w=1-t*t*(3-2*t)
        turn(f'locks{j}',rot(w),pivot,lift*w+Vector((0,26,13))*sin(t*3.14159))

def lift(mode):
    for s in (1,-1):
        hip=Vector((s*73,6,843))
        knee=Vector((s*105,-4,492))
        a=-70 if mode=='Fall' else (-45 if s==1 else 35)
        q=Quaternion((1,0,0),radians(a))
        lower=Quaternion((1,0,0),radians(a+(55 if mode=='Fall' else 0)))
        turn(f'leg{s}',q,hip)
        turn(f'foot{s}',lower,knee,hip+q@(knee-hip)-knee)
    turn('knife',Quaternion((0,-1,0),.15 if mode=='Fall' else .06)@Quaternion((1,0,0),-.24 if mode=='Fall' else -.16),Vector((159,-57,1034)),Vector((14 if mode=='Fall' else 0,0,0)))

def cloth(mode,v):
    # Fitting drapes. Transfer leg swing across the skirt depth, then ease the bend at knee height.
    cloth=set.union(*(groups[tag] for tag in ('Skirt','Lining','Return','Petticoat','Ruffle')))
    k=np.array(sorted(cloth))
    x,y,z=rest[k].T
    t=np.clip((1000-z)/260,0,1)
    if mode=='Step':
        s=np.tanh((y-.48*x)/100)
        spread=np.clip((720-z)/620,0,1)
        v[k,1]+=t*(-.095+(.72-.26*spread)*s)*np.maximum(0,902-z)
        v[k,2]+=t*(.18+.13*s**2-.085*s)*np.maximum(0,843-z)
        v[k,0]*=1-.17*spread
    else:
        theta=np.radians(-70*np.clip((1000-z)/(260+.53*np.minimum(144,np.maximum(y,0))),0,1))
        lower=np.clip((670-z)/350,0,1)
        y=y-22*np.clip(y/120,0,1)*np.exp(-((z-520)/176)**2)*np.isin(k,list(groups["Lining"]))
        bend=theta+np.radians(55*lower)
        v[k,1]=6+352*np.sin(theta)+(y-6)*np.cos(bend)-(z-491)*np.sin(bend)
        v[k,2]=843-352*np.cos(theta)+(y-6)*np.sin(bend)+(z-491)*np.cos(bend)

def crosses(v):
    tree=BVHTree.FromPolygons(v.tolist(),tri.tolist(),all_triangles=True)
    return [(i,j) for i,j in tree.overlap(tree) if i<j and set(tri[i]).isdisjoint(tri[j])]

def trial(mode):
    for bone in rig.pose.bones:
        bone.rotation_quaternion=identity
        bone.location=zero
    if mode in ('Step','Fall'):lift(mode)
    elif mode.startswith('Look'):
        yaw,pitch=map(int,mode.split()[1:])
        look(yaw,pitch)
    else:
        for s in (1,-1):arm(s,mode)
    bpy.context.view_layer.update()
    posed=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    v=np.array([p.co[:] for p in posed.data.vertices])*1000
    if mode in ('Step','Fall'):cloth(mode,v)
    elif mode.startswith('Look'):
        if pitch<0 and yaw:
            # Release the yaw in horizontal sections of the tilted hair so adjacent waves cannot twist through each other.
            k=np.array(sorted(hair))
            w=np.clip((1503-rest[k,2])/177,0,1)
            w=np.round(w*32)/32
            w=1-w*w*(3-2*w)
            f=np.clip((v[k,2]-1360)/124,0,1)
            ang=np.radians(yaw)*(f*f*(3-2*f)-w)
            x,y=v[k,0],v[k,1]
            v[k,0]=x*np.cos(ang)-y*np.sin(ang)
            v[k,1]=x*np.sin(ang)+y*np.cos(ang)+28*np.exp(-((v[k,2]-1398)/54)**2)
        shoulder={i for i in groups['Skin'] if rest[i,2]>1388 and abs(rest[i,0])<80}
        relax(v,set(np.ravel(section['neck']))|hair|shoulder,7,.35)
    else:
        for s in (1,-1):
            off=0 if s==1 else size
            ids=np.r_[section['armhole'][int(s<0)],np.concatenate(rings[:5])+off]
            relax(v,ids,5,.44)
            for j in (2,3,4):
                k=rings[j]+off
                v[k]+=(v[k]-v[k].mean(0))*[.07,.15,.085]
            if mode=='Overhead':
                # Gather the cloth against the arm band, conserving volume across the puff.
                origin=v[rings[6]+off].mean(0)
                axis=v[rings[11]+off].mean(0)-origin
                axis/=np.linalg.norm(axis)
                for j,shorten,spread in [(7,3,1.05),(8,12,1.14),(9,14,1.12),(10,6,1.05)]:
                    k=rings[j]+off
                    radial=v[k]-v[k].mean(0)
                    v[k]+=(spread-1)*radial-axis*(shorten+radial[:,0:1]*s*.09)
            if mode in ('Elbow','Together'):relax(v,np.concatenate(rings[7:11])+off,5,.44)
    hits=crosses(v)
    print(mode,len(hits),Counter(str(parts[a])+'/'+str(parts[b]) for a,b in hits).most_common(10))
    for pair in set((parts[a],parts[b]) for a,b in hits):
        for a,b in hits:
            if pair==(parts[a],parts[b]):
                print(pair[0],pair[1],rest[tri[a]].mean(0).round(),rest[tri[b]].mean(0).round())
                break
    ids=sorted(face)
    a,b,c=np.linalg.svd((rest[ids]-rest[ids].mean(0)).T@(v[ids]-v[ids].mean(0)))
    diff=v[ids]-rest[ids]@(a@c)
    rigid=np.max(np.linalg.norm(diff-diff.mean(0),axis=1))
    rec=dict(crossings=len(hits),head_error_mm=float(rigid))
    if mode=='Together':
        from mathutils.kdtree import KDTree
        hand=sorted(groups['Hand']|groups['Nail'])
        tree=KDTree(len(hand))
        for i in hand:
            if rest[i,0]>0:tree.insert(v[i],i)
        tree.balance()
        rec['hand_gap_mm']=min(tree.find(v[i])[2] for i in hand if rest[i,0]<0)
        print('gap',rec['hand_gap_mm'])
    return v,rec

modes=['Standing','Reach','Level','Overhead','Together','Elbow','Step','Fall']
modes+=['Look %d %d'%(a,b) for a,b in [(60,0),(-60,0),(0,35),(0,-35),(60,35),(-60,35),(60,-35),(-60,-35)]]
data={}
stats={}
for mode in modes:data[mode],stats[mode]=trial(mode)
np.savez(work/'poses.npz',**data)
(work/'trials.json').write_text(json.dumps(stats,indent=2))
