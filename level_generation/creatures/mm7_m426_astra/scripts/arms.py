from mesh import *

digits=[]
lengths=[]
paths=[]
h=Vector((.478,-.145,-.866)).normalized()
normal=h.cross(Vector((.80,.51,.38))).normalized()
across=normal.cross(h)
base=Vector((452,-48,949))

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
                y+=cos(a)*(12*exp(-((x+22)/14)**2-((z-42)/24)**2)-2*exp(-((x-2)/13)**2))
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
                                    (-51,-24,61,11.3),(-59,-28,78,10.8),
                                    (-61,-30,91,9.1),(-62,-32,99,8.2),
                                    (-62,-33.5,103.3,2.7)]):
        row=[]
        z+=1.85*max(0,(j-2)/7)
        x+=11*max(0,(j-1)/4)
        y+=4*j/9
        sides=6
        for k in range(sides):
            t=tau*(k/sides-.125)
            u=r*cos(t)
            v=r*sin(t)
            if j>=6 and v>0: v=min(v,6.9-.032*u*u)
            row.append(p(x-.74*u-.53*v,y-.38*u+.85*v,z-(.68 if j<4 else .35 if j<6 else .14)*u+.1*v))
        join(prev,row,'Hand',True)
        prev=row
        if j==1: root=row
        path.append(row)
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
    for i,(length,radius,splay,bend) in enumerate([(66.5,10,-.071,16),(72.5,10.15,-.017,21),
                                                    (65,9.6,.044,25),(48,8.8,.112,26)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.154,1),(.38,.982),(.49,.86),(.708,.87),(.917,.757),(1,.34)]):
            row=[]
            sides=6
            for k in range(sides):
                a=tau*(k/sides-1/6)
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
                row.append(p(x+u+splay*length*t,-1-6*(x/38)**2-(bend+3)*t*t+v,
                             z+axial*length+2*t*bend*v/length-u*splay))
            join(prev,row,'Hand',True)
            prev=row
            if j==1: root=row
            path.append(row)
        paths.append(path)
        digits.append((root,prev))
        cap(prev,'Hand')
    fair(rows[-1]+top+bottom+webs,.35,2)
    fair([top[0],top[-1],bottom[0],bottom[-1],webs[0],webs[-1]],.5,2)
    for k in top[1::2]: V[k]+=1.2*normal
    for k in top[2:8:2]: V[k]-=.4*normal
    fair(top+bottom+webs+rows[3]+[k for path in paths[1:] for k in path[1]],.3)
    for k in (rows[3][0],rows[3][8]): V[k]+=2*normal
    # Retain the thumb pad and the hollow inside the palm after rounding the web.
    for r in rows[1:3]:
        V[r[14]]-=4*normal
        V[r[13]]-=2*normal
        V[r[12]]+=.4*normal
        V[r[10]]-=2*normal
    for i in (1,3,5,7):
        V[rows[3][i]]+=.9*normal
    fair([top[0],top[-1],bottom[0],bottom[-1],rows[3][0],rows[3][8],
          *rows[2][1:3],rows[2][0],*rows[2][6:9]],.4,2)
    # Blend the palm into the first knuckles and round the radial side of the thumb.
    fair(top+bottom+webs+rows[3]+[k for path in paths[1:] for k in path[1]],.37,2)
    fair(thumb+paths[0][0]+paths[0][1]+[b[-2],c[-2],c[2]],.34,2)
    fair([i for path in paths for r in path[2:-1] for i in r],.20)
    fair(paths[0][-2]+paths[0][-3],.22)
    for p,k in zip(paths[1:],top[1::2]):
        V[k]+=1*normal
        V[p[1][1]]+=1.3*normal
    # Blend the thenar pad into the heel of the palm with a single shallow curve.
    for i,r in enumerate(rows):
        for j in range(9,16):
            v=V[r[j]]
            x=(v-base).dot(across)
            y=(v-base).dot(normal)
            target=-[16,19,18,15][i]+.005*x*x-6*exp(-((x+19)/12)**2)-5*exp(-((x-23)/9)**2)+3*exp(-(x/11)**2)
            v+=normal*(target-y)*(.95 if 10<=j<=14 else .36)
    for i,k in enumerate(webs[1:4]):V[k]+=(2.6-i*2.7)*h
    for k in top[2:8:2]+bottom[2:8:2]:V[k]+=2.2*h
    fair(top+bottom+[k for path in paths[1:] for k in path[1]],.21)
    for path in paths:
        measure(path)
