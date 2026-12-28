"""Blender lofts. Design grid in mm, actor left / up / forward."""
from pathlib import Path
import bpy, bmesh, numpy as np
from math import sin, cos, pi, sqrt, exp
from collections import Counter
P=Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
V=[]; F=[]; weights=[]; tags=[]; mats=[]; bones={}
def bone(k,parent,x,y,z):
    bones[k]=(parent,[x,y,z])
def mix(a,b,t):
    t=min(1,max(0,t))
    return {a:1-t,b:t}
def loft(tag,mat,rows,w,loop=False):
    first=len(V); n=len(rows[0]); m=len(rows)
    for i,row in enumerate(rows):
        for j,v in enumerate(row):
            V.append(v); tags.append(tag); mats.append(mat)
            wt=w(i,j,*v) if callable(w) else w
            weights.append({wt:1} if isinstance(wt,str) else wt)
            k=first+i*n; l=first+(i+1)%m*n
            if loop or i<m-1: F.append((k+j,k+(j+1)%n,l+(j+1)%n,l+j))
    if not loop:
        for i in [0,m-1]:
            k=first+i*n; F.append(tuple(range(k,k+n)) if i else tuple(reversed(range(k,k+n))))
def angles(n):
    return [2*pi*j/n for j in range(n)]
def upright(tag,mat,profile,n,w,fn=None):
    rows=[]
    for i,(y,x,z,rx,rz) in enumerate(profile):
        row=[]
        for t in angles(n):
            pos=(x+rx*sin(t),y,z+rz*cos(t))
            row.append(fn(i,t,*pos) if fn else pos)
        rows.append(row)
    loft(tag,mat,rows,w)
def cord(tag,mat,pts,n,w,ref=(0,0,1),loop=False):
    rows=[]; path=np.array([p[:3] for p in pts],float)
    for i,p in enumerate(pts):
        d=path[(i+1)%len(pts) if loop else min(i+1,len(pts)-1)]-path[i-1 if loop else max(i-1,0)]
        d/=np.linalg.norm(d)
        a=np.cross(d,ref); a/=np.linalg.norm(a); b=np.cross(a,d)
        rows.append([path[i]+a*(p[3]*cos(t))+b*(p[-1]*sin(t)) for t in angles(n)])
    loft(tag,mat,rows,w,loop)
def oval(tag,mat,c,r,w,n=8):
    x,y,z=c; rx,ry,rz=r
    upright(tag,mat,[(y+ry*sin(t),x,z,rx*cos(t),rz*cos(t)) for t in [-1.15,0,1.15]],n,w)
h='B_Head'; neck='B_Neck'; pel='B_Pelvis'; spine='B_Spine'; chest='B_Spine2'
bone(pel,None,0,625,0); bone(spine,pel,0,696,0);bone(chest,spine,0,858,14)
bone(neck,chest,0,1009,28);bone(h,neck,0,1081,58)
def trunk(i,j,x,y,z):
    if y<780:return mix(pel,spine,(y-657)/105)
    return mix(spine,chest,(y-780)/132)
upright('shirt','knit',[(623,0,0,125,94),(660,0,0,146,114),(677,0,0,152,120),(700,0,4,144,115),(775,0,7,116,105),(942,0,22,149,115),(996,0,28,79,80)],14,trunk,
        lambda i,t,x,y,z:(x+3*sin(7*t+i*.43),y+4*sin(5*t+i*.53),z+3*cos(6*t+i)))
# The waistcoat is one closed C-section with its rolled shearling running continuously round the opening.
vest=[(706,148,125,4,22),(734,144,122,5,20),(790,133,117,6,23),(834,149,132,11,24),
      (905,183,151,21,29),(959,182,149,23,36),(995,166,118,26,48),(1024,126,86,30,57),(1028,87,74,34,41)]
def vpoint(row,t):
    y,a,b,z,g=row
    f=np.arcsin(g/a); t=f+t*(2*pi-2*f)
    if cos(t)<0:
        u=abs(a*sin(t))
        z+=exp(-((y-916)/110)**2)*(24*exp(-(u/27)**2)-21*exp(-((u-81)/45)**2))
    return (a*sin(t),y+cos(t)*(-10 if y<740 else 0)+3*sin(4*t+.01*y),z+b*cos(t))
vr=[[vpoint(q,t/16) for t in range(17)] for q in vest]
loft('vest','hide',[row+[(x*.85,y,z*.81) for x,y,z in row[::-2]] for row in vr],trunk)
edge=vr[0]+[r[-1] for r in vr[1:]]+vr[-1][-2::-1]+[r[0] for r in vr[-2:0:-1]]
# horizontal section follows the changing edge normal
rows=[]
for i,p in enumerate(edge):
    d=np.subtract(edge[(i+1)%len(edge)],edge[i-1]);d/=np.linalg.norm(d)
    a=np.cross(d,[p[0],0,p[2]-16]);a/=np.linalg.norm(a);b=np.cross(a,d)
    rows.append([p+(cos(t)*a+sin(t)*b)*(21+6*np.clip((p[1]-946)/68,0,1)+4*sin(i*2.7+t)+3.6*cos(3*t-i)) for t in angles(6)])
loft('edge','fleece',rows,trunk,True)
# Recess the collar under the jaw, allowing room for the sideburns on a downward look.
for i,tag in enumerate(tags):
    if tag in ('vest','edge'):
        x,y,z=V[i]
        V[i]=(x,y,z-28*np.clip((y-922)/76,0,1)*np.clip((z-40)/56,0,1))
upright('throat','skin',[(980,0,30,85,72),(1025,0,38,78,68),(1084,0,52,75,68),(1120,0,57,79,72)],12,
        lambda i,*_: [chest,neck,mix(neck,h,.72),h][i])
upright('belt','leather',[(599,0,0,151,119),(605,0,0,158,124),(652,0,0,156,122),(658,0,0,149,114)],20,pel,
        lambda i,t,x,y,z:(x,y-9*cos(t),z))
cord('buckle','stud',[(35*sin(t),619+29*cos(t),127,6) for t in angles(14)],5,pel,loop=True)
cord('buckle','stud',[(-9,620,128,4),(38,620,131,3)],6,pel)
for t in angles(12)[1:]:
    cord('stud','stud',[(r*157*sin(t),626-9*cos(t),r*123*cos(t),a) for r,a in [(.95,10),(1.06,7)]],7,pel,(0,1,0))
# Continuous gusset underneath the belt, to cover both moving thigh roots.
upright('seat','suede',[(514,0,-4,40,28),(532,0,-3,75,53),(559,0,-3,135,90),(584,0,-1,149,104),(613,0,0,145,109)],16,pel)
for s,side in [(-1,'R'),(1,'L')]:
    b='B_'+side+'_'; thigh=b+'Thigh'; calf=b+'Calf'; foot=b+'Foot'
    bone(thigh,pel,s*83,605,0);bone(calf,thigh,s*83,326,0);bone(foot,calf,s*83,76,0)
    bone(b+'Toe0',foot,s*83,28,120)
    def leg(i,j,x,y,z):
        if y>475:return mix(thigh,pel,(y-486)/90)
        return mix(calf,thigh,(y-283)/85)
    # biased folds across the bent knee
    rows=[(266,83,0,62,60),(302,83,0,64,68),(326,83,2,69,72),(355,83,1,67,74),
          (370,84,6,70,74),(391,85,3,69,72),(444,86,8,74,80),(496,84,5,81,93),
          (544,76,-2,89,105),(573,72,0,85,101),(617,58,0,75,93)]
    def fold(i,t,x,y,z):
        a=sin(2*t+.23*i); f=[0,1,1,6,7,5,1,3,2,0,0][i]
        return x+s*f*.5*a,y+f*(1.4*sin(t)+a),z+f*.7*cos(2*t-i)
    upright(side+'leg','suede',[(y,s*x,z,a,r) for y,x,z,a,r in rows],14,leg,fold)
    for i in range(7):
        for q in [-1,1]:
            knots=[]
            for f in [-1,0,1]:
                y=330+i*37+f*16
                x,a,z,r=[np.interp(y,*[np.array(rows)[:,k] for k in (0,col)]) for col in (1,3,2,4)]
                knots.append((s*(x+a+1-4.8*f*f),y,z+f*q*17,3.8))
            cord(side+'laces','leather',knots,3,leg,(1,0,0))
    def ankle(i,j,x,y,z):return mix(foot,calf,(y-75)/86)
    boot=[(16,51,65,123),(29,51,67,125),(51,50,67,121),(68,36,60,101),(82,14,52,75),
          (93,10,49,66),(104,7,53,66),(124,-1,46,54),(156,-4,52,58),(170,-5,59,64),
          (181,-6,55,61),(201,-6,67,70),(226,-4,71,71)]
    def shoes(i,t,x,y,z):
        if i<5:x=s*83+(x-s*83)*(1+.20*cos(t))
        a=sin(t+.6)*8+3*sin(3*t+.6*i)
        return x,y+(a if 4<=i<12 else 0),z
    upright(side+'boot','leather',[(y,s*83,z,a,r) for y,z,a,r in boot],12,ankle,shoes)
    upright(side+'sole','sole',[(0,s*83,51,65,123),(7,s*83,51,69,127),(23,s*83,51,69,127),(27,s*83,51,65,124)],14,foot,
            lambda i,t,x,y,z:shoes(i,t,x,y+12*(i<2)*(z<49),z))
    upright(side+'sole','sole',[(0,s*83,-29,49,43),(14,s*83,-29,52,46)],10,foot,
            lambda i,t,x,y,z:(s*83+np.sign(x-s*83)*49*abs(sin(t))**.61,y,-29+44*np.sign(cos(t))*abs(cos(t))**.56))
    upright(side+'cuff','fleece',[(208,s*83,-3,75,73),(218,s*83,-3,87,87),(240,s*83,-3,89,90),(287,s*83,-2,89,89),(305,s*83,-1,86,85),(311,s*83,0,63,64)],14,calf,
             lambda i,t,x,y,z:(x+3*sin(5*t+i*.5),y+3*sin(3*t+.35*i)+1.4*cos(7*t),z+3*cos(4*t-i*.5)))
    up=b+'UpperArm'; elbow=b+'Forearm'; twist=b+'ForearmTwist'; hand=b+'Hand'
    x=s*192
    bone(b+'Clavicle',chest,s*55,960,23);bone(up,b+'Clavicle',x,944,23)
    bone(elbow,up,x,716,23);bone(twist,elbow,x,633,23);bone(hand,twist,x,538,23)
    # The bent sleeve follows cross sections from the cuff to the deltoid.
    for i,y in enumerate([643,663,681,700,719,740,764,806,870]):
        bone(b+'Sleeve'+str(i),elbow,x,y,23)
    def arm(i,j,x,y,z):
        if i<2:return twist
        if i<=10:return b+'Sleeve'+str(i-2)
        return mix(up,b+'Clavicle',(y-950)/128)
    def sleeve(i,t,x,y,z):
        f=5 if 1<i<9 else 1.4
        return x+f*sin(3*t+.9*i),y+f*(1.25*sin(t+i*.4)+cos(2*t)),z+f*sin(3*t-.8*i)
    upright(side+'sleeve','knit',[(y,x,z,r,r*1.1) for y,z,r in [(601,23,43),(624,23,48),(643,22,51),(663,19,49),(681,22,56),(700,18,53),(719,20,56),(740,21,54),(764,26,56),(806,31,66),(870,26,74),(925,23,72),(962,23,65),(991,23,48),(1006,24,20)]],11,arm,sleeve)
    band_start=len(V)
    cord(side+'armhole','fleece',[(s*(136-12*cos(t)-24*min(cos(t),0)**2-7*max(0,cos(t))**4+3*sin(t*4)),917+94*cos(t),24+(112+17*min(cos(t),0))*sin(t),22+4*cos(5*t)+2*sin(3*t),30+7*min(cos(t),0)+4*sin(7*t)+11*max(0,cos(t))**4) for t in angles(16)],7,
         lambda i,j,x,y,z:mix(chest,b+'Clavicle',.72),(1,0,0),True)
    # Let the wool lie down at the front of the shoulder under a turning jaw.
    for i in range(band_start,len(V)):
        xx,y,z=V[i]
        V[i]=(xx,y-17*np.clip((y-900)/77,0,1)*np.clip((z-6)/54,0,1),z)
    upright(side+'brace','leather',[(y,x,23,r,r*1.03) for y,r in [(533,36),(539,42),(552,40),(610,50),(632,56),(640,55),(644,48)]],10,twist)
    for t in angles(8):
        cord(side+'rivets','stud',[(x+s*r*sin(t),623,23+r*cos(t),a) for r,a in [(45,8),(58,5)]],7,twist,(0,1,0))
    mp=np.load(P/'work/hands.npz')
    root=np.array([x,538,23])
    if side=='R':bone('Sword',hand,*(root+mp['socket']))
    names=[hand]
    for k,joint in enumerate(mp[side+'j']):
        name=b+'Finger'+str(k//3)+str(k%3)
        bone(name,names[-1] if k%3 else hand,*(root+joint))
        names.append(name)
    F.extend(mp[side+'f']+len(V))
    for pos,k in zip(mp[side+'v'],mp[side+'b']):
        V.append(root+pos)
        mats.append('skin')
        tags.append(side+('digit'+str((k-1)//3) if k else 'palm'))
        weights.append({names[k]:1})
# Fit the actual grip under the finger pads, including the flat chords between rings.
def fit_grip():
    import sys
    from mathutils.bvhtree import BVHTree
    sys.path.insert(0,str(P/'scripts'))
    from fk import G
    club=G('',P.parents[2]/'assets_source/worlds/mm7/models/mm7_m302_club.glb')
    cv=[];cf=[]
    for prim in club.j['meshes'][0]['primitives']:
        cf.extend((club.acc(prim['indices']).astype(int).reshape(-1,3)+len(cv)).tolist())
        cv.extend(club.acc(prim['attributes']['POSITION']))
    grip=np.array(bones['Sword'][1])
    points=np.array(cv)@np.array([[1,0,0],[0,0,1],[0,-1,0]])*1000+grip
    tree=BVHTree.FromPolygons(points.tolist(),cf,all_triangles=True,epsilon=.025)
    ix=np.flatnonzero([t.startswith(('Rdigit','Rpalm')) for t in tags])
    faces=mp['Rf']
    pads=np.array(V)[ix]
    # Move the phalanges around the tapered grip before seating individual pads.
    offsets=np.array([[0,0,0]]+[
        d for x,y in [(10,-4),(8,-4),(16,-9),(16,-12)]
        for d in [(0,0,0),(x*.4,y,0),(x,y,0)]]+[(0,0,0),(3,-2,0),(13,-25,-4)])
    A=np.zeros((len(pads),len(pads)))
    A[faces,faces[:,[1,2,0]]]=1
    A/=A.sum(1,keepdims=True)
    delta=offsets[mp['Rb']]
    for _ in range(3):delta=.67*delta+.33*A@delta
    pads+=delta
    # Relax creases left by the steep middle joints.
    for _ in range(3):pads+=.20*(A@pads-pads)
    # Close the thumb web over the narrower side of the haft.
    pads[:,1]-=9*np.exp(-np.sum(((pads-grip-[9,20,33])/[15,10,12])**2,axis=1))
    pads[:,2]-=7.5*np.exp(-np.sum(((pads-grip-[-4,19,34])/[18,13,17])**2,axis=1))
    dr=pads-grip;dr[:,2]=0
    dr/=np.linalg.norm(dr,axis=1,keepdims=True)
    for i,(p,d) in enumerate(zip(pads,dr)):
        hit,_,_,gap=tree.ray_cast(p+60*d,-d,100)
        if hit is None:continue
        if gap<67:pads[i]=np.array(hit)+d*(.08+.24*max(0,gap-60))
    for _ in range(150):
        overlaps=tree.overlap(BVHTree.FromPolygons(pads.tolist(),faces.tolist(),all_triangles=True))
        if not overlaps:break
        affected=np.unique(faces[np.array(overlaps)[:,1]])
        pads[affected]+=.05*dr[affected]
    else:raise ValueError(overlaps)
    skin=BVHTree.FromPolygons(pads.tolist(),faces.tolist(),all_triangles=True)
    crosses=[(a,b) for a,b in skin.overlap(skin) if a<b and not set(faces[a])&set(faces[b])]
    print('grip self overlaps',len(crosses),Counter((mp['Rb'][faces[a,0]],mp['Rb'][faces[b,0]]) for a,b in crosses))
    assert not crosses
    for index,pos in zip(ix,pads):V[index]=pos
fit_grip()
exec((P/'scripts/head.py').read_text())
mesh=bpy.data.meshes.new('Dwarf')
mesh.from_pydata(np.array(V)*.001,[],F)
assert not mesh.validate()
bm=bmesh.new();bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
bm.to_mesh(mesh);bm.free();mesh.update()
f=np.array([list(p.vertices) for p in mesh.polygons])
exec((P/'scripts/refit.py').read_text())
print(Counter(np.array(tags)[f[:,0]]),len(f),len(bones))
assert max(map(len,weights))<=4 and all(k in set().union(*weights) for k in bones if "Finger" in k)
np.savez(P/'work/shape.npz',v=np.array(V),f=f,n=np.array([v.normal[:] for v in mesh.vertices]),tags=tags,mats=mats,
         bones=bones,w=weights)
