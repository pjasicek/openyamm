from mesh import *

digits=[]
lengths=[]
paths=[]
thumbRims=[]
h=Vector((.394,-.22,-.90)).normalized()
normal=h.cross(Vector((.33,.92,.06))).normalized()
across=normal.cross(h)
base=Vector((346,7,947))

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
    thumbRims.append(thumb)
    prev=thumb
    path=[]
    for j,(x,y,z,r) in enumerate([(-44,-16,48,13.2),(-48,-19,54,12.7),
                                    (-51,-24,61,11.3),(-56,-26,71,10.3),(-59,-28,78,10.8),
                                    (-60,-29,84,9.7),(-61,-30,91,9.1),(-62,-32,99,8.2),
                                    (-62,-33,101.7,5.75),(-62,-33.5,103.3,2.7)]):
        row=[]
        z+=1.85*max(0,(j-2)/7)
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
    for i,(length,radius,splay,bend) in enumerate([(68.5,9,-.125,14),(75.5,9.25,-.025,17),
                                                    (69.7,8.65,.071,20),(54.5,7.7,.189,21)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.30,.92),(.405,.977),(.49,.89),
                                  (.61,.80),(.705,.83),(.78,.78),(.91,.72),(.968,.55),(1,.24)]):
            row=[]
            sides=6 if j in (0,1,2,3,4,5,9) else 8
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
                row.append(p(x+u+splay*length*t,-1-6*(x/38)**2-(bend+3)*t*t+v,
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
            target=-[17,20,19,15][i]+.005*x*x-3*exp(-((x+18)/11)**2)
            v+=normal*(target-y)*(.95 if 10<=j<=14 else .36)
    for k in webs[1:4]:V[k]+=1.8*h
    for k in top[2:8:2]+bottom[2:8:2]:V[k]+=2.2*h
    fair(top+bottom+[k for path in paths[1:] for k in path[1]],.21)
    # Recess the cuticle and lift the nail plate slightly out of the finger pad.
    for digit,path in enumerate(paths):
        ring0,ring1,ring2=path[-4:-1]
        cols=[2,3,4] if not digit else [0,1,2]
        for j,k in enumerate(cols):
            axis=(V[ring1[k]]-sum((V[u] for u in ring1),Vector())/8).normalized()
            V[ring0[k]]-=axis*.37
            V[ring1[k]]+=axis*(.88 if j==1 else .27)
            V[ring2[k]]+=axis*.47


def arms(left,right):
    start,first=len(V),len(F)
    prev=left
    loop=[]
    for j,(x,y,z,w,l,b,part) in enumerate([
        (145,3,1336,10,69,67,'Arm'),(166,4,1329,20,66,61,'Arm'),(182,6,1316,33,51,54,'Arm'),
        (194,9,1293,40,31,49,'Arm'),(202,11,1265,42,18,44,'Arm'),(211,14,1239,36,14,39,'Arm'),
        (211,14,1239,41,16,44,'Gold'),(214,15,1230,41,16,44,'Gold'),
        (224,18,1197,39,14,42,'Armlet'),(227,19,1188,39,14,42,'Gold'),
        (227,19,1188,34,13,36,'Gold'),(239,22,1160,32,14,34,'Arm'),(247,24,1144,33,17,35,'Arm'),
        (256,24,1128,34,19,35,'Arm'),(267,22,1111,37,21,39,'Arm'),(276,20,1095,37,22,40,'Arm'),
        (286,17,1075,34,20,38,'Arm'),(286,17,1075,38,22,42,'Gold'),
        (291,16,1067,38,22,42,'Gold'),
        (331,4,964,25,11,28,'Bracer'),(335,3,954,25,11,28,'Gold'),(335,3,954,19,9,24,'Gold')]):
        n=12 if j<5 or 11<=j<=15 else 10
        def bone(a):
            p=cos(a)
            q=sin(a)
            xoff=np.interp(j,[0,3,5,6,9,10,13,16,17,19,20,21],[0,-20,-26,-26,-26,-26,-27,-21,-21,4,7,7])
            scale=.83 if 14<=j<21 else .91 if j>=2 else .95
            return (x+xoff+scale*w*p,y+scale*b*q+(5 if j==12 else 0)*max(q,0)**3,z+l*p*(.91 if 14<=j<21 else 1)+np.interp(j,[0,3,7,13,16,20,21],[0,-3,0,1,-1,7,7]))
        row=ring(n,bone)
        if j in (6,7,10,11,17,18,20,21):sharp(prev,True)
        join(prev,row,part,True)
        prev=row
        loop.append(row)
    wrist=[xyz(base+20*cos(i*tau/16+.28)*normal+27*sin(i*tau/16+.28)*across) for i in range(16)]
    join(prev,wrist,'Arm',True)
    finger_start=len(V)
    hand(wrist[-4:]+wrist[:-4])
    sections['fingers']=list(range(finger_start+63,len(V)))
    fair([i for r in loop[:5] for i in r]+left,.44,3)
    for j,r in enumerate(loop[:5]):
        for i,k in enumerate(r):
            theta=tau*i/len(r)
            V[k].z-=max(0,cos(theta))**2*[16,17,10,2,0][j]
            V[k].z-=max(0,-cos(theta))**2*[3,6,8,7,3][j]
            V[k].y+=sin(theta)*[2,5,6,5,2][j]
            V[k].x+=max(0,cos(theta))*[0,2,4,3,1][j]
    ids=mirror(start,first,dict(zip(left,right)))
    sections['fingers']+=[ids[k] for k in sections['fingers']]
    sections['arms']=[loop,[[ids[i] for i in r] for r in loop]]
    thumbRims.append([ids[i] for i in thumbRims[0]])
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
    digits.extend([([ids[i] for i in a],[ids[i] for i in b]) for a,b in digits])
