from mesh import *

tips={}
paths=[]
h=Vector((.52,-.395,-.83)).normalized()
normal=h.cross(Vector((.65,.70,.08))).normalized()
across=normal.cross(h)
base=Vector((470,-73,1021))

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

def arms(left,right):
    start,first=len(V),len(F)
    prev=left
    # From the armhole, rotate the sleeve sections into the axis of the upper arm.
    for x,y,z,r,b,pitch,tag in [
        (201,23,1371,88,87,64,'Sleeve'),(215,27,1357,71,81,48,'Sleeve'),
        (227,29,1334,64,74,39,'Sleeve'),(245,31,1297,60,69,34,'Sleeve'),
        (262,33,1276,61,68,34,'Sleeve'),(262,33,1276,53,58,34,'Lining'),
        (275,34,1261,53,57,34,'Cuff'),(302,36,1231,49,54,35,'Cuff'),
        (322,36,1212,50,53,35,'Cuff'),(323,36,1211,43,46,35,'Lining')]:
        if (x==262 and r==53) or x in (275,323): sharp(prev,True)
        row=[]
        for i in range(16):
            a=tau*i/16
            cloth=tag in ('Sleeve','Cuff')
            q=(2.6 if cloth else 1.4)*sin(5*a+z*.035)
            u=(r+q)*cos(a)
            row.append(xyz((x+u*cos(radians(pitch)),y+(b+q)*sin(a),z+u*sin(radians(pitch)))))
        join(prev,row,tag,True)
        prev=row
    sharp(prev,True)
    fair(left+[start+i for i in range(48)],.42,3)
    for j in range(3):
        for i in range(16):
            p=V[start+j*16+i]
            p.x-=8*max(0,cos(i*pi/8))*(1-j*.43)
            p.z-=6*max(0,cos(i*pi/8))*(1-j*.43)
    # Extra cross sections round the deltoid without disturbing the armpit.
    for j in (1,):
        a,b=start+(j-1)*16,start+j*16
        seq=[]
        for i in range(16):
            p=V[a+i].lerp(V[b+i],.5)
            p.z+=max(0,cos(i*pi/8))*(3 if j==1 else 1.6)
            seq.append(xyz(p))
        for i in range(16):
            k=(i+1)%16
            n=F.index((a+i,a+k,b+k,b+i))
            F[n]=(a+i,a+k,seq[k],seq[i])
        join(seq,list(range(b,b+16)),'Sleeve',True)
    for j in range(3):
        for i in range(5,12):
            k=start+16*j+i
            coef=sin(pi*(i-5)/6)
            V[k].z-=(10-j*3)*coef
            V[k].y-=(10-j*5)*coef
    # Let the underarm travel forward without trapping the front of the second loop.
    for j,dx in [(0,-3),(10,-1),(1,5),(2,6)]:
        for i in range(7,13):
            V[start+j*16+i].x+=dx*sin((i-7)*pi/5)
    # A flatter sleeve opening follows the upper arm. Preserve the inside clearance.
    for j,dx in enumerate([1,4,10,9,7,6,6,4,2,2,2]):
        for i in range(16):
            p=V[start+16*j+i]
            p.x-=dx*max(0,cos(i*pi/8))**2
    # Let the underarm turn up into the sleeve as the arms come to rest.
    for j,dx in enumerate([2,10,17,18,19,19,16,11,6,6,6]):
        for i in range(4,13):
            p=V[start+16*j+i]
            p.x+=dx*max(0,-cos(i*pi/8))**1.3
    for i in range(5,13):
        v=V[left[i]]
        v.x-=8*sin((i-5)*pi/8)
    # Shape the outside along the hanging deltoid. Keep the inside seam clear of the rib cage.
    for j,(narrow,drop,tilt) in enumerate([(7,11,5),(11,12,13),(11,6,21),(10,2,32),
            (13,0,32),(13,0,32),(11,0,32),(8,0,32),(5,0,32),(5,0,32),(9,12,8)]):
        a=radians(tilt)
        for i in range(16):
            p=V[start+16*j+i]
            c=max(0,cos(i*pi/8))
            p.x+=(-narrow*cos(a)+drop*sin(a))*c**1.45
            p.z-= (drop*cos(a)+narrow*sin(a))*c**1.45
            if j<=2 or j==10:
                p.x+=5.5*c**2
                p.z+=6.5*c**2
                p.y-=(15 if j!=2 else 8)*exp(-((i-12)/2.4)**2)
    for i in range(18):
        p=V[left[i]]
        p.z-=3*max(0,cos(tau*i/18))**2
        p.y-=13*exp(-((i-14)/1.9)**2)
    for x,y,z,r,b in [(332,31,1199,43,45),(344,26,1185,43,45),(355,20,1172,45,46),
                      (372,10,1153,44,47),(391,-2,1130,41,44),(411,-16,1105,36,40),
                      (436,-39,1070,29,36),(455,-58,1041,25,32),(470,-73,1021,25,32)]:
        row=[]
        f=(z-1024)/175
        r-=4*sin(pi*f)**2
        uaxis=normal.lerp(Vector((.82,0,.57)),f).normalized()
        vaxis=across.lerp(Vector((0,1,0)),f).normalized()
        for i in range(16):
            t=tau*i/16
            q=(3.6*cos(3*t-.6+f*3)+2.4*sin(2*t))*sin(pi*f)
            row.append(xyz(Vector((x,y,z))+uaxis*((r+q)*cos(t))+vaxis*((b+q)*sin(t))))
        join(prev,row,'Arm',True)
        prev=row
    for i,j in zip(left,right):
        V[j]=Vector((-V[i].x,V[i].y,V[i].z))
    hand(prev[-4:]+prev[:-4])
    nails()
    ids=mirror(start,first,dict(zip(left,right)))
    tips.update({ids[a]:ids[b] for a,b in tips.items()})
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
