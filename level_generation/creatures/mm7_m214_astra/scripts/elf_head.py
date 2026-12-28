"""Anatomical loops from the pfem generator, reshaped in mm for the m214 elf."""
from mesh import *
from portrait import face_grid, soften

ends=set()

def p(x,y,d):
    return xyz((x,y,1750-d))

def ear(edge):
    # The ear grows backward as well as outward. Fold the back over into the helix and concha.
    outline=[(69,-12,124),(75,-3,115),(83,10,107),(97,31,86),(108,49,65),
             (101,40,86),(91,32,111),(80,26,131),(75,17,139),(68,7,149),
             (62,0,163),(59,-5,161),(59,-10,155),(62,-12,146),(63,-13,139),(65,-12,131)]
    outline=[(66+.55*(x-66)+4*exp(-((d-108)/32)**2),y-6*(x-64)/43,139+.79*(d-139)) for x,y,d in outline]
    prev=edge
    for j,(s,h) in enumerate(((.81,-6.5),(1,-.8),(.977,2),(.85,3.5),(.74,2),(.59,-1),(.46,2),(.28,-1))):
        row=[]
        for i,(x,y,d) in enumerate(outline):
            # Preserve the thin point and vary the relief of the antihelix.
            u=h
            if j>=5 and i in (0,1,2,7,8,12,13,14,15):
                u+=[-1.6,-1.7,-.6,1.3,1.6,2.2,-2,-2][(0,1,2,7,8,12,13,14,15).index(i)%8]
            if j==6 and i in (2,3,8,9): u+=2
            row.append(p(67+(x-67)*s+.84*u,2+(y-2)*s-.54*u,134+(d-134)*s+(2 if j==0 and i<6 else 0)))
        if j==0:
            join(prev[:4],row[:5],'Ear')
            join(prev[3:9],row[4:11],'Ear')
            join(prev[8:]+prev[:1],row[10:]+row[:1],'Ear')
        else: join(prev,row,'Ear',True)
        prev=row
        if j==2:
            marks.update(ear_top=row[4],ear_bottom=row[10],helix=row[7],helix_front=row[1],lobe=row[12])
        if j==6: marks.update(antihelix=row[8],tragus=row[14],fork=row[2])
    cap(row,'Ear')
    fair(range(row[0]-112,row[-1]+1),.16,1)
    fair(prev,.23,2)

def head():
    rows=face_grid()
    soften(rows)
    # Shape the jaw, broaden the high cheek plane and taper into a small pointed chin.
    for v in V:
        x,y,z=v
        d=1660-z
        down=np.interp(d,[92,110,125,130,135,148,165,174,185,194,203,216,232],
                          [86,101,116,121,126.5,138,155,163,173,181,191,202,216])
        width=np.interp(d,[92,132,152,175,195,211,232],[.99,.99,1.025,1,.958,.93,.87])
        x*=width*(1-.048*exp(-((d-191)/18)**2)*exp(-(x/35)**4))
        v.x=x
        v.y=y-2+4*exp(-((d-174)/19)**2-(x/13)**2)+5*exp(-((d-224)/10)**2-(x/30)**2)
        v.y-=2.2*exp(-((d-147)/10)**2-((x-44)/15)**2)
        v.z=1750-down
    for k in {i for f,n in zip(F,parts) if n=='Brow' for i in f}:
        v=V[k]
        v.z-=2+.04*(v.x-28)
    for k in rows[0]:
        v=V[k]
        v.z=1666-9*(v.x/62)**3
    # Forehead to parted hairline and temple. Ring boundaries follow the sweep above the ears.
    for j,xy in enumerate([
        [(51,-83),(60,-74),(70,-59),(78,-37),(81,-10)],
        [(52,-79),(61,-70),(71,-54),(79,-35),(82,-8)],
        [(54,-68),(60,-59),(71,-51),(79,-32),(82,-6)],
        [(57,-57),(63,-46),(69,-36),(70,-12)],
        [(59,-48),(62,-35),(62,-21)],[(61,-32),(61,-18)]]):
        for i,(x,y) in enumerate(xy,-len(xy)):
            v=V[rows[j][i]]
            v.x,v.y=x,y
    for j in range(6,17):
        v=V[rows[j][-1]]
        v.x=60-.55*(j-6)
        v.y=-17+.6*(j-6)
    # Upper and lower borders of the opening for the ear.
    prev=None
    for j in (0,1,2,3,4,5,8,12,16):
        d=[80,86,92,98,105,114,139,150,163][(0,1,2,3,4,5,8,12,16).index(j)]
        side=rows[j][-1]
        if j<5:
            start=[side,p([82,78,70,65,61][j],14,d),p([80,77,73,68,66][j],34,d)]
        elif j==5: start=[side,p(62,0,117),p(64,15,115),p(66,32,117)]
        elif j<16: start=[p(64 if j==8 else 62,32,d)]
        else: start=[side,p(53,2,163),p(56,15,163),p(58,27,163)]
        r=start[:]
        for i in range(1,13):
            a=pi*i/24
            w=[77,75,72,69,67,65,64,62,60][(0,1,2,3,4,5,8,12,16).index(j)]
            r.append(p(w*cos(a),34+(71-max(0,d-115)*.44)*sin(a)+5*cos(a)**4,d))
        if j==0: crown_back=r[1:]
        if prev:
            if j<=5: join(prev[:-12],start,'Hair')
            join(prev[-13:],r[-13:],'Hair')
        if j==5: opening=start[:]
        if j in (8,12): opening.append(start[0])
        prev=r
    ear(opening+start[::-1]+[rows[j][-1] for j in range(15,5,-1)])
    nape=start+[p(x,y,166) for x,y in [(56,32),(51,42),(44,54),(33,62),(22,67),(11,69),(0,70)]]
    edge=[p(58*sin(i*pi/14),20+55*cos(i*pi/14),168-4*(i/7)**3+2*(i%2)) for i in range(7)]+[nape[3]]
    join(nape[:2:-1],edge,'Hair')
    join(r[:-14:-1],edge,'Hair')
    # Jaw and throat return into the underside of the hair.
    prev=nape
    for j,d,w,b in [(18,174,55,69),(21,185,50,62),(23,193,45,57),(25,203,42,52)]:
        row=[rows[j][-1]]+[p(w*cos(i*pi/16),b*sin(i*pi/16),d+4*sin(i*pi/16)) for i in range(1,9)]
        k0={18:16,21:18,23:21,25:23}[j]
        join(prev[1:],row[1:],'Face')
        join([rows[k][-1] for k in range(k0,j+1)],[prev[1],row[1]],'Face')
        prev=row
    neck=rows[25]+row[1:]
    # Fill the forehead, returning at the centre part. Crown rows join the side and back.
    line=[p(x,y,d) for x,y,d in [(0,-103,68),(6,-103,64),(13,-102,62),(19,-101,62),
          (25,-100,64),(31,-98,67),(36,-95,71),(41,-92,76),(45,-89,81)]]
    join(line,rows[0][:10],'Face')
    face('Face',line[-1],rows[0][9],rows[0][10])
    base=line+rows[0][10:]+crown_back
    sharp(line+[rows[0][10],rows[1][10],rows[2][11],rows[3][12],rows[4][13],rows[5][14]])
    prev=base
    for j,(d,w,f,b) in enumerate([(53,85,-110,105),(45,84,-111,101),(38,82,-108,97),(27,77,-101,90),
                                  (18,70,-92,82),(12,61,-80,73),(7,47,-65,60),(4,32,-48,42),(2,17,-29,26)]):
        n=[22,20,18,18,16,14,12,10,7][j]
        row=[]
        for i in range(n+1):
            a=pi*i/n
            x=w*sin(a)
            y=(f+b)/2-(b-f)/2*cos(a)
            u=exp(-(x/5.5)**2)
            correction=(1.7*cos(.14*y-.00097*x*x)-1.2*cos(.19*y))*(1-u)
            h=d+(21*(1-cos(a)**3) if j==0 else 17*sin(a)**2*(1-j/8))
            if j==0: h=53+20*sin(a)**2+8*(1-cos(a))
            row.append(p(x+correction*sin(a),y-correction*cos(a),h-correction*.6))
        join(prev,row,'Hair')
        prev=row
    mid=[row[0],p(0,-12,4),p(0,2,4),row[-1]]
    join(row[1:-1],mid,'Hair')
    # Blend ridges into the swept hairline without changing the boundary with skin.
    fixed={i for name,f in zip(parts,F) if name!='Hair' for i in f}
    fair([i for i in range(len(V)) if i not in fixed and V[i].x>.01 and V[i].z>1580],.38,3)
    fair([i for r in rows[5:17] for i in r[-4:]]+[k for r in rows[16:25] for k in r[-6:]],.47,5)
    fair([i for r in rows[8:16] for i in r[-9:-4]],.5,4)
    fair([k for r in rows[1:5] for k in r[10:]],.45,3)
    fair([i for f,n in zip(F,parts) if n=='Brow' for i in f],.41,2)
    fair([k for r in rows[1:6] for k in r[:4] if V[k].x>0],.25,2)
    fair([k for r in rows[20:25] for k in r[1:-4]],.38,4)
    for v in V:
        x,y,z=v
        d=1750-z
        if d>169 and y<5 and x>0:
            v.x*=1-.07*exp(-((d-210)/14)**2)*(x/48)**2
            v.z+=3.8*exp(-((d-197)/15)**2)*exp(-((x-46)/12)**2)
    fair([i for r in rows[7:16] for i in r[-11:-1]],.49,4)
    for k in range(len(V)):
        v=V[k]
        x,y,z=v
        d=1750-z
        if d<240:
            v.y+=6*exp(-((y-92)/40)**2)*exp(-((d-120)/95)**2)*(-1)
        if d<150 and y<-40:
            v.z-=4.2*exp(-((x-14)/15)**2-((d-110)/6)**2)
        if d<64: v.z+=2.1*(1-d/64)
    V[marks['brow_end']].y+=4
    V[marks['brow_end']].z-=3
    fair([i for r in rows[16:25] for i in r[-5:]],.47,3)
    fair([i for i in range(len(V)) if 37<V[i].x<60 and 1525<V[i].z<1590 and V[i].y<0],.32,3)
    # Converge the contours along the mandible and lift the mouth into the philtrum.
    for i,v in enumerate(V):
        x,y,z=v
        d=1750-z
        if d<240 and y<-5:
            cheek=exp(-((d-181)/32)**2)
            v.x*=1-.114*cheek-.074*exp(-((d-206)/18)**2)-.08*exp(-((d-152)/20)**2-(x/21)**2)
            v.z+=5.8*exp(-((d-185)/18)**2-(x/32)**4)+7*exp(-((d-198)/20)**2-((x-46)/20)**2)
            v.y+=6.5*exp(-((d-179)/16)**2-(x/16)**2)+4.2*exp(-((d-204)/18)**2-(x/22)**2)
            v.y-=2*exp(-((d-142)/15)**2-((x-41)/13)**2)
            v.y+=4*exp(-((d-99)/12)**2)
    return neck
