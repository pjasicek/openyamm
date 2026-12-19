"""Continuous garment surface. The turned slits expose the trouser surface underneath."""
from mesh import *

def half(n,x,front,back,z,p=1):
    row=[]
    for i in range(n+1):
        a=pi*i/n
        y=(back-front)/2-(back+front)/2*np.sign(cos(a))*abs(cos(a))**p
        row.append(xyz((x*sin(a)**p,y,z)))
    return row

throat=[]

def torso(neck):
    start,first=len(V),len(F)
    prev=neck[:23]
    # The jaw forks into the throat. Preserve full rings all the way into the stand collar.
    for j in range(1,6):
        row=[]
        for i in range(17):
            a=pi*i/16
            c=cos(a)
            u=sin(a)
            tip=max(0,1-i/2)
            d=263+6*c+26*max(c,0)**3
            d=223+(d-223)*j/5+73*tip*(j/5)**3
            v=Vector(((58+7*j/5)*u,-13-58*c,1750-d))
            v.y-=max(0,c)*(3*exp(-((d-250)/12)**2)+max(0,d-265)*.39)
            v.y+=3.8*exp(-((i-3)/1.4)**2)*j/5
            v.y+=7*(1-c)/2*j/5
            if j==1:
                v=V[neck[round(i*22/16)]].lerp(v,.69)
                v.x+=3.5*exp(-((i-9)/2)**2)
            row.append(xyz(v))
        throat.append(row)
        join(prev,row,'Neck')
        prev=row
    fair([k for k in range(start,len(V)) if V[k].x>0.1 and V[k].z>1505],.34,2)
    sharp(prev)
    for x,y,z in [(8,8,7),(4,5,0),(13,13,-26)]:
        row=[]
        for i,k in enumerate(prev):
            a=i*pi/16
            v=V[k]+Vector((x*sin(a),-y*cos(a),z*(min(1,i*.5))))
            if i==1 and x==13:v.x+=3
            if i>=11:v.y+=max(0,(i-11)/5)*(5 if x==13 else -4)
            if x==13:v.z+=11*exp(-((i-8)/2.8)**2)
            row.append(xyz(v))
        join(prev,row,'Collar' if x!=8 else 'Lining')
        sharp(row)
        prev=row
    yoke=[xyz((x,y,z)) for x,y,z in [(0,-129,1300),(43,-132,1300),(88,-124,1300),
          (132,-103,1300),(164,-70,1300),(169,-65,1355),(175,-48,1409),(181,-17,1445),
          (184,20,1460),(181,57,1446),(175,90,1417),(169,116,1356),(164,120,1300),
          (132,119,1300),(87,122,1300),(43,123,1300),(0,124,1300)]]
    boundary=list(prev)
    for t in (.27,.55,.81):
        row=[]
        for i,k in enumerate(yoke):
            v=V[boundary[i]].lerp(V[k],t)
            v.y+=(-14 if i<8 else -9)*cos(i*pi/16)*sin(pi*t)
            v.z+=sin(pi*t)*(4+3*sin(i*pi/16))+7*exp(-((v.x-97)/49)**2-((i-8)/2.3)**2)
            row.append(xyz(v))
        join(prev,row,'Tunic')
        prev=row
    join(prev,yoke,'Tunic')
    fair([i for i in range(row[-1]-50,row[-1]+1) if abs(V[i].x)>.1],.3,2)
    # A shallow trapezius slope leads into the round cap when the sleeve rolls down.
    for k in range(boundary[0],row[-1]+1):
        v=V[k]
        if v.x<65 or v.z<1390:continue
        crest=exp(-((v.y-4)/60)**2)
        v.z+=np.interp(v.x,[65,91,115,141,164,185],[0,6,-3,-5,-3,-2])*crest
        v.y-=6*exp(-((v.x-142)/33)**2-((v.y+67)/29)**2)
    chest=half(16,172,137,121,1258,.91)
    # A continuous thoracic curve from the base of the collar to the small of the back.
    for k in range(boundary[0],chest[-1]+1):
        v=V[k]
        if v.y<=45 or v.x>=153:continue
        axis=np.interp(v.z,[1258,1300,1330,1370,1410,1450,1470],[117,126,126,116,97,72,61])
        blend=min(1.,(v.y-45)/28)*min(1.,(153-v.x)/78)
        v.y+=(axis-v.y-.00068*v.x*v.x)*blend
    for i,k in enumerate(chest[4:13]):
        V[k].z+=40*sin(pi*i/8)
        V[k].x-=13*sin(pi*i/8)
    join(yoke[:5],chest[:5],'Tunic')
    join(yoke[-5:],chest[-5:],'Tunic')
    hole=yoke[8:13]+chest[12:3:-1]+yoke[4:8]
    fair(yoke[1:-1]+prev[1:-1]+chest[1:-1],.22)
    prev=chest
    for z,x,f,b in [(1214,154,134,104),(1170,146,134,90),(1138,140,131,89),
                    (1121,143,128,91),(1110,134,120,88),(1108,139,125,93),
                    (1048,144,126,101),(1045,139,121,96)]:
        row=half(16,x,f,b,z,.94)
        if z>1110:
            for i,k in enumerate(row):
                a=i*pi/16
                q=sin(9*a+z*.035)*(6 if z<1200 else 3)+2*cos(14*a-z*.02)
                V[k]+=Vector((sin(a)*q,-cos(a)*q,3*sin(a*7)))
        if z in (1108,1048,1045):sharp(prev)
        join(prev,row,'Belt' if z<=1108 else 'Tunic')
        prev=row
    sharp(prev)
    # Let the top of the placket recede into the opening and gather cloth above the belt.
    for i in {k for n,f in zip(parts,F) if n=='Tunic' for k in f}:
        v=V[i]
        if v.x<.1 and v.y<0 and v.z>1120:v.y+=4
        if 1140<v.z<1258:v.y-=5*cos(v.x*.084+v.z*.033)*exp(-((v.z-1170)/60)**2)
    # Recessed centre seam between the V and the buckle. The ends close into a triangle.
    strip=[j for j in range(first,len(F)) if parts[j]=='Tunic' and V[F[j][0]].x==0
           and V[F[j][0]].y<0 and V[F[j][0]].z>1138]
    line=[F[j][0] for j in strip]+[F[strip[-1]][-1]]
    seam=[line[0]]+[xyz(V[k]+Vector((2.3,-1.7,0))) for k in line[1:-1]]+[line[-1]]
    for j,a,b in zip(strip,seam,seam[1:]):
        F[j]=(a,*F[j][1:-1],b)
    sharp(seam)
    sharp(line)
    join(line,seam,'Seam')
    ids=mirror(start,first,{i:neck[-k] for k,i in enumerate(neck)})
    for r in throat:r.extend(ids[i] for i in r[-2:0:-1])
    clasp()
    return hole,[ids[i] for i in hole],prev+[ids[i] for i in prev[-2:0:-1]]

def clasp():
    panel=[j for j,(f,t) in enumerate(zip(F,parts)) if t=='Belt' and
            max(abs(V[i].x) for i in f)<64 and V[f[0]].y<0 and max(V[i].z for i in f)==1108]
    assert len(panel)==4
    edge={i for j in panel for i in F[j]}
    for j in sorted(panel,reverse=True):
        F.pop(j)
        parts.pop(j)
    top,bot=[sorted([i for i in edge if V[i].z==z],key=lambda k:V[k].x) for z in [1108,1048]]
    prev=top[2::-1]+bot+top[4:2:-1]
    for j,(radius,depth) in enumerate([(29,128),(28,134),(23,134),(22,128)]):
        row=[xyz((-radius*sin(i*tau/24),-depth+.002*(radius*sin(i*tau/24))**2,
                  1078+radius*cos(i*tau/24))) for i in range(24)]
        join(prev,row,'Belt' if j==0 else 'Brass',True)
        if j in (0,3):sharp(row,True)
        prev=row
    # Short pin running in from the right, with an inset under its tip.
    for i in range(5):face('Belt',row[i],row[i+1],row[-i-1],row[-i])
    for i in range(7,12):face('Belt',row[i],row[i+1],row[-i-1],row[-i])
    a=[xyz((x,-128,1078+z)) for x,z in [(3,4),(18,4),(18,-4),(3,-4)]]
    join([row[5],row[6],row[7]],a[:1]+a[-1:],'Belt')
    join(row[17:20],a[2:0:-1],'Belt')
    face('Belt',row[5],a[0],a[1],row[19])
    face('Belt',row[7],a[3],a[2],row[17])
    b=[xyz((x,-136,1078+z)) for x,z in [(4,2.7),(21,2.7),(21,-2.7),(4,-2.7)]]
    join(a,b,'Brass',True)
    sharp(b,True)
    face('Brass',*b)

def legs(waist):
    prev=waist[:17]
    start,first=len(V),len(F)
    for z,w,f,b in [(1014,154,127,110),(960,171,126,133),
                    (895,185,124,141),(850,193,122,142),(810,201,121,142),(766,209,120,139)]:
        row=half(16,w,f,b,z,.94)
        for i,k in enumerate(row):
            a=pi*i/16
            q=(sin(9*a+.4)+.48*cos(12*a))*(1045-z)/54
            V[k]+=Vector((q*sin(a),-q*cos(a),2.6*cos(6*a)))
        if z==1014:
            for k in row[:2]:V[k].z-=10
        if z<895:
            V[row[0]].x=(895-z)*.245
            V[row[0]].z+=(895-z)*.33
            V[row[1]].z+=(895-z)*.295
            V[row[2]].z+=(895-z)*.058
            V[row[-1]].z+=(895-z)*.24
            V[row[-2]].z+=(895-z)*.21
            V[row[-3]].z+=(895-z)*.09
            V[row[8]].y-=.16*(895-z)
            flap=xyz(V[row[8]]+Vector((-2,.305*(895-z),4)))
            row.insert(9,flap)
            join(prev[:9],row[:9],'Skirt')
            join(prev[-9:],row[-9:],'Skirt')
            front.append(row[0])
            sideA.append(row[8])
            sideB.append(row[9])
        else:
            join(prev,row,'Skirt')
            front=[row[0]]
            sideA=[row[8]]
            sideB=[row[8]]
        prev=row
    # A narrow, upturned hem returns directly into the thighs. Both slits expose wool.
    edge=front[:-1]+prev[:9]+sideA[-2::-1]+sideB[1:-1]+prev[9:]
    sharp(edge)
    inner=[xyz((V[k].x*(.94 if V[k].x>135 else .97),V[k].y*.946,V[k].z+3.5)) for k in edge]
    join(edge,inner,'Binding')
    sharp(inner)
    mid=[inner[0]]+[xyz((0,V[k].y+3,V[k].z)) for k in inner[1:4]]
    join(inner[:4],mid,'Wool')
    join(inner[11:15],inner[17:13:-1],'Wool')
    prev=mid[-1:]+inner[3:12]+inner[17:]
    inner_seam=[xyz((0,y,z)) for y,z in [(85,777),(55,788),(14,792),(-31,794),(-82,799)]]
    sharp([prev[-1]]+inner_seam+[prev[0]])
    prev+=inner_seam
    for z,x,w,f,b in [(724,98,83,87,116),(607,112,77,71,105),
                    (566,116,75,67,100),(516,119,72,57,102),(490,123,70,53,104),
                    (465,129,67,51,110),(439,131,68,42,121),(412,133,70,34,132),
                    (368,135,73,22,146),(249,143,63,7,142),(210,147,58,5,137),
                    (188,146,55,7,134),(166,148,52,5,132),
                    (145,149,51,5,133),(108,151,51,8,135),
                    (96,151,49,6,129)]:
        row=[]
        for i in range(16):
            a=tau*i/16
            k=cos(a)
            u=sin(a)
            centre=x+8*exp(-((z-445)/320)**4)+2*exp(-((z-158)/138)**2)
            # Diagonal tension folds over the patella and compression folds at the ankle.
            dz=4*sin(3*a+.018*z)
            q=3*sin(5*a+.014*z)+1.2*cos(3*a+.031*z)
            if 410<z<565:
                dz+=u*14
                q+=(7+4*max(0,-k)**2)*cos((z-445)*.097+1.45*u)
            if z<=211:
                dz+=11*u-6*k
                q+=7.3*cos(1.7*u-.117*z)+2.5*cos(3*a+.035*z)
            if z<=126:
                dz=(-8*k+dz*.26) if z==126 else -8*k
                q*=.25
                centre=160-((b-f)/2-(f+b)/2*k-48)*.24
            row.append(xyz((centre+(w+q)*u,(b-f)/2-((f+b)/2+q)*k,z+dz)))
        # The inner edge at the fork is shorter than the outer arc.
        if z==724:
            seam=1
            join(prev[:9+seam],row[:5],'Trousers')
            join(prev[8+seam:17+seam],row[4:9],'Trousers')
            join(prev[16+seam:]+prev[:1],row[8:]+row[:1],'Trousers')
        else: join(prev,row,'Trousers',True)
        prev=row
    sharp(prev,True)
    shoe(prev)
    ids=mirror(start,first,{i:waist[-k] for k,i in enumerate(waist)})
    for k,j in ids.items():
        x,y,z=V[j]
        if 110<z<580:
            # Compression differs on the right, with a shallower break at the instep.
            V[j].y+=exp(-((z-490)/52)**2)*max(0,y/126)**2*10*sin(z*.102+x*.038)
            V[j].y+=exp(-((z-171)/36)**2)*8*cos(z*.14+x*.051)
            V[j].z+=exp(-((z-176)/32)**2)*6*sin(x*.05)

def shoe(prev):
    for z,w,f,b,tag in [(84,42,2,114,'Lining'),(73,46,54,124,'Shoe'),
                        (61,50,92,129,'Shoe'),(42,56,132,130,'Shoe'),(29,58,142,130,'Shoe'),
                        (16,59,146,131,'Shoe'),(14,61,148,133,'Sole'),(6,61,148,133,'Sole')]:
        row=[]
        for i in range(16 if z>71 else 24):
            a=tau*i/(16 if z>71 else 24)
            u=sin(a)
            k=cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.75
            if y<-112:y+=8*((-y-112)/63)**1.35
            x=161-(y-53)*.294+w*u*(1+.28*abs(k)**2+.06*k)
            h=z
            if z>70:h-=8*k
            x-=14*u*exp(-((y-26)/55)**2)
            if z==61:h-=11*max(0,k)
            if z==42:h-=6*max(0,k)
            if z<=31:
                h+=3*max(k,0)**10
                h-=6*min(1,max(0,-y/70))
                h+=9*min(1,max(0,(y+35)/83))
            row.append(xyz((x,y,h)))
        if z in (73,14,6):sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
    sharp(prev,True)
    # The heel shares the rear half of the outsole. Only the heel and forefoot bear weight.
    fore=prev[-7:]+prev[:8]
    rear=prev[7:-6]
    cap(fore,'Sole')
    heel=[xyz((*V[i][:2],0)) for i in rear]
    join(rear,heel,'Sole',True)
    sharp(heel,True)
    sharp([rear[0],rear[-1]])
    cap(heel,'Sole')
