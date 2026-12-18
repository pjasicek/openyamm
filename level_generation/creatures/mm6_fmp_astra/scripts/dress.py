"""Blouse and square yoke share their seam. Skirt and apron share only the top seam."""
from mesh import *
sections={}

def half(row):
    return [xyz(p) for p in row]

def torso(neck):
    prev=neck
    sections['neck']=[]
    for z,x,y,c,d in [(1416,51.3,51,-3,7),(1406,51.4,51,-2,7),(1397,51.5,51,-1,8),(1391,52,52,0,9)]:
        row=ring(32,lambda a:(x*sin(a),c-y*cos(a),z-d*cos(a)))
        if not sections['neck']:
            # Align jaw corners with the neck sides despite the denser facial loops.
            assert len(prev)==48
            for s in (1,-1):
                for a,b,c,e in [(0,10,0,5),(10,14,5,8),(14,24,8,16)]:
                    join([prev[s*j] for j in range(a,b+1)],[row[s*j] for j in range(c,e+1)],'Neck')
        else:join(prev,row,'Neck',True)
        sections['neck'].append(row)
        prev=row
    for z,x,y,c,d in [(1388,55,55,1,9),(1394,60,59,2,9),(1371,63,62,7,7),(1367,65,63,8,7)]:
        row=ring(32,lambda a:(x*sin(a),c-y*cos(a),z-d*cos(a)))
        if z in (1389,1371,1367):sharp(prev,True)
        join(prev,row,'Collar' if z in (1371,1367) else 'Collar edge',True)
        prev=row
    sharp(prev,True)
    rim=prev
    prev=rim[:17]
    start,first=len(V),len(F)
    yoke=[(0,-111,1284),(21,-113,1285),(43,-111,1285),(63,-105,1286),(74,-98,1288),
          (77,-84,1296),(79,-68,1313),(81,-53,1331),(84,-38,1344),(86,-22,1354),
          (87,-5,1359),(88,14,1360),(87,32,1358),(85,48,1352),(82,61,1341),
          (80,71,1325),(77,77,1306),(73,80,1296),(63,82,1293),(44,84,1292),
          (22,85,1291),(0,85,1291)]
    for frac in [.36,.68,1]:
        row=[]
        for i,(x,y,z) in enumerate(yoke):
            z+=11*sin(pi*i/21)**4
            a=pi*i/21
            base=Vector((69*sin(a),9-61*cos(a),1371-8*cos(a)))
            v=base.lerp(Vector((x,y,z)),frac)
            if frac<1:
                v.y+=sin(frac*pi)*(5*cos(a)-4*exp(-((i-3)/2)**2))
                v.z-=sin(frac*pi)*(1+6*exp(-(i/1.6)**2))
                if frac==.36 and i<8:
                    v.y-=5*exp(-((i-2.8)/2.4)**2)
                    v.z+=3*exp(-((i-3.5)/2.4)**2)
            row.append(xyz(v))
        join(prev,row,'Blouse')
        prev=row
    sharp(prev)
    for dx,lift,part in [(2,5,'Bodice'),(39,7,'Bodice')]:
        row=[]
        for i,(x,y,z) in enumerate(yoke):
            side=min(1,min(i,21-i)/5)
            front=max(0,(6-i)/6)
            back=max(0,(i-15)/6)
            j=min(i,21-i)
            rise=sin(pi*max(0,(j-6)/9))
            if dx==39:
                q=[(0,-127,1230),(31,-133,1230),(61,-128,1231),(84,-113,1232),(101,-94,1237),
                   (112,-80,1253),(116,-69,1276),(119,-60,1303),(122,-47,1326),(125,-30,1342),
                   (125,-9,1351),(126,12,1352),(125,34,1349),(123,54,1340),(120,71,1320),
                   (116,82,1298),(112,86,1275),(106,86,1256),(87,87,1251),(62,89,1250),
                   (31,88,1250),(0,87,1250)][i]
                row.append(xyz((q[0]+4*side,q[1],q[2]+10*side+1*sin(pi*i/21)**4)))
            else:
                row.append(xyz((x+side*dx,y-(lift+.12*dx)*cos(pi*i/21),
                                z-dx*max(front,back,.65 if j<5 else 0)+12*sin(pi*i/21)**4)))
        if dx==39: sharp(prev)
        join(prev,row,part)
        prev=row
    strap=prev
    # Across the bust, keep a shallow central valley and round the cloth over each side.
    chest=half([(0,-128,1198),(28,-134,1198),(56,-131,1198),(82,-119,1198),(102,-102,1198),
                (114,-82,1198),(121,-58,1198),(124,-34,1198),(124,-10,1198),
                (123,16,1198),(118,40,1198),(110,60,1198),(99,74,1198),(80,83,1198),
                (56,87,1198),(29,87,1198),(0,86,1198)])
    join(strap[:5],chest[:5],'Bodice')
    join(strap[-5:],chest[-5:],'Bodice')
    hole=strap[11:18]+chest[12:3:-1]+strap[4:11]
    prev=chest

    for z,rx,f,b,box in [(1172,122,127,87,.9),(1141,113,117,84,.95),(1110,105,109,82,1),
                         (1092,103,105,81,1),(1090,109,111,87,1),(1066,111,114,90,1)]:
        row=[]
        for i in range(17):
            a=pi*i/16
            y=(b-f)/2-(f+b)/2*np.sign(cos(a))*abs(cos(a))**box
            if z>=1141:y+=cos(a)*(5*exp(-(i/1.1)**2)-5*exp(-((i-2)/1.6)**2))
            row.append(xyz((rx*sin(a)**box,y,z+2*sin(a)**2)))
        if z==1066:lap=prev[3]
        if z in (1090,1066):sharp(prev)
        join(prev,row,'Sash' if z==1066 else 'Sash edge' if z==1090 else 'Bodice')
        prev=row
    sharp(prev)
    ids=mirror(start,first,{i:rim[-k] for k,i in enumerate(rim)})
    # Overlap the sash at her right, with a folded edge running down to the apron.
    upper=ids[lap]
    V[upper].y-=3
    sharp([upper,ids[prev[3]]])
    for k in range(start,len(V)):
        v=V[k]
        v.y+=.10*v.y*exp(-((v.z-1220)/90)**2)
        v.x*=1+.04*exp(-((v.z-1230)/75)**2)
        v.y+=max(0,(v.y-6)/80)*15*exp(-((v.z-1271)/74)**2)
    return hole,[ids[i] for i in hole],prev+[ids[i] for i in prev[-2:0:-1]]

def bow(waist):
    # Open two belt quads and draw a knot, both loops and tails from their boundary.
    lower=waist[15:18]
    upper=[]
    for a,b in zip(lower,lower[1:]):
        k=next(k for k,f in enumerate(F) if a in f and b in f and parts[k]=='Sash')
        upper.extend(i for i in F.pop(k) if i not in lower)
        parts.pop(k)
    upper=sorted(set(upper),key=lambda i:-V[i].x)
    socket=lower+upper[::-1]
    prev=socket
    rails=[]
    for y,x,z in [(94,15,12),(104,16,14),(113,14,12),(118,12,10)]:
        row=half([(u*x,y,1078+v*z) for v in [-1,1] for u in (-v,0,v)])
        for i in range(6):
            if y==104 and i in (0,1,2,5):continue
            face('Bow',prev[i],prev[(i+1)%6],row[(i+1)%6],row[i])
        rails.append(row)
        prev=row
    cap(row,'Bow')
    a,b=rails[:2]
    for s,k,m in [(1,0,5),(-1,2,3)]:
        prev=[a[k],b[k],b[m],a[m]]
        arc=[(23,95,1081,-.23,9),(38,92,1084,-.14,11)]
        for t in np.linspace(0,pi,9):
            arc.append((50+8*sin(t),100-8*cos(t),1085+cos(t),t,11.8))
        arc.extend([(39,109,1081,pi,10),(25,109,1078,3.2,7),(15.7,110,1078,3.25,6.6)])
        for x,y,z,direction,w in arc:
            # Let one loop droop and turn the two ribbons in opposite directions.
            uprise=(x-16)/42
            z+=s*4.5*uprise-2*sin(pi*uprise)
            row=half([(s*(x-v*1.95*sin(direction)-u*1.7*uprise),
                       y+v*1.95*cos(direction)+u*1.6*sin(pi*uprise)*s,z+u*w)
                      for u,v in [(-1,-1),(-1,1),(1,1),(1,-1)]])
            for i in range(4):sharp([prev[i],row[i]])
            join(prev,row,'Bow loop',True)
            prev=row
        sharp(prev,True)
        cap(prev,'Bow')
        prev=[a[k],b[k],b[1],a[1]]
        for t,x,y in [(0,11,104),(.23,15,115),(.48,19,128),(.74,23,140),(1,28,149)]:
            w=8.5+3*t
            x+=5.2*sin(4*t+.45*s)*t
            y+=4.5*sin(6*t+1.6*s)*t
            z=1059-t*(105+11*s)
            row=half([(s*(x+u*w),y+v*2.35+u*(1+4*sin(5*t+s)),z+u*(3*t)) for u,v in
                      [(1,-1),(1,1),(-1,1),(-1,-1)]])
            for i in range(4):
                j=(i+1)%4
                face('Tails' if i%2 else 'Tail edge',prev[i],prev[j],row[j],row[i])
                sharp([prev[i],row[i]])
            prev=row
        sharp(prev,True)
        cap(prev,'Tail edge')

def skirt(waist):
    bow(waist)
    # Nine matching columns under the apron. The two sides of the cloth turn over at the edges.
    rows=[]
    for z,x,f,b,g in [(1063,106,108,84,2),(1033,136,119,99,9),(975,163,132,119,14),
                     (901,191,145,143,17),(817,214,162,165,21),(721,240,181,189,25),
                     (613,265,198,215,29),(516,289,213,233,34),(428,311,227,252,37),
                     (337,333,239,271,39),(220,363,254,296,45),(97,390,275,316,49)]:
        row=[]
        t=(1063-z)/966
        for i in range(-24,24):
            a=tau*i/48
            phase=11*a+.38*sin(4*a)+.24*sin(9*a)+(.5-t)*sin(3*a)*1.1+.25
            q=(1-cos(phase))*.5
            groove=q**1.25*(1+.14*cos(3*a))
            u=a+sin(phase)*.021+.012*sin(6*a)*t
            if abs(i)<=5:
                groove*=.4
                u=a*(1.17-.43*t)+.006*sin(phase)
            if abs(i)<=5:
                # Broad folds continue down the length of the skirt below the apron.
                groove+=.32*(.5+.5*cos(16*u+t*4))*min(1,t*1.6)
            dz=t**3*(8*cos(4*a)-4+14*q+6*cos(5*a))
            row.append(xyz(((x-g*groove)*sin(u),(b-f)/2-((f+b)/2-g*groove)*cos(u),z+dz)))
        rows.append(row)
    for a,b in zip(rows,rows[1:]):join(a,b,'Skirt',True)
    sections['skirt']=rows
    apron(rows,waist)
    prev=rows[-1]
    sharp(prev,True)
    hem=[xyz((V[k].x*.981,V[k].y*.981,V[k].z+3)) for k in prev]
    sections['hem']=hem
    join(prev,hem,'Hem',True)
    sharp(hem,True)
    hem=hem[24:]+hem[:24]
    inner=ring(24,lambda a:(303*sin(a),6-228*cos(a)-45*max(0,-cos(a)),162+20*sin(a)**2+40*max(0,-cos(a))))
    join(hem,inner,'Lining',True)
    upper=ring(16,lambda a:(239*sin(a),-172*cos(a),349))
    join(inner,upper,'Lining',True)
    crotch=[xyz((0,y,374)) for y in (67,0,-67)]
    return upper[:9]+crotch,[upper[-i] for i in range(9)]+crotch

def apron(rows,waist):
    outer,inner=[],[]
    for i,r in enumerate(rows[:9]):
        front=[]
        back=[]
        for j,k in enumerate(r[20:29]):
            x,y,z=V[k]
            gap=8.75+1.05*sin(j*1.35+i*.69)
            back.append(xyz((x,y-gap,z)))
            front.append(xyz((x,y-gap-4,z)))
        for grid,row,part in [(outer,front,'Apron'),(inner,back,'Apron back')]:
            if grid:
                join(grid[-1],row,part)
                for k in (0,-1):sharp([grid[-1][k],row[k]])
            grid.append(row)
        if i:
            for k in (0,-1):
                face('Apron edge',outer[i-1][k],front[k],back[k],inner[i-1][k])
    for grid in (outer,inner):sharp(grid[-1])
    join(outer[-1],inner[-1],'Apron edge')
    # Bridge the waist outside the sewn seam, with the waist lap at her right.
    a=waist[-3:]+waist[:4]
    b=rows[0][20:29]
    for j,k in enumerate(a):
        v=V[k]
        v.x=V[b[round(j*8/6)]].x
        v.y=V[b[round(j*8/6)]].y-15-(3 if j==0 else 0)
    join(a,outer[0],'Sash edge')
    join(b,inner[0],'Sash edge')
    join(waist[3:-2],rows[0][28:]+rows[0][:21],'Sash edge')
    for k in (0,-1):face('Sash edge',a[k],b[k],inner[0][k],outer[0][k])
    sections.update(apron=outer,reverse=inner)

def shoe(opening):
    start,first=len(V),len(F)
    prev=None
    for z,x,c,w,f,b,arch,part in [
        (320,120,23,48,48,45,0,'Calf'),(205,128,20,36,39,39,0,'Calf'),
        (110,133,18,29,33,32,0,'Calf'),(76,133,17,31,43,35,0,'Foot'),
        (62,133,14,32,68,41,0,'Foot'),
        (52,133,11,35,94,46,0,'Foot'),(54,133,11,38,98,50,0,'Shoe'),
        (48,133,5,39,127,57,0,'Shoe'),(39,133,2,41,149,61,0,'Shoe'),
        (27,133,2,43,161,61,3,'Shoe'),(12,133,2,43,162,61,10,'Shoe'),
        (9,133,2,43,160,62,10,'Sole'),(2,133,2,42,159,61,10,'Sole')]:
        row=[]
        n=12 if z>=62 else 18
        for i in range(n):
            a=tau*i/n
            if z<60: a-=.07*sin(a)
            u=cos(a)
            if z<60:
                u=np.sign(u)*abs(u)**.89
            y=c-u*(f if u>0 else b)
            xx=x+w*sin(a)*(1+(.38*u if z<60 else 0))-(y-12)*.21
            zz=z
            if 48<=z<=94: zz+=-7*cos(a)
            if z in (52,54): zz+=3-9*sin(a)**2
            if z==48: zz+=4-13*sin(a)**2
            if z<47: zz+=arch*exp(-((y+7)/35)**2)+5*max(0,(-y-119)/40)
            if z in (48,39): zz-=max(0,u)*2
            if z==27: zz-=3*max(0,u)
            if z<=12 and 0<y<52: zz+=4*sin(pi*y/52)
            row.append(xyz((xx,y,zz)))
        if prev is None: top=row
        else:
            if z in (92,77,54,48,9): sharp(prev,True)
            join(prev,row,part,True)
        prev=row
    sharp(prev,True)
    cap(prev,'Sole')
    ids=mirror(start,first)
    # Back of each leg returns to the shared lining.
    for hole,rim in zip(opening,(top,[ids[i] for i in top])):
        join(hole,rim[-2:]+rim[:-2],'Lining',True)
    for i in range(start,len(V)):
        if V[i].z<20: V[i].z=max(0,V[i].z-3)
