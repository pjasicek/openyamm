"""Independent wool mantle, closed leather torso and fitted armholes. Units in mm."""
from mesh import *

throat=[]
cape=[]
def torso(neck):
    prev=neck
    for j in range(1,5):
        row=[]
        for i in range(32):
            a=tau*i/32
            s,c=sin(a),cos(a)
            f=j/4
            d=297+12*c+12*max(0,c)**2+30*max(0,1-min(i,32-i)*.6)
            v=Vector(((67+18*f*f)*s,-2-(64+4*f*f)*c,1800-max(319,d)))
            k=round(i*22/16)
            base=V[neck[k]]
            v=base.lerp(v,f)
            if c>0:
                v.z=base.z+(1800-max(319,d)-base.z)*(f**1.54)
                v.y+=6*c*sin(f*pi)
            row.append(xyz(v))
        join(prev,row,'Neck',True)
        throat.append(row)
        prev=row
    sharp(prev,True)
    for j in range(3):
        row=[]
        for i,k in enumerate(throat[-1]):
            a=tau*i/32
            s,c=sin(a),cos(a)
            f=1-.78*max(0,1-min(i,32-i)*.77)
            r=[8,27,42][j]*f
            d=297+12*c+12*max(0,c)**2+30*max(0,1-min(i,32-i)*.6)
            dz=([14,7,-17][j])*f+max(0,319-d)*.78+max(-c,0)**3*(20-4*j)
            dz-=12*max(-c,0)**2+5*s*s
            dz+=3.8*sin(3*a+.9*j)+5*max(c,0)**4*sin(5*a+.6)
            if j<2 and i==0:dz+=2
            dz+=max(0,-c)**2*[0,19,12][j]+max(0,c)**3*[5,11,8][j]
            v=V[k]+Vector((r*s,-r*c,dz+13*s*s))
            v.y+=max(-c,0)**2*[2,4,8][j]
            v.y-=max(c,0)**2*[3,9,4][j]
            v.z+=max(c,0)**4*[0,4,0][j]
            v.x-=1.5*max(0,c)**8*(2-j)
            v.y-=max(0,c)**4*[4,6,9][j]*f
            v.z+=max(0,c)**4*[2,-3,-1][j]*f
            row.append(xyz(v))
        if j==1:
            turn=[]
            for a,b in zip(prev,row):
                p=V[a].lerp(V[b],.64)
                p.z+=4
                turn.append(xyz(p))
            join(prev,turn,'Collar',True)
            prev=turn
        if j:join(prev,row,'Collar',True)
        cape.append(row)
        prev=row
    # Front scallop, side over the biceps, long back point.
    top=prev
    steps=[.78,.48,.065,.14,.33,.52,.72,.91,1]
    # Ease the last two rows inward over the chest, following the folds on both sides.
    front=[9,16,15,13,12,14,19,20,16,14,7]
    for j,t in enumerate(steps):
        row=[]
        for i in range(48):
            a=tau*i/48
            s,c=sin(a),cos(a)
            k=i*32/48
            p=V[top[int(k)]].lerp(V[top[(int(k)+1)%32]],k%1)
            # The cloth turns down around the deltoid. Lining shares the inner contact rim.
            hem=Vector(((322-13*max(0,c))*s,(-183 if c>0 else -180)*c+12*s*s,
                        1800-(460+56*max(c,0)**3-22*max(c,0)*s*s+
                              204*max(-c,0)**1.68*(1-.63*abs(s)*c**4))))
            v=p.lerp(hem,t)
            fall=sin(t*pi)
            v.z+=fall*(12+42*s*s)
            v.x+=fall*8*s
            v.y-=fall*c*(5 if c>0 else 31)
            v.y-=6.5*max(-c,0)**3*min(1,t*3)
            v.y+=10*np.clip((abs(v.x)-100)/180,0,1)
            v.y+=16*max(0,-c)**.62*sin(t*pi/2)*abs(s)
            fold=(4.8*sin(5*a+.22+t)+5.2*cos(7*a-1.42*t)+2.7*sin(11*a-.4+.83*t))*sin(t*2.7)
            v+=Vector((s,-c,.52))*fold
            v.z+=3.1*sin(6*a+1.4*t)*t
            if j<3:
                v+=Vector((-10*s,(8 if c>0 else 12)*c,(-33 if j==2 else -15)*s*s-(12 if j==2 else 4)))
            v.y-=6*max(c,0)**4*exp(-((t-.21)/.15)**2)*cos(10*a+2*t)
            if j in (7,8) and min(i,48-i)<6:
                v.y+=front[(i+5)%48]*(1 if j==8 else .55)
            row.append(xyz(v))
        if j>=3:
            join(prev,row,'Mantle',True)
            prev=row
        cape.append(row)
    sharp(prev,True)
    row=[xyz(V[k]+Vector((-9*sin(i*tau/48),9*cos(i*tau/48),3.7))) for i,k in enumerate(prev)]
    join(prev,row,'Binding',True)
    cape.append(row)
    sharp(row,True)
    for inner in [*cape[3:6],cape[0]]:
        join(row,inner,'Lining',True)
        row=inner
    sharp(row,True)
    edge=[(0,-153,1314),(59,-146,1315),(116,-133,1318),(156,-116,1310),
          (164,-92,1342),(174,-55,1362),(179,2,1374),(171,62,1362),
          (160,96,1343),(142,111,1310),(106,127,1310),(55,134,1310),(0,136,1310)]
    yoke=[xyz(v) for v in edge]+[xyz((-x,y,z)) for x,y,z in edge[-2:0:-1]]
    join(throat[-1],yoke,'Jerkin',True)
    chest=ring(24,lambda a:((194-21*sin(a)**6)*sin(a),-14-149*cos(a),1244-17*sin(a)**6))
    for sign in [1,-1]:
        for i in (0,1,2,9,10,11):
            a,b=sign*i,sign*(i+1)
            face('Jerkin',yoke[a],yoke[b],chest[b],chest[a])
    holes=[[yoke[sign*i] for i in (6,7,8,9)]+[chest[sign*i] for i in range(9,2,-1)]+
           [yoke[sign*i] for i in (3,4,5)] for sign in (1,-1)]
    prev=chest
    for z,x,f,b in [(1215,179,163,116),(1184,174,157,110),(1167,169,152,107),
                    (1142,165,163,99),(1119,161,151,96),(1092,163,160,103),(1062,157,149,92),
                    (1030,165,148,104),(977,187,154,122),(909,206,165,138),
                    (841,222,170,147),(769,241,176,154),(745,248,179,157)]:
        row=[]
        for i in range(28):
            a=tau*i/28
            u,c=sin(a),cos(a)
            amp=min(1,max(0,(1050-z)/300))
            q=(3.1*sin(6*a+.016*z)+1.4*cos(11*a+.013*z))*(.4+amp)
            dz=(8*sin(a*2+z*.02)+4*sin(3*a))*(1-amp)+amp*(10*u*u-3*cos(4*a))
            row.append(xyz(((x+q)*u,(b-f)/2-((b+f)/2+q)*c-10*amp-10*max(0,c)**3*exp(-((z-1170)/86)**2),z+dz-12*amp**3)))
        if z==1167:
            # Spend a hidden chest loop on the two caps of the deltoid.
            caps=[row[:14],row[14:]]
            for sign,hole,cap in zip([1,-1],holes,caps):
                sharp(hole,True)
                join(hole,cap,'Arm',True)
                points=[(301,20,1332),(294,69,1316),(262,102,1280),(231,91,1252),
                        (211,69,1240),(201,44,1231),(195,21,1226),(194,-6,1224),
                        (195,-39,1227),(200,-67,1244),(205,-89,1272),
                        (208,-101,1322),(261,-65,1341),(294,-22,1341)]
                for k,(x,y,z) in zip(cap,points):V[k]=Vector((x*sign,y,z))
            continue
        join(prev,row,'Jerkin' if z>1030 else 'Skirt',True)
        prev=row
    sharp(prev,True)
    inner=[xyz((V[k].x*.956,V[k].y*.943,V[k].z+4.5)) for k in prev]
    join(prev,inner,'Binding',True)
    sharp(inner,True)
    return *caps,inner

def legs(waist):
    start,first=len(V),len(F)
    prev=waist[:15]+[xyz((0,y-6,748)) for y in (95,41,-14,-65,-118)]
    for z,x,w,f,b in [(730,112,102,137,113),(720,116,95,134,108),(654,125,83,117,99),
                      (591,132,73,103,88),(554,136,74,92,91),(528,141,83,84,98),
                      (508,145,86,76,108),(486,146,88,74,106),(462,150,78,62,107),
                      (450,151,72,54,102),(449,151,69,51,100),(432,152,71,51,103),
                      (371,157,74,47,113),(321,160,71,44,109),(242,165,55,33,90),
                      (182,170,46,28,79),(162,171,47,31,78),(139,172,46,34,77),
                      (115,173,47,42,78)]:
        row=[]
        for i in range(12):
            a=tau*i/12
            u,c=sin(a),cos(a)
            q=0
            dz=0
            if z>=462:
                q=3*sin(3*a+.017*z)+exp(-((z-516)/68)**2)*9*cos(.084*z+2.7*u+.85*c)
                dz=(13*u+8*sin(2*a-.011*z))*exp(-((z-537)/63)**2)
            elif z<190:
                q=3*sin(a*3+z*.1)
                dz=6*u-5*c
            row.append(xyz((x+4.4*exp(-((z-292)/205)**2)+(w+q)*u,(b-f)/2-((f+b)/2+q)*c,z+dz)))
        if z==730:
            join(prev[:8],row[:4],'Lining')
            join(prev[7:15],row[3:7],'Lining')
            join(prev[14:]+prev[:1],row[6:]+row[:1],'Trousers')
            sharp(row,True)
        else:
            if z in (450,448,432):sharp(prev,True)
            join(prev,row,'Trousers' if z>=450 else 'Binding' if z==448 else 'Boot',True)
        prev=row
    shoe(prev)
    for v in V[start:]:v.y-=9*exp(-((v.z-514)/321)**4)
    ids=mirror(start,first,{i:waist[-k] for k,i in enumerate(waist)})
    for k,j in ids.items():
        x,y,z=V[j]
        if 470<z<610:
            V[j].y+=exp(-((z-526)/50)**2)*10*sin(z*.105+x*.046)
            V[j].z+=8*sin(x*.034)*exp(-((z-526)/58)**2)

def shoe(prev):
    for z,w,f,b,tag in [(88,43,61,83,'Boot'),(73,46,89,87,'Boot'),
                        (61,50,140,91,'Boot'),(42,56,177,91,'Boot'),(29,58,187,91,'Boot'),
                        (16,59,190,92,'Boot'),(14,61,192,93,'Sole'),(6,61,192,93,'Sole')]:
        row=[]
        for i in range(16 if z>71 else 20):
            a=tau*i/(16 if z>71 else 20)
            u=sin(a)
            k=cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.75
            if y<-112:y+=8*((-y-112)/63)**1.35
            x=183-(y-23)*.24+w*u*(1+.28*abs(k)**2+.06*k)
            h=z
            if z>70:h-=8*k
            x-=14*u*exp(-((y+14)/55)**2)
            if z==61:h-=11*max(0,k)
            if z==42:h-=6*max(0,k)
            if z<=31:
                h+=3*max(k,0)**10
                h-=6*min(1,max(0,-y/102))
                h+=9*min(1,max(0,(y+80)/90))
            row.append(xyz((x,y,h)))
        if z in (14,6):sharp(prev,True)
        join(prev,row,tag,True)
        prev=row
    sharp(prev,True)
    # The heel shares the rear half of the outsole. Only the heel and forefoot bear weight.
    fore=prev[-6:]+prev[:7]
    rear=prev[6:-5]
    cap(fore,'Sole')
    heel=[xyz((*V[i][:2],0)) for i in rear]
    join(rear,heel,'Sole',True)
    sharp(heel,True)
    sharp([rear[0],rear[-1]])
    cap(heel,'Sole')
