from mesh import *

def half(row):
    return [xyz(p) for p in row]

def torso(neck):
    # The front of the square yoke is lower than the back. The two sides become armholes.
    start,first=len(V),len(F)
    prev=neck[:25]
    for z,rx,ry,c in [(1419,54,49,6),(1392,55,52,9),(1378,75,60,11)]:
        row=[]
        for i in range(17):
            a=pi*i/16
            muscle=2.2*exp(-((a-(.65+(z-1392)*.012))/.22)**2)
            row.append(xyz(((rx+muscle)*sin(a),c-(ry+muscle)*cos(a)+17.5*max(0,sin(2*a))**2,z-5*cos(a))))
        join(prev,row,'Neck')
        prev=row
    fair([i for i in range(start,start+34) if V[i].x>.01],.22,2)
    yoke=[(0,-111,1271),(21,-113,1272),(43,-111,1273),(63,-105,1275),(74,-98,1280),
          (77,-84,1296),(79,-68,1313),(81,-53,1331),(84,-38,1344),(86,-22,1354),
          (87,-5,1359),(88,14,1360),(87,32,1358),(85,48,1352),(82,61,1341),
          (80,71,1325),(77,77,1306),(73,80,1296),(63,82,1293),(44,84,1292),
          (22,85,1291),(0,85,1291)]
    for frac in [.36,.68,1]:
        row=[]
        for i,(x,y,z) in enumerate(yoke):
            a=pi*i/21
            base=Vector((67*sin(a),13-57*cos(a),1378-5*cos(a)))
            v=base.lerp(Vector((x,y,z)),frac)
            if frac<1:
                v.y+=sin(frac*pi)*(5*cos(a)-4*exp(-((i-3)/2)**2))
                v.z-=sin(frac*pi)*(3+6*exp(-(i/1.6)**2))
                if frac==.36 and i<8:
                    v.y-=5*exp(-((i-2.8)/2.4)**2)
                    v.z+=3*exp(-((i-3.5)/2.4)**2)
            row.append(xyz(v))
        join(prev,row,'Skin')
        prev=row
    sharp(prev)
    for dx,lift,part in [(1,4,'Chemise'),(10,4,'Chemise'),(11,8,'Bodice'),(39,7,'Bodice')]:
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
                row.append(xyz(q))
            else:
                row.append(xyz((x+side*dx,y-(lift+.12*dx)*cos(pi*i/21),
                                z-dx*max(front,back,.65 if j<5 else 0)+rise*lift*.5)))
        if lift==8 or dx==39: sharp(prev)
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
    for z,rx,f,b,box in [(1172,116,123,83,.90),(1144,106,113,80,.97),(1116,98,107,79,1),
                         (1090,94,101,80,1),(1087,100,107,86,1),
                         (1056,103,109,88,1),(1053,97,103,82,1)]:
        row=[]
        for i in range(17):
            a=pi*i/16
            y=(b-f)/2-(f+b)/2*np.sign(cos(a))*abs(cos(a))**box
            if z>=1144:
                y+=cos(a)*(.65 if z==1144 else 1)*(5*exp(-(i/1.1)**2)-5*exp(-((i-2)/1.6)**2))
            row.append(xyz((rx*sin(a)**box,y,z+2*sin(a)**2)))
        if z in (1087,1053): sharp(prev)
        if z==1056: socket=[prev[2],prev[1],row[1],row[2]]
        join(prev,row,'Belt' if z<=1088 else 'Bodice')
        prev=row
    sharp(prev)
    ids=mirror(start,first,{i:neck[-k] for k,i in enumerate(neck)})
    clasp([ids[i] for i in socket])
    return hole,[ids[i] for i in hole],prev+[ids[i] for i in prev[-2:0:-1]]

def clasp(socket):
    # Bridge the back of the frame into the leather and grow the tongue from the opposite rail.
    k=next(k for k,f in enumerate(F) if set(f)==set(socket))
    F.pop(k)
    parts.pop(k)
    mount=half([(-25,-105,1084),(-21,-106,1084),(-21,-108,1060),(-25,-107,1060)])
    join(socket,mount,'Belt',True)
    sharp(mount,True)
    prev=None
    slot=[]
    for r,y in [(0,-109.6),(1,-113),(0,-116),(-4,-116),(-5,-113),(-4,-109.6)]:
        row=[]
        for sx,sz in [(1,1),(-1,1),(-1,-1),(1,-1)]:
            indices=[(23+r,14+r*.6),(21.5+r*.85,18+r*.85),(17+.6*r,20+r)]
            if sx*sz<0: indices.reverse()
            row+=half([(sx*x,y,1072+sz*z) for x,z in indices])
        if prev is None: first=row
        elif r in (-5,-4) and y!=-116: join(prev,row,'Brass')
        else: join(prev,row,'Brass',True)
        if r<0: slot.append(row)
        if y==-116: sharp(row,True)
        prev=row
    join(prev[6:]+prev[:6],first[6:]+first[:6],'Brass')
    join(mount,[first[5],prev[5],prev[6],first[6]],'Belt',True)
    opening=[r[0] for r in slot]+[r[-1] for r in slot[::-1]]
    a=ring(6,lambda t:(8,-113+2*cos(t),1072+2*sin(t)))
    b=ring(6,lambda t:(17.6,-113+2.5*cos(t),1072+2.5*sin(t)))
    join(opening,b[2::-1]+b[:2:-1],'Brass',True)
    join(a,b,'Brass',True)
    cap(a,'Brass')

def skirt(waist):
    prev=waist
    for z,x,y,c,g,lip,part in [
        (1043,120,105,-16,9,0,'Skirt'),(1010,149,122,-22,14,0,'Skirt'),
        (953,177,150,-23,18,0,'Skirt'),(858,219,179,-21,23,0,'Skirt'),
        (746,261,199,-8,28,0,'Skirt'),(610,305,230,-3,34,0,'Skirt'),
        (474,339,259,-2,40,0,'Skirt'),(362,365,278,0,42,0,'Skirt'),
        (342,368,282,0,43,4,'Hem upper'),(297,378,291,0,45,4,'Hem upper'),
        (291,379,292,0,45,0,'Skirt'),(250,389,301,0,46,0,'Skirt'),
        (244,390,302,0,46,4,'Hem lower'),(150,404,317,0,48,4,'Hem lower'),
        (145,403,316,0,48,1,'Hem lower')]:
        row=[]
        for i in range(56):
            a=tau*i/56
            t=(1053-z)/900
            phase=14*a+.35*sin(4*a)+.24*sin(9*a)+(.5-t)*sin(3*a)*1.1
            q=(1-cos(phase))*.5
            groove=q**1.5*(1.15+.16*cos(3*a))
            u=a+sin(phase)*.034+.012*sin(6*a)*t
            dz=t*t*(8*cos(4*a)-5+12*q+3*cos(5*a))
            row.append(xyz(((x+lip-g*groove)*sin(u),c-(y+lip-g*groove-4*t)*cos(u),z+dz)))
        join(prev,row,part,True)
        prev=row
    sharp(prev,True)
    inner=ring(28,lambda a:(295*sin(a),-218*cos(a),192+23*sin(a)**2))
    join(prev,inner,'Lining',True)
    upper=ring(16,lambda a:(244*sin(a),-172*cos(a),382))
    join(inner,upper,'Lining',True)
    crotch=[xyz((0,y,401)) for y in (67,0,-67)]
    return upper[:9]+crotch,[upper[-i] for i in range(9)]+crotch

def shoe(opening):
    start,first=len(V),len(F)
    prev=None
    for z,x,c,w,f,b,arch,part in [
        (353,118,22,49,51,46,0,'Calf'),(274,125,24,43,47,42,0,'Calf'),
        (180,131,19,30,34,33,0,'Calf'),(122,133,18,28,32,31,0,'Calf'),
        (94,133,17,30,46,36,0,'Foot'),
        (92,133,17,34,51,40,0,'Strap'),(79,133,17,35,57,41,0,'Strap'),
        (77,133,17,31,54,38,0,'Strap'),(62,133,14,32,68,41,0,'Foot'),
        (52,133,11,35,94,46,0,'Foot'),(54,133,11,38,98,50,0,'Shoe'),
        (48,133,5,39,127,57,0,'Shoe'),(39,133,2,41,149,61,0,'Shoe'),
        (27,133,2,42,158,61,3,'Shoe'),(12,133,2,42,159,61,10,'Shoe'),
        (9,133,2,43,160,62,10,'Sole'),(2,133,2,42,159,61,10,'Sole')]:
        row=[]
        n=12 if z>=62 else 20
        for i in range(n):
            a=tau*i/n
            if z<60: a-=.19*sin(a)
            u=cos(a)
            if z<60:
                u=np.sign(u)*abs(u)**.89
            y=c-u*(f if u>0 else b)
            xx=x+w*sin(a)*(1+(.38*u if z<60 else 0))-(y-12)*.137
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
