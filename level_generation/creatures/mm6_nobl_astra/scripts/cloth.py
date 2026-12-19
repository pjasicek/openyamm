"""Panel, heavy wool mantle and fluted cape, all with real returns."""
from mesh import *
def sheet(rows,tag,offset):
    def indices(j,r):
        if tag=='Mantle' and 0<j<len(rows)-1:return range(0,len(r),2)
        return range(len(r))
    other=[[xyz(V[r[i]]+offset(j,i,r[i])) for i in indices(j,r)] for j,r in enumerate(rows)]
    for layer,name in ((rows,tag),(other,'Lining')):
        for a,b in zip(layer,layer[1:]):join(a,b,name)
    def edge(layer):
        return layer[0]+[r[-1] for r in layer[1:-1]]+layer[-1][::-1]+[r[0] for r in layer[-2:0:-1]]
    a,b=map(edge,(rows,other))
    if tag=='Panel':
        join(rows[0],other[0],'Return')
        join(rows[-1],other[-1],'Return')
    if tag in ('Mantle','Panel'):
        for i in (0,-1):join([r[i] for r in rows],[r[i] for r in other],'Return')
    else: join(a,b,'Return',True)
    sharp(a,True)
    sharp(b,True)
    return other

def panels(S):
    start=len(V)
    for side in (-1,1):
        rows=[]
        for j,(z,w,r) in enumerate([(993,158,134),(912,164,136),(793,159,141),(672,128,137),(555,104,137)]):
            row=[]
            for i in range(-5,6):
                t=i/5
                a=t*(1.16-.07*j)
                d=(1.4*sin(10*t+.43*j)+cos(7*t-.64*j))*(0 if not j else 3.1)
                x=w*sin(a)
                y=side*(r*cos(a)+d)
                h=z-(35*sin(a) if j==0 else 0)+max(0,j-2)**2*(14*t*t+2*sin(5*t))
                if j==0:y=side*((134 if side<0 else 120)*cos(a))
                if j==1:y=side*((134 if side<0 else 127)*cos(a)+d*.4+6*max(0,-side)+7*t*t)
                if j>=2:y+=side*(42*t*t+.25*d)
                if side>0 and j==2:h-=28-30*t*t
                row.append(xyz((x,y,h)))
            rows.append(row)
            if side==1 and j==2:break
        sheet(rows,'Panel',lambda j,i,k:Vector((0,-side*4,0)))
    S['panels']=[start,len(V)]

def cape(S):
    start=len(V)
    rows=[]
    for j,(z,w,r,side) in enumerate([(1312,199,137,94),(1245,225,175,90),(1090,255,207,91),
                                      (903,300,240,64),(680,351,268,25),(478,389,293,25),(261,503,321,22)]):
        row=[]
        for i in range(-13,14):
            t=i/13
            p=pi*(5.6*t+.46*t*t+.48*t**3)+.49*sin(8*t+.24*j)+.44
            wave=sin(p)*(1+.25*sin(11*t+.8))+.09*sin(2*p)
            fold=wave*(6+j*4.15)
            x=w*t+5*t*wave
            y=side+(r-side)*(1-abs(t)**3.6)+fold
            h=z+(j/6)**3*(12*wave-10*cos(5*t)+11*t+12*(1-t**4))
            if abs(i)>=11:
                u=(abs(i)-10)/3
                y+=12*u**3*(j/6)**3
                x-=t*4*u**5*(j/6)**4
                h+=27*u**6*(j/6)**5
            row.append(xyz((x,y,h)))
        rows.append(row)
    other=sheet(rows,'Cape',lambda j,i,k:Vector((0,-7,0)))
    S['cape']=rows
    S['cape_inside']=other
    S['back']=[start,len(V)]

def mantle(S):
    start=len(V)
    rows=[]
    for j,(w,f,b,z) in enumerate([(101,101,112,1453),(154,118,129,1439),(211,140,151,1413),
                                   (254,145,168,1375),(278,153,187,1330),(296,152,192,1289)]):
        row=[]
        for i in range(33):
            t=(i-16)/16
            a=(pi-.52+.065*j)*t
            s,c=sin(a),cos(a)
            x=w*s
            y=(b if c>0 else f)*c*(1+.29*s*s)
            q=(1.63*sin(8*a+j*.28)+.42*sin(13*a+.27*j))*min(j,3.1)
            x+=q*s
            y+=(q+9*(j==0))*c
            y-=6*max(-c,0)
            h=z+max(-c,0)**4*([0,-6,0,18,47,102][j])*exp(-2.9*max(0,abs(s)-.2))
            if j<3:h-=max(0,-c)**3*(40-12*j)
            m=min(i,32-i)
            if m<=2:
                target=[(42,-101,1423),(44,-112,1407),(46,-124,1391),(48,-134,1381),(50,-143,1366),(56,-147,1356)][j]
                x=np.sign(s)*(target[0]+m*(14+2.6*j))
                h=np.interp(m,[0,1,2],[target[2],[1436,1421,1405,1386,1356,1333][j],[1441,1427,1405,1379,1342,1313][j]])
                y=target[1]+m*(4-j*.85)
            h+=q*.51
            row.append(xyz((x,y,h)))
        rows.append(row)
    # Bend the silhouette through the shoulder without spending extra rings on the straight hem.
    stations=[0,1,1.5,2,2.5,3,3.5,4,5]
    def between(j):
        if j==int(j):return rows[int(j)]
        n=int(j)
        return [xyz((9*(V[b]+V[c])-V[a]-V[d])/16) for a,b,c,d in zip(*rows[n-1:n+3])]
    rows=[between(j) for j in stations]
    def inset(j,i,k):
        a=(pi-.52+.065*stations[j])*(i-16)/16
        b=8+3*(0<stations[j]<5)
        return Vector((-b*sin(a),-b*cos(a),-8*(1-stations[j]/5)))
    inner=sheet(rows,'Mantle',inset)
    S['mantle']=rows
    S['mantle_in']=inner
    # Build the section in final metric coordinates once the garment has been fitted.
    rope=[]
    for j in range(33):
        course=[xyz((0,0,0)) for k in range(8)]
        if rope:join(rope[-1],course,'Cord')
        rope.append(course)
    for k,seam in ((0,rows[-1]),(-1,inner[-1])):
        join(seam,[r[k] for r in rope],'Cord')
    for i in (0,-1):cap([rows[-1][i]]+rope[i]+[inner[-1][i]],'Cord')
    S['rope']=rope
    S['shoulders']=[start,len(V)]

def fit_cord(S):
    rails=np.array([[V[k][:] for k in S[key][-1]] for key in ('mantle','mantle_in')])
    centre=rails.mean(axis=0)
    rope=S['rope']
    for j,course in enumerate(rope):
        t=j*32/(len(rope)-1)
        p=Vector([np.interp(t,np.arange(33),v) for v in centre.T])
        axis=Vector(centre[min(j+1,32)]-centre[max(0,j-1)]).normalized()
        normal=Vector([np.interp(t,np.arange(33),v) for v in (rails[0]-rails[1]).T])
        down=normal.cross(axis).normalized()
        normal=axis.cross(down)
        for k,ang in zip(course,np.linspace(-30,210,8)):
            V[k]=p+down*10.0+9.25*(normal*cos(radians(ang))+down*sin(radians(ang)))

def collar(S):
    start=len(V)
    rows=[]
    for w,f,b,z in [(89,110,96,1474),(89,111,96,1481),(81,102,88,1481)]:
        row=[]
        for j in range(-10,11):
            a=(pi-.46)*j/10
            c=cos(a)
            row.append(xyz((w*sin(a),6+(b if c>0 else f)*c,z-19*max(0,-c)**3+3*c-5*max(0,c)**2)))
        rows.append(row)
    # Shared seams on both sides close the neck opening all the way to the front corners.
    outer,inner=S['mantle'][0],S['mantle_in'][0]
    join(outer,rows[0],'Collar')
    join(inner,rows[-1],'Collar')
    for a,b in zip(rows,rows[1:]):join(a,b,'Gold')
    for a in rows:sharp(a)
    for i in (0,-1):cap([outer[i]]+[r[i] for r in rows]+[inner[i]],'Gold')
    S['collar']=[start,len(V)]

def button(x,y,z,w,h,depth,tilt=0):
    rings=[]
    for u,b in [(1,0),(1,.42),(.63,.65)]:
        rings.append(ring(16 if w>20 else 12,lambda a:(x+w*u*sin(a),y-depth*b+tilt*h*u*cos(a),z+h*u*cos(a))))
    tube(rings,'Gold',False)
    cap(rings[0],'Return')
    top=xyz((x,y-depth*1.28,z))
    for j,k in enumerate(rings[-1]):face('Gem',rings[-1][j-1],k,top)
    for r in rings[:3]:sharp(r,True)

def ornaments(S):
    start=len(V)
    rows=[]
    outline=[(0,22),(75,26),(88,24),(93,17),(91,4),(86,-1),(70,-5),(52,-14),(38,-24)]
    for u,v in [(1,0),(1,8),(.88,11)]:
        path=outline+[(-x,z) for x,z in outline[:0:-1]]
        r=[xyz((x*u,-152+z*u*.54-v,z*u+1373)) for x,z in path]
        if rows:join(rows[-1],r,'Gold',True)
        rows.append(r)
        sharp(r,True)
    for r,v in [(rows[0],0),(rows[-1],11)]:
        c=xyz((0,-152-v,1373))
        for i,k in enumerate(r):face('Gold',k,r[i-1],c)
    for s in (-1,1):
        button(77*s,-157.5,1385,12,11,8,tilt=.54)
        tube([ring(4,lambda a:(x*s+4.1*sin(a),y+1.6*cos(a),z-3*s*sin(a)))
              for x,y,z in [(45,-168,1346),(32,-140,1325),(17,-136,1298),(5,-138,1279)]],'Gold')
    button(0,-139,1264,13,15,8)
    S['clasp']=[start,len(V)]
    start=len(V)
    button(0,-128.4,1100,42,21,15)
    for kind in ('buckle','hook'):
        path=[(19,1043),(67,1029),(63,981),(15,995),(19,1043)] if kind=='buckle' else [(67,974),(76,925),(86,916),(98,924),(112,967)]
        rings=[]
        for i,(x,z) in enumerate(path):
            u,v=np.subtract(path[(i+1)%(len(path)-1)],path[(i-1)%(len(path)-1)]) if kind=='buckle' else np.subtract(path[min(i+1,4)],path[max(i-1,0)])
            length=np.hypot(u,v)
            y=-138*sqrt(1-(x/162)**2)-7
            y+=(7 if i in (0,1,4) else .55) if kind=='buckle' else -4.5
            rings.append(ring(4,lambda a:(x+7*v/length*sin(a),y+4*cos(a),z-7*u/length*sin(a))))
        if kind=='buckle':
            del V[-4:]
            rings[-1]=rings[0]
        tube(rings,'Gold',kind=='hook')
    S['buckles']=[start,len(V)]

def sheath(S):
    start=len(V)
    rows=[]
    for dz,w,b in [(6,27,10),(0,28,12),(0,34,17),(49,30,15),(50,26,12),
                   (626,16,9),(628,19,11),(682,6,5)]:
        rows.append(ring(8,lambda a:(188+.076*dz+.84*b*cos(a)+.54*w*sin(a),
                                    -27+.314*dz-.54*b*cos(a)+.84*w*sin(a),1030-dz+.3*w*sin(a))))
    tube(rows,['Return','Gold','Gold','Gold','Scabbard','Gold','Gold'])
    for r in rows:sharp(r,True)
    # Short leather hanger on the hip, kept on the belt when the scabbard swings.
    S['sheath']=[start,len(V)]
    tube([ring(6,lambda a:(x,-22+w*cos(a),z+12*sin(a))) for x,z,w in
          [(160.5,987,8),(163,991,10),(166,994,8)]],'Scabbard')
    S['hanger']=[S['sheath'][1],len(V)]

def garments(S):
    panels(S)
    cape(S)
    mantle(S)
    collar(S)
    ornaments(S)
    sheath(S)
