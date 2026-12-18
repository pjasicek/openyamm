from mesh import *

digits=[]
lengths=[]
paths=[]
h=Vector((.54,-.15,-.835)).normalized()
normal=h.cross(Vector((.62,.78,.26))).normalized()
across=normal.cross(h)
base=Vector((396,1,919))

def measure(rows):
    # Polyline from the digital base to the tip, through the centres of the joint rings.
    centres=[sum((V[i] for i in r),Vector())/len(r) for r in rows]
    lengths.append(sum((a-b).length for a,b in zip(centres,centres[1:])))

def hand(wrist):
    # Local axes run across the palm from the thumb, toward the back of the hand, and down the fingers.
    def p(x,y,z):
        return xyz(base+x*across+y*normal+z*h)
    rows=[]
    for z,w,b in [(11,30,19),(32,38,19),(55,40,16),(75,39,14)]:
        row=[]
        for i in range(-4,12):
            a=pi*i/8
            x=w*sin(a)
            y=b*cos(a)-4*(x/w)**2
            if z>=55 and cos(a)>0: y+=2.1*cos((x-9.5)*tau/19)
            if cos(a)<0:
                y+=cos(a)*(12*exp(-((x+22)/14)**2-((z-42)/24)**2)-7*exp(-((x-2)/13)**2))
                y-=5*exp(-((x-26)/11)**2-((z-42)/32)**2)
            y-=6*max(0,-sin(a))*max(0,-cos(a)) if z<60 else 0
            if z==55 and i in (-4,-3,11):
                x+=3
                y+=3
            row.append(None if i==-4 and z==32 else p(x,y,z-4*sin(a)-(6*sin(a)**2 if z==75 else 0)))
        rows.append(row)
    join(wrist,rows[0],'Hand',True)
    # The thumb branches through a window in the thenar eminence.
    for i,(a,b) in enumerate(zip(rows,rows[1:])):
        if i<2: join(a[1:],b[1:],'Hand')
        else: join(a,b,'Hand',True)
    a,b,c=rows[:3]
    thumb=[a[-1],a[0],a[1],b[1],c[1],c[0],c[-1],b[-1]]
    # Rim 0 is proximal and 2 dorsal. Roll the thumbnail slightly away from the index.
    prev=thumb
    path=[]
    for j,(x,y,z,r) in enumerate([(-44,-16,48,13.2),(-48,-19,54,12.7),
                                    (-51,-24,61,11.3),(-56,-26,71,10.3),(-59,-28,78,10.8),
                                    (-60,-29,84,9.7),(-61,-30,91,9.1),(-62,-32,99,8.2),
                                    (-62,-33,101.7,5.75),(-62,-33.5,103.3,2.7)]):
        row=[]
        z+=3.55*max(0,(j-2)/7)
        x+=10*max(0,(j-1)/8)
        y+=4*j/9
        sides=6 if j<4 else 8
        for k in range(sides):
            t=tau*(k/sides-.125)
            u=r*cos(t)
            v=r*sin(t)
            if j>=6 and v>0: v=min(v,6.9-.032*u*u)
            row.append(p(x-.74*u-.53*v,y-.38*u+.85*v,z-(.68 if j<4 else .35 if j<6 else .14)*u+.1*v))
        join(prev,row,'Hand',True)
        prev=row
        if j==2: root=row
        path.append(row)
        if j in (7,8): parts[-6:-4]=['Nail']*2
    cap(prev,'Hand')
    digits.append((root,prev))
    paths.append(path)
    fair(path[0]+path[1]+thumb,.27,1)
    fair([i for r in rows[:3] for i in r if i is not None]+thumb,.22,2)
    fair(wrist+rows[0],.48,3)
    fair([a[-2],b[-2],c[-2],b[-1],c[-1]],.41,2)
    for k in (b[-2],c[-2]): V[k]-=2*normal
    for k in (b[-4],c[-4]): V[k]+=3.5*normal
    top=[]
    bottom=[]
    for i in range(9):
        x=-38+9.5*i
        z=89-8*(x/38)**2-3*x/38
        top.append(p(x,10+4*(i%2)-5*(x/38)**2,z-2*(i%2)))
        bottom.append(p(x,-10.5-6*(x/38)**2,z+5))
    join(rows[-1][:9],top,'Hand')
    join(rows[-1][8:]+rows[-1][:1],bottom[::-1],'Hand')
    webs=[p(x,-2-3*(x/38)**2,99-9*(x/38)**2-3*x/38) for x in [-40,-19,0,19,40]]
    for i,k in ((0,0),(8,4)):
        face('Hand',rows[-1][i],top[i],webs[k],bottom[i])
    for i,(length,radius,splay,bend) in enumerate([(68.5,9,-.17,11),(75.5,9.25,-.035,15),
                                                    (69.7,8.65,.094,18),(54.5,7.7,.24,19)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.30,.92),(.405,.977),(.49,.89),
                                  (.61,.80),(.705,.83),(.78,.72),(.91,.655),(.968,.51),(1,.24)]):
            row=[]
            sides=6 if j in (0,1,2,3,9) else 8
            for k in range(sides):
                a=tau*(k/sides-.125)
                axial=t
                u=sin(a)*radius*s
                v=cos(a)*radius*s
                if j in (2,5):
                    v+=1.1*cos(a)**2
                if j>=6:
                    if j==6 and v>0:
                        axial+=.028*(u/radius)**2
                        u*=.91
                    if v>0: v=min(v,radius*.53-.027*u*u)
                    if v<0: v*=1.13
                row.append(p(x+u+splay*length*t,-1-6*(x/38)**2-bend*t*t+v,
                             z+axial*length+2*t*bend*v/length-u*splay))
            join(prev,row,'Hand',True)
            prev=row
            if j==1: root=row
            if j in (7,8): parts[-8:-6]=['Nail']*2
            path.append(row)
        paths.append(path)
        digits.append((root,prev))
        cap(prev,'Hand')
    fair(rows[-1]+top+bottom+webs,.35,2)
    fair([top[0],top[-1],bottom[0],bottom[-1],webs[0],webs[-1]],.5,2)
    for k in top[1::2]: V[k]+=3.8*normal
    for k in top[2:8:2]: V[k]-=1.2*normal
    fair(top+bottom+webs+rows[3]+[k for path in paths[1:] for k in path[1]],.3)
    for k in (rows[3][0],rows[3][8]): V[k]+=2*normal
    # Retain the thumb pad and the hollow inside the palm after rounding the web.
    for r in rows[1:3]:
        V[r[14]]-=4*normal
        V[r[13]]-=2*normal
        V[r[12]]+=3*normal
        V[r[10]]-=2*normal
    for i in (1,3,5,7):
        V[rows[3][i]]+=2.2*normal
    fair([top[0],top[-1],bottom[0],bottom[-1],rows[3][0],rows[3][8],
          *rows[2][1:3],rows[2][0],*rows[2][6:9]],.4,2)
    # Blend the palm into the first knuckles and round the radial side of the thumb.
    fair(top+bottom+webs+rows[3]+[k for path in paths[1:] for k in path[1]],.37,2)
    fair(thumb+paths[0][0]+paths[0][1]+[b[-2],c[-2],c[2]],.34,2)
    fair([i for path in paths for r in path[2:-1] for i in r],.20)
    fair(paths[0][-2]+paths[0][-3],.22)
    for p,k in zip(paths[1:],top[1::2]):
        V[k]+=3.3*normal
        V[p[1][1]]+=1.3*normal
    for path in paths:
        measure(path)

def arms(left,right):
    start,first=len(V),len(F)
    prev=left
    for x,z,w,h,b,wrinkle,n,part in [
        (134,1277,6,78,87,1,24,'Bodice'),(147,1275,15,76,83,4,24,'Sleeve'),
        (166,1258,33,72,77,6,24,'Sleeve'),(185,1233,46,61,75,7,24,'Sleeve'),
        (199,1211,45,43,64,8,24,'Sleeve'),(200,1187,37,29,44,3,24,'Sleeve'),
        (204,1187,36,26,47,1,16,'Cuff'),(212,1174,37,26,47,1,16,'Cuff'),
        (212,1173,31,22,41,0,12,'Cuff')]:
        row=[]
        for i in range(n):
            a=tau*i/n
            q=cos(8*a+x*.033)*wrinkle
            row.append(xyz((x+(w+q)*cos(a),15+(b+q)*sin(a),z+(h+.55*q)*cos(a))))
        if x in (147,204): sharp(prev,True)
        join(prev,row,part,True)
        prev=row
    fair(range(start+24,start+120),.28)
    fair([start+24*j+k for j in range(2,5) for k in range(9,16)],.54,2)
    sharp(prev,True)
    for x,y,z,r,b,roll in [(234,16,1141,39,39,0),(251,17,1114,36,36,1),
                            (262,18,1098,35,35,3),(273,18,1082,37,36,5),
                            (292,17,1052,38,36,9),(311,14,1026,35,33,15),
                            (341,8,993,29,30,22),(370,3,957,23,27,28),
                            (387,1,932,20.5,26,31),(396,1,919,20,27,32)]:
        n=16 if z<=957 else 12
        row=[]
        for i in range(n):
            a=tau*i/n
            u,v=cos(a)*r,sin(a)*b
            q=u*cos(radians(roll))+v*sin(radians(roll))
            row.append(xyz((x+.823*q,y+v*cos(radians(roll))-u*sin(radians(roll)),z+.568*q)))
        join(prev,row,'Arm',True)
        prev=row
    hand(prev[-4:]+prev[:-4])
    ids=mirror(start,first,dict(zip(left,right)))
    fair([side[i] for side in (left,right) for i in (6,7,8,14,15,16)],.4)
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
    digits.extend([([ids[i] for i in a],[ids[i] for i in b]) for a,b in digits])
