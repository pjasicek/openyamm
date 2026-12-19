from mesh import *
from arms import arms

def stud(center,u,v,r,name='Stud',n=8,rise=3):
    axis=u.cross(v).normalized()
    # Bed the settings on the actual facets of the cuff and belt.
    from mathutils.bvhtree import BVHTree
    shell=BVHTree.FromPolygons(V,[f for f,part in zip(F,parts) if part==('Cuff' if name=='Stud' else 'Belt')])
    hits=[shell.ray_cast(center+r*(u*cos(t)+v*sin(t))+axis*8,-axis)[3] for t in np.linspace(0,tau,49)]
    center+=axis*(8.45-min(h for h in hits if h is not None))
    a=ring(n,lambda t:center+r*(u*cos(t)+v*sin(t)))
    tip=xyz(center+rise*axis)
    for i,k in enumerate(a):face(name,a[i-1],k,tip)
    sharp(a,True)
    cap(a,name)

def torso(neck):
    prev=neck
    for j,(z,w,y,b,l,tag) in enumerate([(1440,34,-5,40,7,'Neck'),(1413,39,-4,43,6,'Neck'),
          (1401,46,-3,51,8,'Neck'),(1390,52,0,58,10,'Skin'),(1391,59,0,63,10,'Gold'),
          (1380,63,0,67,10,'Gold'),(1379,60,0,64,10,'Gold'),(1370,88,0,81,15,'Skin'),
          (1367,110,1,86,26,'Skin'),(1359,133,0,91,36,'Skin')]):
        def section(a):
            p=cos(a)
            x=w*sin(a)
            pit=(6*exp(-(x/14)**2) if j>=6 else 0)
            tendon=3.6*exp(-((abs(x)-max(11,33-4*j))/9)**2) if j<8 else 0
            return (x,y-b*p+(pit-tendon)*max(p,0),z-l*p*p-(5 if j>2 else 0)*p)
        if j==6:continue
        row=ring(32 if j>=7 else 16,section)
        if j in (4,5,6,7): sharp(prev,True)
        join(prev,row,tag,True)
        if j>=8:
            for i in range(-32,0):
                if cos((i+.5)*tau/32)<.84:parts[i]='Bodice'
        prev=row
    # Open a window on either side. Follow the V with a continuous column.
    half=prev[:17]
    start,first=len(V),len(F)
    hole=[half[8]]
    rows=[]
    for j,(z,w,front,back,vcut) in enumerate([
        (1312,124,111,85,54),(1278,122,133,89,42),(1241,119,145,90,31),
        (1208,118,144,90,22),(1172,110,124,84,16),(1138,101,111,80,10),(1117,96,106,77,4)]):
        row=[]
        for i in range(17):
            t=i*pi/16
            u=sin(t)
            c=cos(t)
            if j<3 and i==8:
                row.append(None)
                continue
            if i<=6:
                a=(i/2*np.arcsin(vcut/w) if i<=2 else np.arcsin(vcut/w)+(1.16-np.arcsin(vcut/w))*(i-2)/4)
                c,u=cos(a),sin(a)
            x=w*u
            y=-(front if c>0 else back)*c
            if c>0:
                y+=np.interp(j,[0,2,4,6],[9,17,5,0])*exp(-(x/35)**2)
                y-=np.interp(j,[0,2,4,6],[3,12,4,0])*exp(-((x-75)/36)**2)
            if i in (6,10) and j<3:
                x,y=105,(-1 if i==6 else 1)*[66,68,58][j]
            if i in (7,9) and j<3:
                y=(-1 if i==7 else 1)*[51,57,44][j]
                x=[126,123,118][j]
            row.append(xyz((x,y,z+(8 if j==3 and i==8 else 0)+(max(0,1-x/82)**2*[0,0,0,0,5,21,39][j] if i<7 else 0))))
        for i in range(16):
            q=half[i:i+2]+row[i:i+2][::-1]
            if None in q:continue
            tag='Skin' if (i<2 and j<6) or j<=3 and 5<=i<=10 else 'Bodice'
            face(tag,*q)
        if j<3:rows.append(row)
        if j==3:
            hole+= [prev[9]]+[r[9] for r in rows]+[row[9],row[8],row[7]]+[r[7] for r in rows[::-1]]+[prev[7]]
        half=row
    ids=mirror(start,first,dict(zip(prev[:17],prev[:1]+prev[:15:-1])))
    arms(hole,[ids[k] for k in hole])
    prev=half+[ids[k] for k in half[-2:0:-1]]
    # Leather girdle, rising to a point over the front and below the circular boss.
    belt=[]
    for j,(z,w,f,b,point,name) in enumerate([
         (1104,96,109,78,38,'Bodice'),(1104,102,115,84,38,'Gold'),
         (1094,102,115,84,38,'Gold'),(1094,99,112,81,38,'Gold'),
         (1073,101,113,88,0,'Belt'),(1049,109,119,98,-42,'Belt'),
         (1049,112,122,101,-42,'Gold'),(1039,113,123,103,-42,'Gold'),
         (1039,107,117,99,-42,'Gold')]):
        def beltrow(t):
            c=cos(t)
            return (w*sin(t),-c*(f if c>0 else b),z+point*max(0,1-abs(sin(t)))**2.5*max(0,c))
        if j in (3,6):continue
        row=ring(20,beltrow)
        if j:sharp(prev,True)
        join(prev,row,name,True)
        belt.append(row)
        prev=row
    sharp(prev,True)
    sections['belt']=belt
    clasp()
    hips(prev)

def clasp():
    rows=[ring(14,lambda t:(35*r*cos(t),y+4*r*r*cos(t)**2,1072+35*r*sin(t))) for y,r in
          [(-118,1),(-130,1),(-133,.88),(-130,.78)]]
    chain(rows,['Gold','Gold','Gold'],[0,1,3])
    cap(rows[0],'Gold')
    cap(rows[-1],'Armlet')
    prev=None
    for t in np.linspace(0,2.52*pi,12):
        r=2.2+2.55*t
        center=Vector((r*cos(t),-134,1072+r*sin(t)))
        row=ring(4,lambda a:center+Vector((cos(t)*cos(a),-sin(a),sin(t)*cos(a)))*3)
        if prev is None:cap(row,'Scroll')
        else:join(prev,row,'Scroll',True)
        prev=row
    cap(prev,'Scroll')
    for s in (-1,1):
        for a in (.76,1.34):
            stud(Vector((s*108*sin(a),-120*cos(a),1070)),Vector((cos(a),s*sin(a),0)),Vector((0,0,1)),15,'Gold',8,5)

def hips(prev):
    for j,(z,w,f,b) in enumerate([(1017,118,110,115),(974,136,105,130),(927,148,101,133)]):
        def curve(a):
            t=cos(a)
            return (w*sin(a),-t*(f if t>0 else b),z-36*max(0,t)**6+[10,36,64][j]*sin(a)**4)
        row=ring(24,curve)
        join(prev,row,'Bodice',True)
        prev=row
    # Saddle from centre front to centre back shared by both thigh openings.
    saddle=[xyz((0,y,z)) for y,z in [(-66,868),(-24,849),(21,849),(67,863),(110,898)]]
    start,first=len(V),len(F)
    edge=prev[:13]+saddle[::-1]
    loop=[]
    for j,(z,x,y,w,f,b) in enumerate([
         (908,73,4,75,105,124),(872,75,5,76,103,116),(830,78,4,76,100,105),
         (775,83,1,74,95,93),(706,87,-2,67,86,81),(635,87,-7,57,69,67),
         (598,88,-9,52,61,59),(568,90,-7,48,59,53),(547,93,-8,45,57,51),
         (530,95,-4,45,54,49),(515,98,1,44,52,51),(496,103,8,47,51,60),(480,111,16,47,51,58)]):
        def leg(t):
            c=cos(t)
            u=sin(t)
            d=f if c>=0 else b
            hh=z
            if j<2:
                hh+=[46,32][j]*u-12*max(-c,0)**3
            if j<3 and u<0: u*=.91
            knee=exp(-((z-550)/25)**2)
            return (x+w*u-4*exp(-((z-608)/35)**2)*max(0,-u)**3,
                    y-c*d-10*knee*max(0,c)**6-8*knee*min(0,c)**6,hh)
        row=ring(16 if j<2 else 12,lambda t:leg(t-.25*pi))
        if j==0:
            # Index zero is the inside front of the thigh.
            for i,k in enumerate(row):
                if i>=13:V[k].z-=16
        join(edge,row,'Bodice' if j==0 else 'Leg',True)
        
        edge=row
        loop.append(row)
    fair(prev+saddle+loop[0]+loop[1],.38,3)
    boots(edge)
    ids=mirror(start,first,dict(zip(prev[:13],prev[:1]+prev[:11:-1])))
    sections['legs']=[loop,[[ids[i] for i in r] for r in loop]]

def boots(edge):
    prev=edge[2:]+edge[:2]
    for i,k in enumerate(prev):
        V[k].x=111+47*sin(tau*i/12)
        V[k].y=16-(51 if cos(tau*i/12)>0 else 58)*cos(tau*i/12)
    # The cuff dips over the shin. The foot turns out slightly around the ankle.
    def foot(t):
        c=cos(t)
        q=max(c,0)
        x=w*sin(t)*(1+.10*c if z<110 else 1)
        yy=y-c*(f if c>0 else b)
        zz=z-point*q**2+fold*sin(t*2+.09*z)
        if z<42: zz+=np.clip((yy+89)/83,0,1)*22
        return (115+x-.111*(yy-24),yy,zz)
    for i,(z,w,y,f,b,point,fold,name) in enumerate([
        (455,49,22,52,61,52,0,'Leg'),(463,57,22,60,70,52,0,'Cuff'),
        (396,60,22,63,72,54,0,'Cuff'),(396,53,22,57,65,54,0,'Cuff'),
        (334,48,24,51,57,0,0,'Boot'),
        (208,33,23,38,43,0,6,'Boot'),(189,36,23,41,46,0,7,'Boot'),
        (170,31,20,39,42,0,6,'Boot'),(150,37,18,47,48,0,5,'Boot'),
        (130,34,11,50,48,0,4,'Boot'),(107,37,3,65,58,0,0,'Boot'),
        (66,46,-32,110,94,0,0,'Boot'),
        (51,50,-42,122,107,0,0,'Boot'),(18,51,-46,124,111,0,0,'Boot'),
        (15,52,-46,126,112,0,0,'Sole'),(0,52,-46,126,112,0,0,'Sole')]):
        if i in (6,7,13): continue
        row=ring(16 if z<=50 else 10 if 4<=i<=10 else 12,foot)
        if i in (1,2,3,4,14,15):sharp(prev,True)
        join(prev,row,name,True)
        prev=row
    sharp(prev,True)
    # Extrude the rear of the sole itself down to the floor as a full-width heel.
    back=prev[5:12]
    for k in back:V[k].z=22
    cap(prev[11:]+prev[:6],'Sole')
    heel=[xyz((V[k].x,V[k].y,0)) for k in back]
    join(back,heel,'Heel',True)
    sharp([back[-1],back[0]])
    sharp(heel,True)
    cap(heel,'Heel')
    for t in np.linspace(-1.16,1.16,5):
        c=cos(t)
        stud(Vector((115+60*sin(t)+8*c,25-64*c,419-54*c**3)),
             Vector((c,sin(t),0)),Vector((0,0,1)),5,'Stud',8)

def edging(normals=None):
    # Keep one welded shell. The small returns sit between skin and raised leather.
    skin=set()
    outer=set()
    for tag,f in zip(parts,F):
        if tag in ('Skin','Arm','Leg'): skin.update(f)
        if tag=='Bodice':outer.update(f)
    border=skin&outer
    rim=[]
    neighbours={k:[] for k in border}
    for tag,f in zip(parts,F):
        if tag!='Bodice':continue
        for a,b in zip(f,f[1:]+f[:1]):
            if a in border and b in border:
                if (b,a) in rim:rim.remove((b,a))
                else:rim.append((a,b))
    for a,b in rim:
        neighbours[a].append(b)
        neighbours[b].append(a)
    if normals is None:
        for _ in range(3):
            curve={}
            for k,(a,b) in neighbours.items():
                x,y,z=V[k]
                q=V[k].lerp((V[a]+V[b])*.5,.34)
                if -100<y<-55 and 1300<z<1355 and abs(x)<78:
                    q.x=np.sign(x)*max(0,(q.z-1155)*.274)
                curve[k]=q
            for k,q in curve.items():V[k]=q
        return
    raised={}
    for k in sorted(border):
        axis=normals[k]
        amount=4 if V[k].z<1050 else 3.5
        V[k]-=axis*amount*.55
        raised[k]=xyz(V[k]+axis*amount)
    for i,tag in enumerate(parts):
        if tag=='Bodice':F[i]=tuple(raised.get(k,k) for k in F[i])
    sections['edging']=list(raised.items())
    for a,b in rim:
        f=[a,b,raised[b],raised[a]]
        face('Leather edge',*f)
        sharp(f,True)
