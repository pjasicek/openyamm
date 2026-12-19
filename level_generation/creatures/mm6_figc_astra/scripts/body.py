"""The collar, jacket, belt and hose share boundaries. The skirts and pauldrons have turned edges."""
from mesh import *

def torso(neck,waist):
    start=len(F)
    prev=neck
    rows=[]
    for j,(z,w,f,b,tag) in enumerate([
         (1507,85,81,91,'Collar'),(1487,92,87,102,'Collar'),(1466,110,97,118,'Collar'),
         (1432,122,106,126,'Collar'),(1396,139,126,132,'Collar'),(1357,148,132,142,'Collar'),
         (1353,142,125,135,'Binding'),(1320,157,136,135,'Tabard'),(1278,172,140,130,'Tabard'),
         (1233,178,132,120,'Tabard'),(1193,173,128,112,'Tabard'),(1158,169,123,110,'Tabard'),
         (1129,169,127,111,'Tabard'),(1111,169,128,112,'Tabard'),(1104,163,122,109,'Tabard'),
         (1097,157,118,107,'Tabard'),(1096,165,128,116,'Belt'),(1075,167,130,117,'Belt'),
         (1054,169,128,116,'Belt'),(1052,161,119,108,'Binding')]):
        row=[]
        for i in range(24):
            a=tau*i/24
            u,c=sin(a),cos(a)
            lift=0
            depth=f if c>0 else b
            q=0
            if j<7:
                t=min(1,j/5)
                lift=(1-t)*max(0,-c)*28+t*(56*u*u+39*max(-c,0)**3)
                q=(2.7*sin(5*a+2*t)+1.6*sin(8*a)+3.6*cos(j*2.7+2*a))*sin(t*pi)
                lift+=min(t*2,1)*(3*sin(6*a+.4)+2.4*sin(3*a+1))
            if 7<=j<=15:
                bias=sin(pi*(j-6)/9)
                lift=(0 if j>=14 else 1)*bias*(21*cos(2*a)+5*sin(a*3+.4))*(1 if j<=11 else .28)
                # The long folds cross the ribs, the shorter ones pinch at the waist.
                q=abs(sin(2*a))*sin((j-6)*pi/7 if j<=13 else 0)*(
                    8*sin(8.8*abs(u)+1.4*j+.7*sin(a))+5*sin(5*a+.6*j))
                q+=[0,0,1,1.4,2.8,5,4,2,0][j-7]*cos(10*a+.8*sin(3*a)+.24*j)
            if j>=15:lift=2*sin(a*2)
            if j in (7,8,9) and i in (6,18):q-=6
            row.append(xyz(((w+q)*u,-(depth+q)*c,z+lift)))
        rows.append(row)
        if j==0:
            # Align the dense jaw to the front of the collar.
            n=len(prev)//2
            for half,edge in ((prev[:n+1],row[:13]), (prev[n:]+prev[:1],row[12:]+row[:1])):
                if half[0]!=prev[0]:half,edge=half[::-1],edge[::-1]
                for i,end,k,l in ((0,5,0,1),(5,8,1,2),(8,10,2,3),(10,len(half)-1,3,12)):
                    join(half[i:end+1],edge[k:l+1],tag)
        elif j in (7,8,9):
            for i in range(24):
                surface='Mail' if i in (5,6,17,18) else tag
                face(surface,prev[i],prev[(i+1)%24],row[(i+1)%24],row[i])
        else:join(prev,row,tag,True)
        if j in (5,6,15,16,18,19):sharp(row,True)
        if j==5:marks['bib']=row[0]
        prev=row
    # Add a second rail between warp threads across the front and back of the waist.
    for centre in (0,12):
        mids={}
        for j in range(7,15):
            for i in range(-3,4):
                t=i+centre
                a=t*tau/24
                def fall(x):
                    x=x*pi/12
                    return (abs(sin(x))*(19*sin(abs(sin(x))*6.2+1.55*j+sin(x)))*sin((j-7)*pi/7)
                       +[0,.5,1,1.8,5,8,6,2][j-7]*cos(10*x+.8*sin(3*x)+.24*j))
                if 9<=j<14:
                    k=rows[j][t]
                    V[k].y+=(-1 if not centre else 1)*fall(t)*.5
                if i==-3 or j in (7,14):continue
                k,l=rows[j][t-1],rows[j][t]
                v=(V[k]+V[l])/2
                v.y+=(-1 if not centre else 1)*(1+.72*fall(t-.5)-.34*(fall(t)+fall(t-1))-9*exp(-((j-12)/1.4)**2)*(.6+.4*sin(4*t+j*.67)))
                mids[j,t]=xyz(v)
        quads={frozenset(f):i for i,f in enumerate(F)}
        for j in range(7,14):
            for t in range(centre-2,centre+4):
                a,b,c,d=rows[j][t-1],rows[j][t],rows[j+1][t],rows[j+1][t-1]
                ix=quads[frozenset((a,b,c,d))]
                u=mids.get((j,t),a)
                v=mids.get((j+1,t),c)
                F[ix]=tuple(dict.fromkeys([a,u,v,d]))
                face('Tabard',u,b,c,v)
    for i in (6,18):
        V[rows[9][i]].z-=20
        for u in (-1,1):
            V[rows[9][i+u]].z+=9
            V[rows[9][i+u]].y*=.70
            V[rows[8][i+u]].y*=1.23
        loop=rows[6][i-1:i+2]+[r[i+1] for r in rows[7:10]]+[rows[9][i],rows[9][i-1],rows[8][i-1],rows[7][i-1]]
        lowered=[xyz(V[k]-Vector((5 if i==6 else -5,0,0))) for k in loop]
        remap=dict(zip(loop,lowered))
        for j in range(start,len(F)):
            if parts[j]=='Mail':F[j]=tuple(remap.get(k,k) for k in F[j])
        join(loop,lowered,'Binding',True)
        sharp(loop,True)
        sharp(lowered,True)
    join(prev,waist,'Tabard',True)
    buckle()

def buckle():
    rows=[]
    for w,h,y in [(25,22,-131.8),(25,22,-137),(20,17,-138),(20,17,-132)]:
        row=[]
        for sx,sz in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            row+= [xyz((sx*(w-r),y,1074+sz*(h-5+r))) for r in ([0,5] if sx*sz>0 else [5,0])]
        rows.append(row)
    strip(rows+rows[:1],['Steel']*4,range(4))

def shell(grid,under,material):
    # The full edge remains visible underneath. The backs use a coarser sheet.
    def band(rows):
        return rows[0][:-1]+[r[-1] for r in rows[:-1]]+rows[-1][:0:-1]+[r[0] for r in rows[:0:-1]]
    rim,inner=band(grid),band(under)
    join(rim,inner,material,True)
    sharp(rim,True)
    sharp(inner,True)
    for a,b in zip(under,under[1:]):join(a,b,'Lining')

def plates():
    start,first=len(V),len(F)
    grid=[]
    under=[]
    # Circular arch across the shoulder. The outline at the outside corner rises over the deltoid.
    for j,t in enumerate([0,.086,.28,.5,.72,.91,1]):
        row=[]
        lining=[]
        for k,a in enumerate([-1.38,-1.23,-1,-.72,-.44,-.16,.13,.42,.71,.99,1.22,1.36]):
            c=cos(a)
            x=111+226*t-(1-c)*(59+24*t)
            y=23+20*t+(159-32*t)*sin(a)
            z=1518-89*t**1.58-(188-128*t)*(1-c)+7*sin(a)
            z-=min(1,abs(sin(a))**4)*(27*sin(pi*t)+14*t)
            z+=5*sin(pi*t)
            if j==0 and k in (0,11):
                x+=7
                z+=6
            row.append(xyz((x,y,z)))
            if j in (0,2,4,5,6) and k in (0,1,2,4,6,8,10,11):
                lining.append(xyz((x-2,y-8*sin(a),z-9*c)))
        grid.append(row)
        if lining:under.append(lining)
        if j:
            for i in range(len(row)-1):
                tag='Trim' if j in (1,6) or i in (0,10) else 'Steel'
                face(tag,grid[-2][i],grid[-2][i+1],row[i+1],row[i])
    shell(grid,under,'Hem')
    mirror(start,first)

tops={}
def panels():
    for back in (False,True):
        sign=1 if back else -1
        for side in (-1,1):
            grid=[]
            under=[]
            for j,(z,w,gap,mid,edge) in enumerate([
                (1050,158,.8,123,62),(993,168,1,135,82),(927,173,2,143,98),
                (833,167,4,148,127),(737,150,11,146,128),(642,124,20,145,124),
                (560,89,28,140,68),(552,87,29,140,67)]):
                row=[]
                lining=[]
                if back:
                    gap*=.126
                    w=[158,168,176,179,174,157,139,138][j]
                    edge=[61,76,94,105,124,134,115,114][j]
                    mid-=[0,14,19,19,18,14,8,8][j]
                    edge-=12*min(j,1)
                    edge+=8 if j>2 else 0
                for i in range(6):
                    t=i/5
                    x=side*(gap+(w-gap)*t)
                    if i==5 and (side<0 or back):x-=side*[14,12,10,3,0,0,0,0][j]
                    y=mid+(edge-mid)*t**2.25
                    y+=(4.4*sin(7*t+j*.54+side)+5.2*sin(13*t-j*.33+back))*sin(j*pi/9)
                    y+=sin(t*16+side+.3*j)*[2,3,7,9,7,6,4,4][j]
                    if i==0 and j<3:y=mid
                    if j>=3:y+=6*(-.43+sin(t*12-.44*j+side+back))*sin(pi*t)**.5
                    if j>=5:y+=(123-edge)*t**3*(1-t)*2
                    z1=z+(6 if back else 0)*min(j,1)+5*t*sin(j*.36+side)*min(1,j)-4
                    z1+=min(1,j/6)**3*(5.6*sin(7*t+side)+3.5*sin(12*t-1+back))
                    if j>=6:
                        z1=z-4+back*6+3.4*sin(5*t+.44*side)+1.55*cos(7*t+side)
                        y=mid-(14 if back else 18)*t*t+1.4*sin(8*t+side)
                        if j==7:x=side*((28 if not back else 3.53)+(61 if not back else 135.47)*t)
                    row.append(xyz((x,sign*y,z1)))
                    lining.append(xyz((x,sign*(y-4.1),z1+.1)))
                grid.append(row)
                if lining:under.append(lining)
                if j: join(grid[-2],row,'Hem' if j==7 else 'Tabard')
            tops[side,sign]=grid[:3]
            shell(grid,under,'Binding')

def sword():
    # Keep the pommel at the lowest rib. Its axis runs down and behind the left hip.
    root=Vector((189,-56,1040))
    down=Vector((.130,.310,-.942)).normalized()
    u=down.cross(Vector((1,0,0))).normalized()
    b=down.cross(u)
    marks['sword']=len(V)
    prev=None
    for d,w,r,name in [
        (-128,7,5,'Steel'),(-123,15,6,'Steel'),(-114,18,6,'Steel'),(-105,14,6,'Steel'),
        (-99,10,9,'Steel'),(-52,13,12,'Grip'),(-9,10,10,'Grip'),(-6,15,10,'Brass'),
        (-5,90,11,'Steel'),(5,90,11,'Steel'),(6,22.5,10,'Steel'),(35,22.5,9,'Trim'),
        (38,22,9,'Brass'),(685,15,6,'Scabbard'),(687,16,7,'Brass'),(750,11,6,'Brass'),(769,4,4,'Brass')]:
        row=ring(8,lambda t:root+d*down+w*cos(t)*u+r*sin(t)*(1-.35*abs(cos(t)) if d>5 else 1)*b)
        if not prev:close(row,'Steel')
        else:join(prev,row,name,True)
        if -105<=d<=38 or d in (685,687):sharp(row,True)
        prev=row
    close(row,'Brass')

def sash():
    # Tighten each edge against the garment. Bridge short hollows and turn around the scabbard.
    from mathutils.bvhtree import BVHTree
    surf=BVHTree.FromPolygons(V,[f for f in F if any(900<V[i].z<1070 and abs(V[i].x)<280 for i in f)])
    rails=[]
    # Follow the same warp as the two panels, then bridge the open splits at the hips.
    def at(x,y,f):
        t=np.arctan2(x,-y)
        return 1014-29*sin(t)+2.6*sin(3*t-.6)-f*(35+1.6*sin(6*t+.7))
    for side in (1,-1):
        for part in (-side,0,side):
            for i in (range(1,6) if part==-side else range(5,0,-1) if part else range(6)):
                rail=[]
                for f in (0,1):
                    if part:
                        a,b,c=[V[r[i]] for r in tops[side,part]]
                        p=b
                        for _ in range(3):
                            z=at(p.x,p.y,f)
                            q=a if z>b.z else c
                            p=b.lerp(q,(z-b.z)/(q.z-b.z))
                        p=p+Vector((.45*side*i,part*3.05,0))
                    else:
                        y=([-55,-39,-23,-12,26,41][i]+[11,11,11,11,2,4][i]*f if side==1 else [49,29,4,-18,-31,-44][i])
                        z=at(175*side,y,f)
                        hit=surf.ray_cast((270*side,y,z),(-side,0,0))[0]
                        p=hit+Vector((2.6*side,0,0))
                        if side==1:p.x=[202.5,208,206,198,171.8,164][i]+[5,5,5,5,7,4][i]*f
                        elif i==0:p.x=-148-6*f
                        elif i==5:p.x+=1.0
                        elif i==3:p.x+=.6
                        elif i in (1,4):p.x+=1.3
                    rail.append(p)
                rails.append(rail)
            if part==side:
                rail=[]
                for f in (0,1):
                    a,b,c=[V[r[0]] for r in tops[side,part]]
                    z=at(0,side,f)
                    q=a if z>b.z else c
                    p=b.lerp(q,(z-b.z)/(q.z-b.z))
                    rail.append(Vector((0,p.y+part*3.1,z)))
                rails.append(rail)
    rows=[]
    n=len(rails)
    for frac,offset in [(0,2.4),(.18,5),(.6,3),(.92,4),(1,1.9),(1,0),(.5,0),(0,0)]:
        row=[]
        for i,(a,b) in enumerate(rails):
            pos=a.lerp(b,frac)
            d=Vector((*pos[:2],0)).normalized()
            wrinkle=sin(tau*3*i/n+5*frac)*sin(frac*pi) if offset else 0
            row.append(xyz(pos+d*(offset+1.1*wrinkle)))
        rows.append(row)
    strip(rows+rows[:1],['Sash']*5+['Lining','Lining','Sash'],[5,7])
    gaps=[]
    for a,b in zip(rows[-3],rows[-1]):
        gaps.append([round(surf.find_nearest(V[a].lerp(V[b],t))[3],2) for t in (0,.5,1)])
    print('Sash',[(i,x) for i,x in enumerate(gaps) if max(x)>4])
    return gaps
