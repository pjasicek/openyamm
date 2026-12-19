from mesh import *

tips={}
paths=[]
base=Vector((440,-37,930))
elbow=Vector((329,18,1135))
h=Vector((.29,-.16,-.95)).normalized()
normal=h.cross(Vector((.82,.56,.14))).normalized()
across=normal.cross(h)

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
        V[k]+=4.45*normal
        V[p[1][1]]+=2.4*normal
    for ring,i in zip(rows,[.5,2.1,3.8,3.6]):
        for k in [1,3,5,7]:V[ring[k]]+=i*normal
        if ring is rows[1]:
            for k in [14,10]:V[ring[k]]-=3.9*normal
    for k in (rows[2][0],rows[2][-1]):V[k]+=7*h
    for path in paths[1:]:
        for j,r in enumerate(path[1:]):
            middle=sum((V[k] for k in r),Vector())/8
            for k in r:
                diff=V[k]-middle
                V[k]+=[0,.03,.065,.016,.03,.085,.03,.024,0,0][j]*(diff-.5*across.dot(diff)*across)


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


regions=[]
wrists=[]
def arms():
    start,first=len(V),len(F)
    rows=[]
    # Section axes turn from the sleeve into the dorsal normal at the wrist.
    for j,(x,y,z,w,b,pitch) in enumerate([
        (207,6,1398,56,69,26),(220,10,1367,72,80,26),(236,11,1334,76,87,26),
        (270,16,1260,69,75,25),(286,17,1228,64,72,26),
        (298,18,1197,65,68,29),(311,18,1170,59,64,31),(322,18,1135,56,59,32),
        (327,16,1129,51,54,32),(328,15,1128,63,65,32),(334,12,1118,62,64,32),
        (350,7,1092,57,57,30),(368,1,1064,53,53,28),(397,-14,1013,43,47,24),
        (422,-30,957,40,44,21),(425,-32,949,42,45,21),(428,-34,942,42,45,21),
        (428,-34,944,32,31,21)]):
        a=radians(pitch)
        u=Vector((cos(a),0,sin(a)))
        d=Vector((0,1,0))
        row=[]
        for i in range(12):
            t=tau*i/12
            r=(3.3*sin(3*t-.035*z)+1.4*cos(4*t+.009*z)) if j<8 else 0
            v=Vector((x+min(8,max(0,(j-2)*1.5))-8*exp(-((j-4.1)/1.7)**2)*max(0,cos(t))+4.5*exp(-((j-12)/2.2)**2),y,z))+(w+r+max(0,min(6,j-1,18-j)))*cos(t)*u+(b+r)*sin(t)*d
            if j<8:
                v+=u*max(0,-cos(t))*(-10*exp(-((j-3.3)/1.6)**2))
                v+=Vector((cos(t),sin(t),0))*sin(j*2.85+.8*sin(2*t))*3.5
            if j==13 and i<6:
                v+=Vector((12,-7,-24))
            if j<9:
                v.z+=4*sin(t*2+j*.81)
                v.y-=5*max(0,-sin(t))*sin(pi*j/9)
            row.append(xyz(v))
        rows.append(row)
    close(rows[0])
    strip(rows[:10],['Sleeve']*7+['Lining','Trim'],[0,7,8,9])
    # The bracer wraps round a narrow leather closure at the back of the forearm.

    edges=[]
    for j,row in enumerate(rows[9:17]):
        for k in (2,4):
            if 0<j<7:V[row[k]].y+=4.5
        edges.append([xyz(V[row[k]]-Vector((0,5,0))) if 0<j<7 else row[k] for k in (2,4)])
    for j in range(9,16):
        a,b=rows[j:j+2]
        join(a[4:]+a[:3],b[4:]+b[:3],'Trim' if j in (9,15) else 'Steel')
        for k,l in [(2,0),(4,1)]:
            edge=[a[k],b[k]]
            join(edge,[edges[j-9][l],edges[j-8][l]],'Trim')
            sharp(edge)
        join([edges[j-9][0],a[3],edges[j-9][1]],[edges[j-8][0],b[3],edges[j-8][1]],'Strap')
    join(rows[16],rows[17],'Lining',True)
    for j in (10,15,16,17):sharp(rows[j],True)
    wrist=ring(16,lambda t:base+normal*(26*cos(t))+across*(32*sin(t)))
    join(rows[-1],wrist[2:]+wrist[:2],'Hand',True)
    hand(wrist[-4:]+wrist[:-4])
    nails()
    ids=mirror(start,first)
    wrists.extend([wrist[0],ids[wrist[0]]])
    tips.update({ids[a]:ids[b] for a,b in tips.items()})
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
    regions.extend([list(range(start,start+len(ids))),list(ids.values())])
