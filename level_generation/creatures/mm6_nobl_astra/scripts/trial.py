"""Disposable ROM armature. Operates on a reopened copy. No action or rig is saved."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from mesh import *
from mathutils import Matrix,Quaternion
from mathutils.bvhtree import BVHTree
from check import check_digits
def unit(v):
    return v/np.linalg.norm(v)

def frame(t,z):
    x=unit(np.cross(t,z))
    return np.array([x,np.cross(z,x),z]).T

W=P/'work'
s=json.loads((W/'sections.json').read_text())
data=np.load(W/'surface.npz')
rest=data['v'].astype(float)
tri,tags=data['tri'],data['tags']
bpy.ops.wm.open_mainfile(filepath=str(W/'nobl_astra.blend'))
ob=bpy.context.active_object
paths=s['paths']
report={}
report['separated']=check_digits(ob.data,[(p[int(k%5!=0)],p[-1]) for k,p in enumerate(paths)])
report['lengths']=[float(np.linalg.norm(np.diff(rest[p].mean(1),axis=0),axis=1).sum()) for p in paths]
wrist=rest[s['sleeve'][-1]].mean(0)
basis=np.array(s['basis']).T
flip=np.array([-1,1,1])
B=basis*flip[:,None]
wrist=wrist*flip
blade=np.load(W/'sword.npz')
right=np.unique(tri[(tags=='Hand')&(rest[tri[:,0],0]<0)])
local=(rest-wrist)@B
t=tri[np.isin(tri,right).all(1)]
origin=np.array([-21.,-27.51,98])
# x is the leading edge, Y exits the closed hand at the thumb.
socket=np.array([[0,-1,0],[0,0,1],[1,0,0]])
def collisions(v,t,labels):
    tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and set(t[i]).isdisjoint(t[j])]
    if hits:
        pairs=Counter((str(labels[i]),str(labels[j])) for i,j in hits)
        print('contacts',pairs)
        for pair in list(pairs)[:7]:
            loc=np.array([v[t[i]].mean(0) for i,j in hits if (labels[i],labels[j])==pair])
            print(pair,loc.min(0).round(),loc.max(0).round())
    return len(hits)

def apply(name,controls,prop=None):
    rig=bpy.data.objects.new('Fit',bpy.data.armatures.new('Sections'))
    bpy.context.scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode='EDIT')
    transforms={}
    for ids,q,src,dst in controls:
        if len(ids)==0:continue
        bone=rig.data.edit_bones.new('Trial')
        bone.head=(0,0,0)
        bone.tail=(0,.01,0)
        ob.vertex_groups.new(name=bone.name).add(list(map(int,ids)),1.,'REPLACE')
        matrix=Matrix(q).to_4x4()
        matrix.translation=Vector((np.asarray(dst)-np.asarray(q)@src)/1000)
        transforms[bone.name]=matrix
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.modifiers.new('Test','ARMATURE').object=rig
    for b,m in transforms.items():rig.pose.bones[b].matrix=m
    bpy.context.view_layer.update()
    mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.array([p.co[:] for p in mesh.vertices])*1000
    n=np.array([c.vector[:] for c in mesh.corner_normals])[[a.loops[:] for a in mesh.loop_triangles]]
    T=np.array([a.vertices[:] for a in mesh.loop_triangles])
    assert len(T)==len(tri)
    ob.modifiers.clear()
    ob.vertex_groups.clear()
    bpy.data.objects.remove(rig,do_unlink=True)
    bpy.context.view_layer.objects.active=ob
    args=dict(v=v,tri=T,n=n,tone=data['tone'],tags=tags)
    if prop:
        o,R=prop
        args=dict(v=np.vstack((v,blade['v']@R.T+o)),tri=np.vstack((T,blade['tri']+len(v))),
                  n=np.concatenate((n,blade['n']@R.T)),tone=np.r_[data['tone'],blade['tone']],
                  tags=np.concatenate((tags,np.full(len(blade['tri']),'Sword'))))
    print(name,flush=True)
    hits=collisions(args['v'],args['tri'],args['tags'])
    a,b,c=v[T].transpose(1,0,2)
    report[name]=dict(intersections=hits,min_area_mm2=float(np.linalg.norm(np.cross(a-b,a-c),axis=1).min()/2))
    if name=='kneel':
        v[:,2]-=v[:,2].min()
        report[name]['knee_mm']=[round(float(v[(np.sign(v[:,0])==side)&(v[:,1]<130),2].min()),3) for side in (-1,1)]
    np.savez(W/f'{name}.npz',**args)
    return v

def grip():
    controls=[]
    for i,rows in enumerate(paths[5:]):
        p=local[rows]
        centre=p.mean(1)
        if i==0:
            dst=np.array([[-48,-20,52],[-49,-35,56],[-48,-48,63],[-45,-58,72],
                          [-36,-65,86],[-23,-65,96],[-17,-64,100],[-12,-61,103]],float)
            for j,row in enumerate(rows):
                d=unit(np.gradient(dst,axis=0)[j])
                src=unit(np.gradient(centre,axis=0)[j])
                axis=unit(np.cross(src,d))
                a=1.6*min(1,j/5)**1.35
                spin=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])
                R=frame(axis,d)@spin@frame(axis,src).T
                controls.append((row,B@R@B.T,rest[row].mean(0),wrist+B@dst[j]))
        else:
            for j,row in enumerate(rows[1:],1):
                axis=unit(p[j,3]-p[j,7])
                dorsal=unit(p[j,1]-p[j,5])
                source=frame(dorsal,unit(np.cross(axis,dorsal)))
                angle=radians([0,39,80,107,159,212,241,266][j]+[0,-2,2,0,-12][i])
                c,g=cos(angle),sin(angle)
                R=np.array([[1.,0,0],[0,c,-g],[0,g,c]])@source.T
                extent=((centre[j]-p[j])@source[:,1]).max()
                r=13+max(7.7,extent)+[0,.91,.8,1.1,2.38,2.73,.46,.1][j]
                if i==4 and j==1:r+=1.3
                if i==3 and j==1:r+=.34
                step=[0,19.12,19.84,18.48,16.72,15.35,14.86,14.56][j]
                dst=np.array([step*(i-2.5)+(.24 if j==1 and i==3 else 0)-((0.83 if j==1 else 1.2) if i==4 else 0),origin[1]+r*c,origin[2]+r*g])
                controls.append((row,B@R@B.T,rest[row].mean(0),wrist+B@dst))
    prop=(wrist+B@origin,B@socket)
    v=apply('fist',controls,prop)
    p=(v-wrist)@B
    labels=np.full(len(t),'palm')
    for j,path in enumerate(paths[5:]):labels[np.isin(t,path[1:]).any(1)]=str(j)
    T=np.vstack((t,blade['tri']+len(v)))
    q=np.vstack((p,blade['v']@socket.T+origin))
    collisions(q,T,np.concatenate((labels,np.full(len(blade['tri']),'sword'))))
    bvh=BVHTree.FromPolygons(q.tolist(),T[len(t):].tolist(),all_triangles=True)
    contact={}
    for name in np.unique(labels):
        ids=np.unique(t[labels==name])
        gap=min(bvh.find_nearest(p[k])[3] for k in ids)
        hand=BVHTree.FromPolygons(p.tolist(),t[labels==name].tolist(),all_triangles=True)
        gap=min(gap,min(hand.find_nearest(k)[3] for k in q[len(p):]))
        contact[{'0':'thumb','1':'index','2':'middle','3':'ring','4':'little'}.get(name,str(name))]=round(gap,3)
        print(name,round(gap,2),end=' ')
    print()
    gaps=[]
    for row in list(zip(*paths[6:]))[1:6]:
        gaps.append([round(float(p[b,0].min()-p[a,0].max()),2) for a,b in zip(row,row[1:])])
    report['grip']=dict(lateral_gaps_mm=gaps,axis=origin.tolist(),vertex_surface_gaps_mm=contact)
    print('gaps',gaps)
    return v,prop
fist,prop=grip()
identity=np.eye(3)
def rot(axis,angle):
    return np.array(Matrix.Rotation(radians(angle),3,axis))
def swing(a,b):
    return np.array(Vector(a).rotation_difference(Vector(b)).to_matrix())

head=json.loads((W/'mesh.json').read_text())['head_end']
def look(yaw,pitch):
    pivot=np.array([0,31,1480])
    R=rot('Z',yaw)@rot('X',pitch)
    lift=np.array([0,0,abs(pitch)*(1.23 if pitch>0 else 1.06)+4])
    controls=[(range(head),R,pivot,pivot+lift)]
    # Let the rim yield under the low side of the jaw or hair.
    for i in range(*s['collar']):
        dz=min(0,(rot('Z',-yaw)@(rest[i]-pivot))[1]*pitch/260.)
        controls.append(([i],np.eye(3),rest[i],rest[i]+[0,0,dz]))
    for j,row in enumerate(s['throat']):
        f=[.93,.84,.76,0][j]
        controls.append((row,rot('Z',yaw*f)@rot('X',pitch*f),pivot,pivot+lift*f))
    v=apply('look_%s_%s'%(yaw,pitch),controls)
    assert np.abs((rest[:head]-pivot)@R.T+pivot+lift-v[:head]).max()<.01

def bend(name):
    controls=[]
    if name=='bow':
        pivot=np.array([0,-131,1120])
        R=rot('X',70)
        use=np.r_[np.arange(s['chest'][4][-1]+1),np.arange(*s['shoulders']),np.arange(*s['collar']),
                  np.arange(*s['clasp']),np.arange(*s['back']),np.arange(s['arms'],len(rest))]
        controls.append((use,R,pivot,pivot))
        for row,ang in zip(s['chest'][5:7],[47,20]):
            controls.append((row,rot('X',ang),pivot,pivot))
    else:
        both=name=='kneel'
        first,n=s['legs']
        for side in ([1,-1] if both else [-1]):
            base=first if side==1 else first+n-4
            ids=np.arange(base+4,base+n)
            knee=np.array([150*side,54,495])
            R=rot('X',100 if not both else 104)
            for j,row in enumerate(s['leg'][:7]):
                angle=[0,0,2,12,24,44,74][j]
                r=[k+base-first for k in row]
                ids=np.setdiff1d(ids,r)
                controls.append((r,rot('X',angle),knee,knee))
            controls.append((ids,R,knee,knee))
        # Lift the loose hems away from the boot and carry the scabbard out to the side.
        for j,(row,r) in enumerate(zip(s['cape'],s['cape_inside'])):
            pivot=np.array([0,217,875])
            controls.append((row+r,rot('X',[0,0,0,6,36,64,78][j]),pivot,pivot))
        if both:
            pivot=np.array([192,-25,1010])
            controls.append((range(*s['sheath']),rot('Y',-55),pivot,pivot+[12,0,0]))
    v=apply(name,controls)
    if name!='bow':
        for side in ([1,-1] if both else [-1]):
            base=first if side==1 else first+n-4
            plate=np.arange(s['leg'][-1][-1]+1+base-first,base+n)
            assert np.max(np.abs(np.linalg.norm(np.diff(v[plate],axis=0),axis=1)-np.linalg.norm(np.diff(rest[plate],axis=0),axis=1)))<.005

def arm(name):
    controls=[]
    qprop=None
    for side in ([-1,1] if name=='stand' else [-1]):
        sleeve=s['sleeve'] if side==1 else s['other']
        shoulder=np.array([side*177,15,1375])
        elbow=rest[sleeve[5]].mean(0)
        base=rest[sleeve[-1]].mean(0)
        if name=='out':
            upper=np.array([-1,-.12,.03])
            lower=np.array([-.96,-.31,.04])
        elif name=='across':
            upper=np.array([-.05,-1,-.21])
            lower=np.array([.92,-.42,.09])
        elif name=='elbow':
            upper=unit(elbow-shoulder)
            lower=np.array(Matrix.Rotation(radians(-110),3,Vector(np.cross(upper,[0,1,0])).normalized()))@upper
        else:
            upper=np.array([side*.36,-.15,-1])
            lower=np.array([side*.19,-.43,-1])
        upper,lower=map(unit,(upper,lower))
        A=swing(elbow-shoulder,upper)
        C=swing(base-elbow,lower)
        dst=shoulder+A@(elbow-shoulder)
        if name=='across':dst+=np.array([-48,-35,-6])
        if name=='elbow':dst+=np.array([-28,-12,-32])
        hand=dst+C@(base-elbow)
        if name=='stand':
            edge=unit(np.array([.17,-.94,-.405]))
            fwd=unit(lower-lower.dot(edge)*edge)
            cross=-edge
            D=np.array([cross,np.cross(cross,fwd),fwd]).T@B.T
            if side==1:D=flip[:,None]*D*flip[None,:]
            # Keep the gauntlet on the forearm. Turn the wrist below the cuff.
            forearm=unit(D@(base-rest[sleeve[8]].mean(0)))
            E=swing(forearm,unit(.26*forearm+.74*lower))@D
            if side==1:D=E
            band=rest[sleeve[13]].mean(0)
            shift=hand+(D-E)@(band-base)
        else:
            D=C
        for j,row in enumerate(sleeve[:8]):
            c=rest[row].mean(0)
            a=[.2,.69,.97,1,1,1,1,1][j]
            b=[0,0,0,.03,.19,.52,.82,1][j]
            Q=Quaternion().slerp(Matrix(A).to_quaternion(),a).slerp(Matrix(C).to_quaternion(),b)
            if name=='stand':Q=Q.slerp(Matrix(E).to_quaternion(),[0,.05,.22,.38,.54,.71,.87,1][j])
            target=(shoulder+np.array(Quaternion().slerp(Matrix(A).to_quaternion(),a).to_matrix())@(c-shoulder))*(1-b)+(dst+C@(c-elbow))*b
            if name=='stand' and j==7:
                target=shift+E@(c-base)
            if name=='stand' and j<7:
                t=[0,0,.04,.14,.24,.41,.62][j]
                target=target*(1-t)+(shift+E@(c-base))*t
                target[0]+=side*[4,9,10,7,5,3,1][j]
            if name in ('out','across'):
                target[2]+=[14,12,6,0,0,0,0,0][j]
            if name=='elbow':
                target+=np.array([-15,-38,0])*max(0,(j-4)/3)
            if name=='across':
                target+=np.array([-48,-35,-6])*(1-b)*a
            controls.append((row,np.array(Q.to_matrix()),c,target))
        if name=='elbow':hand+=np.array([-15,-38,0])
        end=s['other'][0][0] if side==1 else len(rest)
        if name=='stand':
            controls.append((range(sleeve[8][0],sleeve[13][0]),E,base,shift))
            controls.append((range(sleeve[13][0],end),D,base,hand))
        else:
            controls.append((range(sleeve[8][0],end),D,base,hand))
        if side==-1:
            o,M=prop
            qprop=(hand+D@(o-base),D@M)
        if name!='elbow':
            # Spread the shoulder lift over mantle and cord together.
            inner={i:b[round(k*(len(b)-1)/(len(a)-1))] for a,b in zip(s['mantle_in'],s['mantle']) for k,i in enumerate(a)}
            for k in range(*s['shoulders']):
                x,y,z=rest[k]
                f=np.clip((x*side-90)/190,0,1)
                if f==0:continue
                if name=='across':
                    lift=1.16*max(0,-x-90)*np.clip((126-y)/182,0,1)
                    delta=[-8*f,0,lift]
                elif name=='out':
                    t=np.clip((x*side-61)/224,0,1)
                    delta=[side*35*f,0,(177-.62*max(0,z-1290))*t*t*(3-2*t)]
                else:delta=[side*4*f,-2*f,5*f]
                controls.append(([k],identity,rest[k],rest[k]+delta))
    apply(name,controls,qprop)
if 'grip' not in sys.argv:
    for k in right:ob.data.vertices[k].co=Vector(fist[k])/1000
    for name in ['out','across','elbow','stand']:arm(name)
    for k in right:ob.data.vertices[k].co=Vector(rest[k])/1000
    for yaw in (-60,60):
        for pitch in (-35,0,35):look(yaw,pitch)
    for name in ['knee','kneel','bow']:bend(name)

(W/'trial.json').write_text(json.dumps(report,indent=2))
