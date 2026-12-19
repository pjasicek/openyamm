"""Sweep the back of the crown into a continuous fall over the yoke. Distances are mm."""
from mesh import *

rails=[]
ends=[]
notches=[]
creases_lock=set()
def drape(start,ids,remap):
    def row(j):
        a=[remap[start+32*j+i] for i in range(21,32)]
        return [remap[ids[start+32*j+i]] for i in range(21,31)]+a[::-1]
    roots,back=row(0),row(1)
    spans=[0,3,5,7,9,11,13,15,17,20]
    def fold(a,b):
        creases_lock.add(tuple(sorted((a,b))))
    def across(pts,j):
        # Column offsets are staggered so the highlights continue around the shoulders.
        out=[]
        for i in range(21):
            side=1 if i>10 else -1
            q=min(i,20-i)
            a,b,c=pts[q]
            x,y,z=a*side,b,c
            u=min(1,(y+6)/70)
            x+=u*(-2+3*sin(q*.55+j*.41))*min(1,(j+6)/4)
            x*=1+(.04 if side<0 else -.022)*min(1,(j+6)/4)
            n=Vector((side*a,y+5,0)).normalized()
            strength=np.interp(j,[-6,-4,-2,0,3],[0,.14,.53,.9,1])
            wave=0 if i in spans else [3.8,5.8,4.2,6,4.9,6.2,4,5.2,4.1][np.searchsorted(spans,i)-1]
            out.append(Vector((x,y,z))+n*wave*strength)
        return out
    # Carry the dome across the former join with the same radius slope as the fall.
    crown=[]
    for j,w,y0,y1,z0,z1 in [(6,86,28,106,1565,1535),(4,91,23,113,1538,1510),
                          (2,95,20,118,1514,1488),(1,97,15,122,1494,1468)]:
        pts=[]
        for i in range(11):
            a=pi*i/20
            pts.append([w*cos(a),y0+(y1-y0)*sin(a),z1+(z0-z1)*(1-sin(a))])
        loop=row(j)
        for i,(k,pos) in enumerate(zip(loop,across(pts,-j+1))):
            blend=min(1,min(i,20-i)*.37)*min(1,(7-j)/4)
            V[k]=V[k].lerp(pos,blend)
        crown.append(loop)
    # Re-space the back of the dome where the twenty columns thin towards the crown.
    # Retain the scalp margin above the ear.
    for j,end in [(7,start+7*32+28),(8,start+7*32+29+25),(9,start+7*32+29+26+22)]:
        for i in range(10):
            for at in (lambda k:k,ids.get):
                v=V[remap[at(end-i)]]
                t=np.clip((8.5-i)/4,0,1)
                target=[1548,1565,1581][j-7]+.23*i*i
                v.z+=(target-v.z)*t
                v.y+=t*[3.5,2.4,1.1][j-7]
    # Keep the short helix attachment and the return around it on separate planes.
    for sign,at in [(-1,ids.get),(1,lambda k:k)]:
        for i,(x,y,z) in enumerate([(74,15,1531),(75,19,1523),(77,19,1512),
                                    (81,19,1501),(72,17,1492),(66,21,1485),(61,14,1483)]):
            V[remap[at(start-143+i)]]=Vector((sign*x,y,z))
    for i,k in enumerate(roots):
        if i in (0,20):
            V[k]=Vector((86*np.sign(i-10),19,1501))
            continue
        t=(10-i)*pi/20
        V[k]=Vector((-72*sin(t),16+48*cos(t),1486-16*cos(t)))
        if i in (1,19):V[k]=Vector((74*np.sign(i-10),27,1488))
        if i in (2,18):V[k]=Vector((70*np.sign(i-10),30,1482))
    # The underside clears the rising back of the collar, then returns to the tunic.
    rows=[
      [(96,15,1477),(99,27,1468),(97,38,1461),(92,54,1456),(86,76,1452),(75,85,1450),
       (62,99,1449),(49,110,1448),(32,118,1447),(15,123,1446),(0,125,1446)],
      [(103,8,1449),(103,20,1446),(100,35,1442),(96,51,1439),(94,77,1433),(83,92,1429),
       (67,101,1427),(50,114,1426),(33,122,1425),(14,127,1424),(0,129,1424)],
      [(111,6,1424),(111,21,1423),(110,40,1420),(107,59,1418),(103,79,1413),(90,94,1409),
       (72,107,1405),(54,118,1402),(35,127,1399),(15,131,1397),(0,133,1395)],
      [(120,13,1414),(121,36,1414),(118,56,1410),(113,74,1400),(106,89,1390),(94,103,1381),
       (76,115,1374),(56,124,1362),(37,131,1359),(17,135,1357),(0,136,1356)],
      [(119,46,1409),(115,65,1398),(108,79,1384),(99,92,1373),(86,105,1353),(75,111,1346),
       (61,118,1339),(46,125,1332),(32,129,1328),(15,131,1326),(0,131,1325)]]
    under=[
      [(90,20,1478),(79,26,1471),(75,33,1469),(68,41,1467),(63,52,1449),(54,62,1448),
       (45,69,1447),(35,74,1447),(24,77,1446),(13,78,1446),(0,79,1446)],
      [(93,14,1450),(85,23,1449),(81,33,1447),(78,39,1433),(73,51,1433),(67,65,1432),
       (55,79,1432),(43,87,1432),(30,94,1431),(14,97,1431),(0,98,1431)],
      [(101,8,1424),(97,21,1425),(94,38,1424),(93,55,1421),(88,67,1419),(77,81,1412),
       (62,89,1408),(46,99,1405),(30,103,1403),(14,106,1400),(0,107,1400)],
      [(112,13,1413),(111,33,1410),(107,49,1406),(101,62,1396),(92,74,1389),(82,84,1381),
       (66,98,1374),(52,110,1361),(33,115,1359),(16,118,1356),(0,119,1355)],
      [(115,43,1404),(110,60,1395),(104,74,1380),(95,86,1369),(84,99,1353),(73,107,1346),
       (60,114,1339),(45,118,1332),(31,121,1328),(15,123,1326),(0,124,1325)]]
    prev=back+roots[::-1]
    for j,(top,bottom) in enumerate(zip(rows,under),1):
        outside=[xyz(v) for v in across(top,j)]
        inside=[xyz(((-1 if i<10 else 1)*x,y,z)) for i,(x,y,z) in enumerate(bottom+bottom[-2::-1])]
        if j>=4:
            for i,k in enumerate(outside):
                q=min(i,20-i)
                if q>6:continue
                x,y,z=top[q]
                sign=np.sign(i-10)
                wave=(0,2,3,1,0,2,2)[q]
                V[k]=Vector((sign*x,y+wave,z+wave))
        loop=outside+inside[::-1]
        join(prev,loop,'Hair',True)
        for k in (0,20,21,41):fold(prev[k],loop[k])
        prev=loop
        crown.append(outside)
    # Continuous almost to the hem. Six short scallops share a return at each notch.
    cuts=[0,4,7,10,13,16,20]
    notches.extend(outside[i] for i in cuts[1:-1])
    edges=[
      [(-114,74,1375),(-110,81,1364),(-103,89,1354),(-94,97,1344),(-84,104,1339)],
      [(-80,108,1333),(-70,113,1324),(-60,115,1319),(-47,118,1321)],
      [(-43,120,1317),(-31,123,1309),(-16,125,1307),(-4,125,1311)],
      [(1,125,1310),(14,125,1305),(28,123,1308),(41,120,1316)],
      [(45,118,1320),(59,116,1316),(71,112,1321),(80,105,1331)],
      [(85,104,1337),(96,97,1342),(104,90,1353),(111,81,1364),(115,73,1376)]]
    for m,(a,b) in enumerate(zip(cuts,cuts[1:])):
        count=b-a+1
        prev=outside[a:b+1]+inside[a:b+1][::-1]
        mid=[2,5,8,12,15,18][m]
        rail=[loop[mid] for loop in crown]
        for layer,top in [(7,start+7*32+28),(8,start+7*32+29+25),(9,start+7*32+29+26+22)]:
            k=abs(mid-10)
            if k<=6 or layer==7:
                rail.insert(0,remap[ids[top-k] if mid<10 else top-k])
        fold(prev[0],prev[-1])
        fold(prev[count-1],prev[count])
        for t in [.37,.73,1.]:
            front,inner=[],[]
            for i,edge in enumerate(edges[m]):
                x,y,z=edge
                normal=Vector((.33*x,y,max(0,z-1336))).normalized()
                p=Vector(edge)
                relief=sin(pi*i/(count-1))
                offset=normal*(sin(pi*t)*(.3+.8*relief))
                front.append(xyz(V[outside[a+i]].lerp(p+normal*3.7,t)+offset))
                inner.append(xyz(V[inside[a+i]].lerp(p,t)))
            loop=front+inner[::-1]
            join(prev,loop,'Hair',True)
            for k in (0,count-1,count,-1):fold(prev[k],loop[k])
            rail.append(front[mid-a])
            prev=loop
        for k in range(len(prev)):fold(prev[k],prev[(k+1)%len(prev)])
        cap(prev,'Hair')
        ends.append(prev)
        rails.append(rail)
    creases.update(creases_lock)
    round_crown()

def round_crown():
    # Subdivide the long chords of the rear silhouette and lift their midpoints.
    for a,b,rise in [(959,991,1.35),(991,1021,1.2),(1021,1048,1.7),(1072,1093,2),
                     (1109,1122,1.7),(1122,1131,1.9)]:
        for sign in [1,-1]:
            if sign<0:
                def mirror_id(k):
                    x,y,z=V[k]
                    return min(range(1136,2240),key=lambda j:(V[j]-Vector((-x,y,z))).length)
                a,b=mirror_id(a),mirror_id(b)
            mid=V[a].lerp(V[b],.5)
            n=Vector((mid.x,0,mid.z-1551)).normalized()
            k=xyz(mid+n*rise)
            pair=[j for j,f in enumerate(F) if a in f and b in f]
            assert len(pair)==2,(a,b,pair)
            for j in pair:
                f=F[j]
                assert parts[j]=='Hair'
                u=next(i for i,v in enumerate(f) if {v,f[(i+1)%len(f)]}=={a,b})
                f=f[u:]+f[:u]
                F[j]=(f[0],k,f[-1])
                face('Hair',k,*f[1:])
