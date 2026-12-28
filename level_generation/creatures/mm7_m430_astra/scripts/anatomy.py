"""Fit exposed regions of the CC0 MPFB body. Lengths in mm until the Blender conversion."""
from pathlib import Path
import bpy, bmesh, json
import numpy as np
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parents[1]
src=P.parent/'mm7_m422_opus/work'
base=np.load(src/'body.npz')
V=base['v']*1000
F=base['f']
W=base['w']
groups=list(base['names'])
J={k:np.array(v)*1000 for k,v in json.loads((src/'body_joints.json').read_text()).items()}
def weight(k):return W[:,groups.index(k)]
def unit(v):return v/np.linalg.norm(v)
def ease(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
def gauss(d,r):return np.exp(-(d/r)**2)
def frame(direction,across):
    t=unit(direction);z=unit(np.cross(t,across))
    return np.stack((t,np.cross(z,t),z))
def clean(obj,iterations):
    me=obj.data
    bm=bmesh.new();bm.from_mesh(me)
    # A buried mouth bag or eye lining has no place inside the closed skin.
    left=set(bm.verts)
    while left:
        seed=left.pop();seen={seed};q=[seed]
        while q:
            v=q.pop()
            for e in v.link_edges:
                u=e.other_vert(v)
                if u not in seen:
                    left.discard(u);q.append(u);seen.add(u)
        if len(seen)<len(bm.verts)*.5:bmesh.ops.delete(bm,geom=list(seen),context='VERTS')
    assert all(e.is_manifold for e in bm.edges)
    for i in range(iterations):bmesh.ops.smooth_vert(bm,verts=bm.verts[:],factor=.56,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free();me.update()
def piece(name,xyz,sel,size):
    faces=F[sel[F].all(1)]
    ids,t=np.unique(faces.ravel(),return_inverse=True)
    me=bpy.data.meshes.new(name)
    me.from_pydata(xyz[ids]*.001,[],t.reshape(-1,3))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active=o
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary],sides=0)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me);bm.free()
    me.remesh_voxel_size=size*.001
    me.use_remesh_preserve_volume=False
    bpy.ops.object.voxel_remesh()
    clean(o,6)
    return o,ids
def coords(me):return np.array([v.co[:] for v in me.vertices])*1000
def setco(me,v):
    me.vertices.foreach_set('co',(v*.001).astype('f4').ravel());me.update()
def curves(p):
    x,y,z=p.T;u=abs(x)
    orbit=np.hypot((u-30)/19.5,(z-1657-.074*(u-30))/17)
    nose=np.hypot(u/(12-.22*np.clip(z-1613,-16,16)),(z-1613-4*gauss(u,3))/16.5)
    mouth=z-1576+.0022*u*u-.6*gauss(u-9,6)
    return orbit,nose,mouth

def detail(p):
    # Fine furrows and branching temple veins stay on the bake mesh.
    x,y,z=p.T;u=abs(x)
    d=np.zeros_like(z)
    for i,h in enumerate([1690,1701,1713,1726]):
        t=z-h-5*gauss(u-30,18)-1.5*np.cos(.12*x+i*.85)-.62*np.sin(.26*x+i)
        d+=(2.3*gauss(t,1.8)-1.3*gauss(t-3,2.4))*ease(76-i*5,25,u)
    d+=2.6*gauss(u-6+.11*(z-1674),2)*gauss(z-1674,13)
    for i in range(3):
        q=y+45-17*i+9*np.sin(z*.054+i)+4*np.cos(.144*z+i)
        v=gauss(z-1682,42)*ease(64,82,u)
        x+=np.sign(x)*v*(1.9*gauss(q,2.3)+1.4*gauss(q+.37*(z-1660),1.9)-gauss(q+4,2))
        d+=gauss(z-1650+i*5-(u-54)*(.25-i*.18),1.4)*gauss(u-60,11)*1.6
    y+=d*ease(-46,-88,y)

def face(o):
    me=o.data;p=coords(me);x,y,z=p.T;u=abs(x)
    orbit,nose,mouth=curves(p)
    front=ease(-40,-83,y)*ease(89,62,u)
    # Strong zygomatic arch over the sunken cheek. Broad bony ridge above the orbit.
    d=18*gauss(u-50,16)*gauss(z-1588,27)-13*gauss(u-55,18)*gauss(z-1623-.14*u,12)
    d+=9*gauss(u-71,15)*gauss(z-1661,21)-13*gauss(u-31,34)*gauss(z-1678-.06*u,10)
    d+=34*ease(1.05,.46,orbit)-4.5*gauss(orbit-1.11,.16)
    d+=27*ease(1.03,.54,nose)-3*gauss(nose-1.09,.19)-7*gauss(u,9)*gauss(z-1637,22)
    d+=ease(44,30,u)*(4.3*gauss(mouth,1.8)-2.9*gauss(abs(mouth)-3.4,2.2))
    d+=3*gauss(u-39,4)*gauss(mouth,5)+4*gauss(z-1556,4)*gauss(x,30)
    d+=3*gauss(u-26+.52*(z-1594),3.7)*gauss(z-1594,21)
    d-=4*gauss(z-1576,23)*gauss(u,39)+14*gauss(z-1540,13)*gauss(u,28)
    # Sternomastoid, clavicle and four ribs raised in the same skin, including the sternum hollow.
    frontneck=ease(-15,-62,y)
    neck=(u-14-.35*(z-1430))
    h=-9*gauss(neck,8)*gauss(z-1476,58)+5*gauss(neck-11,6)*gauss(z-1465,38)
    h+=-5*gauss(x,11)*gauss(z-1486,7)+4*gauss(x,9)*gauss(z-1416,31)
    for i in range(5):
        a=z-(1428-25*i)-.20*u-2*np.sin(.049*u+1.3*i)
        h+=(-gauss(a,6.1)*(12 if i==0 else 8)+3*gauss(a+9,4))*ease(2,15,u)*ease(113,64,u)
    p[:,1]+=d*front*ease(1498,1532,z)+h*frontneck
    p[:,0]*=1+.12*gauss(z-1550,36)*ease(30,-58,y)+.03*gauss(z-1623,20)
    p[:,1]-=ease(1440,1540,z)*(38+12*gauss(z-1543,54))
    p[:,2]-=ease(1480,1524,z)*ease(1670,1540,z)*19
    setco(me,p)
def upper():
    v=V.copy();x,y,z=v.T
    sel=(z>1204)&(abs(x)<141)
    # MPFB underlying cheek, mandible, ears and brow. Close its expression and recessed bags
    # onto a common front surface prior to carving the empty orbits and nasal opening.
    u=abs(x)
    # The donor has an open mouth and eyes. Cut at the guard loops before filling,
    # leaving the cheek and mandible on the outside and discarding the mouth bag.
    rings=json.loads((src.parent/'scripts/face_ids.json').read_text())
    for i in rings['half']+rings['q']+rings['R1']+rings['R2']:
        sel[i]=False
        sel[np.argmin(np.sum((V-V[i]*[-1,1,1])**2,1))]=False
    around=[set() for _ in V]
    for i,j,k in F[sel[F].all(1)]:
        around[i].update((j,k));around[j].update((i,k));around[k].update((i,j))
    active=[z.argmax()];sel[:]=False
    while active:
        a=active.pop()
        if not sel[a]:
            sel[a]=True;active.extend(around[a])
    z[:]=np.interp(z,[1200,1310,1407,1459,1490,1543,1661],[1275,1413,1519,1562,1601,1653,1770])
    x*=np.interp(z,[1300,1450,1510,1565,1630,1700],[.90,.92,.89,1.04,1.15,1.26])
    y+=np.interp(z,[1300,1410,1500,1560,1650,1770],[-13,-15,6,25,32,28])
    # Thin the throat and move the larynx toward the V.
    y-=gauss(z-1437,38)*ease(5,-57,y)*8
    alpha=ease(1518,1548,z)*ease(1695,1660,z)*ease(72,52,u)*ease(-25,-75,y)
    plane=-127+.0054*x*x+4*gauss(z-1654,18)-3*gauss(u,13)*gauss(z-1604,29)
    y+=.90*alpha*(plane-y)
    y+=ease(19,96,u)*ease(1480,1370,z)*ease(-36,-90,y)*22
    y+=ease(1382,1300,z)*ease(-45,-88,y)*23
    o,ids=piece('Head and chest',v,sel,1.95)
    face(o)
    def label(p):
        x,y,z=p.T;u=abs(x)
        stage=p.copy()
        stage[:,2]=np.interp(z,[1461,1505,1521,1651,1670,1800],[1461,1524,1540,1661,1670,1800])
        stage[:,2]+=19*ease(1480,1524,stage[:,2])*ease(1670,1540,stage[:,2])-(stage[:,2]-z)
        stage[:,0]/=1+.12*gauss(stage[:,2]-1550,36)*ease(30,-58,y+43)+.03*gauss(stage[:,2]-1623,20)
        orb,nose,lip=curves(stage)
        return np.select([(orb<1)&(y<-92),(nose<1)&(y<-105),
                          (abs(lip)<1.65)&(u<39)&(y<-106),(abs(lip)<5.2)&(u<40)&(y<-106),
                          (u>80)&(z>1550)&(z<1655)&(y>-59),
                          (z>1519)&((y<-130)|(z>1544)),
                          (z>1436)&(abs(u-14-.35*(z-1430))<10)&(y<-31),
                          (z<1444)&(y<-67)],['Socket','Nose','Mouth','Lips','Ear','Skull','Tendon','Ribs'],'Throat')
    return o,label
def hand(side):
    sign=1 if side=='L' else -1
    right=side=='R'
    suf='.'+side
    wrist=J['wrist'+suf][0];elbow=J['lowerarm01'+suf][0]
    knuckles=np.stack([J[f'finger{i}-1'+suf][0] for i in range(2,6)])
    a=knuckles.mean(0)-wrist;across=knuckles[0]-knuckles[-1]
    srcframe=frame(a,across)
    pos=np.array([sign*171,-253,1093.])
    center=pos+[0,-86,0]
    axis=np.array([0,0,1.]) if right else np.array([-1.,0,0])
    fore=unit(wrist-elbow)
    sel=(V[:,0]*sign>282)&((V-wrist)@fore>-177)
    baseLocal=(V-wrist)@srcframe.T
    t=baseLocal[:,0]/np.linalg.norm(a)
    k=ease(-26,12,baseLocal[:,0])[:,None]
    arm=(V-wrist)@frame(fore,across).T@frame([0,-1.,0],axis)*[.84,1.,.87]
    palm=pos+baseLocal@[[-.27 if right else 0,-.71,-.25 if not right else 0],axis*(.88 if right else 1.08),[-.78,0,0] if right else [0,0,-.80]]
    palm=pos+arm*(1-k)+(palm-pos)*k
    unmixed=palm.copy()
    skin={}
    targets=[]
    for i in range(5):
        if i==0:
            dst=pos+np.array([(4,-29,18),(22,-57,37),(24,-91,47),(8,-123,29)] if right else [(-21,-27,-6),(-58,-53,-21),(-80,-79,-58),(-76,-93,-94)])
        elif right:
            z=36-(i-1)*23
            dst=center+np.array([(-33,4,z),(-19,-24,z),(14,-25,z+1),(25,1+(5-i)*2,z+2)])
        else:
            dx=(i-2.5)*27
            end=146-[11,0,7,28][i-1]
            dst=pos+np.array([(dx,-88,-26),(dx*1.14,-121,-62),(dx*1.38,-141,-end+29),(dx*1.62,-136,-end)])
        targets.append(dst)
        for j in range(3):
            key=f'finger{i+1}-{j+1}'+suf
            w=weight(key)
            a,b=J[key]
            along=srcframe[2] if i==0 else across
            normal=(-np.array([1.,0,0]) if right else np.array([0,0,1.])) if i==0 else axis
            old=frame(b-a,along);new=frame(dst[j+1]-dst[j],normal)
            scale=np.linalg.norm(dst[j+1]-dst[j])/np.linalg.norm(b-a)
            uvw=(V-a)@old.T
            shaft=np.clip(uvw[:,0]/np.linalg.norm(b-a),0,1)
            joint=np.maximum(gauss(shaft,.23),gauss(shaft-1,.24) if j<2 else .58)
            uvw[:,1:]*=((.85 if not i else .80)+.34*joint[:,None])
            uvw[:,0]*=scale
            moved=uvw@new+dst[j]
            palm+=w[:,None]*(moved-unmixed)
            skin[key]=w
    def grip(p):
        if not right:return
        x,y,z=(p-center).T;r=np.hypot(x,y)
        band=ease(75,53,abs(z))*ease(48,20,r)
        d=np.maximum(0,16.8-r)*band
        p[:,:2]+=np.c_[x,y]*(d/np.maximum(r,.01))[:,None]
    grip(palm)
    o,ids=piece(side+' hand',palm,sel,1.42)
    me=o.data;p=coords(me)
    # Deepen the spaces between the tendons on the back of the hand.
    local=(p-pos)@frame([0,-1.,0],axis).T
    t,u,b=local.T
    b=-b if not right else b
    d=(2.55*np.cos(.236*u-.005*t+.4)-1.0*np.sin(.47*u))*gauss(t-49,34)*ease(1,14,b)
    p+=d[:,None]*([-1,0,0] if right else [0,0,1])
    grip(p)
    setco(me,p)
    tree=KDTree(len(ids))
    for ix in ids:tree.insert(palm[ix],int(ix))
    tree.balance()
    def nearest(p):return np.asarray([tree.find(x)[1] for x in p])
    def label(p):
        near=nearest(p)
        fg=sum(w[near] for w in skin.values())
        return np.select([weight('fingernails')[near]>.35,fg>.45,p[:,1]>-235],[side+'Nail',side+'Digit',side+'Wrist'],side+'Palm')
    return o,label,nearest,skin,targets,grip
def detailed(o,label,target):
    # Store the actual high mesh used for reduction and, after review, for baking.
    me=o.data;me.calc_loop_triangles()
    v=coords(me);f=np.array([t.vertices[:] for t in me.loop_triangles])
    print(o.name,len(v),'points',len(f),'triangles')
    if o.name=='Head and chest':detail(v)
    else:v[:,1]+=61*ease(-192,-86,v[:,1])
    np.savez_compressed(P/f'work/{o.name}.npz',v=v.astype('f4'),f=f.astype('i4'))
    bpy.context.view_layer.objects.active=o
    m=o.modifiers.new('game','DECIMATE');m.ratio=target/len(f);m.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=m.name)
    clean(o,0)
    v=coords(me);f=np.array([p.vertices[:] for p in me.polygons])
    assert f.shape[1]==3
    return v,f,label(v[f].mean(1)).tolist()
def lip_loops(v,f,m,label):
    # Rebuild the strip between nose and chin with continuous edges on both lips.
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    x,y,z=v.T
    drop=(y<-137)&(abs(x)<43)&(abs(z-1558)<12)
    patch=drop[f].any(1)
    edges=set()
    for tri in f[patch]:
        for a,b in zip(tri,np.roll(tri,1)):
            if (b,a) in edges:edges.remove((b,a))
            else:edges.add((a,b))
    ids=sorted({i for e in edges for i in e})
    remap={k:i for i,k in enumerate(ids)}
    rim=[(remap[a],remap[b]) for a,b in edges]
    grid=[]
    for dz,offset in [(-4,-2),(-.94,1.8),(.94,1.8),(4,-2)]:
        row=[]
        for x in [-37,-26,-13,0,13,26,37]:
            row.append(len(ids))
            ids.append(len(v))
            v=np.vstack([v,[x,-179+.005*x*x+offset,1558+dz*(1-.00026*x*x)-.0022*x*x]])
        grid.append(row)
        rim.extend(zip(row,row[1:]))
    for a,b in zip(grid,grid[1:]):rim.extend(zip(a,b))
    pts=[Vector((v[i,0],v[i,2])) for i in ids]
    p,e,t,*_=delaunay_2d_cdt(pts,rim,[],1,.0001)
    assert len(p)==len(ids)
    faces=np.array(ids)[t]
    lips=set(np.array(ids)[grid].ravel())
    line=set(np.array(ids)[grid[1:3]].ravel())
    tags=['Mouth' if set(t)<=line else 'Lips' if set(t)<=lips else 'Skull' for t in faces]
    return v,np.vstack([f[~patch],faces]),np.array(m)[~patch].tolist()+tags

def make(add,bone,throat,along,parts):
    o,label=upper()
    v,f,m=detailed(o,label,3170)
    # Keep the nasal rim and the corners of the sockets clear of needle facets.
    for i in range(2):
        a,b,c=f.T
        nb=np.zeros_like(v)
        for j,k,l in ((a,b,c),(b,c,a),(c,a,b)):np.add.at(nb,j,v[k]+v[l])
        x,y,z=v.T
        part=(((abs(x)<21)&(y<-115)&(z>1575)&(z<1672))|((abs(x)>78)&(z>1550)&(z<1655)))
        v[part]+=.22*(nb[part]/(2*np.bincount(f.ravel(),minlength=len(v))[part,None])-v[part])
    v,f,m=lip_loops(v,f,m,label)
    def headweight(p):
        if p[2]>1492 and p[1]<-122:return {'B_Head':1.}
        return throat(p)
    add(m,headweight,v,f)
    for side in 'RL':
        o,label,nearest,skin,targets,grip=hand(side)
        v,f,m=detailed(o,label,1080)
        v[:,1]+=61*ease(-192,-86,v[:,1])
        grip(v)
        b='B_'+side+'_';handbone=b+'Hand'
        weights=[]
        for i,dst in enumerate(targets):
            parent=handbone
            for j in range(3):parent=bone(b+f'Finger{i}{j}',parent,dst[j])
        for p,ix in zip(v,nearest(v)):
            wt={}
            for key,w in skin.items():
                if w[ix]>.04:wt[b+'Finger'+str(int(key[6])-1)+str(int(key[8])-1)]=float(w[ix])
            free=1-sum(wt.values())
            for k,q in along([(b+'Forearm',100),(b+'ForearmTwist',188),(handbone,250)],-p[1]).items():
                wt[k]=q*free
            wt[handbone]=wt.get(handbone,0)+1-sum(wt.values())
            weights.append(wt)
        parts.append((m,v,weights,f))
