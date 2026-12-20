from mesh import *

from body import band
loops=[]
paths=[]
h=Vector((.425,-.22,-.91)).normalized()
normal=h.cross(Vector((.66,.78,.0))).normalized()
across=normal.cross(h)
base=Vector((412,-42,955))

def hand(wrist):
    # Local axes run across the palm from the thumb, toward the back of the hand, and down the fingers.
    def p(x,y,z):
        return xyz(base+1.16*x*across+1.15*y*normal+1.115*z*h)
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
    for i,(length,radius,splay,bend) in enumerate([(67.3,9,-.174,15),(75.5,9.25,-.04,17),
                                                    (70.7,8.8,.098,22),(53.35,7.9,.256,23)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.405,.977),(.49,.89),
                                  (.705,.83),(.78,.72),(.91,.655),(.968,.51),(1,.24)]):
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
            if j in (5,6): parts[-8:-6]=['Nail']*2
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


def arms(left,right):
    # Move the yoke and shoulder centres together, tapering into the unchanged waist and hands.
    for p in V:
        if abs(p.x)>84 and p.z>1195 and p.z<1490:
            p.x-=np.sign(p.x)*16*np.clip((abs(p.x)-84)/72,0,1)*np.clip((p.z-1170)/95,0,1)
    for side,hole in zip((1,-1),(left,right)):
        first=len(V)
        prev=hole
        rows=[]
        for j,(x,y,z,r,b,pitch,tag) in enumerate([
            (181,8,1364,106,94,85,'Trim'),(182,8,1364,99,86,85,'Trim'),
            (201,10,1362,90,81,77,'Arm'),(221,15,1357,77,74,56,'Arm'),
            (240,20,1333,65,68,37,'Arm'),(257,22,1312,62,69,27,'Arm'),
            (257,23,1300,55,64,24,'Arm'),(258,23,1299,61,70,24,'Trim'),
            (275,25,1268,61,68,24,'Band'),(275,25,1267,55,62,24,'Trim'),
            (291,27,1229,57,64,26,'Arm'),(308,26,1194,56,60,25,'Arm'),
            (322,23,1167,50,53,27,'Arm'),(331,18,1148,49,51,29,'Arm'),
            (345,9,1121,54,57,30,'Arm'),(362,-5,1086,48,51,27,'Arm'),
            (363,-5,1084,55,59,27,'Trim'),(382,-24,1039,49,49,24,'Wrap'),
            (383,-24,1038,45,46,24,'Trim'),(397,-39,994,37,42,19,'Wrap'),
            (397,-39,994,41,46,19,'Trim'),(403,-48,970,40,44,16,'Band'),
            (403,-48,969,27,33,16,'Trim'),(405,-51,959,27,33,16,'Arm')]):
            if j in (5,11) or (side==1 and j in [7,8]):continue
            if side==1 and j==9:tag='Arm'
            f=np.clip((j-12)/10,0,1)
            u=Vector((cos(radians(pitch)),0,sin(radians(pitch)))).lerp(normal,f**3).normalized()
            v=Vector((0,1,0)).lerp(across,f).normalized()
            row=[]
            for i in range(16):
                t=i*tau/16
                q=sin(3*t-.6+.39*j)*(3 if tag=='Arm' else .5)
                dx=np.interp(z,[959,994,1086,1148,1229,1312,1364],[6,-3,-14,-13,-18,-22,-17])
                p=Vector((x+dx*(min(j/3,1)),y+14*f,z))+(r+q)*cos(t)*u+(b+q)*sin(t)*v
                if j<5:
                    p.x+=(14-j*.7)*max(0,-cos(t))**1.5
                    p.z-=9*max(0,-cos(t))**1.5
                p.x-=16*np.clip((z-1120)/155,0,1)
                if j<2:p.z-=(6 if j==0 else 4)*max(0,cos(t))**3
                if j in (17,18):p.z+=9*sin(t)
                row.append(xyz((side*p.x,p.y,p.z)))
            if tag=='Trim':
                sharp(prev,True)
                sharp(row,True)
            if tag=='Band':
                band(prev,row,tag,[0,2,4,8,12,14] if j==8 else [0,12],5.9)
            else:join(prev,row,tag,True)
            rows.append(row)
            prev=row
        fair(sum(rows[2:5],[]),.32,2)
        begin=len(V)
        if side==-1:
            for i in prev+rows[-2]:V[i].x*=-1
        if side==-1:
            keep=paths[:]
            paths.clear()
        hand(prev[-4:]+prev[:-4])
        if side==-1:
            paths[:0]=keep
            for i in prev+rows[-2]+list(range(begin,len(V))):
                p=V[i]
                p.x*=-1
                p.x+=4*np.clip((870-p.z)/85,0,1)**2
            # Relax the right shoulder and let the empty hand hang a little farther back.
            for p in V[first:]:
                p.y+=np.clip((1400-p.z)*.077,0,42)
        loops.append((first,len(V),rows))
