"""Stiff collar, wing shells, pendant and girdle."""
from mesh import *

def collar():
    # Open at the throat. A binding wraps both ends and the upswept top.
    rails=[]
    # X, Y, Z of the rolled edge. Long sweep in profile and a curved return at the jaw.
    lip=[(0,125,1550),(43,119,1549),(84,103,1545),(116,78,1537),
         (135,47,1528),(141,15,1519),(134,-20,1509),(116,-54,1496),
         (91,-80,1481),(74,-86,1457),(57,-104,1441)]
    for j in range(8):
        row=[]
        for i in range(-10,11):
            a=pi-i*(pi-.60)/10
            c=cos(a)
            t=max(0,c)
            x,y,z=lip[abs(i)]
            z0=1447-32*t**2.35+10*sin(a)**2-42*t**12
            x0=89*abs(sin(a))+6*t**9
            y0=-91*c-13*t-39*t**9
            h=[0,.47,.86,1,1,.86,.47,0][j]
            bend=[0,7.8,5.1,0,6.2,11.3,14,6.2][j]*(1-.47*t)
            xx=x0+(x-x0)*h-bend*abs(sin(a))
            yy=y0+(y-y0)*h+bend*c
            if abs(i)==10:
                xx=63.5+3*h-bend
                yy=-85-6*h+.69*bend
                z0=1418
            row.append(xyz((np.sign(i)*xx,yy,z0+(z-z0)*h-(1.2 if j==4 else 0))))
        rails.append(row)
    for i,tag in enumerate(['Collar','Collar','Collar','Gold','Brocade','Brocade','Brocade','Binding']):
        a,b=rails[i],rails[(i+1)%8]
        if i in (0,3,4,7):sharp(a)
        join(a,b,tag)
    for i in (0,-1):
        edge=[r[i] for r in rails]
        sharp(edge,True)
        cap(edge,'Gold')
    return rails

def wings():
    ids=[]
    for sign in (-1,1):
        start=len(V)
        grid=[]
        for j in range(4):
            row=[]
            for k in range(-7,8):
                t=abs(k)/7
                # The outer edge sweeps back into the chest at both ends.
                a=pi*t/2
                x=np.interp(t,np.arange(8)/7,[
                    [134,133,130,128,126,126,128,133],
                    [185,183,176,168,158,150,144,141],
                    [210,208,203,192,178,160,148,142],
                    [234,232,224,210,191,169,156,147]][j])
                z=np.interp(t,np.arange(8)/7,[
                    [1449,1446,1441,1433,1424,1408,1388,1359],
                    [1446,1444,1439,1428,1411,1394,1377,1355],
                    [1463,1458,1447,1431,1413,1398,1381,1355],
                    [1487,1471,1443,1419,1393,1373,1354,1330]][j])
                y=(104+5*j)*sin(a)*np.sign(k)-3
                row.append(xyz((sign*x,y,z)))
            grid.append(row)
        inner=[]
        for j,row in enumerate(grid):
            inner.append([xyz(V[i]+Vector((0,-6.8*sin((k-7)*pi/14),-6.8*cos((k-7)*pi/14)))) for k,i in enumerate(row)])
        for rows in (grid,inner):
            for j in range(3):
                join(rows[j],rows[j+1],'Gold' if j==2 else 'Wing')

            sharp(rows[0])
            sharp(rows[-1])
            for i in (0,-1):sharp([r[i] for r in rows])
        for i in (0,-1):
            join(grid[i],inner[i],'Gold')
            join([r[i] for r in grid],[r[i] for r in inner],'Gold')
        ids.append(list(range(start,len(V))))
    return ids

def belt():
    band=[]
    for z,r,b in [(1147,128,116),(1147,132,120),(1109,139,123),(1109,135,119)]:
        row=ring(16,lambda a:(r*sin(a),-b*cos(a),z))
        sharp(row,True)
        band.append(row)
    for j in range(4):join(band[j-1],band[j],'Belt',True)
    roses=[]
    for i in range(16):
        a=tau*i/16
        x=Vector((cos(a),sin(a),0))
        n=Vector((sin(a),-cos(a),0))
        center=Vector((135.5*sin(a),-(120.2 if i==0 else 121.5)*cos(a),1128))
        r=25 if i==0 else 18
        rows=[]
        for d,radius in [(2.1,r),(7.7,r),(6.1,.60*r)]:
            row=[]
            segments=[6,8,4][len(rows)]
            for k in range(segments):
                t=tau*k/segments
                row.append(xyz(center+n*(d-.11*radius*sin(t))+radius*(cos(t)*x+Vector((0,0,sin(t))))))
            sharp(row,True)
            rows.append(row)
        join(rows[0],rows[1],'Gold',True)
        join(rows[1],rows[2],'Gold',True)
        cap(rows[0],'Gold')
        peak=xyz(center+n*10.1)
        for k,v in enumerate(row):face('Gold',row[k-1],v,peak)
        roses.append(sum(rows,[])+[peak])
    return roses

def pendant():
    rows=[]
    for u,b,w in [(0,128,12),(0,133,12),(0,139,-6),(0,134,-6)]:
        row=[]
        for i in range(-4,5):
            a=i*.139
            row.append(xyz((109*sin(a),-b*cos(a)+6*sin(a)**2+21*cos(a)**4+(11 if w>0 else 0),1399+122*(1-cos(a))+w)))
        sharp(row)
        rows.append(row)
    for i in range(4):join(rows[i-1],rows[i],'Gold')
    for i in (0,-1):cap([r[i] for r in rows],'Gold')
    prev=[]
    for r,y,name in [(21,-140,'Gold'),(21,-146,'Gold'),(16,-147,'Gold'),(11,-155,'Gem')]:
        row=ring(9,lambda a:(r*cos(a),y+13.2+.34*r*sin(a),1371+r*sin(a)))
        if prev:join(prev,row,name,True)
        else:cap(row,'Gold')
        if name=='Gold':sharp(row,True)
        prev=row
    cap(prev,'Gem')
    p=[xyz((0,-139.5,1350)),xyz((10,-139.5,1342)),xyz((0,-139.5,1322)),xyz((-10,-139.5,1342))]
    for y in (-146,-135):
        m=xyz((0,y,1341))
        for i,k in enumerate(p):face('Gold',p[i-1],k,m)

def ornaments(sections):
    sections.update(collar=collar(),wings=wings(),roses=belt())
    pendant()
