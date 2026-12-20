"""Welded yoke, inset placket and buttonholes, continuous sleeves and palms."""
from mesh import *
import arms
sections={}
def button(corners):
    p,q,r,s=[V[k] for k in corners]
    centre=(p+q+r+s)/4
    u=((q-p)+(r-s)).normalized()
    down=((s-p)+(r-q)).normalized()
    normal=down.cross(u).normalized()
    if normal.y>0:normal=-normal
    prev=corners
    for j,(radius,height) in enumerate([(12,3.8)]):
        row=[]
        for i in range(8):
            t=tau*i/8-3*pi/4
            row.append(xyz(centre+radius*(u*cos(t)+down*sin(t))+height*normal))
        join(prev,row,'Coat' if not j else 'Button',True)
        sharp(row,True)
        prev=row
    peak=xyz(centre+normal*8.6)
    for i,k in enumerate(row):face('Button',k,row[i-1],peak)

def torso(neck):
    throat=[]
    prev=neck
    for j in range(1,5):
        row=[]
        for i in range(28):
            a=tau*i/28
            u,c=sin(a),cos(a)
            dest=Vector((66*u,4-66*c,1443-41*max(0,c)**3+11*max(0,-c)))
            v=V[neck[round(i*len(neck)/28)]].lerp(dest,j/4)
            v.y+=3*c*sin(pi*j/4)
            row.append(xyz(v))
        join(prev,row,'Neck',True)
        throat.append(row)
        prev=row
    sections['neck']=throat
    sharp(prev,True)
    # Fold out and turn back under the collar.
    for j in range(3):
        row=[]
        for i,k in enumerate(throat[-1]):
            a=tau*i/28
            u,c=sin(a),cos(a)
            flare=[8,58,56][j]*(1-.72*max(0,c)**4)
            drop=[-7,17,25][j]+max(c,0)**3*[0,20,20][j]
            row.append(xyz(V[k]+Vector((flare*u,-flare*c,-drop))))
        join(prev,row,'Collar',True)
        if j:sharp(row,True)
        prev=row
    edge=[(0,-96,1367),(32,-95,1377),(62,-93,1390),(70,-102,1394),(104,-92,1398),
          (141,-79,1390),(167,-52,1404),(173,2,1409),(161,59,1400),(138,90,1387),
          (114,106,1387),(84,113,1392),(50,116,1395),(25,117,1396),(0,118,1396)]
    yoke=[xyz(v) for v in edge]+[xyz((-x,y,z)) for x,y,z in edge[-2:0:-1]]
    join(prev,yoke,'Coat',True)
    prev=yoke
    # Half rows. The inner three columns are the shirt and the return edge of the opening.
    grid=[]
    for j,(z,x,b,f,lap) in enumerate([
        (1352,164,119,116,66),(1311,165,122,127,66),(1254,158,121,137,62),
        (1195,151,117,133,61),(1126,147,113,128,64),(1043,153,119,130,68),
        (992,165,125,133,72),(932,178,132,137,76),(879,191,141,140,80),
        (840,203,149,144,84),(824,207,150,146,86)]):
        row=[]
        for i in range(28):
            k=min(i,28-i)
            sign=1 if i<=14 else -1
            if k<=4:
                xx=[0,lap*.52,lap,lap+4,lap+45][k]
                yy=-f+(xx/x)**2*f*.39+[13,14,15,0,0][k]
                if j>=5 and k<3:yy+=11
                if j==10 and k<3: yy-=6
            else:
                start=np.arcsin((lap+45)/x)
                a=start+(pi/2-start)*(k-4)/3 if k<=7 else pi/2+(k-7)*pi/14
                wave=(2.7*sin(a*7+.02*z)+1.8*cos(4*a-.009*z))*(.5+.1*j)
                xx=(x+wave)*sin(a)
                yy=-(b if cos(a)<0 else f)*cos(a)+wave
            if j<2 and 5<k<9:row.append(None);continue
            row.append(xyz((sign*xx,yy,z+2.7*sin(k*.87+j*.84))))
        for s in (-1,1):
            for i in range(14):
                if j<3 and 5<=i<9:continue
                a=[prev[s*i],prev[s*(i+1)],row[s*(i+1)],row[s*i]]
                if i==3 and j<10:
                    button(a)
                elif i<2:
                    if j>=3 and j!=5:face('Shirt' if j<5 else 'Trousers',*a)
                else:
                    face('Edge' if i==2 else 'Coat',*a)
            sharp([row[s*2],prev[s*2]])
            sharp([row[s*3],prev[s*3]])
        prev=row
        grid.append(row)
    # Turn back the shirt fronts along an open V beneath the beard.
    for s in (-1,1):
        prior=[yoke[0],yoke[s],yoke[2*s]]
        for j,r in enumerate(grid[:2]):
            V[r[s]].x=s*(26 if j==0 else 13)
            V[r[s]].y=-103 if j==0 else -115
            coords=[(30,-120),(46,-126),(55,-110),(56,-102)] if j==0 else [
                    (17,-130),(42,-136),(55,-125),(56,-113)]
            line=[r[0],r[s]]+[xyz((s*x,y,V[r[s]].z)) for x,y in coords]+[r[2*s]]
            if j:
                for k in range(6):
                    face('Neckline' if k==0 else 'Fold' if k<5 else 'Shirt',prior[k],prior[k+1],line[k+1],line[k])
                for k in [1,2,4,5]:sharp([prior[k],line[k]])
            else:
                join(prior,line,'Fold')
                sharp(line[2:6])
            prior=line
        r=grid[2]
        join(prior,[r[0],r[s],r[2*s]],'Shirt')
        sharp([prior[1],r[0]])
        sharp([prior[4],r[s]])
    caprows=[yoke]+grid[:3]
    holes=[[yoke[7*s],yoke[8*s]]+[r[9*s] for r in caprows]+[grid[2][k*s] for k in (8,7,6)]
           +[r[5*s] for r in caprows[::-1]]+[yoke[6*s]] for s in (1,-1)]
    sections['holes']=holes
    sash(grid[4],grid[5])
    inner=[]
    for i,k in enumerate(prev):
        x,y,z=V[k]
        if min(i,28-i)<=2:inner.append(k)
        elif min(i,28-i)==3:inner.append(xyz((x*1.17,-98,z-2)))
        else:inner.append(xyz((x*.924,y*.81,z+10)))
    for s in (1,-1):
        for i in range(2,14):face('Edge',prev[s*i],prev[s*(i+1)],inner[s*(i+1)],inner[s*i])
    sharp(prev[2:-1]);sharp(inner[2:-1])
    return holes,inner

def sash(top,bottom):
    start=top[-2:]+top[:3]
    stop=bottom[-2:]+bottom[:3]
    prev=start
    for j in range(1,9):
        u=j/9
        row=[start[0]]+[xyz(V[k].lerp(V[m],u)+Vector((0,-(8 if j%2 else 1),0))) for k,m in zip(start[1:-1],stop[1:-1])]+[start[-1]]
        if j==4:
            bridge=prev[1:4]+row[3:0:-1]
            join(prev[:2],row[:2],'Sash')
            join(prev[3:],row[3:],'Sash')
        else:join(prev,row,'Sash')
        if j%2==0:sharp(row)
        prev=row
    join(prev,stop,'Sash')
    prev=None
    for j,(z,w,y,b) in enumerate([(1161,31,-133,7),(1155,38,-139,11),(1105,38,-143,12),
                   (1081,37,-143,11),(1074,32,-141,8),(1002,23,-144,9),(977,19,-146,10),
                   (974,23,-146,13),(961,22,-146,13),(957,19,-146,10),(878,40,-160,15),
                   (870,39,-160,14),(856,24,-153,9),(781,50,-151,18),(774,49,-151,17)]):
        row=[]
        for i in range(20):
            a=i*tau/20-pi*.5+pi/20
            pleat=(4 if j not in (7,8) else .5)*sin(10*a+.035*j)
            u=sin(a)
            row.append(xyz((w*u+4,y-8-(b+pleat)*cos(a),z-34+1.6*sin(3*a+.26*j)+max(0,j-12)*u*u)))
        if prev is None:cap(row,'Sash')
        elif j==2:
            join(prev[16:]+prev[:14],row[16:]+row[:14],'Sash')
            knot=prev[16:12:-1]+row[13:17]
            join(bridge,knot,'Sash',True)
            sharp(knot,True)
        else:join(prev,row,'Tie' if 7<=j<=9 else 'Sash',True)
        if j and j not in (7,8,9):
            for i in range(0,10,2):sharp([prev[i],row[i]])
        if j in (0,3,4,6,7,8,9,10,11,12,14):sharp(row,True)
        prev=row
    cap(row,'Sash')

def sleeves(holes):
    arms.base=Vector((439,-17,1005))
    arms.h=Vector((.64,-.11,-.78)).normalized()
    arms.normal=arms.h.cross(Vector((-.77,-.44,-.64))).normalized()
    arms.across=arms.normal.cross(arms.h)
    start,first=len(V),len(F)
    prev=holes[0]
    loops=[]
    for j,(x,y,z,w,b) in enumerate([
        (195,1,1334,76,88),(218,2,1318,74,85),(246,5,1288,70,78),
        (270,8,1254,69,74),(290,9,1226,70,73),(304,7,1208,69,71),
        (316,4,1193,68,70),(320,2,1187,73,75),(329,-2,1176,74,74),
        (337,-6,1166,68,71),(341,-7,1161,72,73),(348,-10,1152,70,72),
        (354,-12,1145,62,64),(354,-12,1145,45,46),(364,-17,1130,44,45),
        (380,-26,1106,40,40),(399,-39,1072,32,34),(418,-55,1024,24,29),(425,-60,1009,23,29)]):
        x+=np.interp(j,[0,3,7,12,16,18],[-20,-30,-24,-7,7,13])
        z+=np.interp(j,[0,3,7,12,16,18],[-18,-33,-41,-35,-15,-3])
        y+=np.interp(j,[0,7,13,16,18],[0,15,22,28,43])
        row=[]
        tilt=radians(52 if j==0 else 43 if j==1 else 37)
        ax=Vector((cos(tilt),0,sin(tilt)))
        ay=Vector((0,1,0))
        roll=np.clip((j-12)/6,0,1)
        ax=ax.lerp(-arms.across,roll).normalized()
        ay=ay.lerp(arms.normal,roll).normalized()
        n=14 if j<3 else 12 if j<15 else 16
        for i in range(n):
            t=tau*i/n
            q=(2.6*cos(3*t-.53*j)+1.6*sin(4*t+.45*j)) if 2<j<8 or 13<j<17 else 0
            offset=ax*((w+q)*cos(t))+ay*((b+q)*sin(t))
            if j<2:offset.z+=6*abs(cos(t))**3
            row.append(xyz(Vector((x,y,z))+offset))
        join(prev,row,'Sleeve' if j<7 else 'Cuff' if j<=13 else 'Arm',True)
        if j in (6,9,12,13):sharp(row,True)
        prev=row;loops.append(row)
    fair(holes[0]+loops[0]+loops[1],.36,2)
    for i,k in zip(*holes):V[k]=Vector((-V[i].x,*V[i][1:]))
    handstart=len(V)
    arms.hand(prev)
    ids=mirror(start,first,dict(zip(*holes)))
    paths=arms.paths
    paths.extend([[[ids[i] for i in r] for r in path] for path in paths])
    sections.update(loops=loops,hand=handstart,basis=np.array([arms.across,arms.normal,arms.h]).T.tolist(),
                    wrist=list(arms.base),arms=start)
    return paths
