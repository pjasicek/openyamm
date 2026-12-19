from mesh import *
from arms import arms,paths,sleeve,base,across,normal,h
import json
from pathlib import Path
sections={}
def coat(neck):
    throat=[]
    prev=neck
    for z,w,b,y,tilt,tag in [(1477,54,55,10,8,'Neck'),
                         (1475,61,61,6,9,'Stock'),(1469,63,64,5,10,'Stock'),(1397,65,69,3,9,'Stock')]:
        row=ring(20,lambda a:(w*sin(a),y-b*cos(a),z-tilt*cos(a)))
        if tag=='Stock':
            for i,k in zip((-2,-1,0,1,2),(-2,-1,0,1,2)):
                V[row[i]].x*=.60 if abs(k)==1 else .92
                V[row[i]].y+=-2.1 if abs(k)==1 else .2
                V[row[i]].z-=1 if k==0 else 0
        join(prev,row,tag,True)
        if z in (1475,1397):sharp(row,True)
        throat.append(row)
        prev=row
    sections['throat']=throat
    chest=[]
    for j,(z,x,b,f,tag) in enumerate([(1387,158,92,103,'Tunic'),(1347,180,104,124,'Tunic'),
            (1284,177,106,129,'Tunic'),(1238,162,100,131,'Tunic'),(1175,143,97,128,'Tunic'),
            (1146,147,103,135,'Tunic'),(1130,149,106,136,'Tunic'),(1120,136,99,124,'Tunic'),
            (1117,139,102,127,'Return'),(1084,139,102,127,'Belt'),(1082,135,98,123,'Return'),
            (1039,148,110,128,'Tunic'),(1039,151,113,131,'Gold'),(996,157,117,131,'Sash'),
            (996,154,114,128,'Gold'),(887,154,108,109,'Tunic'),(847,166,110,106,'Trousers')]):
        row=[]
        for i in range(20):
            if j in (1,2) and i%10 in (4,5,6):
                row.append(None)
                continue
            a=i*pi/10
            p=sin(a)
            c=cos(a)
            q=(sin(8*a+.016*z+.55*sin(3*a))+cos(5*a-.021*z)*.55)*[0,2,4,4,6,9,7,0,0,0,0,0,0,0,0,0,0][j]
            drop=-35*p if 11<=j<=14 else 0
            w=x-.09*drop
            row.append(xyz(((w+q)*p,-((f if c>0 else b)+q)*c,z+drop+q*.5-abs(p)**4*19*(j==3)
                            +16*abs(p)**4*(j==0))))
        if j in (1,2,3):
            for m in (0,10):
                arc=[(m+k)%20 for k in range(-3,4)]
                join([prev[k] for k in arc],[row[k] for k in arc],'Tunic')
        else:join(prev,row,tag,True)
        if j in (7,8,9,10,11,12,13,14):sharp(row,True)
        chest.append(row)
        prev=row
    sections['chest']=chest
    a,b,c,d=chest[:4]
    left=a[5:8]+[b[7],c[7]]+d[7:2:-1]+[c[3],b[3]]+a[3:5]
    right=a[15:12:-1]+[b[13],c[13]]+d[13:18]+[c[17],b[17]]+a[17:15:-1]
    return left,right,prev

def shoe(prev):
    for z,w,f,b,tag in [(128,44,31,86,'Shoe'),
                        (92,50,59,101,'Shoe'),(63,53,99,104,'Shoe'),(40,56,160,106,'Shoe'),
                        (19,58,170,109,'Shoe'),(14,60,174,111,'Sole'),(5,60,174,111,'Sole')]:
        row=[]
        n=10 if z>65 else 16
        for i in range(n):
            a=tau*i/n
            u,k=sin(a),cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.8
            x=177-(y-29)*.19+w*u*(1+.46*k*k+.17*k)-11*u*exp(-((y+1)/43)**2)
            h=z
            if 90<=z<160:h+=8*u-6*k+3*sin(.17*z+2*a)
            if z==63:h-=9*max(0,k)+6*u*u
            if z==40:h-=6*u*u-3*k
            if z==48:h-=4*max(0,k)
            if z<=19:
                h+=5*max(k,0)**10
                h-=5*min(1,max(0,-y/68))
                h+=12*min(1,max(0,(y+31)/72))
            row.append(xyz((x,y-15,h)))
        if z in (137,14,5):sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
    sharp(prev,True)
    fore=prev[-5:]+prev[:6]
    rear=prev[5:-4]
    def sole(r):
        center=xyz(sum((V[k] for k in r),Vector())/len(r))
        for i,k in enumerate(r):face('Sole',r[i-1],k,center)
    sole(fore)
    heel=[xyz((*V[i][:2],0)) for i in rear]
    join(rear,heel,'Sole',True)
    sharp(heel,True)
    sharp([rear[0],rear[-1]])
    sole(heel)

def plate(rows,tag='Steel'):
    border=rows[0]+[r[-1] for r in rows[1:-1]]+rows[-1][::-1]+[r[0] for r in rows[-2:0:-1]]
    for a,b in zip(rows,rows[1:]):join(a,b,tag)
    sharp(border,True)
    raised={}
    inner=[]
    for j,row in enumerate(rows):
        normalrow=[]
        for i,k in enumerate(row):
            a=V[row[min(i+1,len(row)-1)]]-V[row[max(0,i-1)]]
            b=V[rows[min(j+1,len(rows)-1)][i]]-V[rows[max(0,j-1)][i]]
            normal=a.cross(b).normalized()
            if k in border:
                outward=Vector()
                if not i or i==len(row)-1:outward+=a.normalized()*(1 if i else -1)
                if not j or j==len(rows)-1:outward+=b.normalized()*(1 if j else -1)
                raised[k]=xyz(V[k]+outward*4-normal*3.6)
            if i%2==0 or len(row)==5:
                normalrow.append(xyz(V[k]+normal*(4 if len(row)>5 else 3)))
        inner.append(normalrow)
    for a,b in zip(inner,inner[1:]):join(a,b,'Return')
    other=inner[0]+[r[-1] for r in inner[1:-1]]+inner[-1][::-1]+[r[0] for r in inner[-2:0:-1]]
    rim=[raised[k] for k in border]
    join(border,rim,'Gold',True)
    for j in (0,-1):join([raised[k] for k in rows[j]],inner[j],'Gold')
    for i in (0,-1):join([raised[r[i]] for r in rows],[r[i] for r in inner],'Gold')
    sharp(other,True)

def legs(waist):
    start,first=len(V),len(F)
    crotch=[xyz((0,y,805+abs(y)*.15)) for y in [79,33,-20,-76]]
    prev=waist[:11]+crotch
    leg=[]
    for j,(z,x,w,f,b) in enumerate([(767,98,86,92,96),(642,123,75,82,85),(593,132,70,75,79),
                  (552,140,64,66,74),(532,144,60,67,70),(507,148,58,65,66),
                  (480,151,53,57,65),(454,155,53,52,66),(405,160,56,52,83),
                  (329,167,51,43,82),(231,175,36,36,59),(161,177,32,29,59)]):
        row=[]
        n=12 if j<7 else 8
        for i in range(n):
            a=tau*i/n
            k=cos(a)
            u=sin(a)
            crease=exp(-((z-550)/54)**2)
            q=crease*(3.2*cos(.105*z+2.28*u)+2*cos(3*a+.051*z))
            row.append(xyz((x+(w+q)*u,(b-f)/2-((f+b)/2+q)*k,z+(12*u-6*k)*crease)))
        if j==0:
            join(prev[:6],row[:4],'Trousers')
            join(prev[5:11],row[3:7],'Trousers')
            join(prev[10:]+prev[:1],row[6:]+row[:1],'Trousers')
        else:join(prev,row,'Trousers' if j<7 else 'Boot',True)
        leg.append(row)
        prev=row
    shoe(prev)
    sections['leg']=leg
    # The pointed cop and flared side edges are continuous with the greave.
    rows=[]
    for z,x,w,f,b,lift in [(470,150,78,72,66,57),(444,154,75,82,73,46),
              (395,161,75,74,85,0),(328,168,69,62,80,0),(226,176,51,50,62,0),
              (141,178,53,52,61,15)]:
        row=[]
        for i in range(-4,5):
            a=i*(.406 if z>=328 else .403)
            c=cos(a)
            h=z+lift*max(0,c)**2.3
            row.append(xyz((x+w*sin(a)-lift*.065*max(0,c)**2,(b-f)/2-((b+f)/2)*c-9*max(0,c)**14,h)))
        rows.append(row)
    plate(rows)
    front=trace(['Steel'])
    rim=[(0,489),(-16,480),(-27,462),(-33,439),(-31,419),(-22,392),(-8,300),(0,256),
         (6,242),(14,292),(29,393),(37,414),(37,438),(31,460),(19,480)]
    def crest(scale,offset):
        r=[]
        for dx,z in rim:
            h=409+(z-409)*scale
            x=160+(409-h)*.088+dx*scale
            r.append(xyz((x,front(x,h)-offset,h)))
        return r
    rows=[crest(1,4),crest(.80,10)]
    tube(rows,['Gold','Gold'],False)
    centre=xyz((160,front(160,409)-4,409))
    for j,k in enumerate(rows[0]):face('Return',rows[0][j-1],k,centre)
    for r in rows:sharp(r,True)
    c=xyz((160,front(160,409)-14,409))
    for j,k in enumerate(rows[-1]):face('Inlay',rows[-1][j-1],k,c)
    # Instep over the toe box, following its turn.
    rows=[]
    from mathutils.bvhtree import BVHTree
    leather=BVHTree.FromPolygons(V,[f for f,tag in zip(F,parts) if tag=='Shoe'])
    for y,w in [(-62,32),(-94,42),(-136,39)]:
        row=[]
        for i in range(-2,3):
            u=i/2
            x=177-(y-14)*.19+w*u
            b=y+5*u*u
            z=leather.ray_cast((x,b,180),(0,0,-1))[0].z
            row.append(xyz((x,b,z+9+2.7*u*u)))
        rows.append(row)
    plate(rows)
    n=len(V)-start
    ids=mirror(start,first,{i:waist[-k] for k,i in enumerate(waist)})
    for k in sum(leg[1:6],[]):
        v=V[ids[k]]
        v.y+=3.8*sin(v.z*.096+v.x*.041)
        v.z+=3.2*cos(v.x*.052)
    sections['legs']=[start,n]

def costume(neck):
    left,right,waist=coat(neck)
    legs(waist)
    from cloth import garments
    garments(sections)
    sections['arms']=len(V)
    other=arms(left,right)
    sections.update(sleeve=sleeve,other=other,paths=paths,base=list(base),basis=[list(k) for k in (across,normal,h)])
    (Path(__file__).resolve().parents[1]/'work/sections.json').write_text(json.dumps(sections))
