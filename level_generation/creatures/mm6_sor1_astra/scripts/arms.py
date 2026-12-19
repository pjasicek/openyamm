from mesh import *

tips={}
paths=[]
h=Vector((.566,-.289,-.776)).normalized()
normal=h.cross(Vector((.12,.99,-.06))).normalized()
across=normal.cross(h)
base=Vector((383,-54,1012))

def hand(wrist):
    # Local axes run across the palm from the thumb, toward the back of the hand, and down the fingers.
    def p(x,y,z):
        return xyz(base+1.16*x*across+1.23*y*normal+1.112*z*h)
    rows=[]
    for z,w,b in [(11,30,19),(32,35.6,19),(55,37.5,16),(75,36.5,14)]:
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
                                    (-60,-29,84,9.7),(-61,-30,91,9.1),(-62,-32,99,9.25),
                                    (-62,-33,101.7,6.9),(-62,-33.5,104,3.8)]):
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
    webs=[p(x,-2-3*(x/38)**2,95-9*(x/38)**2-3*x/38) for x in [-40,-19,0,19,40]]
    for i,k in ((0,0),(8,4)):
        face('Hand',rows[-1][i],top[i],webs[k],bottom[i])
    for i,(length,radius,splay,bend) in enumerate([(67.3,9,-.093,13),(75.5,9.25,-.027,17),
                                                    (70.4,8.8,.054,20),(54.7,7.9,.168,20)]):
        x=(i-1.5)*19
        z=92-8*(x/38)**2-3*x/38
        prev=top[i*2:i*2+3]+bottom[2*i:2*i+3][::-1]
        prev=prev[:3]+[webs[i+1]]+prev[3:]+[webs[i]]
        path=[prev]
        for j,(t,s) in enumerate([(.135,1),(.30,.92),(.405,.945),(.49,.906),
                                  (.61,.80),(.705,.819),(.78,.797),(.929,.766),(.99,.49),(1,.24)]):
            row=[]
            if j in (4,9):continue
            sides=8
            s*=1.13 if j>=2 else 1.06
            for k in range(sides):
                a=tau*(k/sides-.125)
                axial=t
                u=sin(a)*radius*s
                v=cos(a)*radius*s
                if j in (2,5):
                    v+=.48*cos(a)**2
                if j>=6:
                    if j==6 and v>0:
                        axial+=.028*(u/radius)**2
                        u*=.91
                    if v>0: v=min(v,radius*.53-.027*u*u)
                    if v<0: v*=1.045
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



sleeve=[]
scale=.88
def arms(left,right):
    start,first=len(V),len(F)
    prev=left
    for j,(x,y,z,r,b,pitch) in enumerate([
        (178,1,1355,75,77,52),(194,3,1333,72,76,38),(209,7,1300,69,76,21),
        (224,11,1254,66,73,23),(242,16,1212,73,81,32),(256,8,1185,84,88,36),
        (277,-9,1146,89,90,40),(303,-22,1115,88,87,40),
        (308,-30,1093,76,72,40),(314,-30,1080,36,38,40)]):
        row=[]
        ax=Vector((cos(radians(pitch)),0,sin(radians(pitch))))
        ay=Vector((.12*min(1,j/6),1,-.22*min(1,j/6))).normalized()
        for i in range(16):
            a=tau*i/16
            u,v=cos(a),sin(a)
            q=(1+min(j,6)*1.3)*cos(5*a+.59*j)+min(7,max(0,j-4)*2.1)*sin(4*a+j*.68)
            center=Vector((x,y,z+5*sin(3*a+.52*j)-max(0,3-j)*10*max(0,-u)))
            point=center+ax*(r+q)*u+ay*(b+q)*v
            if j>=7:
                t=[-140,-116,-99][j-7]
                end=base+t*h+normal*(r+q*(.15 if j==9 else .53))*u+across*(b+q*(.15 if j==9 else .53))*v
                point=point.lerp(end,(j-6)/3)
            row.append(xyz(point))
        join(prev,row,'Sleeve',True)
        prev=row
        sleeve.append(row)
    fair(left+sum(sleeve[:3],[]),.39,3)
    for k,i in zip(left,right):V[i]=Vector((-V[k].x,V[k].y,V[k].z))
    # Gather under the rolled top lip. Share the wrist loop with the palm.
    for t,r,b,tag in [(-95,40,42,'Gather'),(-94,42,45,'Gold'),(-87,42,45,'Cuff'),
                      (-85,38,41,'Gold'),(-15,30,34,'Cuff'),(-13,33,37,'Gold'),
                      (-6,33,37,'Cuff'),(-5,23,30,'Gold'),(0,23,30,'Wrist')]:
        center=base+t*h
        row=ring(11 if t<=-6 else 16,lambda a:center+r*cos(a)*normal+b*sin(a)*across)
        sharp(prev,True)
        join(prev,row,tag,True)
        sleeve.append(row)
        prev=row
    handStart=len(V)
    hand(prev[-4:]+prev[:-4])
    for k in range(handStart,len(V)):
        V[k]=base+scale*(V[k]-base)
    for ringPath in paths[:1]:
        root=sum((V[k] for k in ringPath[0]),Vector())/8
        for row in ringPath[1:]:
            delta=.034*(root-sum((V[k] for k in row),Vector())/8)
            for k in row:V[k]+=delta
    ids=mirror(start,first,dict(zip(left,right)))
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
