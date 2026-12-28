"""Generate and validate the neutral elf surface in Blender. All dimensions in mm."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
from legs import *
from elf_head import head
bpy.ops.wm.read_factory_settings(use_empty=True)

def stack(name,rows,n=8,power=1,axis='z'):
    prev=None
    def point(a):
        u,v=[np.sign(k)*abs(k)**power for k in (sin(a+.5*pi/n),cos(a+.5*pi/n))]
        if axis=='x': return (x,y+w*u,z+h*v)
        if axis=='y': return (x+w*u,y,z+h*v)
        return (x+w*u,y+h*v,z)
    for x,y,z,w,h in rows:
        row=ring(n,point)
        if prev: join(prev,row,name,True)
        else: cap(row,name)
        prev=row
    cap(row,name)

neck=head()
print('head',len(V))
rim,waist=torso(neck)
arm(rim)
legs(waist)
# Flattened cloth pockets. The flap projects only a few millimetres from the leg.
stack('Pocket',[(155,-13,874,15,37),(161,-14,853,20,62),(167,-13,783,21,65),
                (174,-16,694,17,60),(175,-16,670,14,48),(174,-16,663,12,28)],10,.78)
stack('Flap',[(164,-16,866,14,49),(169,-16,852,18,64),(175,-16,823,14,57),(177,-16,806,13,31)],8,.72)
stack('Pin',[(184,-20,826,7,8),(193,-20,826,6,6)],5,axis='x')
for v in V:
    x,y,z=v
    if z>1515:
        v.z-=19*min(1,(z-1515)/40)
        v.x*=1+.04*min(1,(z-1515)/40)
    if 1490<z<1580 and y>-56: v.y+=3
    if 1180<z<1390 and y<-100: v.y+=6*exp(-((z-1290)/60)**2)
reflected=mirror(0,0)
piping(hem+[reflected[i] for i in hem[-2:0:-1]],7.2,True)
def indices(mat): return {i for f,n in zip(F,parts) if n==mat for i in f}
skin=indices('Face')
fair([i for i in skin if 1510<V[i].z<1591 and (abs(V[i].x)>25 or V[i].z<1541)],.41,4)
fair([i for i in skin if 1510<V[i].z<1610 and V[i].y<-48],.30,2)
fair([i for i in skin if V[i].z<1590 and (V[i].y>0 or abs(V[i].x)>32)],.42,5)
fair([i for i in skin if V[i].y>10 and V[i].z<1575],.42,3)
fair(indices('Brow'),.52,4)
parts[:]=['Face' if m=='Brow' else m for m in parts]
fair([i for i in skin if 18<abs(V[i].x)<34 and 1534<V[i].z<1555 and V[i].y<-54],.43,4)
for i in skin | indices('Lip'):
    v=V[i]
    x,y,z=v
    if y>-5: continue
    tip=exp(-(x/14)**2-((z-1569)/13)**2)
    v.x*=1-.175*tip-.10*exp(-((z-1534)/18)**2-(y/62)**2)
    v.y+=3.8*tip-1.6*exp(-(x/14)**2-((z-1547)/8)**2)
    v.z+=2.1*tip+.23*(z-1546)*exp(-(x/15)**2-((z-1546)/10)**2)
    v.z+=6*exp(-((abs(x)-43)/13)**2-((z-1534)/21)**2-((y+33)/28)**2)
# Ease skin inside the facing, keeping the binding line and bust coverage.
for i in indices('Skin'):
    v=V[i]
    x,y,z=v
    if abs(x)>50 or y>-47 or not 1150<z<1460:continue
    centre=np.interp(z,[1150,1170,1196,1218,1243,1271,1300,1331,1355,1383,1410,1450,1460],
                      [-102,-109,-122,-145,-161,-165,-159,-150,-128,-104,-80,-55,-51])
    v.y=centre-3*(x/38)**2+1.5*exp(-(x/10)**2)
fair([i for i in indices("Vest") if V[i].y>0 and V[i].z>1300 and abs(V[i].x)<82],.38,4)
fair(indices('Lip'),.28,1)
# A shallow part to her right. The crown sweeps diagonally into the forelock.
for i in indices('Hair'):
    v=V[i]
    x,y,z=v
    a=np.arctan2(x+29,-y+8)+.39*sin(.03*z+.018*y)
    w=2.9*sin(a*12)+1.2*sin(22*a+.2)
    u=exp(-((x+30-.12*y)/7)**2)*min(1,max(0,(z-1640)/50))
    d=Vector((x,y,z-1625)).normalized()
    v+=d*(w*.58-5*u)
    v.x+=5*max(0,(z-1650)/80)
fair([i for i in indices("Hair") if V[i].z>1635 or V[i].y>30],.34,2)
for i in indices('Hair'):
    v=V[i]
    if v.y>20 and v.z<1615:
        r=exp(-((v.z-1566)/34)**2)*min(1,(v.y-20)/25)
        v.x*=1-.14*r
        v.y-=8*r
        v.z+=12*r
# Pull the upper shell onto a round cranial vault, rising just behind the part.
for i in indices('Hair'):
    v=V[i]
    x,y,z=v
    dz=z-1632
    if dz<0: continue
    q=Vector((x,y-8,dz))
    scale=1/max(.01,sqrt((x/85)**2+((y-8)/(115 if y<8 else 98))**2+(dz/100)**2))
    v+=q*((scale-1)*min(1,dz/46)*.97)
# Sweep short locks along the surface. Each side and the entire root sink into
# the underlying crown, leaving a continuous ridge which lifts only at the tip.
from mathutils.bvhtree import BVHTree
outer=BVHTree.FromPolygons(V,[f for m,f in zip(parts,F) if m in ('Hair','Face')])
def sweep(path,side=0):
    prev=None
    for j,(u,z,w,h) in enumerate(path):
        row=[]
        for a,b in [(-1,-1.7),(-.39,.8),(.24,1),(1,-1.7),(0,-5)]:
            k=u+a*w
            ray=Vector((-side,0,0) if side else (0,1,0))
            o=Vector((side*150,k,z) if side else (k,-150,z))
            hit=outer.ray_cast(o,ray)[0]
            assert hit is not None, (k,z)
            row.append(xyz(hit-ray*(b*h if b>0 else b)-ray*(-4 if not j else 0)))
        if prev: join(prev,row,'Hair',True)
        else: cap(row,'Hair')
        prev=row
    cap(row,'Hair')
sweep([(-29,1704,6,.6),(-16,1692,18,1.3),(10,1678,22,3.8),(28,1660,14,5.1),(43,1640,2,4)])
sweep([(-30,1695,8,1),(-22,1680,12,2),(-9,1662,14,4),(7,1646,9,5),(21,1633,1,3)])
sweep([(-37,1695,4,1),(-40,1673,10,2),(-34,1652,13,5),(-19,1636,1,3)])
sweep([(-44,1687,5,.5),(-54,1668,10,2),(-59,1648,9,4),(-55,1621,1,3)])
sweep([(17,1697,10,1),(41,1680,14,2),(57,1656,11,4),(63,1630,1,3)])
for side in [-1,1]:
    sweep([(-21,1659,7,1),(-29,1636,12,2),(-31,1616,10,4),(-33,1586,1,3)],side)
# Padded stand collar, curved into the shoulders behind the neck.
prev=None
for r,h in [(59,-16),(77,-7),(81,16),(79,25),(68,30),(57,21)]:
    row=[]
    for a in np.linspace(-2.39,2.39,15):
        row.append(xyz((r*sin(a),r*cos(a),1451-20*(a/2.39)**2+h)))
    if prev: join(prev,row,'Collar')
    else: first=row
    prev=row
join(first,row,'Collar')
for a in [0,-1]:
    join([first[a]+i*15 for i in range(3)],[first[a]+i*15 for i in (5,4,3)],'Collar')
for z,y in [(1216,-150),(1168,-110)]:
    stack('Cord',[(x,y+dy,z+dz,5,5) for x,dy,dz in [(-61,2,2),(-38,-6,0),(0,-4,-4),(38,-6,0),(61,2,2)]],6,1,'x')
    for s in [-1,1]:
        stack('Tab',[(s*60,y+14,z,15,12),(s*60,y-8,z,15,11)],6,.64,'y')
        stack('Pin',[(s*60,y-7,z,9,9),(s*60,y-15,z,7,7)],6,1,'y')
stack('Pouch',[(-127,-24,1007,16,24),(-140,-28,988,24,36),(-145,-26,946,29,37),(-143,-25,922,18,23)],8,.84)
stack('Tab',[(-136,-25,1002,16,28),(-149,-26,985,21,35),(-151,-26,963,21,23)],8)
stack('Pouch',[(114,29,1009,16,19),(142,36,989,28,40),(150,41,957,32,49),(152,42,926,24,39),(149,42,917,13,16)])
stack('Tab',[(121,39,1002,14,20),(146,40,981,29,40),(153,40,965,29,37)])
stack('Tab',[(48,-97,970,5,5),(65,-144,980,5,5),(89,-136,986,5,5),(107,-128,994,5,5),(122,-65,998,5,5)],5,1,'x')
for i in range(3):
    x=69+19*i
    stack('Tooth',[(x,-112+i*7,980+i*7,6,6),(x,-114+i*7,964+i*7,8,7),(x,-114+i*7,918+i*9,1,1)],5)
me=bpy.data.meshes.new('Elf')
me.from_pydata([v*.001 for v in V],[],F)
labels=sorted(set(parts))
for n in labels: me.materials.append(bpy.data.materials.new(n))
for f,name in zip(me.polygons,parts): f.material_index=labels.index(name)
bm=bmesh.new()
bm.from_mesh(me)
print('open edges',sum(not e.is_manifold for e in bm.edges))
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY')
bm.to_mesh(me)
bm.free()
me.update()
ob=bpy.data.objects.new('Elf',me)
bpy.context.scene.collection.objects.link(ob)
vg=ob.vertex_groups.new(name="protect")
for p in me.vertices:
    x,y,z=p.co
    if (.936<z<.99 and abs(x)>.3) or (1.528<z<1.628 and y<-.062 and abs(x)<.049) or (.942<z<1.020 and abs(x)<.14) or (z<.045 and y<-.175) or (.213<z<.487 and abs(x)>.195) or (1.105<z<1.46 and abs(x)<.141):
        vg.add([p.index],1,'REPLACE')
md=ob.modifiers.new('Envelope','DECIMATE')
md.ratio=9146/len(me.polygons)
md.vertex_group=vg.name
md.invert_vertex_group=True
md.vertex_group_factor=25
md.use_symmetry=True
md.use_collapse_triangulate=True
bpy.context.view_layer.objects.active=ob
bpy.ops.object.modifier_apply(modifier=md.name)
me=ob.data
v=np.array([p.co[:] for p in me.vertices])
f=np.array([p.vertices[:] for p in me.polygons])
mat=np.array([labels[p.material_index] for p in me.polygons])
print(len(v),len(f),Counter(mat))
np.savez(P/'work/figure.npz',v=v,f=f,mat=mat,n=np.array([p.normal[:] for p in me.vertices]))
