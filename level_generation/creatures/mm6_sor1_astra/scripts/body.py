"""Sorcerer garment construction. +X is his left, front is -Y. All distances in mm."""
from mesh import *
from arms import arms, sleeve

sections={}
leg=[]
def torso(neck):
    throat=[]
    prev=neck
    for j in range(3):
        row=[]
        for i in range(24):
            a=tau*i/24
            c=cos(a)
            t=(j+1)/3
            p=Vector(((53+10*t*t)*sin(a),-6-(53+13*t*t)*c,1462-33*max(c,0)**3))
            row.append(xyz(V[neck[round(i*44/24)]].lerp(p,t)))
        join(prev,row,'Neck',True)
        throat.append(row)
        prev=row
    sections.update(neck=throat)
    sharp(prev,True)
    chest=[]
    front={2:[],23:[]}
    # Shoulder yoke and front bands. The two missing side panels form the sleeve sockets.
    for j,(z,x,b,f,width) in enumerate([
        (1441,114,80,91,31),(1429,176,99,112,31),(1378,172,111,128,30),
        (1318,169,121,138,26),(1240,151,117,131,18),(1175,139,112,122,9),
        (1160,133,109,117,7),(1143,115,91,97,6),(1124,105,82,87,5),
        (970,115,91,92,0),(841,121,93,85,0)]):
        row=[]
        for i in range(24):
            if j in (2,3) and i%12 in (5,6,7):
                row.append(None)
                continue
            k=min(i,24-i)
            a=i*pi/12
            if k in (1,2) and j<9:
                a=np.sign(sin(a))*np.arcsin((width+23*(k-1))/x)
            u,c=sin(a),cos(a)
            q=[0,1.3,2.4,4,10,14,9,0,0,0,2,2][j]*(.76*sin(9*a+.028*z)+.46*cos(6*a-.016*z))
            if k<=2:q=(2*k if j in (2,3) else 0)
            if k>=4 and j in (1,2,3,4): q*=.52
            lift=[-33*max(c,0)**2,-38*max(c,0)**3,-13*max(c,0)**3,0,9*u**6,0,0,0,0,0,0,0][j]
            row.append(xyz(((x+q)*u,-((f if c>0 else b)+q)*c,z+lift+.38*q)))
        for i in range(24):
            t=(prev[i-1],prev[i],row[i],row[i-1])
            if None in t:continue
            if j in (2,3,4) and i%12 in (5,6,7,8):continue
            name='Robe' if j<9 else 'Trousers'
            if j==0 and i in (20,21,22,23,0,1,2,3,4,5):name='Neck'
            if 0<j<9 and i in (0,1):name='Insert'
            if 0<j<9 and i in (2,23):
                # Raised facing, with turned 2.6 mm edges welded to the robe.
                top=t[:2]
                rails=front[i]
                if not rails:
                    rails.append([xyz(V[n]+Vector((0,-2.6,0))) for n in top])
                    join(list(top),rails[-1],'Gold')
                lower=[xyz(V[n]+Vector((0,-2.6,0))) for n in t[:1:-1]]
                join(rails[-1],lower,'Brocade')
                for m in range(2):
                    a,b=top[m],t[3-m]
                    face('Gold',a,b,lower[m],rails[-1][m])
                    sharp([a,b])
                    sharp([lower[m],rails[-1][m]])
                if j==8:join(lower,list(t[:1:-1]),'Gold')
                rails.append(lower)
            else:face(name,*t)
        chest.append(row)
        prev=row
    a,b,c,d=chest[1:5]
    left=a[6:9]+[b[8],c[8]]+d[8:3:-1]+[c[4],b[4]]+a[4:6]
    right=a[18:15:-1]+[b[16],c[16]]+d[16:21]+[c[20],b[20]]+a[20:18:-1]
    sections.update(chest=chest,armholes=[left,right])
    return left,right,prev

def legs(waist):
    start,first=len(V),len(F)
    crotch=[xyz((0,y,793+abs(y)*.18)) for y in [55,12,-42]]
    sharp([waist[12]]+crotch+[waist[0]])
    prev=waist[:13]+crotch
    for z,x,w,f,b in [(760,78,66,85,88),(569,99,61,79,79),(508,106,57,79,67),
                      (467,111,55,72,70),(419,116,57,54,93),
                      (352,123,62,49,100),(254,129,48,31,86),
                      (180,135,46,24,85),(169,136,46,20,89)]:
        row=[]
        n=12 if z==760 else 9
        for i in range(n):
            a=tau*i/n
            k=cos(a)
            u=sin(a)
            crease=exp(-((z-485)/58)**2)+exp(-((z-207)/34)**2)
            q=crease*(8*cos(.118*z+2.28*u)+2*cos(3*a+.051*z))
            row.append(xyz((x+(w+q)*u,(b-f)/2-((f+b)/2+q)*k,z+(12*u-6*k)*crease)))
        if z==760:
            join(prev[:7],row[:4],'Trousers')
            join(prev[6:13],row[3:7],'Trousers')
            join(prev[12:]+prev[:1],row[6:]+row[:1],'Trousers')
        else: join(prev,row,'Trousers',True)
        leg.append(row)
        prev=row
    sharp(prev,True)
    shoe(prev)
    for v in V[start:]:
        v.y-=13*min(1,max(0,(560-v.z)/355))
    ids=mirror(start,first,{i:waist[-k] for k,i in enumerate(waist)})
    for k,j in ids.items():
        x,y,z=V[j]
        if 160<z<580:
            V[j].y+=exp(-((z-490)/52)**2)*7*sin(z*.102+x*.038)
            V[j].z+=exp(-((z-202)/32)**2)*5*sin(x*.05)
    sections.update(leg=leg,legStart=start,legEnd=len(V))

def shoe(prev):
    for z,w,f,b,tag in [(138,48,22,93,'Shoe'),
                        (95,49,51,105,'Shoe'),(66,51,82,109,'Shoe'),(48,55,141,109,'Shoe'),(37,56,163,109,'Shoe'),
                        (19,58,170,109,'Shoe'),(14,60,174,111,'Sole'),(5,60,174,111,'Sole')]:
        row=[]
        n=12 if z>65 else 16
        for i in range(n):
            a=tau*i/n
            u,k=sin(a),cos(a)
            y=(b-f)/2-((b+f)/2)*np.sign(k)*abs(k)**.8
            x=132-(y-38)*.135+w*u*(1+.59*k*k+.09*k)-13*u*exp(-((y-1)/49)**2)
            h=z
            if 90<=z<160:h+=8*u-6*k+3*sin(.17*z+2*a)
            if z==66:h-=9*max(0,k)
            if z==48:h-=4*max(0,k)
            if z<=19:
                h+=5*max(k,0)**10
                h-=5*min(1,max(0,-y/68))
                h+=12*min(1,max(0,(y+31)/72))
            row.append(xyz((x,y,h)))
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

def skirt():
    outside=[]
    inside=[]
    # The long folds follow slightly diverging, asymmetric paths. Several die below the knee.
    for j,z in enumerate([1128,1020,820,620,415,238,99]):
        row=[]
        t=(1128-z)/1052
        w=[124,152,195,240,280,318,344][j]
        b=[112,128,150,178,198,219,230][j]
        gap=5+48*t**1.52
        start=np.arcsin((gap+37)/w)
        for i in range(53):
            k=min(i,52-i)
            a=start+((i-1)/50)*(tau-2*start)
            if k==0:a=np.arcsin(gap/w)*(1 if i==0 else -1)
            u,c=sin(a),cos(a)
            wave=10*a+.42*sin(3*a+1.6*t)+.64*cos(2*a-2.4*t)+.93*t*sin(2*a+.41)
            fold=[0,5,11,14,16,16,8][j]*(.95+.16*sin(4*a+2*t)+.11*cos(3*a))*cos(wave)
            fold+=3.8*sin(5*a+4*t)*sin(pi*t)
            if k<=1:fold=0
            h=z+(27*u*u+4*sin(5*a)+2*cos(wave)+3*cos(3*a))*t**6
            center=18*t+14*t*t
            row.append(xyz(((w+fold)*u,center-(b+fold)*c,h)))
        if j==6:
            for _ in range(12):
                for a,b,c in zip(row,row[1:],row[2:]):
                    if (V[b]-V[a]).angle(V[c]-V[b])>radians(22):
                        V[b]=V[b].lerp((V[a]+V[c])*.5,.17)
        if outside:
            join(outside[-1][1:-1],row[1:-1],'Robe')
        outside.append(row)
    for j,row in enumerate(outside):
        inner=[]
        for i,k in enumerate(row):
            x,y,z=V[k]
            direction=Vector((.56*x,y,0)).normalized()
            inner.append(xyz(V[k]-direction*6))
        if j:join(inside[-1],inner,'Lining')
        inside.append(inner)
    for j in (0,-1):
        sharp(outside[j],False)
        sharp(inside[j],False)
        join(outside[j][1:-1],inside[j][1:-1],'Hem')
    bands=[]
    for a,b in [(0,1),(-1,-2)]:
        strip=[]
        for j,row in enumerate(outside):
            edge,fold=row[a],row[b]
            upper=[xyz(V[k]+Vector((0,-2.55,0))) for k in (edge,fold)]
            strip.append(upper)
            if j:
                last=outside[j-1]
                join(strip[-2],upper,'Brocade')
                face('Gold',upper[1],strip[-2][1],last[b],fold)
                face('Gold',upper[0],strip[-2][0],last[a],edge)
                face('Brocade',edge,last[a],inside[j-1][a],inside[j][a])
                for i,k in enumerate((a,b)):
                    sharp([last[k],row[k]])
                    sharp([strip[-2][i],upper[i]])
                sharp([inside[j-1][a],inside[j][a]])
            if j in (0,len(outside)-1):
                join(upper,[edge,fold],'Gold')
                join([edge,fold],[inside[j][a],inside[j][b]],'Hem')
        bands.append(strip)
    sections.update(outer=outside,inner=inside,bands=bands)

def costume(neck):
    left,right,waist=torso(neck)
    legs(waist)
    skirt()
    sections.update(arms=len(V))
    arms(left,right)
    sections.update(sleeve=sleeve,armEnd=len(V))
    from trim import ornaments
    ornaments(sections)
