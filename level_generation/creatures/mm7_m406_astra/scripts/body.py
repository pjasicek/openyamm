"""Stations are in thousandths of the standing height, down from the spike."""
from mesh import *

def p(x,y,d):return pt(x*1.718,y*1.718,d*1.718)

def shade(start,cloth='Tabard'):
    for i in range(start,len(F)):
        if sum(V[k].x for k in F[i])<0:parts[i]='Dye' if cloth=='Tabard' else 'Blue'

def strip(a,b,name,hard=True):
    join(a,b,name,True)
    if hard:sharp(b,True)
    return b

def chest(bound,s):
    # From the yoke down the centre of each armhole stays open.
    yoke=[]
    for i in range(32):
        t=i*pi/16
        x=98*sin(t)
        y=3-62*cos(t)
        d=216+17*cos(t)**2+4*cos(t)
        yoke.append(p(x,y,d))
    at=len(F)
    join(bound,yoke,'Tabard',True)
    shade(at)
    def path(row,a,b):return [row[k%32] for k in range(a,b+1)]
    rows=[yoke]
    for j,(d,w,f,b,depth) in enumerate([(245,101,-62,77,1),(270,98,-75,83,4),(292,98,-79,83,5),
                        (316,102,-76,82,6),(334,99,-72,80,6),(354,98,-68,77,6),
                        (371,91,-65,73,7),(382,84,-65,72,9),(389,81,-64,71,7),(396,76,-61,66,2)]):
        row=[]
        for i in range(32):
            a=pi*i/16
            u=min(i,32-i)
            if j<4 and 5<u<11:
                row.append(None)
                continue
            t=sin(a)
            x=w*t
            y=(f+b)/2-(b-f)/2*cos(a)
            if u in (5,11) and j<6:
                x=np.sign(t)*[81,83,87,89,87,81][j]
                y=(f+15 if u==5 else b-15)+[4,3,6,10,16,19][j]*(1 if u==5 else -1)
            if j==4 and 5<u<11:
                x=np.sign(t)*(97-2*(u-8)**2)
                y=5+17*(u-8)
            # Unequal diagonal ridges, compressed at the belt and calmer over the sternum.
            if u<5 or u>11:
                dist=min(u,16-u)
                phase=dist*2.51-.032*(d-265)+(.48 if t<0 else -.3)
                q=1.36*depth*(cos(phase)+.21*sin(3*a+.07*d))
                if j>=6:q=depth*(.98*cos(2.92*i+.64+.023*d)+.32*sin(4*a+.057*d))
                if dist==0:q*=.64
                y-=cos(a)*q
                if u<5:y-=5*exp(-((d-298)/32)**2-((u-2.2)/1.6)**2)
                if j>=6:x+=t*q*.42
            down=d-9*max(0,1-abs(u-8)/3)**2 if j==4 else d
            row.append(p(x,y,down+(1.6*sin(5*a+.03*d) if j>=4 else 0)))
        at=len(F)
        for k in (0,16):
            join(path(rows[-1],k-5,k+5),path(row,k-5,k+5),'Tabard')
        shade(at)
        if j>=5:
            for k in (8,24):join(path(rows[-1],k-3,k+3),path(row,k-3,k+3),'Mail')
        rows.append(row)
    s['chest']=rows
    # Binding sits directly on the rolled mail. No cap at the root of either arm.
    holes=[]
    for side in [1,-1]:
        def key(j,k):return rows[j][k*side%32]
        edge=([key(0,k) for k in range(8,12)]+[key(j,11) for j in range(1,6)]+
              [key(5,k) for k in range(10,4,-1)]+[key(j,5) for j in range(4,-1,-1)]+[key(0,6),key(0,7)])
        sharp(edge,True)
        rim=[xyz(V[k]+Vector((side*11,0,0))) for k in edge]
        strip(edge,rim,'Binding')
        hem=[xyz(V[k]+Vector((side*1,-.068*(V[k].y-6),.072*(1245-V[k].z)))) for k in rim]
        strip(rim,hem,'Mail')
        holes.append(hem)
    s['holes']=holes
    return rows[-1]

def belt(a):
    sharp(a,True)
    for d,w,r,t in [(401,75,68,'Belt'),(428,75,68,'Belt'),(431,74,66,'Belt')]:
        row=[p(w*sin(i*pi/16),3-r*cos(i*pi/16),d) for i in range(32)]
        strip(a,row,t)
        a=row
    # Hollow buckle with clipped corners.
    loop=[]
    for y,w,h in [(-68.5,18,17),(-73,18,17),(-73,14,13),(-68.5,14,13)]:
        row=[p(6+x,y,415+z) for x,z in [(-w+3,-h),(w-3,-h),(w,-h+3),(w,h-3),
                  (w-3,h),(-w+3,h),(-w,h-3),(-w,-h+3)]]
        loop.append(row)
    for i,row in enumerate(loop):strip(loop[i-1],row,'Buckle')
    return a

def skirts(waist,s):
    # Front and rear open panels turn back on themselves and continue into the hip yoke.
    inner=[p(73*sin(i*pi/16),3-58*cos(i*pi/16),435) for i in range(32)]
    s['panels']=[]
    for sign in (-1,1):
        center=0 if sign<0 else 16
        order=[(center+i)%32 for i in range(-6,7)]
        a=[waist[i] for i in order]
        b=[inner[i] for i in order]
        panel=[(a,b)]
        for d,w,h,r,flutes in [(445,79,71,6.5,7),(462,83,72,7.5,7),(487,85,73,6.8,5),
                               (536,89,76,8.6,5),(594,98,78,9,5)]:
            outside=[]
            inside=[]
            for j in range(-9,10):
                t=j/9
                x=-sign*w*(t+.09*sin(pi*t))
                phase=pi*flutes*t+.011*(d-594)+sign*.57+.21*sin(4*t+.01*d)
                q=r*(cos(phase)+.24*sin(8*t+sign))
                y=h-14*t**4+q
                z=d-(6*t*t+6*cos(phase)+1.4*cos(j*2.7+sign) if d==594 else 0)
                if sign>0:
                    x*=1+(.34*min(1,(d-435)/125))*t**2
                    z-=6 if d==594 else 0
                    y-=20*t**4
                outside.append(p(x,3+sign*y,z))
                inside.append(p(x,3+sign*(y-2.4),z-.3))
            at=len(F)
            join(a,outside,'Panel')
            shade(at,'Panel')
            join(b,inside,'Lining')
            for k in (0,-1):
                face('Binding',a[k],b[k],inside[k],outside[k])
                sharp([a[k],outside[k]])
                sharp([b[k],inside[k]])
            panel.append((outside,inside))
            a,b=outside,inside
        sharp(a)
        sharp(b)
        join(a,b,'Binding')
        s['panels'].append(panel)
    for i in (6,22):join(waist[i:i+5],inner[i:i+5],'Gusset')
    # Two trouser roots share the saddle between the thighs.
    a=inner
    s['hiprows']=[inner]
    for d,w,r in [(475,88,52),(537,102,50)]:
        a=strip(a,[p(w*sin(i*pi/16),3-r*cos(i*pi/16),d) for i in range(32)],'Gusset',False)
        s['hiprows'].append(a)
        if d>=501:
            for i in range(32):
                if 3<=i%16<=12:parts[len(F)-32+i]='Plate'
    saddle=[p(0,y,552) for y in (30,4,-23)]
    return (a[:17]+saddle,[a[-i] for i in range(17)]+saddle)

def body(bound,s):
    waist=chest(bound,s)
    s['waist']=waist
    waist=belt(waist)
    hips=skirts(waist,s)
    from legs import legs
    legs(hips,s)
    from arms import arms
    arms(s)
