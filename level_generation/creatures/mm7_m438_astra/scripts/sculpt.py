"""Blender construction in millimetres. Closed sections with local shaping, per-vertex clay and skin."""
import bpy, bmesh, numpy as np, sys
from pathlib import Path
from math import sin,cos,pi,exp,sqrt
P=Path(__file__).resolve().parents[1]
W=P/'work'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
V=np.array
X,Y,Z=np.eye(3)
def unit(v):return v/np.linalg.norm(v)
def bell(x,v,w):return exp(-((x-v)/w)**2)
def ramp(x,a,b):return min(1.,max(0.,(x-a)/(b-a)))
def pitch(a):
    a=np.deg2rad(a)
    return V([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])
skin,cloth,bone,red,dark,raw,cord,black,white,lip,fray,rot,shade=range(13)
palette=V([[161,163,143],[104,94,68],[235,209,161],[142,40,33],[62,21,24],[188,67,48],
           [218,212,190],[19,15,20],[249,248,224],[112,87,76],[141,129,98],[99,34,29],[122,126,107]])
bones={}
def joint(key,parent,p):
    bones[key]=(parent,V(p,dtype=float))
def mix(a,b,x):
    return a if a==b else {a:1-x,b:x}
def span(z,stops):
    for (a,l),(b,r) in zip(stops,stops[1:]):
        if z<b:return mix(l,r,ramp(z,a,b))
    return stops[-1][1]
for name,parent,z in [('Pelvis',None,917),('Spine','Pelvis',1010),('Spine1','Spine',1120),
                      ('Spine2','Spine1',1250),('Neck','Spine2',1468),('Head','Neck',1552)]:
    joint(name,parent,[0,0,z])
for side,s in [('L',1),('R',-1)]:
    k=side+'_'
    joint(k+'Clavicle','Spine2',[s*50,0,1405])
    joint(k+'UpperArm',k+'Clavicle',[s*174,0,1390])
    joint(k+'Cap',k+'Clavicle',[s*174,0,1423])
    joint(k+'Deltoid',k+'Clavicle',[s*174,0,1423])
    joint(k+'Forearm',k+'UpperArm',[s*174,0,1096])
    joint(k+'ForearmTwist',k+'Forearm',[s*174,0,970])
    joint(k+'Hand',k+'ForearmTwist',[s*174,0,846 if s==1 else 976])
    joint(k+'Thigh','Pelvis',[s*88,0,917])
    joint(k+'Calf',k+'Thigh',[s*88,0,507])
    joint(k+'Foot',k+'Calf',[s*88,0,78])
    joint(k+'Toe0',k+'Foot',[s*88,-130,23])
grip=V([155,0,773])
joint('Sword','L_Hand',grip)
pieces=[]
def surface(label,rows,color,weights,cyclic=False):
    a=V(rows,float); m,n,_=a.shape
    def ix(j,i):return (j%m)*n+i%n
    faces=[]
    for j in range(m if cyclic else m-1):
        for i in range(n):
            faces.append((ix(j,i),ix(j,i+1),ix(j+1,i+1),ix(j+1,i)))
    if not cyclic:
        for j in [0,m-1]:
            for i in range(1,n-1):
                faces.append((ix(j,-(i//2)),ix(j,1+(i-1)//2),ix(j,-1-i//2 if i%2 else 1+i//2)))
    mesh=bpy.data.meshes.new(label)
    flat=a.reshape(-1,3)
    mesh.from_pydata((flat*.001).tolist(),[],faces)
    assert not mesh.validate(),label
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges),label
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='SHORT_EDGE')
    bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new(label,mesh)
    bpy.context.collection.objects.link(ob)
    cols=mesh.color_attributes.new(name='Clay',type='FLOAT_COLOR',domain='POINT')
    for l,v in enumerate(flat):
        j,i=divmod(l,n)
        col=color(j,i,*v) if callable(color) else color
        cols.data[l].color=(*((palette[col]/255)**2.2),1)
        w=weights(j,i,*v) if callable(weights) else weights
        for key,f in ({w:1} if isinstance(w,str) else w).items():
            if f<.0001:continue
            g=ob.vertex_groups.get(key) or ob.vertex_groups.new(name=key)
            g.add([l],float(f),'REPLACE')
    for f in mesh.polygons:f.use_smooth=True
    pieces.append((label,ob))
def rings(label,n,rows,color,weights,change=None,cyclic=False):
    out=[]
    for j,(cx,cy,z,rx,ry) in enumerate(rows):
        r=[]
        for i in range(n):
            t=2*pi*i/n
            p=V([cx+rx*sin(t),cy-ry*cos(t),z],float)
            r.append(change(p,j,i,t) if change else p)
        out.append(r)
    surface(label,out,color,weights,cyclic)
def tube(label,pts,radii,n,col,w,ref=X,rough=0):
    rows=[]
    for j,p in enumerate(pts):
        d=unit(V(pts[min(j+1,len(pts)-1)])-pts[max(j-1,0)])
        v=unit(np.cross(d,ref));ref=np.cross(v,d)
        rx,ry=np.broadcast_to(radii[j] if not np.isscalar(radii) else radii,2)
        rows.append([p+(rx*cos(t)*ref+ry*sin(t)*v)*(1+rough*sin(4*t+3.1*j))
                     for t in np.arange(n)*2*pi/n])
    surface(label,rows,col,w)
def oval(label,p,r,col,w,n=8,m=5):
    x,y,z=p;u,v,h=r
    rings(label,n,[(x,y,z+h*sin(t),u*cos(t),v*cos(t)) for t in np.linspace(-1.26,1.26,m)],col,w)
def trunk(j,i,x,y,z):
    return span(z,[(978,'Pelvis'),(1060,'Spine'),(1170,'Spine1'),(1290,'Spine2'),(1440,'Spine2'),
                   (1490,'Neck'),(1532,'Head')])
def leg(j,i,x,y,z):
    k='L_' if x>0 else 'R_'
    return span(z,[(449,k+'Calf'),(558,k+'Thigh'),(780,k+'Thigh'),(934,'Pelvis')])
# The skin is continuous. The part names are audit masks only.
masks={}
def section(ob,tags,weights):
    for i,(tag,w) in enumerate(zip(tags,weights)):
        for k,r in ({w:1} if isinstance(w,str) else w).items():
            if r<.0001:continue
            group=ob.vertex_groups.get(k) or ob.vertex_groups.new(name=k)
            group.add([i],float(r),'REPLACE')
    for f in ob.data.polygons:f.use_smooth=True
    masks[ob.name]=tags
    pieces.append((ob.name,ob))
    for v in ob.data.vertices:v.co*=.001
    ob.data.update()
def add_skin(ob):
    v=an.coords(ob)
    a,low,hand,*fingers=[an.attr(ob,'p'+str(i)) for i in range(8)]
    # Blend by distance along the skin, keeping the chest and upper arm apart below the axilla.
    edges=V([e.vertices[:] for e in ob.data.edges])
    i,j=np.vstack([edges,edges[:,::-1]]).T
    dist=np.linalg.norm(v[i]-v[j],axis=1)
    b=1/np.maximum(dist,5)
    b/=np.bincount(i,b)[i]
    u,y,z=v.T
    t=abs(u)
    sleeve=an.smooth(t,95,241)
    zone=an.smooth(z,1270,1380)*an.smooth(t,58,115)
    a=a*(1-zone)+sleeve*zone
    for _ in range(10):
        a+=.61*an.smooth(z,1180,1330)*(np.bincount(i,b*a[j])-a)
    diffusion=b
    labels=[];ww=[]
    digits=V(fingers).T
    for i,(x,y,z) in enumerate(v):
        side='L' if x>0 else 'R'
        s=1 if x>0 else -1
        k=side+'_'
        label='Skull' if z>1532 or (z>1499 and y<-59) else 'Torso'
        w='Head' if label=='Skull' else trunk(0,0,x,y,z)
        if (a[i]>.01 or abs(x)>76) and 1235<z<1517 or a[i]>.5:
            xx,yy,h=an.unbind(v[i],s)
            arm=float(a[i])
            shoulder=an.smooth(abs(x),41,184)*an.smooth(z,1245,1444)
            # The top of the deltoid swings with the humerus but axial roll is taken
            # farther down the arm. Follow the collar bone on both sides of the crease.
            cap=2*arm*(1-arm)
            roll=an.smooth(h,1360,1200)
            blade=(1-arm)*(1-cap)*shoulder
            w={'Spine2':(1-arm)*(1-cap)-blade,k+'Clavicle':blade,k+'Cap':cap,
               k+'Deltoid':arm*(1-cap)*(1-roll),k+'UpperArm':arm*(1-cap)*roll}
            if a[i]>.43:label=side+' arm'
            if h<1250 and arm>.93:
                w=span(h,[(905,k+'ForearmTwist'),(1080,k+'Forearm'),(1170,k+'UpperArm')])
            if s==1 and h<925:
                label='Palm' if h<875 else 'L arm'
                w=mix('L_ForearmTwist','L_Hand',ramp(h,924,865))
                j=digits[i].argmax()
                if digits[i,j]>.20:
                    label='Thumb' if j==0 else 'Digit'+str(j)
                    b='L_Finger'+str(j)
                    angle=np.degrees(np.arctan2(806-h,xx-155))
                    if angle<-90:angle+=360
                    if j==0:
                        t=(185-xx)+.55*(843-h)
                        w=span(t,[(0,'L_Hand'),(20,b),(48,b+'1'),(84,b+'2')])
                    else:
                        w=span(angle,[(-14,'L_Hand'),(12,b),(58,b),(82,b+'1'),(124,b+'1'),(150,b+'2')])
        labels.append(label);ww.append(w)
    i,j=np.vstack([edges,edges[:,::-1]]).T
    u,y,z=v.T
    b=diffusion
    # Diffuse on the welded skin, then cap the slope on short edges in the armpit.
    for side,s in [('L',1),('R',-1)]:
        keys=['Spine2']+[side+'_'+k for k in ('Clavicle','Cap','Deltoid','UpperArm')]
        weights=V([[float(w==k) if isinstance(w,str) else w.get(k,0) for k in keys] for w in ww])
        good=(weights.sum(1)>.999)&(u*s>26)
        free=good&(z>1198)&(z<1524)
        sel=good[i]&good[j]&(free[i]|free[j])
        ii,jj=i[sel],j[sel]
        limit=(dist[sel]*.0055)[:,None]
        for it in range(60):
            delta=weights[jj]-weights[ii]
            diff=delta*(.18 if it<7 else .004)+delta*np.maximum(0,1-limit/np.maximum(np.abs(delta).max(1,keepdims=True),1e-8))
            tmp=np.zeros_like(weights)
            np.add.at(tmp,ii,diff*b[sel,None])
            weights[free]+=.86*tmp[free]
        for q in np.where(free)[0]:
            w=weights[q]
            if w[4]>0 and w[1]>0:
                if w[1]<w[4]:w[0]+=w[1];w[1]=0
                else:w[3]+=w[4];w[4]=0
            x,y,z0=v[q]
            fade=max(an.smooth(z0,1440,1518)*an.smooth(abs(x),126,47),an.smooth(z0,1325,1230)*an.smooth(abs(x),191,149))
            base=trunk(0,0,x,y,z0)
            merged=dict(zip(keys,w*(1-fade)))
            for key,amount in ({base:1} if isinstance(base,str) else base).items():
                merged[key]=merged.get(key,0)+fade*amount
            if z0>1440 and fade>.001:
                # Close to the neck trade the swing helpers into the collar bone.
                merged[side+'_Cap']+=merged.pop(side+'_Deltoid')+merged.pop(side+'_UpperArm')
                if len([k for k,t in merged.items() if t>0])>4:
                    merged[side+'_Clavicle']+=merged.pop(side+'_Cap')
            ww[q]=merged
    # Where the pads turn round the wrist, constrain the whole triangle, including its interior.
    q=an.unbind(v,1)-[155,0,806]
    grip=np.isin(labels,['Palm','Thumb','Digit1','Digit2','Digit3','Digit4'])
    uv=q[:,[0,2]].copy()
    uv[grip]*=.98
    f=V([tuple(p.vertices) for p in ob.data.polygons])
    f=f[grip[f].all(1)]
    theta=(np.arange(14)+.5)*pi/7
    planes=V([np.cos(theta),np.sin(theta)]).T
    for _ in range(5):
        d=(uv[f]@planes.T).min(1)
        for t in f[d.max(1)<20.55]:
            support=(uv[t]@planes.T).min(0)
            n=planes[support.argmax()]
            uv[t]+=np.maximum(0,20.56-uv[t]@n)[:,None]*n
    q[:,[0,2]]=uv
    v[grip]=an.bind(q[grip]+[155,0,806],1)
    an.update(ob,v)
    section(ob,labels,ww)
sys.path.insert(0,str(P/'scripts'))
import anatomy as an
colors=(palette/255.)**2.2
if '--cache' in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=str(W/'human.blend'))
    ob=bpy.data.objects['Skin']
    pants=bpy.data.objects['Trousers']
    feet=[bpy.data.objects[k+' foot'] for k in 'LR']
else:
    ob,rawbody=an.make_skin(colors)
    feet=an.feet(rawbody,colors)
    pants=an.trousers(rawbody,colors)
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'human.blend'),compress=True)
add_skin(ob)
for foot,side in zip(feet,'LR'):
    v=an.coords(foot)
    v[:,2]-=min(v[:,2])
    an.update(foot,v)
    section(foot,[side+(' toes' if y<-132 else ' heel' if y>-35 else ' foot') for x,y,z in v],
            [side+('_Toe0' if y<-132 else '_Foot') for x,y,z in v])
v=an.coords(pants)
section(pants,['Seat' if z>830 else ('L' if x>0 else 'R')+' trouser' for x,y,z in v],
        [leg(0,0,*p) for p in v])
# Five flat arcs. The last third of the fourth rib is gone.
for r in range(5):
    curve=[]
    for j,t in enumerate(np.linspace([-1,-.94,-.39,-.85,-.76][r],[.78,.93,.97,.22,.84][r],10)):
        z=[1248,1213,1185,1151,1118][r]-(42-2*r)*t+6*sin(3*t+r)
        inset=56+5*sin(2*r)+max(0,abs(t)-.58)*31
        curve.append([-(147+(.11*(z-1200))-inset)*cos(t),-73*sin(t)+1,z])
    tube('Ribs',curve,[(w*(1+.11*sin(j*2.7+r)),4.8) for j,w in enumerate([5,8,10,9,10,9,8,8,7,5])],5,bone,trunk,Z)
# Cranium and cheek are recessed on the skin, the band rolls around the brow.
def band(p,j,i,t):
    p[2]+=14*sin(t)+3*cos(t)+2.1*sin(4*t+j*.5)
    p[1]-=10*max(cos(t),0)**2
    return p
rings('Band',20,[(0,-18,z,w,h) for z,w,h in [(1655,74,95),(1653,88,103),(1660,90,104),
      (1673,87,104),(1684,85,102),(1691,83,99),(1689,69,87)]],cloth,'Head',band,True)
oval('Eye',[31,-91.7,1632],[14,13.6,12.4],white,'Head',10,5)
for x,z in [(-19,1558),(-12,1559),(-5,1560),(3,1558),(17,1558),(-8,1548),(1,1547),(8,1547)]:
    y=(-105 if z>=1558 else -103)+x*x*.005
    tip,tilt={-19:(-2,-1),-12:(-5,0),-5:(-5,1),3:(-6,-2.5),17:(-3,.6)}.get(x,(-4,0))
    rings('Teeth',5,[(x+tilt,y-.5,z+tip,2.8,2),(x,y,z+5,3.6,2.7)],
          lambda j,i,*_:lip if j==(1 if z>=1558 else 0) else bone,'Head',
          lambda p,j,i,t:p+Z*(.9*sin(t+x)))
x0=-88;k='R_'
for q in [-1,1]:
    rings('Shins',6,[(x0+q*d,5*q,z,r*(1 if q==1 else .68),r) for z,d,r in
        [(66,13,16),(110,13,16),(165,16,11),(277,20,12),(389,18,14),(448,14,24),(495,13,26)]],
         lambda j,*_:bone if j<=3 else rot,k+'Calf')
def torn(p,j,i,t):
    p[2]+=ramp(j,3,0)*(36*sin(3*t)+58*sin(5*t+1)+28*cos(t))
    p[:2]+=(p[:2]-[x0,0])*(.13*sin(5*t+j)+.08*cos(7*t-j))
    return p
rings('Knee',14,[(x0,6,z,r,r) for z,r in [(366,36),(399,55),(449,65),(487,72),(523,67),(565,53)]],
      lambda j,i,*_: [red,raw,rot,red,dark][(j+4*i)%5],leg,torn)
for j in range(8):
    t=2*pi*j/8
    tube('Shreds',[[x0+sin(t)*r,-cos(t)*r,z] for z,r in
        [(476,48),(408,50),(348+32*cos(t*3),42),(265+62*sin(3*t+.4),29)]],
        [19,16,11,4],4,red if j%2 else rot,k+'Calf',rough=.22)
rings('Ankle',11,[(x0,0,z,r,r) for z,r in [(55,37),(91,43),(114,38),(137,32),(179,20)]],
      lambda j,i,*_: [rot,red,raw][(j+i)%3],k+'Calf',
      lambda p,j,i,t:p+Z*(7*j*sin(5*t))+X*(6*sin(3*t+j)))

# Helical braid around a dipped cord. Two weighted tails with three links apiece.
def braid(steps,sides,turns):
    rows=[]
    for t in np.arange(steps)*2*pi/steps:
        radial=V([sin(t),-cos(t),0])
        center=V([159*sin(t),-118*cos(t),1023-23*max(0,cos(t))**8+4*sin(3*t)])
        row=[]
        for a in np.arange(sides)*2*pi/sides:
            # Envelope of three twisted strands. Carry their crests round the cord.
            radius=6+4*abs(cos(1.5*a))**.62
            angle=a+turns*t
            row.append(center+radius*(radial*cos(angle)+Z*sin(angle)))
        rows.append(row)
    surface('Rope',rows,cord,'Pelvis',True)
braid(480,30,17)
_,fine=pieces.pop()
mesh=fine.data
np.savez(W/'rope_high.npz',v=an.coords(fine),f=V([p.vertices[:] for p in mesh.polygons]),
         n=V([p.normal[:] for p in mesh.vertices]))
bpy.data.objects.remove(fine,do_unlink=True)
bpy.data.meshes.remove(mesh)
braid(38,6,4)
for s in [-1,1]:
    chain=['Cord'+str(s)+'_'+str(i) for i in range(3)]
    def at(j):return V([s*(8+3*j),-133-1.6*j,980-j*(17+s*4.8)])
    for i,name in enumerate(chain):
        joint(name,chain[i-1] if i else 'Pelvis',at(2*i))
    tube('Knot',[[s*24,-113,1009],[-s*9,-126,999],[-s*10,-135,990],[s*10,-131,978],
                *[at(j) for j in range(1,7)]],[7,10,9,9,(6,7),(6,7),(5,7),(4,8),(3,9),(1.6,13)],5,cord,
         lambda j,*_:span(j,[(3,'Pelvis'),(4,chain[0]),(6,chain[1]),(8,chain[2])]),Y)
    tail=pieces[-1][1]
    for v in tail.data.vertices[-5:]:
        v.co.z+=.009*sin(v.index*2.52)
    tail.data.update()
    for i in [-1,0,1]:
        tube("Knot",[at(6)+X*i*6+Z*6,at(6)+X*i*12-Z*(13+5*sin(i+2*s))],[2.5,.85],3,cord,chain[-1],Y)
def broken(label,base,d,u,v,w):
    rows=[]
    for j,(h,rad) in enumerate([(-40,40),(-29,51),(-4,54),(7,48),(2,36),(5,26),(-2,13)]):
        row=[]
        for i in range(16):
            t=i*pi/8
            a=(cos(t)*u+sin(t)*v)*rad*(1+.11*sin(5*t+j)+.05*cos(t*7))
            row.append(base+d*(h+sin(5*t+1)*10+cos(7*t-j*.5)*7)+a)
        rows.append(row)
    surface(label,rows,lambda j,i,*_:[red,raw,rot,red,dark][(i+j*j)%5],w)
    for s,length in ([(-1,27),(1,75)] if label=="Stump" else [(-1,40),(1,62)]):
        p=base+s*(10 if label=="Stump" else 14)*u
        rows=[]
        for j,(h,r) in enumerate([(-27,11),(15,9),(length-14,8),(length,8),(length-3,4)]):
            rows.append([p+d*(h+(sin(t*3)*6+cos(t*2)*4+(10*cos(t) if label=="Stump" else 0))*(j>=3))+
                         (cos(t)*u+sin(t)*v)*r+s*d[2]*v*j for t in np.arange(7)*2*pi/7])
        surface(label+' splinters',rows,lambda j,*_:bone if j<4 else lip,w)
for i in [0,2,5]:
    t=i*pi/3+.26
    tube('Stump',[[-174+r*cos(t),r*sin(t),z] for r,z in [(40,1051),(48,1016),(40,983),(32,963+17*sin(t*4))]],
        [13,14,9,2],4,red,'R_Forearm',rough=.18)
broken('Stump',V([-174,0,998]),-Z,X,Y,'R_Forearm')
# The club has a 42 mm waist through the whole fist.
rows=[]
for y,r,h,z in [(-241,42,43,0),(-205,49,52,1),(-173,47,49,1),(-130,39,40,3),(-82,29,30,1),
                (-53,21,21,0),(53,21,21,0),(65,27,22,-1),(86,38,21,-4),(115,43,19,-9),
                (140,40,15,-18),(148,31,11,-22)]:
    rows.append([[r*cos(t),y,z+h*sin(t)] for t in np.arange(14)*pi/7])
surface('Club',rows,lambda j,i,*_:rot if j<2 else skin,'Prop')
broken('Elbow',-Y*241,-Y,X,Z,'Prop')
for i,x in enumerate([-31,-10,11,31]):
    l=[60,73,76,66][i]
    tube('Loose digits',[[x,127,-14],[x,146,-21],[x*1.04,147+.38*l,-29],[x*1.05,144+.70*l,-44],
         [x*1.08,141+.87*l,-57],[x*1.08,139+.89*l,-64],[x*1.08,137+.9*l,-68]],
         [10,10,9,9,8,7,4],7,skin,'Prop')
tube('Loose digits',[[23,80,-7],[39,98,-15],[52,113,-31],[57,122,-52],[55,130,-62],[53,132,-64]],
     [16,15,12,10,9,5],7,skin,'Prop')
# Weld all digit roots into the palm. Retain the machined 14-sided grip section unchanged.
palm=next(ob for name,ob in pieces if name=='Club')
for name,ob in pieces.copy():
    if name!='Loose digits':continue
    an.modify(palm,'BOOLEAN',operation='UNION',object=ob,solver='EXACT')
    pieces.remove((name,ob))
    bpy.data.objects.remove(ob,do_unlink=True)
bm=bmesh.new();bm.from_mesh(palm.data)
bmesh.ops.triangulate(bm,faces=list(bm.faces))
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00015)
assert all(e.is_manifold for e in bm.edges)
for _ in range(4):
    bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if .075<v.co.y<.164],factor=.34,use_axis_x=True,use_axis_y=True,use_axis_z=True)
bm.to_mesh(palm.data);bm.free()
an.modify(palm,'TRIANGULATE')
if len(palm.data.polygons)>788:
    guard=palm.vertex_groups.new(name='Shaft')
    guard.add([v.index for v in palm.data.vertices if v.co.y<.063],1.,'REPLACE')
    an.modify(palm,'DECIMATE',ratio=788/len(palm.data.polygons),vertex_group=guard.name,invert_vertex_group=True,vertex_group_factor=100,use_collapse_triangulate=True)
for poly in palm.data.polygons:poly.use_smooth=True
palm.data.update()
masks['Club']=['Loose digits' if v.co.y>.147 or v.co.x>.042 and v.co.y>.09 else 'Club' for v in palm.data.vertices]
for i,y in enumerate([-32,-10,12,33]):
    angles=np.deg2rad(V([-9,7,36,68,93,119,145,167,186,197,205])*(1 if i<3 else .92))
    pts=[grip+V([r*cos(t),y,-r*sin(t)]) for t,r in zip(angles,[34,33,33,33,33,33,33,33,33,33,33])]
    names=[f'L_Finger{i+1}{v}' for v in ('','1','2')]
    for j,idx in enumerate([1,4,7]):joint(names[j],names[j-1] if j else 'L_Hand',pts[idx])
thumb=[grip+V(t) for t in [(26,-17,41),(11,-27,38),(-13,-35,31.9),(-35,-37,25),(-48,-34,14),
                           (-51,-24,2),(-50,-13,-5),(-49,-9,-6)]]
for j,suf in enumerate(['','1','2']):
    joint('L_Finger0'+suf,['L_Hand','L_Finger0','L_Finger01'][j],thumb[2*j])
# Bring the shoulder shelf and waist up to the silhouette landmarks.
for key,(parent,p) in bones.items():
    if any(x in key for x in ('Clavicle','Arm','Forearm','Hand','Finger','Sword')):p[2]+=33
for label,ob in pieces:
    if 'Prop' in ob.vertex_groups:continue
    for v in ob.data.vertices:
        z=v.co.z*1000
        if label.startswith("Stump"):v.co.z+=.033
    ob.data.update()
# Move arm chains from their construction planes into the A bind, retaining their local frames.
names=list(bones)
par=[names.index(bones[k][0]) if bones[k][0] else -1 for k in names]
bind=np.stack([bones[k][1] for k in names])
frames=np.tile(np.eye(3),(len(names),1,1))
for side,s in [('L',1),('R',-1)]:
    rot=pitch(-s*29)
    root=bones[side+'_UpperArm'][1]
    for i,k in enumerate(names):
        if k.startswith(side+'_') and k[2:] in ['UpperArm','Forearm','ForearmTwist','Hand'] or (
                s==1 and (k.startswith('L_Finger') or k=='Sword')):
            bind[i]=root+rot@(bind[i]-root);frames[i]=rot
    for label,ob in pieces:
        if s<0 and label.startswith('Stump'):
            for v in ob.data.vertices:v.co=(root+rot@(V(v.co)*1000-root))/1000
            ob.data.update()
def collect(prop,lod,ratio):
    vs=[];fs=[];cs=[];js=[];ws=[];parts=[];ns=[]
    for label,ob in pieces:
        if ('Prop' in ob.vertex_groups)!=prop:continue
        if lod:
            m=ob.modifiers.new('Preview','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True
            mesh=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        else:mesh=ob.data
        start=len(vs)
        for v in mesh.vertices:
            vs.append(tuple(v.co));ns.append(tuple(v.normal));parts.append(masks[label][v.index] if not lod and label in masks else label)
            wt=[(names.index(ob.vertex_groups[g.group].name),g.weight) for g in v.groups if g.weight>.00001 and not prop]
            if not prop and not wt:raise ValueError((label,v.index,tuple(v.co),list(ob.vertex_groups.keys())))
            wt=sorted(wt, key=lambda a:-a[1])[:4]
            wt+=[(0,0.)]*(4-len(wt))
            js.append([i for i,w in wt]);ws.append([w for i,w in wt])
        fs.extend([V(f.vertices)+start for f in mesh.polygons])
        cs.extend([tuple(c.color)[:3] for c in mesh.color_attributes['Clay'].data])
        if lod:ob.modifiers.remove(m)
    ww=V(ws)
    if not prop:
        assert ww.sum(1).min()>.01
        ww/=ww.sum(1)[:,None]
    return dict(v=V(vs),n=V(ns),c=V(cs),f=V(fs),j=V(js),w=ww,part=V(parts))
np.savez(W/'bind.npz',p=bind*.001,r=frames,parent=par,names=names)
for prop in [True,False]:
    base='club' if prop else 'body'
    g=collect(prop,0,1)
    np.savez(W/(base+'.npz'),**g)
    print(base,len(g['f']),len(g['v']))
    if '--levels' in sys.argv:
        rows=['level,requested,actual']
        for lod,target in enumerate(([.50,.25,.12] if prop else [4000,1600,900,1200,1000,566,287]),1):
            ratio=target if prop else target/len(g['f'])
            coarse=collect(prop,lod,ratio)
            rows.append(f'{lod},{round(ratio*len(g["f"]))},{len(coarse["f"])}')
        (P/'review/stopB'/(base+'_trial.csv')).write_text('\n'.join(rows)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(W/'sections.blend'),compress=True)
