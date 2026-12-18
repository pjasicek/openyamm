from mesh import *

digits=[]
lengths=[]
paths=[]
h=Vector((.625,-.27,-.76)).normalized()
normal=h.cross(Vector((.53,.83,.28))).normalized()
across=normal.cross(h)
base=Vector((422,-70,961))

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
            sides=6 if j in (1,2,3,9) else 8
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
        measure(path)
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
    from dress import sections
    sections['arms']=start
    # Deltoid sections rotate from a vertical armhole to a plane normal to the humerus.
    for j,(x,y,z,w,l,b,fold,part) in enumerate([
        (140,8,1289,8,80,80,0,'Bodice'),(152,8,1286,17,81,79,2,'Sleeve'),
        (168,10,1277,30,78,74,3,'Sleeve'),(185,13,1255,42,69,69,3,'Sleeve'),
        (202,16,1223,50,45,63,4,'Sleeve'),(233,23,1179,48,36,57,3,'Sleeve'),
        (262,27,1140,45,35,53,4,'Sleeve'),(277,30,1121,44,34,52,5,'Sleeve'),
        (287,31,1107,44,33,50,5,'Sleeve'),(297,32,1094,44,33,50,6,'Sleeve'),
        (311,32,1079,43,33,49,6,'Sleeve'),(341,30,1048,39,32,43,2,'Sleeve'),
        (377,26,1011,30,27,36,1,'Sleeve'),(398,23,989,25,23,31,0,'Sleeve'),
        (399,23,987,27,24,33,0,'Cuff edge'),(418,21,965,25,22,32,0,'Cuff'),
        (418,21,965,19,16,27,0,'Cuff edge')]):
        y-=90*min(1,max(0,(x-160)/258))
        if j<6:
            z-=[-1,-1,0,0,0,0][j]
        if j<14:
            taper=[1,1,1,1,.95,.824,.84,.83,.83,.82,.8,.83,.89,1][j]
            w*=taper
            b*=taper
            l*=.90 if j<5 else taper
        row=[]
        n=12 if 5<=j<=13 else 16
        for i in range(n):
            a=tau*i/n
            q=fold*((.94*sin(2*a+.147*z)+.22*cos(3*a-.082*z)))
            axial=sin(a)*min(1,j/6)*fold*1.35
            row.append(xyz((x+(w+q)*cos(a)+axial,y+(b+q)*sin(a),z+(l+q*.7)*cos(a)-axial)))
        if j in (1,14,15,16):sharp(prev,True)
        join(prev,row,part,True)
        if part=='Cuff':
            # Turn one cuff panel into a small sewn button.
            idx=len(F)-15
            patch=F.pop(idx)
            parts.pop(idx)
            centre=sum((V[k] for k in patch),Vector())/4
            u=(V[patch[1]]-V[patch[0]]).normalized()
            v=(V[patch[-1]]-V[patch[0]]).normalized()
            d=u.cross(v).normalized()
            if d.x<0:d=-d
            prior=list(patch)
            for radius,lift in [(4.6,.6),(5,3.1),(4.1,4.2)]:
                loop=ring(8,lambda a:centre+d*lift-radius*(cos(a+pi/4)*u+sin(a+pi/4)*v))
                if lift==.6:sharp(loop,True)
                join(prior,loop,'Cuff' if lift==.6 else 'Button',True)
                prior=loop
            cap(loop,'Button')
        prev=row
    sharp(prev,True)
    fair(range(start,start+16*5),.42,3)
    # Let the strap turn continuously over the deltoid and round the armpit seam.
    for j in range(3):
        for i in range(16):
            p=V[start+16*j+i]
            a=tau*i/16
            p.z+=[-.5,-1,0][j]*max(0,cos(a))
            p.x-=[1,4,3][j]*max(0,cos(a))
            if 4<=i<=12:
                target=Vector(([141,153,167][j]+[8,14,26][j]*cos(a),
                               -3+[83,79,73][j]*sin(a),
                               [1268,1264,1250][j]+[57,54,45][j]*cos(a)))
                V[start+16*j+i]=p.lerp(target,.69)
    wrist=[xyz(base+20*cos(i*tau/16+.66)*normal+27*sin(i*tau/16+.66)*across) for i in range(16)]
    join(prev,wrist,'Hand',True)
    prev=wrist
    hand(prev[-4:]+prev[:-4])
    ids=mirror(start,first,dict(zip(left,right)))
    fair([side[i] for side in (left,right) for i in (6,7,8,14,15,16)],.4)
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
    digits.extend([([ids[i] for i in a],[ids[i] for i in b]) for a,b in digits])
