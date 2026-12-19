from mesh import *

tips={}
paths=[]
h=Vector((.398,-.12,-.909)).normalized()
normal=h.cross(Vector((.9,.26,.4))).normalized()
across=normal.cross(h)
base=Vector((459.6,-31,939))

def hand(wrist):
    # Local axes run across the palm from the thumb, toward the back of the hand, and down the fingers.
    def p(x,y,z):
        return xyz(base+1.16*x*across+1.23*y*normal+1.112*z*h)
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
    for i,(length,radius,splay,bend) in enumerate([(67.3,9,-.145,11),(75.5,9.25,-.035,15),
                                                    (70.7,8.8,.084,18),(55.1,7.9,.215,19)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.30,.92),(.405,.977),(.49,.89),
                                  (.61,.80),(.705,.83),(.78,.72),(.91,.655),(.968,.51),(1,.24)]):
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
                row.append(p(x+u+splay*length*t,-1-6*(x/38)**2-bend*t*t+v,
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
    start,first=len(V),len(F)
    prev=left
    for j,(x,y,z,r,b) in enumerate([
        (244,12,1302,60,67),(266,16,1281,59,68),(290,27,1249,56,65),
        (314,41,1214,51,53),(330,42,1197,52,51),(345,41,1174,54,54),
        (360,39,1151,57,57),(378,37,1122,57,56),(390,35,1100,54,52),
        (392,35,1098,58,56),(398,34,1085,57,55),(427,28,1017,46,47),
        (451,24,966,37,41),(454,23,958,38,42),(454,23,955,27,34)]):
        row=[]
        for i in range(16 if j>=11 else 12):
            a=tau*i/(16 if j>=11 else 12)
            u,c=sin(a),cos(a)
            roll=np.clip((j-4)/6,0,1)
            tilt=radians(34 if j<6 else 26)
            ax=Vector((cos(tilt),0,sin(tilt))).lerp(normal,roll).normalized()
            ay=Vector((0,1,0)).lerp(across,roll).normalized()
            q=0
            if j<9:
                # The biceps sits in front, deltoid outside, olecranon behind.
                q=1.6*cos(3*a+j*.55)+1.3*sin(2*a)
                q+=3*max(0,c)**2*exp(-((j-.8)/1.4)**2)
                q+=5*max(0,-u)**2*exp(-((j-1.6)/1.4)**2)
                q+=4*max(0,u)**2*exp(-((j-2.1)/1.9)**2)
                q+=6*u*exp(-((j-4)/.92)**2)
                q+=4.5*max(0,c)**2*exp(-((j-5.8)/1.4)**2)
            v=Vector((x,y,z))+ax*((r+q)*c)+ay*((b+q)*u)
            row.append(xyz(v))
        if j in (9,10,14):sharp(prev,True)
        join(prev,row,'Arm' if j<9 else 'Binding' if j in (9,14) else 'Cuff',True)
        prev=row
    sharp(prev,True)
    for i,j in zip(left,right):
        V[j]=Vector((-V[i].x,V[i].y,V[i].z))
    for j,k in enumerate(range(start,len(V))):
        v=V[k]
        factor=np.clip((1360-v.z)/100,0,1)
        v.x-=(3+13*exp(-((v.z-1165)/120)**2))*factor
        v.y-=(1+50*np.clip((1210-v.z)/245,0,1))*factor
        v.x-=7*exp(-((v.z-1140)/96)**2)
        v.x+=(8.6-8.8*np.clip((v.z-965)/210,0,1))*factor
        v.y-=(3+3*np.clip((v.z-965)/200,0,1))*factor
        v.z-=16*factor
        if j<48:
            v.x+=[18,13,6,0][j//12]
            v.z-=[27,16,10,5][j//12]
    # Planar cross sections keep the inside crease and leather lip flush at flexion.
    for j,angle in enumerate([0,0,0,0,0,0,0,0,0,60,60]):
        row=V[start+12*j:start+12*(j+1)]
        center=sum(row,Vector())/12
        tilt=radians(32-6*np.clip((j-2)/6,0,1))
        center.x-=4*exp(-((j-2.5)/2.3)**2)
        center.y=[10,12,16,20,23,23,20,15,8,7,3][j]
        x=Vector((cos(tilt),0,sin(tilt)))
        y=Vector((0,1,0))
        w=[67,64,59,53,49,51,55,56,52,56,55][j]
        b=[73,71,65,56,50,53,56,56,52,56,55][j]
        if j==9:center=lip+Vector((2,-.4,-3.6))
        if j==8:lip=center
        for i,k in enumerate(row):
            a=tau*i/12-radians(angle)
            bulge=1.4*sin(2*a+.53*j)+2.4*sin(a)*exp(-((j-4)/1.2)**2)
            if j>=8:bulge=0
            k.xyz=center+x*((w+bulge)*cos(a))+y*((b+bulge)*sin(a))
    # Re-index the rolled edge so its longitudinal seams run straight.
    lip=list(range(start+108,start+120))
    turn=dict(zip(lip,lip[2:]+lip[:2]))
    for j in range(first,len(F)):
        if any(start+96<=k<start+108 for k in F[j]):
            F[j]=tuple(turn.get(k,k) for k in F[j])
    hand(prev[-4:]+prev[:-4])
    thumb=paths[0]
    root=sum((V[i] for i in thumb[0]),Vector())/8
    for ring in thumb[1:]:
        offset=.034*(root-sum((V[i] for i in ring),Vector())/8)
        for k in ring:V[k]+=offset
    ids=mirror(start,first,dict(zip(left,right)))
    tips.update({ids[a]:ids[b] for a,b in tips.items()})
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
