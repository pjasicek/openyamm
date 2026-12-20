"""One garment and figure surface. The turned hem returns into the trouser fork."""
from mesh import *

throat=[]
def band(a,b,name,positions=(),radius=8):
    for i in range(len(a)):
        j=(i+1)%len(a)
        panel=[a[i],a[j],b[j],b[i]]
        if i not in positions:
            face(name,*panel)
            continue
        p,q,r,s=[V[k] for k in panel]
        center=(p+q+r+s)/4
        u=(q-p+r-s).normalized()
        n=u.cross(s-p+r-q).normalized()
        if n.dot(center-(sum((V[k] for k in a+b),Vector())/(2*len(a))))<0:n=-n
        w=(s-p+r-q)
        w=(w-u*u.dot(w)).normalized()
        rim=[xyz(center+radius*(u*cos(t)+w*sin(t))) for t in (tau*i/8-3*pi/4 for i in range(8))]
        join(panel,rim,name,True)
        sharp(rim,True)
        top=[xyz(center+n*radius*.70+radius*.46*(u*cos(t)+w*sin(t))) for t in (tau*i/4-3*pi/4 for i in range(4))]
        join(rim,top,'Brass',True)
        face('Brass',*top)

def oval(n,w,front,back,z,p=1,offset=0):
    def point(a):
        u,c=sin(a+offset),cos(a+offset)
        return w*np.sign(u)*abs(u)**p,(back-front)/2-(back+front)/2*np.sign(c)*abs(c)**p,z
    return ring(n,point)


def torso(neck):
    prev=neck
    # Roll the neck edge over a standing collar, with the opening dropping to the sternum.
    for j in range(3):
        row=[]
        for i in range(24):
            a=tau*i/24
            s,c=sin(a),cos(a)
            q=Vector((60*s,-15-68*c,1456-13*c-55*max(c,0)**12))
            n=round(np.interp(i,[0,3,6,9,12,15,18,21,24],[0,9,15,19,22,25,29,35,44]))
            p=V[neck[n]].lerp(q,(j+1)/3)
            p.y+=sin(pi*(j+1)/3)*max(0,c)*8
            row.append(xyz(p))
        throat.append(row)
        join(prev,row,'Neck',True)
        prev=row
    fair(throat[0]+throat[1],.32,2)
    sharp(prev,True)
    rim=ring(24,lambda a:(69*sin(a),-14-77*cos(a),V[prev[round(a*24/tau)]].z+4))
    join(prev,rim,'Binding',True)
    sharp(rim,True)
    seam=ring(24,lambda a:(88*sin(a),-12-96*cos(a),1432-10*cos(a)-62*max(0,cos(a))**4))
    for k in (2,-2):
        V[seam[k]].z-=11
        V[seam[k]].y-=10
    join(rim,seam,'Collar',True)
    sharp(seam,True)
    start,first=len(V),len(F)
    # The vest grows out of the shirt along a stepped facing. The inner and outer edges run to the belt.
    yoke=[xyz(p) for p in [(0,-137,1272),(34,-134,1272),(50,-132,1272),(51,-139,1272),
          (99,-128,1272),(133,-103,1272),(155,-80,1272),(166,-72,1322),(176,-55,1376),
          (191,-27,1421),(195,10,1442),(191,48,1427),(180,80,1390),(169,101,1329),
          (154,105,1272),(124,113,1272),(87,116,1272),(45,118,1272),(0,119,1272)]]
    upper=[xyz(p) for p in [(0,-124,1330),(34,-121,1345),(68,-111,1370),(71,-117,1370),
          (113,-87,1404),(128,-76,1415),(135,-61,1422),(141,-44,1432),(143,-26,1441),
          (146,-6,1445),(145,14,1448),(143,33,1443),(140,50,1435),(135,66,1421),
          (127,79,1407),(110,87,1397),(78,98,1381),(41,104,1378),(0,107,1377)]]
    for k in upper[4:16]:
        V[k].z-=8*np.clip((V[k].z-1380)/48,0,1)
    join(seam[:3],upper[:3],'Shirt')
    join(seam[2:7],upper[2:11],'Shirt')
    join(seam[6:13],upper[10:],'Facing')
    def panels(a,b):
        join(a[:3],b[:3],'Shirt')
        join(a[2:4],b[2:4],'Binding')
        join(a[3:5],b[3:5],'Facing')
        join(a[4:],b[4:],'Tunic')
        for k in (2,3):sharp([a[k],b[k]])
    panels(upper,yoke)
    chest=[xyz(p) for p in [(0,-140,1210),(21,-139,1210),(36,-138,1210),(37,-145,1210),
           (82,-132,1210),(126,-101,1210),(151,-63,1210),(151,-32,1242),(151,4,1248),
           (151,41,1242),(148,76,1210),(128,95,1210),(91,107,1210),(48,112,1210),(0,114,1210)]]
    panels(yoke[:7],chest[:7])
    join(yoke[14:],chest[10:],'Tunic')
    hole=yoke[10:15]+chest[10:5:-1]+yoke[6:10]
    prev=chest
    for z,w,f,b,edge in [(1180,147,137,104,23),(1142,145,131,102,12)]:
        row=[]
        for k,x in enumerate([0,edge*.5,edge,edge+1,edge+49,99,128,w,134,107,75,38,0]):
            yy= -f*sqrt(1-(x/w)**2) if k<7 else b*sqrt(1-(x/w)**2)
            if k in (3,4):yy-=6
            q=(4.5*sin(2.5*k+z*.04) if k>4 else 0)
            row.append(xyz((x,yy+q,z+(22*exp(-(x/43)**2) if z==1142 else 0))))
        panels(prev,row)
        prev=row
    ids=mirror(start,first,{k:seam[-i] for i,k in enumerate(seam)})
    prev=prev+[ids[k] for k in prev[-2:0:-1]]
    for j,z in enumerate([1116,1114,1080,1046,1044]):
        r=1 if j in (0,4) else 6
        row=oval(24,139+r,125+r,99+r,z,.95)
        for i,k in enumerate(row):
            a=tau*i/24
            V[k].z+=(1 if j<2 else -1 if j>2 else 0)*21*max(0,cos(a))**16
            V[k].y-=6*max(0,cos(a))**8
        if j in (2,3):band(prev,row,'Belt',range(0,24,2),9)
        elif j:join(prev,row,'Belt',True)
        else:
            for s in (1,-1):
                a=[prev[s*i] for i in range(13)]
                c=[row[s*i] for i in range(13)]
                join(a[:3],c[:1],'Shirt')
                face('Binding',a[2],a[3],c[0])
                join(a[3:5],c[:3],'Facing')
                join(a[4:8],c[2:7],'Tunic')
                join(a[7:],c[6:],'Tunic')
        if j!=2:sharp(row,True)
        prev=row
    laces()
    return hole,[ids[i] for i in hole],prev

def laces():
    # The diagonals share five pairs of eyelets. Both ends of a turn meet on the same rim.
    ports={}
    for j in range(5):
        for s in (-1,1):
            x=s*(25-2*j)
            z=1362-37*j
            y=[-119,-129,-137,-142,-144][j]
            def socket(u,h,lift):
                return xyz((x+u,y+.18*h-lift,z+h))
            rim=[socket(6.6*cos(tau*i/8),6.6*sin(tau*i/8),0) for i in range(8)]
            cap(rim,'Brass')
            lip=[socket(u,h,2.7) for u,h in [(2.4,0),(2.4,4),(-2.4,4),(-2.4,0),(-2.4,-4),(2.4,-4)]]
            join(rim,lip,'Brass',True)
            sharp(lip,True)
            for d in (-1,1):
                port=[lip[3],lip[0],lip[d],lip[3-d]]
                if 0<=j-d<=4:ports[j,s,d]=port
                else:face('Lace',*port)
    for j in range(4):
        for s in (-1,1):
            row=ports[j,s,-1]
            end=ports[j+1,-s,1]
            a,b=[sum((V[i] for i in loop),Vector())/4 for loop in [row,end]]
            u=Vector((.65,0,-.8*s)).normalized()*2.2
            for t in (.12,.5,.88):
                c=a.lerp(b,t)-Vector((0,10+3*s if t==.5 else 6,0))
                row2=[xyz(c+u*i+Vector((0,-1.8*h,0))) for i,h in [(-1,1),(1,1),(1,-1),(-1,-1)]]
                join(row,row2,'Lace',True)
                row=row2
            join(row,end,'Lace',True)

def legs(waist):
    prev=waist
    for k in (1,-1):V[waist[k]].x*=.85
    # Four panels are sewn to a common waistband. Return the three vents into the lining.
    outer=oval(28,166,135,113,963,.94)
    for k in (1,27):
        V[outer[k]].x*=.64
    for i,k in enumerate(outer):
        a=tau*i/28
        # Folds open below the waistband and die away at the lower edge.
        tuck=sum(h*exp(-((i-m)/1.07)**2) for m,h in [(3,12),(11,10),(16,8),(24,13)])
        V[k]+=Vector((sin(a),-cos(a),0))*(tuck-3.1)
    first=len(F)
    join(waist,outer,'Skirt',True)
    parts[first]=parts[-1]='Facing'
    inner=oval(28,151,117,96,966,.94)
    for k in [0,7,14,21]:
        a=(outer+[outer[0]])[k:k+8]
        b=(inner+[inner[0]])[k:k+8]
        rim=[]
        for i in range(8):
            angle=(k+i)*tau/28
            angle+=.034*(1 if i==0 else -1 if i==7 else 0)
            x=194*sin(angle)
            if k+i in (1,27):x*=.63
            if k+i in (0,28):x*=.24
            y=-18-144*cos(angle)
            z=879-17*max(0,cos(angle))**5+3*sin(6*angle)
            rim.append(xyz((x,y,z)))
        rev=[xyz((V[i].x*.976,V[i].y*.966,V[i].z+.5)) for i in rim]
        for j in range(7):
            face('Facing' if k+j in (0,27) else 'Skirt',a[j],a[j+1],rim[j+1],rim[j])
        join(rev,b,'Lining')
        join(rim,rev,'Binding')
        for j in (0,7):
            face('Binding',a[j],rim[j],rev[j],b[j])
            sharp([a[j],rim[j],rev[j],b[j]])
        sharp(rim)
        sharp(rev)
    seam=[xyz((0,y,870+9*cos(.018*y))) for y in (70,33,-7,-45,-84)]
    sharp([inner[14],*seam,inner[0]])
    for side in [1,-1]:
        prev=[inner[side*i] for i in range(15)]+seam
        for z,x,w,cy,ry in [(899,81,69,-13,91),(852,91,83,-19,101),(785,99,86,-30,100),
                             (706,112,81,-35,92),(650,121,84,-28,95),(615,126,91,-24,100),
                             (583,128,90,-22,99),(566,132,82,-19,90),(555,135,68,-17,77),
                             (540,137,58,-15,64)]:
            row=[]
            for i in range(14):
                a=tau*i/14
                u,c=sin(a),cos(a)
                q=2.2*sin(4*a+.015*z+side)
                dz=0
                if 552<z<706:
                    q+=7.3*cos(.105*z+2*u-2.7*c+side*.64)+3*sin(5*a+.03*z)
                    dz=11*sin(2*a+.021*z)+8*u
                if z==899:dz=-59*max(-u,0)**2
                if z==852:dz=-21*max(-u,0)**2
                if z<=555:q=0
                if z<=566:dz=7*u+(.0 if z<=552 else 3*sin(3*a))
                row.append(xyz((side*(x+(w+q)*u),cy-(ry+q)*c,z+dz)))
            if z==899:
                join(prev[:8],row[:5],'Lining')
                join(prev[7:15],row[4:8],'Lining')
                join(prev[14:]+prev[:1],row[7:]+row[:1],'Trousers')
            else:join(prev,row,'Trousers',True)
            prev=row
        sharp(prev,True)
        for z,x,w,cy,ry,tag in [(545,137,69,-17,77,'Binding'),(470,144,79,-10,86,'Turn'),
                (471,144,70,-10,78,'Binding'),(410,152,76,-2,81,'Boot'),(365,160,73,10,79,'Boot'),
                (310,169,57,14,66,'Boot'),(248,178,41,16,51,'Boot'),(211,181,40,16,49,'Boot'),
                (171,183,44,15,51,'Boot'),(145,183,43,15,50,'Boot')]:
            row=[]
            count=14 if z==545 else 12
            for i in range(count):
                a=tau*i/count
                u,c=sin(a),cos(a)
                q=4.5*sin(2*u-.142*z+1.1*side) if 160<z<240 else 0
                dz=7*u if z>=470 else -8*c if z<160 else 8*u
                y=cy-(ry+q)*c
                row.append(xyz((side*(x+(w+q)*u-.13*(y-15)*max(0,(250-z)/105)),y,z+dz)))
            join(prev,row,tag,True)
            if z>=470:sharp(row,True)
            prev=row
        shoe(prev,side)

def shoe(prev,side):
    for z,w,f,b,tag in [(132,47,5,109,'Boot'),(121,48,8,109,'Shoe'),
                        (91,47,38,116,'Shoe'),(60,51,118,116,'Shoe'),(37,54,157,117,'Shoe'),
                        (16,55,168,117,'Shoe'),(14,56,169,118,'Sole'),(6,56,169,118,'Sole')]:
        row=[]
        for i in range(12 if z>71 else 14):
            a=tau*i/(12 if z>71 else 14)
            u=sin(a)
            k=cos(a)
            y=-36+(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.75
            if y<-148:y+=9*((-y-148)/60)**1.6
            x=183-(y-16)*.225+w*u*(1+.32*abs(k)**2+.06*k+.32*max(0,k)**6)
            h=z
            if z>70:h-=8*k
            x-=(14 if z<=91 else 0)*u*exp(-((y+10)/55)**2)
            if z==91:h-=13*max(0,k)
            if z==60:h-=10*max(0,k)
            if z<=37:
                h+=3*max(k,0)**10
                h-=6*min(1,max(0,-y/70))
                h+=9*min(1,max(0,(y+71)/83))
            row.append(xyz((side*x,y,h)))
        if z in (121,91,16,14,6):sharp(prev,True)
        join(prev,row,"Turn" if z==121 else tag,True)
        prev=row
    sharp(prev,True)
    # The heel shares the rear half of the outsole. Only the heel and forefoot bear weight.
    fore=prev[-4:]+prev[:5]
    rear=prev[4:-3]
    cap(fore,'Sole')
    heel=[xyz((*V[i][:2],0)) for i in rear]
    join(rear,heel,'Sole',True)
    sharp(heel,True)
    sharp([rear[0],rear[-1]])
    cap(heel,'Sole')
