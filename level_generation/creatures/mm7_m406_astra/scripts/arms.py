from body import *

h=Vector((.385,-.17,-.91)).normalized()
normal=h.cross(Vector((.90,.53,.2))).normalized()
across=normal.cross(h)
base=Vector((231,32,495))*1.718

def hand(wrist,s):
    def q(x,y,z):return xyz(base+across*x+normal*y+h*z)
    paths=[]
    rows=[]
    for j,(d,w,r) in enumerate([(9,37,24),(33,44,25),(55,47,24),(76,47,22)]):
        row=[]
        for i in range(16):
            a=pi*(i-4)/8
            x=w*sin(a)
            y=r*cos(a)-4*sin(a)**2
            if i>8:y-=7*exp(-((x+22)/14)**2-((d-34)/21)**2)
            if j in (2,3) and i<8:y+=2.6*cos((x-11)*pi/11)
            row.append(None if (i,j)==(0,1) else q(x,y,d-6*sin(a)**2-2*sin(a)))
        rows.append(row)
    # Back-of-hand lames share a border with the glove around the thumb window.
    edges=[]
    for j,(a,b) in enumerate(zip([wrist]+rows,rows)):
        facets={}
        for i in range(16):
            f=[a[i-1],a[i],b[i],b[i-1]]
            if None not in f:
                facets[i]=len(F)
                face('Lames' if 0<i<=8 else 'Glove',*f)
        if j>0:
            # Turn down the trailing lip of each lame over the following one.
            ids=list(range(1,9))
            lip=[a[1]]+[xyz(V[a[i]]+normal*2.35+h*1.1) for i in ids[1:-1]]+[a[8]]
            for i,k in enumerate(ids[1:]):
                face('Rim',a[k-1],a[k],lip[i+1],lip[i])
                F[facets[k]]=(lip[i],lip[i+1],b[k],b[k-1])
            sharp(lip)
            edges.append([a[2:8],lip[1:-1]])
        sharp(b[1:9])
    s['lames']=edges
    a,b,c=rows[:3]
    thumb=[a[-1],a[0],a[1],b[1],c[1],c[0],c[-1],b[-1]]
    last=thumb
    path=[]
    for j,(x,y,z,r) in enumerate([(-47,-15,43,14),(-58,-23,56,12.5),(-68,-29,68,11.8),
             (-71,-30,72,11),(-80,-32,85,11),(-83,-33,89,10),(-89,-34,96,9),(-91,-34,100,5)]):
        row=[]
        for i in range(8):
            a=tau*(i-1)/8
            u,v=r*cos(a),r*sin(a)
            row.append(q(x-.82*u-.40*v,y-.31*u+.91*v,z-(.64 if j<2 else .38)*u+.06*v))
        join(last,row,'Glove',True)
        path.append(row)
        last=row
    cap(last,'Plate')
    paths.append(path)
    fair(thumb+path[0]+[k for row in rows[:3] for k in row if k is not None],.42,3)
    top=[]
    palm=[]
    for i in range(9):
        x=(i-4)*11
        d=90-7*(x/44)**2-3*x/44
        top.append(q(x,13+8*(i%2)-5*(x/44)**2,d))
        palm.append(q(x,-11-4*(x/44)**2,d+4))
    join(rows[-1][:9],top,'Knuckle')
    join(rows[-1][8:]+rows[-1][:1],palm[::-1],'Glove')
    webs=[q(i*22.2,-4,98-i*i*2.35-i) for i in range(-2,3)]
    for i in (0,8):face('Glove',rows[-1][i],top[i],webs[i//2],palm[i])
    for i,(length,radius,splay,bend) in enumerate([(78,10.6,-.14,9),(86,10.9,-.015,13),
                                                   (81,10.6,.089,15),(63,9.7,.31,16)]):
        x=(i-1.5)*22
        d=92-7*(x/44)**2-3*x/44
        last=top[2*i:2*i+3]+[webs[i+1]]+palm[2*i:2*i+3][::-1]+[webs[i]]
        path=[last]
        for j,t in enumerate([.135,.38,.45,.674,.73,.941,1]):
            row=[]
            for k in range(8):
                a=tau*(k-1)/8
                radius_t=radius*[1,.99,.94,.91,.85,.82,.5][j]
                u,v=sin(a)*radius_t,cos(a)*radius_t
                if k in (0,1,2):
                    v+=1.5+2.35*(j%2)
                    if j%2:v+=1.4*(k==1)
                row.append(q(x+u+splay*length*t,-1-6*(x/44)**2-bend*t*t+v,
                             d+length*t+2*t*bend*v/length-u*splay))
            join(last,row,'Glove',True)
            path.append(row)
            last=row
        cap(last,'Plate')
        paths.append(path)
    fair(rows[3]+top+palm+webs,.29,2)
    fair([top[0],palm[0],top[-1],palm[-1],webs[0],webs[-1]],.4,2)
    # Each dorsal plate ends before a narrow glove hinge. The trial rotates both ends together.
    plates=[]
    for j,path in enumerate(paths):
        for a,b in [(1,2),(3,4),(5,6)]:
            indices=[1,2,3,4,5] if not j else [7,0,1,2,3]
            plate=[row[i] for row in path[a:b+1] for i in indices]
            for i,f in enumerate(F):
                if parts[i]=='Glove' and set(f)<=set(plate):parts[i]='Plate'
            for row in path[a:b+1]:sharp([row[i] for i in indices])
            plates.append(plate)
    for edge,lip in edges:
        for i,k in zip(edge,lip):V[k]=V[i]+normal*2.35+h*1.1
    s['plates']=plates
    s['paths']=paths
    s['basis']=[list(v) for v in (across,normal,h)]
    s['base']=list(base)
    s['palm']=rows

def arms(s):
    left,right=s['holes']
    start,first=len(V),len(F)
    prev=left
    rings=[]
    for j,(x,y,d,r,b,pitch) in enumerate([
        (110,10,281,47,50,69),(120,11,282,47,50,55),(125,14,296,40,47,47),
        (127,19,310,32,38,35),(135,22,323,34,41,31),(144,26,340,34,41,33),
        (153,32,357,30,35,33),(162,37,368,27,29,34),(168,39,374,27,31,33),
        (173,40,380,29,33,32),(178,41,386,30,34,32)]):
        row=[]
        for i in range(14):
            a=tau*i/14
            relief=2.2*sin(3*a+.3)*exp(-((j-4)/2)**2)
            u=(r+relief)*cos(a)
            v=(b+relief)*sin(a)
            t=radians(pitch)
            row.append(p(x+u*cos(t),y+v,d-u*sin(t)))
        join(prev,row,'Arm',True)
        rings.append(row)
        prev=row
    fair(sum(rings[:3],[]),.32,3)
    wrist=base
    fore=Vector((.42,-.116,-.90)).normalized()
    for j,(d,w,r,name) in enumerate([(-195,67,66,'Rim'),(-189,67,66,'Rim'),(-166,62,64,'Plate'),
         (-163,65,67,'Rim'),(-145,66,67,'Strap'),(-141,60,61,'Rim'),
         (-38,41,43,'Plate'),(-35,45,47,'Rim'),(-20,44,46,'Strap'),(-16,39,41,'Rim'),(-12,38,34,'Gusset'),(0,37,27,'Rim')]):
        row=[]
        for i in range(16):
            a=tau*i/16
            u=(Vector((.9,0,.42)).lerp(across,(d+194)/194)).normalized()
            v=fore.cross(u).normalized()
            u=v.cross(fore).normalized()
            row.append(xyz(wrist+d*fore+w*cos(a)*u-r*sin(a)*v))
        if not j:sharp(prev,True)
        ix=len(F)
        strip(prev,row,name,j!=6)
        if name=='Strap':
            for i in (0,1,14,15):parts[ix+i]='Plate'
            for i in (2,13):parts[ix+i]='Buckle'
            for i in (2,13):
                k=len(V)
                stud(ix+i,5,tag='Buckle')
                rings[-1].extend(range(k,len(V)))
        prev=row
        rings.append(row)
    palmStart=len(V)
    # The dorsal arc runs from the thumb side via the front of the wrist to the little finger.
    hand(row[8:]+row[:8],s)
    ids=mirror(start,first,dict(zip(left,right)))
    s['arms']=[rings,[[ids[k] for k in row] for row in rings]]
    s['paths']+=[[[ids[k] for k in row] for row in path] for path in s['paths']]
    s['hands']=[list(range(palmStart,ids[start])),[ids[k] for k in range(palmStart,ids[start])]]
