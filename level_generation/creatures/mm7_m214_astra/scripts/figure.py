from mesh import *

def rail(points):
    return [xyz(q) for q in points]

def cross(a,b,normal,under='Skin',middle=None):
    # Half of an X, with a raised intersection. The other half shares both axial vertices.
    x,y,z=a
    u,v,w=b
    if middle is None:
        c=V[x].lerp(V[u],.5)+normal*5.2
        dz=(V[x]-V[u]).normalized()*5.1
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
    mid=cross(a[2:],b[2:],normal,'Trousers')
    cross(a[2::-1],b[2::-1],normal,'Trousers',middle=mid)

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
    yoke=[(0,-112,1326),(14,-126,1327),(24,-150,1328),(30,-156,1330),(35,-158,1332),
          (39,-139,1354),(43,-114,1381),(48,-87,1408),(54,-67,1426),(71,-45,1438),
          (72,-21,1446),(73,4,1449),(73,30,1444),(70,53,1434),(65,68,1414),
          (60,78,1387),(56,83,1357),(51,84,1331),(43,85,1330),(25,86,1330),(0,86,1330)]
    for frac in (.32,.65,.92,1):
        row=[]
        for i,(x,y,z) in enumerate(yoke):
            a=pi*i/20
            z+=31*exp(-((i-11)/4.3)**2)
            v=Vector((56*sin(a),3-53*cos(a),1483-7*cos(a))).lerp(Vector((x,y,z)),frac)
            if frac<.92:
                v.y+=sin(pi*frac)*(14*cos(a)-4*exp(-((i-3)/2)**2))
                v.z-=sin(pi*frac)*(5+9*exp(-(i/1.6)**2))
                if frac==.32:
                    v.y-=6*exp(-((i-3)/2)**2)
                    v.z+=3*exp(-((i-3)/2)**2)
            if frac==.92:
                v.y+=6*cos(a)
                v.x-=min(7,v.x*.17)
            row.append(xyz(v))
        first=len(F)
        join(prev,row,'Vest' if frac==1 else 'Skin')
        if frac>=.65:
            for j in range(first+11,len(F)): parts[j]='Vest'
        prev=row
    # Keep the collar trim on the edges, not across the upper chest.
    for j in range(len(F)-20,len(F)):
        if j<len(F)-16: parts[j]='Skin'
        elif j>=len(F)-3: parts[j]='Vest'
    front=prev[4:10][::-1]
    sharp(prev[4:18])
    # At either end the inner facing turns down the centre panel.
    outer=[(0,-144,1300),(17,-153,1300),(32,-161,1300),(43,-165,1300),(60,-167,1300),
           (80,-165,1302),(103,-152,1307),(118,-127,1330),(120,-96,1374),(120,-74,1409),
           (120,-46,1427),(120,-12,1434),(120,23,1430),(119,52,1413),(116,72,1379),
           (113,77,1339),(105,78,1309),(80,86,1304),(53,89,1302),(46,87,1300),(39,84,1300),
           (32,84,1300),(0,85,1300)]
    # Front and rear panel endpoints stay within the edge binding.
    row=rail([(x,y,z+31*exp(-((i-11)/3.4)**2)) for i,(x,y,z) in enumerate(outer)])
    join(prev[:4],row[:3],'Skin')
    join(prev[3:5],row[2:4],'Vest')
    join(prev[4:18],row[3:20],'Vest')
    join(prev[17:],row[19:],'Vest')
    sharp(row[7:17])
    prev=row

    def chest(z,w,f,lift,e,b,back):
        e=min(e,32)+15*exp(-((z-1196)/97)**2)
        w=max(w,108)
        pts=[(0,-f+lift,z),(e-10,-f+3,z),(e,-f,z),(e+11,-f-2,z),
             (e+27,-f+1,z),(e+45,-f+10,z),(.88*w,-.72*f,z),(.96*w,-.5*f,z),(w,-.24*f,z),
             (.97*w,8,z),(.89*w,.51*b,z),(.72*w,.8*b,z),(.54*w,.94*b,z),(back+6,b,z),
             (back,b-2,z),(back-7,b-4,z),(0,b-2,z)]
        return rail(pts)
    # First waist ring forms the bottom of the armhole.
    row=chest(1271,134,173,21,50,91,36)
    join(prev[:3],row[:3],'Skin')
    join(prev[2:4],row[2:4],'Vest')
    join(prev[3:8],row[3:7],'Vest')
    join(prev[16:21],row[11:15],'Vest')
    join(prev[20:],row[14:],'Vest')
    rim=prev[7:17]+row[11:5:-1]
    front.extend([prev[2],row[2]])
    prev=row
    for j,args in enumerate([(1243,132,169,17,45,91,34),(1218,117,150,12,38,89,31),
                    (1196,109,125,6,32,85,28),(1168,102,111,4,27,81,25),
                    (1138,95,104,4,23,80,22),(1141,91,98,3,22,76,21)]):
        row=chest(*args)
        if j==5:
            for k in row: V[k].z-=10
            sharp(prev)
            join(prev,row,'Vest')
            sharp(row)
        else:
            join(prev[:3],row[:3],'Skin' if j<4 else 'Vest')
            join(prev[:13:-1],row[:13:-1],'Vest')
            join(prev[2:4],row[2:4],'Vest')
            join(prev[3:5],row[3:5],'Vest')
            front.append(row[2])
            join(prev[4:13],row[4:13],'Vest')
            join(prev[12:15],row[12:15],'Vest')
        prev=row

    # The vest edge rolls over its inner facing at the open front and the hem.
    piping(front+[row[2]],6.8,False)
    hem.extend(row[::2])
    for z,w,f,b in [(1127,103,92,76),(1092,105,95,78),(1054,115,98,86),(1016,132,102,97)]:
        row=[xyz((w*sin(a),-(f if cos(a)>0 else b)*cos(a),z-(52 if z==1016 else 15)*max(0,cos(a))**3)) for a in
             (i*pi/12 for i in range(13))]
        join(prev,row,'Skin')
        prev=row
    return rim,prev

def arm(rim):
    # Root starts on the shoulder crown and runs toward the back.
    prev=rim[4:]+rim[:4]
    # Round off the corners of the scye and add an intermediate row.
    for _ in range(5):
        targets=[V[k]*.5+(V[prev[j-1]]+V[prev[(j+1)%16]])*.25 for j,k in enumerate(prev)]
        for k,q in zip(prev,targets):V[k]=q
    rings=[]
    for j,(x,y,z,w,r,tilt,mat) in enumerate([
        (144,-8,1375,85,73,87,'Arm'),(159,-7,1378,78,74,79,'Arm'),
        (175,-6,1364,62,63,65,'Arm'),(189,-5,1330,51,54,64,'Arm'),
        (205,0,1284,44,46,64,'Arm'),(225,6,1238,40,42,65,'Arm'),
        (239,10,1202,35,38,65,'Arm'),(247,11,1187,35,37,65,'Arm'),
        (255,10,1171,36,39,65,'Arm'),(270,8,1141,39,41,66,'Arm'),
        (279,6,1121,39,40,68,'Arm'),(280,6,1119,44,45,68,'Vest'),
        (286,5,1106,43,44,68,'Wrap'),(310,1,1062,38,40,69,'Guard'),
        (316,0,1049,37,39,69,'Wrap'),(353,-7,970,28,30,70,'Guard'),
        (357,-9,960,30,32,70,'Wrap'),(362,-11,949,31,34,70,'Wrap'),
        (363,-11,946,24,27,70,'Vest')]):
        n=16 if j<2 or j>=18 else 12
        row=[]
        for i in range(n):
            t=tau*i/n
            a=radians(tilt)
            if j>=11:a=radians(np.interp(j,[11,14,16],[57,40,25]))
            u=cos(t)*w
            v=sin(t)*r
            speed=8*cos(t+.5) if j in (13,14) else 0
            loc=Vector((x+u*cos(a),y+v,z+u*sin(a)+speed))
            row.append(xyz(loc))
        if j==0:
            middle=[xyz(V[k].lerp(V[m],.53)) for k,m in zip(prev,row)]
            join(prev,middle,'Arm',True)
            prev=middle
        if j in (11,12,16,18): sharp(prev,True)
        join(prev,row,mat,True)
        prev=row
        rings.append(row)
    fair(rim+[k for r in rings[:4] for k in r],.32,2)
    fair([k for r in rings[4:10] for k in r],.19)
    cap(prev,'Wrap')
    piping(rim,7.7,True)

hem=[]
def piping(path,r,closed):
    centers=[V[i].copy() for i in path]
    for i,c in enumerate(centers):
        a=centers[i-1] if i or closed else c
        b=centers[(i+1)%len(path)] if i+1<len(path) or closed else c
        t=(b-a).normalized()
        if closed and c.z>1200: c+=Vector((c.x,c.y*1.35,0)).normalized()*2.2
        if i==0: u=t.orthogonal().normalized()
        v=t.cross(u).normalized()
        u=v.cross(t)
        row=ring(5,lambda f:c+(u*sin(f)+v*cos(f))*r)
        if i: join(prev,row,'Edge',True)
        else: first=row
        prev=row
    if closed: join(prev,first,'Edge',True)
    else:
        cap(first,'Edge')
        cap(prev,'Edge')
