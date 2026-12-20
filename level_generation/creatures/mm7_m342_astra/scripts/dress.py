from mesh import *

def half(row):
    return [xyz(p) for p in row]

def torso(neck):
    # The front of the square yoke is lower than the back. The two sides become armholes.
    start,first=len(V),len(F)
    prev=neck[:25]
    sections['neck']=[]
    for z,rx,ry,c in [(1418,48,48,5),(1393,48,50,7),(1377,63,56,10)]:
        row=[]
        for i in range(13):
            a=pi*i/12
            muscle=.9*exp(-((a-(.65+(z-1392)*.012))/.22)**2)
            row.append(xyz(((rx+muscle)*sin(a),c-(ry+muscle)*cos(a)+3.4*max(0,sin(2*a))**2,z-5*cos(a))))
        sections['neck'].append(row)
        join(prev,row,'Neck')
        prev=row
    fair([i for i in range(start,start+26) if V[i].x>.01],.22,2)
    yoke=[(0,-111,1271),(21,-113,1272),(43,-111,1273),(63,-105,1275),(74,-98,1280),
          (77,-84,1296),(79,-68,1313),(81,-53,1331),(84,-38,1344),(86,-22,1354),
          (87,-5,1359),(88,14,1360),(87,32,1358),(85,48,1352),(82,61,1341),
          (80,71,1325),(77,77,1306),(73,80,1296),(63,82,1293),(44,84,1292),
          (22,85,1291),(0,85,1291)]
    yoke=[(x,y+11*max(0,1-i/6),z+18*max(0,1-(i/6)**3)) for i,(x,y,z) in enumerate(yoke)]
    for frac in [.39,1]:
        row=[]
        for i,(x,y,z) in enumerate(yoke):
            a=pi*i/21
            base=Vector((63*sin(a),10-56*cos(a),1378-5*cos(a)))
            v=base.lerp(Vector((x,y,z)),frac)
            if frac<1:
                v.y+=sin(frac*pi)*(5*cos(a)-4*exp(-((i-3)/2)**2))
                v.z-=sin(frac*pi)*(3+6*exp(-(i/1.6)**2))
                if frac<1 and i<8:
                    v.y-=11*exp(-((i-3.7)/2.9)**2)
                    v.z+=4*exp(-((i-3.5)/2.4)**2)
            row.append(xyz(v))
        if frac<1:
            trough=[]
            for j in range(6):
                p=V[prev[j]].lerp(V[row[j]],.72)
                p.y+=4*exp(-((j-3)/2.3)**2)
                trough.append(xyz(p))
            join(prev[:6],trough,'Skin')
            join(trough,row[:6],'Skin')
            face('Skin',prev[5],trough[-1],row[5])
            join(prev[5:],row[5:],'Skin')
        else:
            join(prev,row,'Skin')
        prev=row
    sharp(prev)
    for dx,lift,part in [(1,3,'Skin'),(13,13,'Skin'),(32,7,'Bodice')]:
        row=[]
        for i,(x,y,z) in enumerate(yoke):
            side=min(1,min(i,21-i)/5)
            front=max(0,(6-i)/6)
            back=max(0,(i-15)/6)
            j=min(i,21-i)
            rise=sin(pi*max(0,(j-6)/9))
            if dx==32:
                q=[(0,-127,1230),(31,-133,1230),(61,-128,1231),(84,-113,1232),(101,-94,1237),
                   (112,-80,1253),(116,-69,1276),(119,-60,1303),(122,-47,1326),(125,-30,1342),
                   (125,-9,1351),(126,12,1352),(125,34,1349),(123,54,1340),(120,71,1320),
                   (116,82,1298),(112,86,1275),(106,86,1256),(87,87,1251),(62,89,1250),
                   (31,88,1250),(0,87,1250)][i]
                row.append(xyz(q))
            else:
                row.append(xyz((x+side*dx,y-(lift+.12*dx)*cos(pi*i/21),
                                z-dx*max(front,back,.65 if j<5 else 0)+rise*lift*.18)))
        if dx in (13,32): sharp(prev)
        if dx==13:
            for a,b in [(0,4),(17,21)]:
                frill=[]
                for i in range(17):
                    k=min(3,i//4)+a
                    v=V[prev[k]].lerp(V[prev[k+1]],i/4-(k-a))
                    v.y+=(1 if a else -1)*(i%2)*6.5
                    v.z+=3.5*(i%2)
                    frill.append(xyz(v) if i%4 else prev[i//4+a])
                # Insert the gathered edge into the existing neckline.
                for k in range(a,b):
                    ix=next(j for j,f in enumerate(F) if prev[k] in f and prev[k+1] in f)
                    f=F.pop(ix); parts.pop(ix)
                    other=[q for q in f if q not in prev]
                    join(other,frill[(k-a)*4:(k-a)*4+5],'Frill')
                join(frill,row[a:b+1],'Frill')
            join(prev[4:18],row[4:18],part)
        else:
            join(prev,row,part)
        prev=row
    strap=prev
    # Across the bust, keep a shallow central valley and round the cloth over each side.
    chest=half([(0,-128,1198),(28,-134,1198),(56,-131,1198),(82,-119,1198),(102,-102,1198),
                (114,-82,1198),(121,-58,1198),(124,-34,1198),(124,-10,1198),
                (123,16,1198),(118,40,1198),(110,60,1198),(99,74,1198),(80,83,1198),
                (56,87,1198),(29,87,1198),(0,86,1198)])
    # Reserve the central fabric for the two inset fronts.
    panels=[strap,chest]
    join(strap[2:5],chest[2:5],'Bodice')
    join(strap[-5:-2],chest[-5:-2],'Bodice')
    hole=strap[11:18]+chest[12:3:-1]+strap[4:11]
    prev=chest
    for z,rx,f,b,box in [(1144,106,113,80,.97),(1116,98,107,79,1),
                         (1090,94,101,80,1),(1087,100,107,86,1),
                         (1056,103,109,88,1),(1046,97,103,82,1)]:
        row=[]
        for i in range(17):
            a=pi*i/16
            y=(b-f)/2-(f+b)/2*np.sign(cos(a))*abs(cos(a))**box
            if z>=1144:
                y+=cos(a)*(.65 if z==1144 else 1)*(5*exp(-(i/1.1)**2)-5*exp(-((i-2)/1.6)**2))
            row.append(xyz((rx*sin(a)**box,y,z+2*sin(a)**2)))
        if z in (1087,1053): sharp(prev)
        if z==1056: socket=[prev[2],prev[1],row[1],row[2]]
        if z>1088:
            panels.append(row)
            join(prev[2:-2],row[2:-2],'Bodice')
        else:
            join(prev,row,'Belt')
        prev=row
    sharp(prev)
    placket(panels,-1)
    placket([r[::-1] for r in panels],1)
    ids=mirror(start,first,{i:neck[-k] for k,i in enumerate(neck)})
    sections['neck']=[r+[ids[k] for k in r[-2:0:-1]] for r in sections['neck']]
    clasp([ids[i] for i in socket])
    for v in V[start:]:
        x,y,z=v
        high=np.clip((z-1080)/200,0,1)
        slope=-.191*x*np.clip((1174-z)/84,0,1)
        v.x*=1.09-.09*np.clip((z-1359)/26,0,1)
        v.z+=-3+45.3*high+slope-7*np.clip((abs(x)-49)/70,0,1)*np.clip((z-1220)/95,0,1)
        v.y+=min(0,y)*(.06+.217*exp(-((z-1210)/68)**2)*( .34+.66*exp(-((abs(x)-54)/39)**2)))
        if y<-75:
            v.y-=5*exp(-((abs(x)-60)/33)**2-((z-1201)/38)**2)
        if z<1091:
            v.z+=(z-1072)*.21
    # Pull a leather frog from the left panel of the belt to the guard.
    k=next(k for k,f in enumerate(F) if parts[k]=='Belt' and
        min(V[i].x for i in f)>87 and -63<sum(V[i].y for i in f)/4<-40 and
        max(V[i].z for i in f)-min(V[i].z for i in f)>25)
    panel=F.pop(k)
    parts.pop(k)
    tab=[xyz((143.3+(V[i].y+52)*.306,V[i].y-4,1027+(V[i].z-1048)*.46)) for i in panel]
    join(list(panel),tab,'Belt',True)
    face('Belt',*tab)
    sharp(tab,True)
    sections['armhole']=[hole,[ids[i] for i in hole]]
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

def placket(rows,side):
    # Eyelets and cord crossings are relief in the cloth itself, with no concealed disks.
    height=1230 if side<0 else 1250
    zlist=[V[r[0]].z for r in rows]
    unused=[k for r in rows[1:-1] for k in r[:2]]
    depths=[V[r[1]].y for r in rows][::-1]
    def stitch(x,z,h=0):
        y=np.interp(z,zlist[::-1],depths)
        v=Vector((x,y+h*side,z))
        if unused:
            k=unused.pop()
            V[k]=v
            return k
        return xyz(v)
    outside=[rows[0][2]]
    old=None
    for j,z in enumerate(np.linspace(height-9,1101,8)):
        x=25+18*(1-j/7)**1.8 if side<0 else 27
        angles=[pi*(3-i)/4 for i in range(8)]
        hoop=[stitch(x+5.25*cos(a),z+5.25*sin(a),1.25) for a in angles]
        rim=[stitch(x+2.55*cos(a),z+2.55*sin(a),3.35) for a in angles]
        hole=stitch(x,z,-2.5)
        sections.setdefault('eyelets',[]).append([hoop,rim,hole])
        # Feed both arms of the X over the lip and down into the recessed eye.
        for i,k in enumerate(rim):
            m=(i+1)%8
            lace=(i==6 and j<7) or (i==7 and j>0)
            face('Cord' if lace else 'Grommet',hoop[i],hoop[m],rim[m],k)
            face('Cord' if lace else 'Bore',k,rim[m],hole)
        sharp(rim,True)
        sharp(hoop,True)
        outside+=hoop[2:5]
        if old is None:
            join(rows[0][:3],hoop[:3],'Bodice')
            face('Inset',rows[0][0],hoop[0],hoop[7])
        else:
            mid=(last+z)/2
            hi=stitch(0,mid+1.9,2.5)
            lo=stitch(0,mid-1.9,2.5)
            knot=stitch(x*.23,mid,2.3)
            face('Cord',hi,old[7],old[6],knot)
            face('Cord',knot,hoop[0],hoop[7],lo)
            face('Cord',hi,knot,lo)
            face('Bodice',old[6],hoop[0],knot)
            face('Bodice',old[6],old[5],hoop[1],hoop[0])
            face('Bodice',old[5],old[4],hoop[2],hoop[1])
            face('Inset',before,old[7],hi)
            before=lo
        if j==0:before=rows[0][0]
        last=z
        old=hoop
    face('Inset',lo,hoop[7],rows[-1][0])
    face('Inset',rows[-1][0],hoop[7],hoop[6])
    join(hoop[6:3:-1],rows[-1][:3],'Bodice')
    outside.append(rows[-1][2])
    # Each horizontal seam lands beside its nearest pair of grommets.
    j=0
    for a,b in zip(rows,rows[1:]):
        k=j+1
        while k<len(outside)-1 and V[outside[k]].z>V[b[2]].z:k+=1
        join([a[2],b[2]],outside[j:k+1],'Bodice')
        j=k
