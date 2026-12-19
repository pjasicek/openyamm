from mesh import *

tips={}
paths=[]
h=Vector((.225,-.12,-.957)).normalized()
normal=h.cross(Vector((-1,.11,0))).normalized()
across=normal.cross(h)
base=Vector((399,-21,970))

def hand(wrist):
    # Local axes run across the palm from the thumb, toward the back of the hand, and down the fingers.
    def p(x,y,z):
        return xyz(base+1.11*x*across+1.13*y*normal+1.11*z*h)
    rows=[]
    for z,w,b in [(11,32,20),(32,38,19),(55,40,16),(75,39,14)]:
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
    for j,(x,y,z,r) in enumerate([(-44,-16,48,13.2),
                                    (-51,-24,61,11.3),(-56,-26,71,10.3),(-59,-28,78,10.8),
                                    (-61,-30,91,9.1),(-62.8,-32,98.9,8.35),
                                    (-65,-32.8,102.5,5.82),(-67.4,-33,104,2.7)]):
        row=[]
        z+=4.75*max(0,(j-2)/7)
        x+=11*max(0,(j-1)/6)
        y+=4*j/9
        sides=8
        for k in range(sides):
            t=tau*(k/sides-.125)
            u=r*cos(t)
            v=r*sin(t)
            if j>=4 and v>0: v=min(v,6.9-.032*u*u)
            row.append(p(x-.74*u-.53*v,y-.38*u+.85*v,z-(.68 if j<4 else .35 if j<6 else -.12 if j>6 else .08)*u+.1*v))
        join(prev,row,'Hand',True)
        prev=row
        path.append(row)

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
    for i,(length,radius,splay,bend) in enumerate([(70.1,9,.014,14),(75.5,9.25,.006,17),
                                                    (70,8.8,-.012,18),(55,7.9,-.055,19)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.405,.977),(.49,.89),
                                  (.705,.83),(.895,.78),(.963,.61),(1,.33)]):
            row=[]
            sides=8
            for k in range(sides):
                a=tau*(k/sides-.125)
                axial=t
                u=sin(a)*radius*s
                v=cos(a)*radius*s
                if j in (1,3):
                    v+=1.1*cos(a)**2
                if j>=4:
                    if j==4 and v>0:
                        axial+=.028*(u/radius)**2
                        u*=.91
                    if v>0: v=min(v,radius*.53-.027*u*u)
                    if v<0: v*=1.13
                row.append(p(x+u+splay*length*t,-1-6*(x/38)**2-bend*t*t+v,
                             z+axial*length+2*t*bend*v/length-u*splay))
            join(prev,row,'Hand',True)
            prev=row
    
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
            V[r[j]]-=q*normal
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
    for k in (b[12],c[12]):V[k]+=1.9*normal


    # Arch the metacarpals over a central hollow, with separate thenar and hypothenar pads.
    for j,row in enumerate(rows):
        for i,k in enumerate(row):
            if k is None:continue
            u,v,t=[(V[k]-base).dot(d) for d in (across,normal,h)]
            if 9<=i<=15:
                relief=([0,2,4,4,-1.7,3,2,0][i-8] if j in (1,2) else 0)
                V[k]-=normal*relief
            if 1<=i<=7 and j>0:
                V[k]+=normal*((2.6 if i%2 else -1.6)*[0,.43,.84,1][j])
    for i,k in enumerate(top):
        V[k]+=normal*(3.3 if i%2 else -1.35)
    for i,k in enumerate(bottom):
        V[k]+=normal*(2 if i in (0,1,7,8) else 0)
    fair([i for r in rows for i in r[9:16]],.42,3)
    for k in rows[0]+wrist:
        V[k]+=across*(.005*(V[k]-base).dot(across))


sleeve=[]
def arms(left,right):
    start,first=len(V),len(F)
    prev=left
    for j,(x,y,z,r,b,pitch) in enumerate([
         (171,3,1360,70,70,47),(194,4,1322,65,67,34),(218,7,1269,61,64,26),
         (254,9,1212,54,60,29),(274,8,1183,52,55,29),(290,5,1160,52,54,29),
         (312,2,1141,54,56,26),(322,-1,1122,53,55,25)]):
        row=[]
        for i in range(12):
            a=tau*i/12
            q=(4*sin(3*a+.071*z)+3*cos(2*a+.13*z))*exp(-((z-1170)/86)**2)
            u=(r+q)*cos(a)
            v=(b+q)*sin(a)
            t=radians(pitch)
            row.append(xyz((x+u*cos(t),y+v,z+u*sin(t)+6*sin(2*a+.06*z))))
        join(prev,row,'Sleeve',True)
        sleeve.append(row)
        prev=row
    fair(left+sum(sleeve[:3],[]),.39,3)
    # A turned edge, flared leather, two narrow creases and the dorsal seam.
    for t,r,b,tag in [(-134,54,56,'Sleeve'),(-138,62,64,'Return'),(-128,62,64,'Gold'),
                       (-29,39,41,'Cuff'),(-22,43,43,'Cuff'),
                       (-14,40,41,'Cuff'),(-12,35,27,'Return'),(0,34,25,'Hand')]:
        u=Vector((.93,0,.37)).lerp(-across,(t+138)/138).normalized()
        v=u.cross(h).normalized()
        u=h.cross(v).normalized()
        center=base+Vector((.398,-.174,-.902))*t
        row=ring(12 if t<-12 else 16,lambda a:center+r*cos(a)*u+b*sin(a)*v)
        if tag in ('Return','Gold') or t==-128:sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
        sleeve.append(row)
    hand(prev)
    ids=mirror(start,first,dict(zip(left,right)))
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
    return [[ids[k] for k in r] for r in sleeve]
