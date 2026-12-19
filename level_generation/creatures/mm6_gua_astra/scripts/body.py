"""Visible cloth, leather and mail. The lining returns from the split into the trouser legs."""
from mesh import *

def half(n,x,front,back,z,p=1):
    row=[]
    for i in range(n+1):
        a=pi*i/n
        y=(back-front)/2-(back+front)/2*np.sign(cos(a))*abs(cos(a))**p
        row.append(xyz((x*sin(a)**p,y,z)))
    return row

def torso(neck):
    start,first=len(V),len(F)
    prev=neck[:21]
    # Turn the hem directly into the shirt on a two-millimetre binding.
    inner=[xyz(V[k]+Vector((0,0,-1.9))) for k in prev]
    join(prev,inner,'Coif trim')
    sharp(inner)
    row=[]
    for i,k in enumerate(inner):
        a=i*pi/20
        c=cos(a)
        v=V[k]
        tip=max(0,1-i/5)
        row.append(xyz((v.x+9*sin(a),v.y-7*c, v.z-4-60*tip**1.5)))
    join(inner,row,'Hauberk')
    parts[-20:-15]=['Collar']*5
    sharp(row[:6])
    prev=row
    yoke=[xyz((x,y,z)) for x,y,z in [(0,-122,1370),(44,-122,1370),(88,-117,1370),
          (124,-100,1370),(151,-68,1370),(153,-64,1425),(155,-48,1480),(155,-19,1523),
          (156,17,1535),(155,54,1521),(155,101,1481),(153,127,1425),(151,129,1370),
          (124,141,1370),(88,151,1370),(44,159,1370),(0,161,1370)]]
    for t in (.31,.64,.84):
        row=[]
        for i,k in enumerate(yoke):
            loc=V[prev[round(i*20/16)]] if t==.31 else V[prev[i]]
            v=loc.lerp(V[k],.32 if t==.31 else .48)
            v.x+=min(i,16-i,4)*.68
            v.z+=1.3*max(0,1-abs(i-8)/5)**.5
            v.y+=(-1 if i<8 else -10)*cos(i*pi/16)
            row.append(xyz(v))
        join(prev,row,'Hauberk')
        prev=row
    join(prev,yoke,'Hauberk')
    # Smooth the yoke as one piece before growing the sleeves.
    fair([i for i in range(row[-1]-49,row[-1]+1) if abs(V[i].x)>.1],.38,3)
    chest=half(16,177,128,151,1317,.88)
    for i,k in enumerate(chest[4:13]):
        V[k].z+=26*sin(pi*i/8)
        V[k].x-=27*sin(pi*i/8)
    join(yoke[:5],chest[:5],'Hauberk')
    join(yoke[-5:],chest[-5:],'Hauberk')
    hole=yoke[8:13]+chest[12:3:-1]+yoke[4:8]
    fair(yoke[1:-1]+prev[1:-1]+chest[1:-1],.19)
    prev=chest
    for z,x,f,b in [(1270,165,125,136),(1214,157,122,127),(1181,155,120,112),
                    (1164,149,116,109),(1162,154,121,114),(1105,159,122,119),(1103,155,118,116)]:
        row=half(16,x,f,b,z,.94)
        if z in (1162,1105,1103):sharp(prev)
        join(prev,row,'Belt' if z<=1162 else 'Hauberk')
        prev=row
    sharp(prev)
    ids=mirror(start,first,{i:neck[-k] for k,i in enumerate(neck)})
    clasp()
    return hole,[ids[i] for i in hole],prev+[ids[i] for i in prev[-2:0:-1]]

def clasp():
    # Build the brass frame and tab as relief on the centre of the belt.
    panels=[j for j,(f,t) in enumerate(zip(F,parts)) if t=='Belt' and
            max(abs(V[i].x) for i in f)<70 and V[f[0]].y<0 and max(V[i].z for i in f)==1162]
    assert len(panels)==4,panels
    edge=set(i for j in panels for i in F[j])
    for j in sorted(panels,reverse=True):
        F.pop(j)
        parts.pop(j)
    stripes=[sorted([i for i in edge if V[i].z==z],key=lambda k:V[k].x) for z in [1162,1105]]
    for stripe in stripes:
        for i in stripe[1:-1]:
            V[i].z+=10 if V[i].z>1135 else -10
    def corners(r,h):
        for sx,sz in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            q=[(r,h-12),(r-3,h-4),(r-11,h)]
            if sx*sz<0:q.reverse()
            for x,z in q:yield sx*x,sz*z
    a,b=stripes
    prev=[a[4],a[3],a[2],a[1],a[0],b[0],b[1],b[2],b[3],b[4]]
    # leather backing spans the whole buckle, its two side edges meet the belt.
    for j,(r,h,y) in enumerate([(39,32,-126),(38,33,-131),(35,31,-135),(30,26,-134),
                                 (28,24,-130),(27,23,-125)]):
        row=[xyz((x,y+.003*x*x,1133.5+z)) for x,z in corners(r,h)]
        join(prev,row,'Belt' if j==0 else 'Brass',True)
        if j in (0,2,3,5):sharp(row,True)
        prev=row
    for i in (0,1,3,4):
        face('Belt',row[i],row[i+1],row[10-i],row[11-i])
    opening=[row[2],row[3],row[8],row[9]]
    line=[xyz((x,-125,z)) for x,z in [(15,1138),(-4,1138),(-4,1129),(15,1129)]]
    join(opening,line,'Belt',True)
    raised=[xyz((x,-131,z)) for x,z in [(26,1137),(-1,1137),(-1,1130),(26,1130)]]
    join(line,raised,'Brass',True)
    sharp(raised,True)
    face('Brass',*raised)


def legs(waist,tailor):
    prev=waist[:17]
    start,first=len(V),len(F)
    for z,w,f,b in [(1077,171,127,137),(1054,178,128,147),(1030,184,128,154),(1002,190,130,159),(974,196,131,162),
                    (921,204,134,164),(884,209,136,163),(845,213,138,161),(815,216,140,159)]:
        row=half(16,w,f,b,z,.93)
        if z<921:
            V[row[0]].x=(921-z)*.17
            V[row[0]].y+=3
        for i,k in enumerate(row):
            a=pi*i/16
            q=(sin(8*a+.4)+.48*cos(12*a))*(1103-z)/46
            V[k]+=Vector((q*sin(a),-q*cos(a),1.8*cos(6*a)))
        join(prev,row,'Skirt')
        if z==921:split=[row[0]]
        if z<921:split.append(row[0])
        prev=row
    sharp(prev)
    sharp(split)
    # Turn the edge up and behind the split, leaving trousers visible all the way up.
    edge=split[:-1]+prev
    inner=[]
    for j,k in enumerate(edge):
        x,y,z=V[k]
        inner.append(xyz((x*.965,y*.942,z+(.6 if j<3 else 3))))
    sharp(inner)
    if tailor:
        # On the animated mesh turn the hem straight into the trousers. Fill the slit
        # with a centre strip and omit the deep internal return exposed in die1.
        for j,k in enumerate(inner):
            x,y,z=V[edge[j]]
            V[k]=Vector((x*.976,y*.962,z+(.6 if j<3 else 2)))
        join(edge,inner,'Binding')
        middle=[inner[0]]+[xyz((0,V[k].y+4,V[k].z)) for k in inner[1:4]]
        join(inner[:4],middle,'Trousers')
        prev=middle[-1:]+inner[3:]
        inner_seam=[xyz((0,y,z)) for y,z in [(95,811),(60,806),(12,797),(-33,806),(-89,811)]]
    else:
        join(edge,inner,'Lining')
        hip=half(16,190,103,127,951,.98)
        V[hip[0]].y=-111
        join(inner[3:],hip,'Lining')
        for j in range(3):face('Lining',inner[j],inner[j+1],hip[0])
        prev=hip
        for z,w,f,b in [(889,191,104,121),(850,194,103,121)]:
            row=half(16,w,f,b,z)
            join(prev,row,'Trousers')
            prev=row
        inner_seam=[xyz((0,y,z)) for y,z in [(88,819),(56,805),(12,797),(-33,806),(-75,821)]]
    sharp([prev[-1]]+inner_seam+[prev[0]])
    prev=prev+inner_seam
    for z,x,w,f,b in [(767,110,97,102,127),(694,117,91,88,116),(624,128,85,80,113),
                    (560,137,81,69,116),(536,140,80,66,119),(518,144,79,63,122),(496,147,79,58,128),
                    (469,151,79,50,136),(446,155,79,44,142),(418,158,80,39,146),
                    (378,163,81,33,150),(309,168,79,26,145),(246,172,75,22,141),
                    (225,174,74,22,139),(203,176,73,23,138),(185,178,72,24,138),(165,180,71,26,137),
                    (145,181,72,32,140),(126,182,72,38,141),(102,183,68,41,134),
                    (91,184,61,39,130)]:
        row=[]
        for i in range(16):
            a=tau*i/16
            k=cos(a)
            u=sin(a)
            # Diagonal tension folds over the patella and compression folds at the ankle.
            dz=4*sin(3*a+.018*z)
            q=3*sin(5*a+.014*z)+1.2*cos(3*a+.031*z)
            if 410<z<565:
                dz+=u*26
                q+=9*max(0,-k)**2*cos((z-445)*.105+1.3*u)
            if z<=211:
                dz+=11*u-6*k
                q+=8*k*k*cos(2*a-.095*z)+3*cos(4*a+.035*z)
            if z<=126:
                dz=(-8*k+dz*.26) if z==126 else -8*k
                q*=.25
                x=184-((b-f)/2-(f+b)/2*k-48)*.24
            row.append(xyz((x+(w+q)*u,(b-f)/2-((f+b)/2+q)*k,z+dz)))
        # The inner edge at the fork is shorter than the outer arc.
        if z==767:
            seam=1 if tailor else 0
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
    for z,w,f,b,tag in [(84,46,25,114,'Lining'),(75,50,73,124,'Shoe'),(71,54,94,126,'Shoe'),
                        (67,57,134,129,'Shoe'),(56,58,156,130,'Shoe'),(42,59,166,130,'Shoe'),(27,59,172,130,'Shoe'),
                        (16,60,173,131,'Shoe'),(14,62,175,133,'Sole'),(5,62,175,133,'Sole')]:
        row=[]
        for i in range(16 if z>71 else 32):
            a=tau*i/(16 if z>71 else 32)
            u=sin(a)
            k=cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.75
            if y<-112:y+=8*((-y-112)/63)**1.35
            x=185-(y-48)*.34+w*u*(1+.28*abs(k)**2+.06*k)
            h=z
            if z>70:h-=8*k
            if z==67:h-=5*max(0,k)
            if z==52:h-=3*max(0,k)
            if z<=27:
                h+=3*max(k,0)**10
                h-=5*min(1,max(0,-y/83))
            row.append(xyz((x,y,h)))
        if z in (75,14,5):sharp(prev,True)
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
