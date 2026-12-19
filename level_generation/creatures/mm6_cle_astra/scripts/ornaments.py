from mesh import *
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

tongue=[]
def belt():
    rails=[]
    for z,w,f,b in [(1068,151,133,120.4),(1011,165,142,133),(1011,159,136,127),(1068,145,127,114.4)]:
        row=ring(20,lambda a:((w-(9 if z==1011 and abs(cos(a))<.01 else 0))*sin(a),-(f if cos(a)>0 else b)*cos(a),z))
        sharp(row,True)
        rails.append(row)
    for i,r in enumerate(rails):join(rails[i-1],r,'Belt',True)
    # Clipped corners on the cast brass frame.
    rails=[]
    for w,h,y in [(31,29,-150.8),(32,30,-156),(25,24,-158),(24,23,-151)]:
        row=[xyz((x-26,y+11+.156*z+.0028*(x-26)**2,1040+z)) for x,z in [(-w,-h+4),(-w+4,-h),(w-4,-h),(w,-h+4),
                        (w,h-4),(w-4,h),(-w+4,h),(-w,h-4)]]
        sharp(row,True)
        rails.append(row)
    for i,r in enumerate(rails):join(rails[i-1],r,'Brass',True)
    # The loose end passes over the belt and drops forward of the skirt.
    def strap(coords,rows):
        for x,y,z,dx,dz in coords:
            row=[xyz((x+k*dx,y+d+((4.65 if z<960 else 3)*k if x>20 and dx>16 else 0),z+k*dz)) for k,d in [(-1,0),(1,0),(1,-5),(-1,-5)]]
            if rows:join(rows[-1],row,'Tongue',True)
            rows.append(row)
        for row in [rows[0],rows[-1]]:cap(row,'Tongue')
        for col in zip(*rows):sharp(list(col))
    strap([(29,-133,1066,18,0),(30,-137.5,1036,18,0),(32,-140.5,1007,19,0),
           (36,-146,936,20,1),(39,-149.1,872,20,15)],tongue)
    strap([(-30,-139,1054,1,7),(-11,-153,1050,8,11),(14,-157,1023,12,10),
           (36,-158,1001,8,13),(58,-156,1002,4,13),(66,-140,1007,3,13)],[])

def emblem():
    surface=BVHTree.FromPolygons(V,[f for f,t in zip(F,parts) if t=='Cloak'])
    def relief(x,z,h):
        y=surface.ray_cast((x,-400,z),(0,1,0))[0].y
        return xyz((x,y-h,z))
    rails=[]
    for r,h in [(25,.65),(23.9,4.1),(14.3,4.1),(13.2,.65)]:
        row=[relief(r*sin(tau*i/10),1393+r*.91*cos(tau*i/10),h) for i in range(10)]
        rails.append(row)
        if h<1:sharp(row,True)
    for i,r in enumerate(rails):join(rails[i-1],r,'Ankh',True)
    # A single bevelled double cross ending in a point.
    half=[(7,1369),(7,1363),(30,1366),(30,1352),(7,1355),(7,1340),(24,1342),
          (24,1330),(7,1332),(9,1320)]
    profile=half+[(0,1313)]+[(-x,z) for x,z in reversed(half)]
    rows=[]
    for h,bevel in [(.65,0),(4.1,.5)]:
        row=[]
        for i,p in enumerate(profile):
            a=Vector(p)
            t=(a-Vector(profile[i-1])).normalized()+(Vector(profile[(i+1)%len(profile)])-a).normalized()
            a+=Vector((t.y,-t.x)).normalized()*bevel
            row.append(relief(*a,h))
        if rows:join(rows[-1],row,'Ankh',True)
        rows.append(row)
    sharp(rows[0],True)
    for row in (rows[0],rows[-1]):
        for a,b,c in tessellate_polygon([[Vector((V[k].x,V[k].z,0)) for k in row]]):
            face('Ankh',row[a],row[b],row[c])
