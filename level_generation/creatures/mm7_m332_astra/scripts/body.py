"""Integrated waistcoat, hose and footwear. All trim grows out of the parent surface."""
from mesh import *

throat=[]
def band(a,b,name,positions=(),radius=8):
    for i in range(1 if len(a)==2 else len(a)):
        j=(i+1)%len(a)
        panel=[a[i],a[j],b[j],b[i]]
        if i not in positions:
            face(name,*panel)
            continue
        p,q,r,s=[V[k] for k in panel]
        center=(p+q+r+s)/4
        u=(q-p+r-s).normalized()
        n=u.cross(s-p+r-q).normalized()
        outward=Vector((0,-1,0)) if len(a)==2 else center-sum((V[k] for k in a+b),Vector())/(2*len(a))
        if n.dot(outward)<0:n=-n
        w=(s-p+r-q)
        w=(w-u*u.dot(w)).normalized()
        rim=[xyz(center+radius*(u*cos(t)+w*sin(t))) for t in (tau*i/6-2*pi/3 for i in range(6))]
        join(panel,rim,name,True)
        sharp(rim,True)
        top=[xyz(center+n*radius*.63+radius*.62*(u*cos(t)+w*sin(t))) for t in (tau*i/4-3*pi/4 for i in range(4))]
        join(rim,top,'Brass',True)
        face('Brass',*top)

def oval(n,w,front,back,z,p=1,offset=0):
    def point(a):
        u,c=sin(a+offset),cos(a+offset)
        return w*np.sign(u)*abs(u)**p,(back-front)/2-(back+front)/2*np.sign(c)*abs(c)**p,z
    return ring(n,point)

def tail():
    # Extrude two adjacent occipital quads, preserving their common boundary with the crown.
    seam=sorted((k for k,p in enumerate(V) if abs(p.x)<.01 and p.y>50),key=lambda k:V[k].z)
    a=min(seam,key=lambda k:abs(V[k].z-1605))
    b=seam[seam.index(a)-1]
    patch=[i for i,f in enumerate(F) if a in f and b in f]
    assert len(patch)==2
    border=set(F[patch[0]]+F[patch[1]])
    for i in reversed(patch):
        assert parts.pop(i)=='Hair'
        F.pop(i)
    prev=sorted(border,key=lambda k:np.arctan2(V[k].z-1598,V[k].x) % tau)
    rows=[]
    for j,(x,y,z,rx,ry,degrees,n) in enumerate([
            (0,72,1604,15,14,30,10),(0,75,1602,17,16,30,10),(0,86,1594,17,16,38,10),
            (0,88,1592,14,13,39,12),(-2,90,1569,25,25,61,14),(-5,96,1533,35,33,83,16),
            (-7,113,1498,43,36,71,16),(-9,139,1453,44,36,71,16),(-8,165,1405,40,32,71,16),
            (-8,177,1366,32,27,83,16),(-4,179,1334,22,18,72,14),(-3,190,1309,13,11,57,12),
            (1,202,1291,6,6,49,10),(5,208,1286,2.7,2.6,48,8)]):
        def point(t):
            t+=.14*sin(j*.64)
            a=radians(degrees)
            r=1+(0 if j<4 else .075*sin(5*t+j*.45))
            return x+rx*r*cos(t),y+ry*sin(t)*sin(a)*r,z+ry*sin(t)*cos(a)*r
        row=ring(n,point)
        join(prev,row,'Hair' if j==0 else 'Tie' if j<4 else 'Tail',True)
        if j<=3:sharp(row,True)
        rows.append(row)
        prev=row
    sharp(prev,True)
    cap(prev,'End')
    return rows

holes=[]
def torso(neck):
    prev=neck
    for j in range(1,5):
        row=[]
        for i in range(32):
            a=tau*i/32
            s,c=sin(a),cos(a)
            v=Vector((68*s,-5-73*c,1509-20*c-61*max(0,c)**2))
            v.y-=10*max(0,-c)**4
            v.y-=max(0,c)*(8+4*exp(-((abs(s)-.6)/.13)**2))
            v=V[neck[round(i*44/32)]].lerp(v,j/4)
            v.x+=3.8*s*sin(pi*j/4)
            v.y-=6*sin(pi*j/4)*max(0,c)**9
            row.append(xyz(v))
        throat.append(row)
        join(prev,row,'Neck',True)
        prev=row
    fair(throat[0]+throat[1]+throat[2],.24,2)
    start,first=len(V),len(F)
    # From the sternum to the back seam, a yoke ring runs over the deltoid.
    prev=prev[:17]
    yoke=[xyz(q) for q in [(0,-130,1386),(20,-136,1386),(39,-136,1386),(39,-147,1386),
        (52,-146,1386),(92,-133,1386),(128,-113,1386),(149,-88,1365),
        (155,-76,1415),(160,-56,1444),(166,-28,1457),(170,9,1461),(169,44,1451),
        (164,73,1430),(157,92,1395),(149,97,1365),(128,115,1351),(92,128,1351),
        (48,135,1351),(6,137,1351),(0,134,1351)]]
    rim=[V[prev[k]] for k in [0,1,2,3,4,5,6,6,7,8,8,9,10,11,12,12,13,14,15,16,16]]
    for t in (.26,.60,1.):
        if t==1:row=yoke
        else:
            row=[]
            for i,k in enumerate(yoke):
                v=rim[i].lerp(V[k],t)
                v.y-=cos(pi*i/20)*sin(pi*t)*6
                v.y-=21*max(0,-cos(pi*i/20))*sin(pi*t)
                if i==2:v.x=55-16*t
                if i==3:v.x=V[row[2]].x;v.y=V[row[2]].y-10;v.z=V[row[2]].z+5
                if i==4:v.x=V[row[2]].x+14;v.y=V[row[2]].y-8;v.z=V[row[2]].z+8
                if i>=5:v.z+=sin(t*pi)*(3+6*sin(i*pi/20))
                row.append(xyz(v))
        if t==.26:
            join(prev[:4],row[:4],'Chest')
            join(prev[3:],row[3:],'Trim')
        else:
            join(prev[:3],row[:3],'Chest')
            join(prev[2:5],row[2:5],'Trim')
            join(prev[4:],row[4:],'Vest')
            sharp([prev[3],row[3]])
        prev=row
    stripes=[yoke]
    for j,(z,x,f,b,gap) in enumerate([(1335,177,154,139,30),(1278,171,153,135,25),
             (1225,161,142,126,22),(1172,149.65,132,119,21),(1118,139,127,114,17),(1070,135,123,110,10)]):
        row=[]
        for i in range(21):
            a=(i-4)*pi/30+.24
            if i>=7:a=pi/2+(i-11)*.158
            if i<=5:
                u=[0,gap*.51,gap,gap,gap+14,gap+54][i]
                y=-f+(.00213*u*u)+[21,15,12,0,0,0][i]
            elif i==6:u=x*.695;y=-f*.746
            elif i<=15:
                u=x*sin(a)
                y=(b-f)/2-(b+f)/2*cos(a)
            else:
                u=x*[.73,.53,.28,.036,0][i-16]
                y=b*sqrt(1-(u/x)**2)-(3 if i==20 else 0)
            h=z
            if j==1 and i>=7:
                h-=42*sin(pi*(i-6)/14)**2
            if j==0 and i>=6:
                h-=7*sin(pi*(i-6)/14)**.73
                if 7<=i<=15:
                    h-=57*sin(pi*(i-7)/8)
                    u-=20*sin(pi*(i-7)/8)
            row.append(xyz((u,y,h)))
        join(prev[:3],row[:3],'Chest')
        join(prev[2:4],row[2:4],'Trim')
        # Inset the two ends of the crossing thongs in the leather edge.
        a,b1,c,d=prev[3],prev[4],row[4],row[3]
        if j==5:face('Trim',a,b1,c,d)
        else:
            result=[]
            for t in [.235,.765]:
                p=V[a].lerp(V[d],t)*.55+V[b1].lerp(V[c],t)*.45
                loop=[xyz(p+Vector((dx,dz*(V[a].y-V[d].y)/(V[a].z-V[d].z),dz))) for dx,dz in [(-3,3),(3,3),(3,-3),(-3,-3)]]
                result.append(loop)
                sharp(loop,True)
            u,v=result
            face('Trim',a,b1,u[1],u[0])
            face('Trim',u[3],u[2],v[1],v[0])
            face('Trim',v[3],v[2],c,d)
            for k,l,r in [(a,d,[u[0],u[3],v[0],v[3]]),(b1,c,[u[1],u[2],v[1],v[2]])]:
                join([k,l],r,'Trim')
            holes.append(result)
        sharp([a,d])
        sharp([prev[2],row[2]])
        band(prev[4:6],row[4:6],'Vest',[0],14)
        join(prev[5:8],row[5:8],'Vest')
        if j!=0:join(prev[7:16],row[7:16],'Vest')
        join(prev[15:20],row[15:20],'Vest')
        join(prev[19:],row[19:],'Trim')
        stripes.append(row)
        prev=row
    hole=yoke[11:16]+stripes[1][15:6:-1]+yoke[7:11]
    ids=mirror(start,first,{k:throat[-1][-i] for i,k in enumerate(throat[-1])})
    for j,(a,b) in enumerate(holes):
        for k in (0,1):
            # Two parallel depths leave an air gap over the sternum.
            r=[ids[i] for i in (b if k==0 else a)]
            l=a if k==0 else b
            lace(l,r,k)
    return hole,[ids[i] for i in hole],row+[ids[k] for k in row[-2:0:-1]]

def lace(a,b,k):
    p,q=[sum((V[i] for i in r),Vector())/4 for r in (a,b)]
    prev=a
    for t in [.04,.27,.73,.96]:
        c=p.lerp(q,t)
        c.y-=(8+9*k)*min(1,t/.095,(1-t)/.095)
        u=Vector((0,-1,0))
        v=Vector((0 if t<.1 or t>.9 else p.z-q.z,0,q.x-p.x)).normalized()
        if t<.1:u=Vector((1,0,0))
        if t>.9:u=Vector((-1,0,0))
        row=[xyz(c+2.7*(dx*u+dz*v)) for dx,dz in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        join(prev,row,'Lace',True)
        prev=row
    join(prev,b,'Lace',True)

def legs(waist):
    prev=waist
    for z,w,f,b in [(1061,134,124,106),(1058,145,133,114),(1015,149,130,117),(1011,144,122,113),
                    (965,161,112,117),(924,177,111,125),(888,185,115,131)]:
        row=oval(24,w,f,b,z,.96)
        if z>=1011:
            sharp(row,True)
            if z==1061:
                for s in (1,-1):
                    join([prev[s*j] for j in range(6)],[row[s*j] for j in range(3)],'Vest')
                    join([prev[s*j] for j in range(5,21)],[row[s*j] for j in range(2,13)],'Vest')
            else:join(prev,row,'Belt',True)
            if z==1015:
                buckle(prev,row)
                dagger(prev,row)
        else:
            for i,k in enumerate(row):
                t=tau*i/24
                u=abs(sin(t))
                V[k].z+=(875-z)*.12*u+(13*u-4)*cos(t)
                V[k].y+=cos(t)*(6*sin(z*.091+2*u)+max(0,1-u*2)*(966-z)*.058)
            join(prev,row,'Trousers',True)
        prev=row
    seam=[xyz((0,y,z)) for y,z in [(80,843),(39,846),(-5,850),(-71,838)]]

    for side in [1,-1]:
        prev=[row[side*i] for i in range(13)]+seam
        for z,x,w,cy,ry in [(819,105,90,-2,104),(756,113,85,-6,96),(677,126,75,-8,83),
                (623,137,67,-8,72),(583,146,59,-6,67),(559,150,57,-1,66),(534,155,56,8,66),
                (507,159,57,20,68),(478,164,62,30,69),(406,173,75,49,80),
                (341,179,67,53,76),(253,188,49,52,55),
                (183,192,43,46,47),(147,196,40,43,46)]:
            loop=[]
            for i in range(14):
                a=tau*i/14
                s,c=sin(a),cos(a)
                q=2.2*sin(3*a+.008*z)+1.2*cos(5*a-.009*z)
                dz=4*sin(2*a+.021*z)
                if z>740:
                    q+=2*cos(z*.047+2*s+side)*c*c
                    dz+=(7+side*4)*s
                if 462<z<630:
                    q+=(3+3*max(0,-c))*cos(.117*z+2*s+.45*side)
                    dz+=14*s-6*c*side
                if z<=204:
                    q+=3.8*cos(.128*z+2.6*s+.32*side)
                    dz+=7*s-6*c
                if z==147:dz=6*s-12*c
                y=cy-(ry+q)*c
                loop.append(xyz((side*(x+(w+q)*s-(y-40)*.228*np.clip((281-z)/144,0,1)),y,z+dz)))
            if z==819:
                join(prev[:7],loop[:5],'Trousers')
                join(prev[6:13],loop[4:8],'Trousers')
                join(prev[12:]+prev[:1],loop[7:]+loop[:1],'Trousers')
            else:join(prev,loop,'Trousers',True)
            prev=loop
        sharp(prev,True)
        shoe(prev,side)
    fair([i for i,p in enumerate(V) if 773<p.z<934 and abs(p.x)<131 and abs(p.y)>35],.22,2)
    for p in V:
        if 760<p.z<906 and abs(p.x)<108 and p.y<-55:
            p.y-=9*exp(-((p.z-819)/39)**2-((p.x+12)/72)**2)

def shoe(prev,side):
    for z,w,f,b,tag in [(144,54,18,106,'Trim'),(109,55,47,108,'Wrap'),
                        (106,49,42,103,'Trim'),(86,50,72,110,'Shoe'),(60,51,118,116,'Shoe'),(37,58,165,117,'Shoe'),
                        (16,59,177,117,'Shoe'),(14,60,178,118,'Sole'),(6,60,178,118,'Sole')]:
        row=[]
        for i in range(16 if z>71 else 20):
            a=tau*i/(16 if z>71 else 20)
            u=sin(a)
            k=cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.75
            if y<-112:y+=14*((-y-112)/63)**1.6
            x=198-(y-40)*.312+w*u*(1+.32*abs(k)**2+.06*k+.32*max(0,k)**6)
            h=z
            if z>70:h-=12*k-6*u
            x-=(14 if z<=91 else 0)*u*exp(-((y-26)/55)**2)
            if z==86:h-=13*max(0,k)
            if z==60:h-=10*max(0,k)
            if z<=37:
                h+=3*max(k,0)**10
                h-=6*min(1,max(0,-y/70))
                h+=9*min(1,max(0,(y+35)/83))
            row.append(xyz((side*x,y,h)))
        if z in (109,106,86,14,6):sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
    sharp(prev,True)
    # The heel shares the rear half of the outsole. Only the heel and forefoot bear weight.
    fore=prev[-6:]+prev[:7]
    rear=prev[6:-5]
    cap(fore,'Sole')
    heel=[xyz((*V[i][:2],0)) for i in rear]
    join(rear,heel,'Sole',True)
    sharp(heel,True)
    sharp([rear[0],rear[-1]])
    cap(heel,'Sole')

def buckle(top,bot):
    # The frame stands proud of the leather, with an inset under the tongue.
    for j in reversed(range(len(F))):
        if parts[j]=='Belt' and set(F[j])<={*top[-1:],*top[:2],*bot[-1:],*bot[:2]}:
            F.pop(j)
            parts.pop(j)
    prev=[top[-1],top[0],top[1],bot[1],bot[0],bot[-1]]
    for w,h,y in [(23,18,-135),(23,18,-142),(18,13,-142),(18,13,-135)]:
        row=[xyz((w*x,y,1036.5+h*z)) for x,z in [(-1,1),(0,1),(1,1),(1,-1),(0,-1),(-1,-1)]]
        join(prev,row,'Belt' if prev[0]==top[-1] else 'Brass',True)
        sharp(row,True)
        prev=row
    # Tongue set into the inner left edge of the frame.
    a=[xyz((x,-135,1036.5+z)) for x,z in [(-16,3),(-4,3),(-4,-3),(-16,-3)]]
    face('Belt',row[0],row[1],a[1],a[0])
    face('Belt',row[5],row[4],a[2],a[3])
    face('Belt',row[1],row[4],a[2],a[1])
    face('Belt',row[1],row[2],row[3],row[4])
    b=[xyz((x,-144,1036.5+z)) for x,z in [(-16,2),(-5,2),(-5,-2),(-16,-2)]]
    join(a,b,'Brass',True)
    face('Brass',*b)
    face('Brass',row[5],row[0],a[0],a[3])

def dagger(top,bot):
    # The leather frog is part of the belt. The hilt angles forward above it.
    edge=[top[-4],top[-3],bot[-3],bot[-4]]
    i=next(i for i,f in enumerate(F) if set(f)==set(edge))
    F.pop(i)
    parts.pop(i)
    prev=edge
    for x in [-148]:
        row=[xyz((x,y,z)) for y,z in [(-72,1057),(-100,1057),(-84,1018),(-56,1018)]]
        join(prev,row,'Belt',True)
        sharp(row,True)
        prev=row
    frog=prev
    prev=None
    for x,z,w,b,tag in [(142,1161,7,7,'Brass'),(143,1152,20,20,'Brass'),(148,1136,19,19,'Brass'),
                        (151,1131,13,13,'Brass'),(173,1079,14,14,'Grip'),(174,1077,24,31,'Brass'),
                        (179,1056,24,31,'Brass'),(180,1054,20,27,'Brass'),(184,1035,19,26,'Sheath'),
                        (194,991,18,26,'Sheath'),(208,934,17,25,'Sheath'),(221,873,16,23,'Sheath'),
                        (222,870,18,25,'Brass'),(230,828,13,20,'Brass'),(232,815,7,11,'Brass')]:
        def p(t):
            dx,dy=w*cos(t),b*sin(t)
            return -x-1+.008*(1036-z)+dx,-94+.437*(1036-z)+dy,z-.219*dx+.409*dy
        row=ring(8,p)
        if prev is None:cap(row,'Brass')
        else:
            if z in (1131,1079,1077,1056,1054,873,870):sharp(prev,True)
            join(prev,row,tag,True)
        if z==991:
            # Remove two inner scabbard panels. Their perimeter stitches directly to the frog.
            for i in reversed(range(len(F)-8,len(F))):
                if prev[0] in F[i]:
                    del F[i],parts[i]
            join(frog,[prev[1],prev[0],prev[-1],row[-1],row[0],row[1]],'Belt',True)
        prev=row
    cap(prev,'Brass')
