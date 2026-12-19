from mesh import *

tips={}
paths=[]
h=Vector((.048,-.262,-.964)).normalized()
normal=h.cross(Vector((.26,.97,.04))).normalized()
across=normal.cross(h)
base=Vector((322,-34,914))

def hand(wrist):
    # Local axes run across the palm from the thumb, toward the back of the hand, and down the fingers.
    def p(x,y,z):
        return xyz(base+1.16*x*across+1.23*y*normal+1.112*z*h)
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
    for j,(x,y,z,r) in enumerate([(-44,-16,48,13.2),(-48,-19,54,12.7),
                                    (-51,-24,61,11.3),(-56,-26,71,10.3),(-59,-28,78,10.8),
                                    (-60,-29,84,9.7),(-61,-30,91,9.1),(-62.8,-32,98.9,8.35),
                                    (-65,-32.8,102.5,5.82),(-67.4,-33,104,2.7)]):
        row=[]
        z+=4.75*max(0,(j-2)/7)
        x+=23*max(0,(j-1)/8)
        y+=4*j/9
        sides=8
        for k in range(sides):
            t=tau*(k/sides-.125)
            u=r*cos(t)
            v=r*sin(t)
            if j>=6 and v>0: v=min(v,6.9-.032*u*u)
            row.append(p(x-.74*u-.53*v,y-.38*u+.85*v,z-(.68 if j<4 else .35 if j<6 else -.12 if j>6 else .08)*u+.1*v))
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
    for i,(length,radius,splay,bend) in enumerate([(70.1,9,.014,22),(75.5,9.25,.006,26),
                                                    (69,8.8,-.012,29),(51.3,7.9,-.095,27)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.30,.92),(.405,.977),(.49,.89),
                                  (.61,.80),(.705,.83),(.78,.72),(.91,.655),(.968,.51),(1,.24)]):
            row=[]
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


    # Arch the metacarpals over a central hollow, with separate thenar and hypothenar pads.
    for j,row in enumerate(rows):
        for i,k in enumerate(row):
            if k is None:continue
            u,v,t=[(V[k]-base).dot(d) for d in (across,normal,h)]
            if 9<=i<=15:
                relief=([0,3,7,6,-5,5,2,0][i-8] if j in (1,2) else 0)
                V[k]-=normal*relief
            if 1<=i<=7 and j>0:
                V[k]+=normal*((2.6 if i%2 else -1.6)*[0,.43,.84,1][j])
    for i,k in enumerate(top):
        V[k]+=normal*(3.3 if i%2 else -1.35)
    for i,k in enumerate(bottom):
        V[k]+=normal*(2 if i in (0,1,7,8) else 0)
    for k in rows[0]+wrist:
        V[k]+=across*(.005*(V[k]-base).dot(across))

def relax():
    # Build the right hand in its resting posture. Preserve arc lengths and the nail frames.
    from mathutils import Quaternion
    basis=np.stack([across,normal,h],axis=1)
    flip=np.array([-1,1,1])
    local=(np.array(V)*flip-base[:])@basis
    def place(k,pos):
        V[k]=Vector((base[:]+basis@pos)*flip)
    for i,path in enumerate(paths[6:]):
        p=local[path].mean(1)
        q=p[0].copy()
        bend=[15,25,30,35][i]
        first=[13,16,19,21][i]
        for j,row in enumerate(path[1:],1):
            delta=p[j]-p[j-1]
            angle=first+bend*(j>3)+(7+2*i)*(j>6)
            a=radians(angle)
            width=np.interp(j,[1,3,5,7,10],[21.5,20.9,19.5,17.4,16.3])
            x=width*(i-1.5)
            length=sqrt(delta@delta-(x-q[0])**2)
            q+=np.array([x-q[0],-length*sin(a),length*cos(a)])
            t=p[min(j+1,10)]-p[j-1]
            roll=angle-(bend*.5 if j==3 else (3.5+i if j==6 else 0))
            r=np.array(Quaternion((1,0,0),radians(roll)+np.arctan2(t[1],t[2])).to_matrix())
            for k in row+[a for a,b in tips.items() if b in row]:
                place(k,q+r@(local[k]-p[j]))
    for j,row in enumerate(paths[5]):
        t=j/9
        for k in row+[a for a,b in tips.items() if b in row]:
            place(k,local[k]+[10*t**2,11*t**2,-1.3*t])
    # Round off the palm pads and smooth the back into the finger roots.
    start=sleeve[-1][-1]+1+(len(V)-sleeve[0][0])//2
    fair([k for k in range(start,start+63) if local[k,1]>-6 or local[k,2]<54],.27,2)
    # Shallow palmar arch between the pads. Keep the distal grip surface in place.
    for k in range(start,start+63):
        x,y,z=local[k]
        if y<-10 and abs(x)<32 and 20<z<70:
            depth=np.interp(abs(x),[0,16,27,32],[19,22,23,20])
            place(k,(x,-depth,z))
        if y>8 and abs(x)<32 and z>47:
            place(k,(x,16.9-.008*x*x,z))
    for path in paths[6:]:
        for k in path[0][:3]:
            x,y,z=local[k]
            if abs(x)<32:place(k,(x,13-.008*x*x+2.7*(k==path[0][1]),z))

def nails():
    # A short raised plate with a narrow cuticle bevel, part of each distal pad.
    for j in reversed([i for i,tag in enumerate(parts) if tag=='Nail']):
        del parts[j]
        del F[j]
    for k,path in enumerate(paths):
        ix=2 if k==0 else 0
        a,b,c=[r[ix:ix+3] for r in path[-4:-1]]
        border=a+[b[2]]+c[::-1]+[b[0]]
        n=(V[b[1]]-V[path[-3][(ix+5)%8]]).normalized()
        centre=V[b[1]].copy()
        row=[]
        for i,v in enumerate(border):
            s=.24 if i%2==0 else .09
            row.append(xyz(V[v].lerp(centre,s)+n*(.77 if i%2==0 else .88)))
            tips[row[-1]]=v
        V[b[1]]+=n*1.14
        join(border,row,'Hand',True)
        sharp(row,True)
        for i in range(0,8,2):face('Nail',row[i-1],row[i],row[i+1],b[1])


sleeve=[]
def arms(left,right):
    start,first=len(V),len(F)
    prev=left
    for j,(x,y,z,r,b,pitch) in enumerate([
            (190,1,1350,81,73,49),(210,2,1322,72,72,32),(225,4,1279,66,70,16),
            (243,9,1215,60,67,13),(254,12,1168,61,65,14),(264,10,1137,66,67,15),
            (276,4,1102,67,72,15),(291,-6,1044,69,72,16),(301,-13,1019,61,65,16),
            (305,-16,998,38,41,16)]):
        row=[]
        for i in range(12):
            a=tau*i/12
            crease=(2+j*.64)*sin(a*4+.057*z)+3*cos(3*a-.019*z)
            u=(r+crease)*cos(a)
            v=(b+crease)*sin(a)
            tilt=radians(pitch)
            q=max(0,(6-j)/6)**2
            row.append(xyz((x+u*cos(tilt),y+v,z+u*sin(tilt)-.25*v*(1-q)
                         -q*31*max(0,-cos(a))+(0 if j==9 else 4)*sin(3*a+.07*z))))
        join(prev,row,'Sleeve',True)
        sleeve.append(row)
        prev=row
    fair(left+sum(sleeve[:3],[]),.39,3)
    # Gather the sleeve inside the upper rim. The wrist leaves the narrower lower rim.
    for t,r,b,tag in [(-77,42,45,'Binding'),(-76,45,48,'Cuff'),(-69,45,48,'Cuff'),(-66,40,44,'Cuff'),
                      (-15,36,39,'Cuff'),(-12,39,42,'Cuff'),(-5,39,42,'Cuff'),(-4,28,35,'Binding'),
                      (0,28,35,'Arm')]:
        u=Vector((.97,0,.24)).lerp(normal,(t+77)/77).normalized()
        v=u.cross(h).normalized()
        u=h.cross(v).normalized()
        center=base+Vector((.221,-.241,-.945))*t
        row=ring(12 if t<-4 else 16,lambda a:center+r*cos(a)*u+b*sin(a)*v)
        sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
        sleeve.append(row)
    hand(prev[-4:]+prev[:-4])
    nails()
    ids=mirror(start,first,dict(zip(left,right)))
    tips.update({ids[a]:ids[b] for a,b in tips.items()})
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
    relax()
