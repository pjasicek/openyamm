"""Half figure. Strap roots, finger webs, soles and all the cross-lacing share the body surface."""
from mesh import *
import arms

def rail(points):
    return [xyz(q) for q in points]

def cross(a,b,normal,under='Skin',middle=None):
    # Half of an X, with a raised intersection. The other half shares both axial vertices.
    x,y,z=a
    u,v,w=b
    if middle is None:
        c=V[x].lerp(V[u],.5)+normal*2.7
        dz=(V[x]-V[u]).normalized()*3.6
        middle=[xyz(c+dz),xyz(c-dz)]
    h,k=middle
    m=xyz(V[z].lerp(V[w],.5).lerp((V[h]+V[k])*.5,.84))
    face(under,x,y,h)
    face('Cord',y,z,m,h)
    face('Cord',h,m,k)
    face(under,z,w,m)
    face('Cord',m,w,v,k)
    face(under,k,v,u)
    return middle

def panel(a,b,normal):
    mid=cross(a[2:],b[2:],normal)
    cross(a[2::-1],b[2::-1],normal,middle=mid)

def eyelet(j):
    # Cut a shallow socket into the exact junction of two adjacent laces and the binding.
    original=list(zip(F,parts))
    F.clear()
    parts.clear()
    rim={}
    def point(k):
        if k not in rim:
            d=V[k]-V[j]
            rim[k]=xyz(V[j]+d.normalized()*min(5.2,.72*d.length)+Vector((0,-2.2,0)))
        return rim[k]
    for f,material in original:
        if j not in f:
            face(material,*f)
            continue
        i=f.index(j)
        f=f[i:]+f[:i]
        pairs=[(f[1],f[-1])]
        if len(f)==4 and material=='Edge':
            pairs=[(f[1],f[2]),(f[2],f[3])]
        for a,b in pairs:
            s,t=point(a),point(b)
            if len(f)==4 and len(pairs)==1:
                face(material,a,f[2],b)
            face(material,a,b,t,s)
            face('Brass',s,t,j)
            sharp([s,t])
    V[j].y+=.8

def torso(neck):
    prev=neck
    for z,rx,ry,c in [(1524,43,49,-2),(1502,45,48,0),(1483,56,53,3)]:
        row=[]
        for i in range(13):
            a=pi*i/12
            bump=2*exp(-((a-.8-(z-1500)*.012)/.23)**2)
            row.append(xyz(((rx+bump)*sin(a),c-(ry+bump)*cos(a)+4*max(0,sin(2*a)),z-7*cos(a))))
        join(prev,row,'Neck')
        prev=row
    yoke=[(0,-112,1326),(20,-126,1327),(39,-150,1328),(53,-156,1330),(60,-158,1332),
          (64,-139,1354),(67,-114,1381),(69,-87,1408),(70,-67,1426),(71,-45,1438),
          (72,-21,1446),(73,4,1449),(73,30,1444),(70,53,1434),(65,68,1414),
          (60,78,1387),(56,83,1357),(51,84,1331),(43,85,1330),(25,86,1330),(0,86,1330)]
    for frac in (.32,.65,1):
        row=[]
        for i,(x,y,z) in enumerate(yoke):
            a=pi*i/20
            z+=31*exp(-((i-11)/4.3)**2)
            v=Vector((56*sin(a),3-53*cos(a),1483-7*cos(a))).lerp(Vector((x,y,z)),frac)
            if frac<1:
                v.y+=sin(pi*frac)*(14*cos(a)-4*exp(-((i-3)/2)**2))
                v.z-=sin(pi*frac)*(5+9*exp(-(i/1.6)**2))
                if frac==.32:
                    v.y-=6*exp(-((i-3)/2)**2)
                    v.z+=3*exp(-((i-3)/2)**2)
            row.append(xyz(v))
        join(prev,row,'Skin')
        prev=row
    sharp(prev[4:18])
    # At either end the inner facing turns down the centre panel.
    outer=[(0,-144,1300),(32,-153,1300),(48,-161,1300),(53,-165,1300),(60,-167,1300),
           (80,-165,1302),(103,-152,1307),(118,-127,1330),(120,-96,1374),(120,-74,1409),
           (120,-46,1427),(120,-12,1434),(120,23,1430),(119,52,1413),(116,72,1379),
           (113,77,1339),(105,78,1309),(80,86,1304),(53,89,1302),(46,87,1300),(39,84,1300),
           (32,84,1300),(0,85,1300)]
    # Front and rear panel endpoints stay within the edge binding.
    row=rail([(x,y,z+31*exp(-((i-11)/3.4)**2)) for i,(x,y,z) in enumerate(outer)])
    join(prev[:5],row[:4],'Skin')
    join(prev[4:18],row[3:20],'Vest')
    join(prev[17:],row[19:],'Skin')
    sharp(row[7:17])
    prev=row
    # Rows follow tension around the bust, then the ribs and the waist. Each side
    # of the panel has a narrow leather return with a row of set-in brass eyelets.
    def chest(z,w,f,lift,e,b,back):
        pts=[(0,-f+lift,z),(e-10,-f+3,z),(e,-f,z),(e+11,-f-2,z),
             (e+27,-f+1,z),(e+45,-f+10,z),(.88*w,-.72*f,z),(.96*w,-.5*f,z),(w,-.24*f,z),
             (.97*w,8,z),(.89*w,.51*b,z),(.72*w,.8*b,z),(.54*w,.94*b,z),(back+6,b,z),
             (back,b-2,z),(back-7,b-4,z),(0,b-2,z)]
        return rail(pts)
    # First waist ring forms the bottom of the armhole.
    row=chest(1271,134,173,21,50,91,36)
    join(prev[:3],row[:3],'Skin')
    join(prev[2:8],row[2:7],'Vest')
    join(prev[16:21],row[11:15],'Vest')
    join(prev[20:],row[14:],'Skin')
    rim=prev[7:17]+row[11:5:-1]
    prev=row
    eyelets=[row[2]]
    for j,args in enumerate([(1243,132,169,17,45,91,34),(1218,117,150,12,38,89,31),
                    (1196,109,125,6,32,85,28),(1168,102,111,4,27,81,25),
                    (1138,95,104,4,23,80,22),(1141,91,98,3,22,76,21)]):
        row=chest(*args)
        if j==5:
            for k in row: V[k].z-=10
            sharp(prev)
            join(prev,row,'Edge')
            sharp(row)
        else:
            cross(prev[:3],row[:3],Vector((0,-1,0)))
            cross(prev[:13:-1],row[:13:-1],Vector((0,1,0)))
            join(prev[2:4],row[2:4],'Edge')
            join(prev[3:5],row[3:5],'Vest')
            eyelets.append(row[2])
            join(prev[4:13],row[4:13],'Vest')
            join(prev[12:15],row[12:15],'Edge')
        prev=row
    for i in eyelets: eyelet(i)
    for z,w,f,b in [(1127,90,90,70),(1100,93,91,72),(1081,102,97,79)]:
        row=[xyz((w*sin(a),-(f if cos(a)>0 else b)*cos(a),z-12*cos(a))) for a in
             (i*pi/12 for i in range(13))]
        join(prev,row,'Skin')
        prev=row
    return rim,prev

def arm(rim):
    arms.base=Vector((363,-11,946))
    arms.h=Vector((.377,-.084,-.92)).normalized()
    arms.normal=arms.h.cross(Vector((.58,.8,-.1))).normalized()
    arms.across=arms.normal.cross(arms.h)
    # Root starts on the shoulder crown and runs toward the back.
    prev=rim[4:]+rim[:4]
    rings=[]
    for j,(x,y,z,w,r,tilt,mat) in enumerate([
        (144,-8,1375,85,73,87,'Arm'),(159,-7,1378,78,74,79,'Arm'),
        (175,-6,1364,62,63,65,'Arm'),(189,-5,1330,51,54,64,'Arm'),
        (205,0,1284,44,46,64,'Arm'),(225,6,1238,40,42,65,'Arm'),
        (239,10,1202,35,38,65,'Arm'),(247,11,1187,35,37,65,'Arm'),
        (255,10,1171,36,39,65,'Arm'),(270,8,1141,39,41,66,'Arm'),
        (279,6,1121,39,40,68,'Arm'),(280,6,1119,44,45,68,'Edge'),
        (286,5,1106,43,44,68,'Wrap'),(310,1,1062,38,40,69,'Guard'),
        (316,0,1049,37,39,69,'Wrap'),(353,-7,970,28,30,70,'Guard'),
        (357,-9,960,30,32,70,'Wrap'),(362,-11,949,29,31,70,'Wrap'),
        (363,-11,946,21,26,70,'Edge')]):
        n=16 if j<2 or j>=18 else 12
        row=[]
        for i in range(n):
            t=tau*i/n
            a=radians(tilt)
            u=cos(t)*w
            v=sin(t)*r
            speed=8*cos(t+.5) if j in (13,14) else 0
            loc=Vector((x+u*cos(a),y+v,z+u*sin(a)+speed))
            if j>=15:
                loc=Vector((x,y,z))+arms.normal*u+arms.across*v
            row.append(xyz(loc))
        if j in (11,12,16,18): sharp(prev,True)
        join(prev,row,mat,True)
        prev=row
        rings.append(row)
    fair(rim+[k for r in rings[:4] for k in r],.32,2)
    fair([k for r in rings[4:10] for k in r],.19)
    arms.hand(prev[-4:]+prev[:-4])
