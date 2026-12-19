from mesh import *

paths=[]
sleeve=[]
h=Vector((.31,-.18,-.95)).normalized()
normal=h.cross(Vector((.36,.9,.03))).normalized()
across=normal.cross(h)
base=Vector((356,-11,909))

def hand(wrist):
    # Local axes run across the palm from the thumb, toward the back of the hand, and down the fingers.
    def p(x,y,z):
        return xyz(base+1.055*x*across+1.12*y*normal+1.038*z*h)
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
                                    (-62,-33,101.7,5.15),(-62,-33.5,103.3,2.15)]):
        row=[]
        z+=3.55*max(0,(j-2)/7)
        x+=10*max(0,(j-1)/8)
        y+=4*j/9
        sides=8
        for k in range(sides):
            t=tau*(k/sides-.125)
            u=r*cos(t)
            v=r*sin(t)
            if j>=6 and v>0: v=min(v,6.9-.032*u*u)
            row.append(p(x-.74*u-.53*v,y-.38*u+.85*v,z-(.68 if j<4 else .35 if j<6 else .14)*u+.1*v))
        join(prev,row,'Hand',True)
        prev=row
        path.append(row)
        if j in (7,8): parts[-6:-4]=['Nail']*2
    cap(prev,'Hand')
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
    for i,(length,radius,splay,bend) in enumerate([(67.3,9,-.145,11),(75.5,9.25,-.035,15),
                                                    (70.7,8.8,.084,18),(55.1,7.9,.215,19)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.30,.92),(.405,.977),(.49,.89),
                                  (.61,.80),(.705,.83),(.78,.72),(.91,.71),(.968,.32),(1,.24)]):
            row=[]
            if j in (4,9):continue
            sides=8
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
                row.append(p(x+u+splay*length*t*.55,-1-6*(x/38)**2-1.4*bend*t*t+v,
                             z+axial*length+2*t*bend*v/length-u*splay))
            join(prev,row,'Hand',True)
            prev=row
            if j in (7,8): parts[-8:-6]=['Nail']*2
            path.append(row)
        paths.append(path)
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
        V[r[13]]+=.6*normal
        V[r[12]]-=4.6*normal
        V[r[10]]-=2*normal
    fair([i for r in rows[1:3] for i in r[9:15]],.45,2)
    fair([rows[3][12],rows[3][11],rows[3][13]],.25)
    for i in (1,3,5,7):
        V[rows[3][i]]+=2.2*normal
    fair([top[0],top[-1],bottom[0],bottom[-1],rows[3][0],rows[3][8],
          *rows[2][1:3],rows[2][0],*rows[2][6:9]],.4,2)
    # Blend the palm into the first knuckles and round the radial side of the thumb.
    fair(top+bottom+webs+rows[3]+[k for path in paths[1:] for k in path[1]],.37,2)
    fair(thumb+paths[0][0]+paths[0][1]+[b[-2],c[-2],c[2]],.34,2)
    fair([i for path in paths for r in path[2:-1] for i in r],.20)
    fair(paths[0][-2]+paths[0][-3],.22)
    for r in rows[1:3]:
        for j,q in ((9,2),(10,4.7),(11,1.3),(13,1.8),(14,4.5),(15,2)):
            V[r[j]]-=(q+2.6)*normal
    fair(thumb+[b[14],c[14],c[2]]+paths[0][0],.36,2)
    fair(top+webs+[j for path in paths[1:] for j in path[1][:3]],.3)
    for p,k in zip(paths[1:],top[1::2]):
        V[k]+=2.6*normal
        V[p[1][1]]+=1.3*normal
    for i in range(1,8):
        ridge=.9 if i%2 else -.65
        for row,q in zip(rows[1:],(.7,1.7,2.5)):
            V[row[i]]+=normal*(ridge*q)
        V[top[i]]+=1.5*ridge*normal
    for k in (b[10],b[14],c[10],c[14]):V[k]-=3.1*normal
    for k in (b[12],c[12]):V[k]+=.9*normal
    for path in paths[1:]:
        ring0,ring1=path[-2:]
        axis=(sum((V[i] for i in ring1),Vector())-sum((V[i] for i in ring0),Vector())).normalized()
        for k in ring0:V[k]+=axis*.75
        for i,k in enumerate(ring1):V[k]+=axis*(.44*cos(pi*(i-1)/2))



def arms(left,right):
    from body import band
    start,first=len(V),len(F)
    prev=left
    for j,(x,y,z,r,b,pitch) in enumerate([
        (192,15,1279,87,86,66),(207,17,1261,77,82,48),(225,20,1231,72,79,34),
        (246,23,1185,72,81,24),(270,25,1126,73,81,23),(287,26,1082,73,80,23),
        (299,25,1054,74,79,23),(301,25,1050,78,83,23),(318,21,1009,74,81,23),
        (318,21,1009,65,73,23),(300,24,1051,64,70,23),(287,25,1082,61,64,23),
        (276,25,1106,46,51,23)]):
        row=[]
        n=16 if j<4 else 20 if j in (5,6) else 12 if j in (4,11,12) else 16 if j<10 else 9
        for i in range(n):
            t=tau*i/n
            c,u=cos(t),sin(t)
            q=(2.7*sin(5*t+.023*z)+1.3*cos(4*t-.6))*(1 if j<6 else .5)
            v=Vector((x+(r+q)*c*cos(radians(pitch)),y+(b+q)*u,z+(r+q)*c*sin(radians(pitch))))
            v.z-=max(0,-c)**2*max(0,j-3)*1.5
            v.x-=[4,11,19,25,18,11,10,10,10,10,10,11,13][j]
            v.z-=[-4,-6,-5,2,18,34,38,38,42,42,38,34,28][j]
            row.append(xyz(v))
        sleeve.append(row)
        if j==6:band(prev,row,'Sleeve',range(0,20,2),8.4)
        else:join(prev,row,'Sleeve' if j<7 else 'Cuff' if j==8 else 'Binding' if j in (7,9) else 'Lining',True)
        if j in (6,7,8,9,12):sharp(row,True)
        prev=row
    fair(left+list(range(start,start+48)),.38,4)
    for i,k in enumerate(left):
        V[k].x-=5*max(0,-cos(tau*i/18))
    # Open the bunched rows in the hollow under the deltoid.
    for j in (0,1,2,3):
        for i,k in enumerate(sleeve[j]):
            w=max(0,min(1,(-cos(tau*i/16)-.12)/.65))
            V[k]+=Vector(([2,10,12,8][j],0,-[0,9,27,13][j]))*w
    # Forearm at full section behind the turn-up, rolling gradually onto the wrist.
    for j,(x,y,z,r,b) in enumerate([(282,25,1089,46,50),(293,23,1061,47,51),
                  (303,18,1034,46,49),(316,11,1002,47,51),(330,1,967,40,47),
                  (346,-6,931,25,34),(351,-11,918,24,33)]):
        row=[]
        x-=14*(1-j/6)
        z-=29*(1-j/6)
        roll=j/6
        ax=Vector((.924,0,.382)).lerp(normal,roll).normalized()
        ay=Vector((0,1,0)).lerp(across,roll).normalized()
        n=12 if j<5 else 16
        for i in range(n):
            t=tau*i/n
            q=(2.5*cos(3*t-.6+roll*3)+1.7*sin(2*t))*sin(pi*roll)
            row.append(xyz(Vector((x,y,z))+ax*((r+q)*cos(t))+ay*((b+q)*sin(t))))
        join(prev,row,'Arm',True)
        prev=row
    for i,j in zip(left,right):V[j]=Vector((-V[i].x,V[i].y,V[i].z))
    hand(prev[-4:]+prev[:-4])
    ids=mirror(start,first,dict(zip(left,right)))
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
