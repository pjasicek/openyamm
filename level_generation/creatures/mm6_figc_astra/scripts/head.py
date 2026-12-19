"""One continuous surface from the nasal over the crown, round the jaw and into the face."""
from mesh import *
from face import exposed,hidden

def horn(border):
    prev=border
    # Bend the taper in the frontal plane. Each section stays normal to the centre line.
    stations=[(84,84,29),(85,84,30),(89,84,26),(92,83,26),(93,83,22),
              (106,81,20),(117,74,18),(124,64,15.7),(127,54,13.7),
              (126,42,11.3),(121,30,8.2),(115,18,5),(108,9,2)]
    for j,(x,d,r) in enumerate(stations):
        if j in (2,11):continue
        angle=[.18,.18,.18,.18,.18,.32,.65,1.14,1.54,1.76,1.96,2.13,2.28][j]
        row=[]
        for i in range(12):
            t=tau*(i-2)/12
            row.append(pt(x-r*sin(angle)*cos(t),r*sin(t),d-r*cos(angle)*cos(t)))
        join(prev,row,'Trim' if j<5 else 'Horn',True)
        if j<=4:sharp(row,True)
        if j in [1,4,8,10]:
            for n,k in zip(['front','top','back','bottom'],[-1,2,5,8]):marks[f'h{j}{n}']=row[k]
        prev=row
    tip=pt(106.8,0,3.8)
    marks['horn']=tip
    for i,k in enumerate(prev):face('Horn',k,prev[i-1],tip)

def head():
    exposed()
    # Find the open boundary from forehead to throat. Exclude the mirrored midline.
    count=Counter(tuple(sorted((i,j))) for f in F for i,j in zip(f,f[1:]+f[:1]))
    boundary=[(i,j) for (i,j),n in count.items() if n==1 and max(V[i].x,V[j].x)>.001]
    edges=[i for e in boundary for i in e if V[i].x<.001]
    path=[max(edges,key=lambda k:V[k].z)]
    while boundary:
        edge=next(e for e in boundary if path[-1] in e)
        boundary.remove(edge)
        path.append(sum(edge)-path[-1])
    assert V[path[-1]].x==0
    brow_end=max(j for j,k in enumerate(path) if k<15)
    eye_end=next(j for j,k in enumerate(path) if V[k].z<1765-151)
    jaw=next(j for j,k in enumerate(path) if V[k].z<1765-213)
    for k,v in enumerate(V):
        d=1765-v.z
        v.y+=10*np.clip((117-d)/21,0,1)
        v.x*=1-.105*np.clip((d-133)/25,0,1)*np.clip((v.x-27)/12,0,1)
        v.y+=5*np.clip((d-131)/22,0,1)*np.clip((v.x-28)/8,0,1)
        v.z+=.27*(d-191)*exp(-((d-191)/17)**2)
        v.y+=2.9*exp(-((d-190)/12)**2)
        v.z-=2.2*exp(-((d-109)/5)**2)

        v.y-=2*exp(-((d-221)/13)**2)
        v.y+=3.6*exp(-((d-160)/16)**2)*exp(-(v.x/20)**2)
        v.x-=min(1,v.x/10)*.93*exp(-((d-125)/11)**2-((v.x-35)/17)**2)
        v.x-=1.4*exp(-((d-125)/8)**2-((v.x-48)/15)**2)
        v.y+=4.5*exp(-((d-124)/14)**2-((v.x-32)/16)**2)
        v.y-=3*exp(-((d-192)/9)**2-((v.x-22)/12)**2)
        v.x+=1.4*exp(-((d-165)/10)**2-((v.x-19)/6)**2)
        v.z+=2.6*exp(-((d-191)/18)**2)
    # Blend the inner canthus into the bridge without collapsing the tear duct.
    fair([i for i,v in enumerate(V) if 13<v.x<16 and 126<1765-v.z<130],.12)
    for i,k in enumerate(path[12:22],12):
        v=V[k]
        v.y=max(v.y,-49-(i-14)*3.25)
    for i,k in enumerate(path[22:35],22):
        V[k].y+=5
    fair(path[11:22],.32,2)
    V[marks['brow_end']].x=52
    V[marks['brow_end']].z+=3
    V[marks['brow_end']].y+=5
    # Face dimensions are now in the finished head frame. Soften the jaw and fill the sulcus.
    for v in V:
        x,y,z=v
        d=1765-z
        if d>199 and y<-54:
            v.y-=4.2*exp(-((d-207)/7)**2)*exp(-(x/22)**2)
            v.y+=1.3*exp(-((d-226)/7)**2)*exp(-(x/13)**2)
            v.z-=min(3.2,.19*x)*exp(-((d-235)/9)**2-((x-11)/13)**2)
            v.y-=3*exp(-((x-24)/11)**2-((d-222)/12)**2)
    V[marks["brow_mid"]].z-=2.7
    V[marks["brow_mid"]].x-=2
    V[marks["brow"]].z-=1.4
    for i in range(10):
        x=[0,3.3,6.6,9.9,13.2,16.3,19.5,22,24,25.6][i]
        t=x/25.6
        depth=103.2-17.8*t*t
        z=1573.5-.78*t**2
        V[marks['line'+str(i)]]=Vector((x,-depth,z))
        for j in range(4):
            for upper in (True,False):
                if i==9 and not upper:continue
                k=marks[f'lip{j}_{i if upper else 18-i}']
                height=([.98,2.95,4.95,8.0] if upper else [1.55,5.25,8.24,10.8])[j]
                offset=([1.0,1.78,1.3,.24] if upper else [1.53,2.85,1.23,-1.7])[j]
                u=x+([.6,1.6,3,5][j])*t**4
                a=1-[.84,.92,.79,.53][j]*t**1.95
                offset*=1-.96*t**2
                h=height*a
                if upper:h+=1.92*exp(-((x-6)/4)**2)*min(1,j/2)*a
                if i==9:h=0
                if i==8:u-=.6
                if i==7:u-=.25
                V[k]=Vector((u,-depth-offset*a+1.35*(u-x),z+(h if upper else -h)))
    for i in range(16):
        k=marks["lid"+str(i)]
        V[k].z+=(.32 if i<8 else -.44)*sin(pi*i/8)**2
        for name,r in [('pupil',2.08),('iris',4.25)]:
            k=marks[name+str(i)]
            a=i*pi/8
            x,h=-r*cos(a),r*sin(a)
            V[k]=Vector((31.75+x,-84.4+.22*x+.102*r*r,1640.16+h))
    # Dome latitude rails, reserving two rows around the horn mount.
    rows=[]
    for j,t in enumerate([.21,.409,.62,.83,1.015,1.255,pi/2]):
        row=[]
        for i in range(19):
            u=min(i,18-i)
            w=87*sin(t)
            if u<2:
                x=[7.8,10][u]
                a=np.arcsin(x/w)
            else:
                a=np.arcsin(10/w)+(pi/2-np.arcsin(10/w))*(u-1)/8
            x=w*sin(a)
            y=(-104 if i<=9 else 97)*sin(t)*cos(a)
            d=110-106*cos(t)
            if j==6 and i<=6:
                x,y,d=[(8,-105,110),(10,-103,111),(26,-100,108),(43,-94,106),
                       (55.75,-85,107),(61,-77,111),(66,-62,119)][i]
            if not u:
                d-=3.4*cos(t)
                y+=(-3 if i<9 else 3)*sin(t)
            row.append(pt(x,y,d))
        if j:
            for i in range(18):
                if j>=5 and 7<=i<11:continue
                face('Crest' if i in (0,17) else 'Dome',rows[-1][i],rows[-1][i+1],row[i+1],row[i])
            for i in (0,1,17,18):sharp([rows[-1][i],row[i]])
        rows.append(row)
    hidden.update(rows[5][8:11])
    # The socket is inset in the same topology as the dome.
    socket=rows[4][7:12]+[rows[5][11]]+rows[6][11:6:-1]+[rows[5][7]]
    for j,k in enumerate(socket):
        t=tau*(j-2)/12
        y,d=36*sin(t),83-34*cos(t)
        V[k]=Vector((87*sqrt(1-(y/101)**2-((d-110)/106)**2),y,1765-d))
    horn(socket)
    top=rows[0]
    middle=[top[0]]+[pt(7.8,y,.0039*y*y) for y in (-13,0,13)]+[top[-1]]
    marks['top']=middle[2]
    flank=[top[1]]+[pt(10,y,4.4+.004*y*y) for y in (-12,0,12)]+[top[-2]]
    join(middle,flank,'Crest')
    sharp(middle)
    sharp(flank)
    join(flank,top[1:-1],'Dome')
    rail=[r[0] for r in rows[::-1]]+middle[1:-1]+[r[-1] for r in rows]
    prev=rows[-1][6:]
    opening=rows[-1][:7]
    marks.update(browCorner=opening[4],browCentre=opening[0],browMid=opening[2])
    side=[]
    for j,(d,x,y) in enumerate([(127,67,-52),(138,64,-56),(146,56,-71),(151,45,-75),
                               (155,43,-75),(190,43,-75),(219,43,-76),(234.5,43,-76)]):
        a0=np.arcsin(x/(87+max(0,d-155)*.14))
        row=[]
        for i in range(13):
            w=87+max(0,d-155)*.14
            a=a0+(pi-np.arcsin(10/w)-a0)*min(i,11)/11
            sx=w*sin(a)
            sy=-(97+max(0,d-155)*.028)*cos(a)
            if i<3: sy+=(y+(97+max(0,d-155)*.11)*cos(a0))*(1-i/3)
            z=d-max(0,d-155)*.55*(1-exp(-i*.26))
            if i==12:sx,sy=7.8,sy+3
            row.append(pt(sx,sy,z))
        join(prev[:-1],row[:-1],'Cheek')
        join(prev[-2:],row[-2:],'Crest')
        for k in [-2,-1]:sharp([prev[k],row[k]])
        side.append(row)
        rail.append(row[-1])
        opening.append(row[0])
        prev=row
        if j in (0,1,3,4,6,7):marks['edge'+str(j)]=row[0]
        if j in (0,4,7):
            for i in (4,8,11):marks[f'skirt{j}_{i}']=row[i]
    rim=opening+prev[1:]
    sharp(rim)
    inner=[]
    for i,k in enumerate(rim):
        x,y,z=V[k]
        if i<=5:v=Vector((x,y+5,z+2))
        elif i<14:v=Vector((x-2,y+5,z))
        else:v=Vector((x*.95,y*.94,z+3))
        inner.append(xyz(v))
    lip=[]
    for i,k in enumerate(rim):
        v=V[k].lerp(V[inner[i]],.36)
        if i<=5:v.z-=1.8
        elif i<14:v.x-=1.8
        else:v.z-=1.7
        lip.append(xyz(v) if i else k)
    join(rim,lip,'Crest')
    join(lip,inner,'Rim')
    sharp(inner)
    join(inner[:6],path[:brow_end+1],'Window')
    join(inner[5:12],path[brow_end:eye_end+1],'Window')
    join(inner[11:15],path[eye_end:jaw+1],'Window')
    # Roll the lower edge back under the jaw. No skull under the closed metal.
    throat=[path[39]]+[pt(x,y,d) for x,y,d in [(56,-16,220),(64,9,211),
          (57,48,202),(35,70,193),(0,82,192)]]
    join(inner[14:17],path[jaw:40],'Window')
    for j in range(len(F)-2,len(F)):
        a,b,c,d=F[j]
        F[j]=(a,b,d)
        face('Window',b,c,d)
    V[path[38]].x=35
    V[path[38]].y=-44
    V[path[39]].x=38
    V[path[39]].y=-32
    join(inner[16:],throat,'Lining')
    throat=path[:39:-1]+throat
    sharp(throat)
    # The bridge is clear of the nose even at its tip.
    back=[inner[0],pt(8,-108,128),pt(8,-115,144),pt(8,-120.2,162),pt(8,-120.3,164)]
    front=[opening[0],pt(8,-113,128),pt(8,-120,144),pt(8,-123.7,162),pt(8,-123.6,164)]
    join(front,back,'Nasal')
    sharp(front)
    sharp(back)
    marks.update(bar=front[2],nose_end=front[-1],barBack=back[-1])
    ids=mirror(0,0)
    for k,i in list(marks.items()):
        if i!=ids[i]:marks[k+'R']=ids[i]
    def bridge(seq,tag):
        join(seq,[ids[i] for i in seq],tag)
    bridge(rail,'Crest')
    bridge(front,'Nasal')
    bridge(back,'Nasal')
    mid=pt(0,-123.4,168)
    end=pt(0,-120,167)
    face('Nasal',front[-1],mid,ids[front[-1]])
    face('Nasal',back[-1],end,ids[back[-1]])
    marks['tip']=mid
    for a,b in [(front,back),([ids[k] for k in front],[ids[k] for k in back])]:
        face('Nasal',a[-1],mid,end,b[-1])
        sharp([a[-1],mid,end,b[-1],a[-1]])
    face('Window',inner[0],ids[inner[0]],path[0])
    bridge([rim[-1],lip[-1],inner[-1]],'Rim')
    face('Lining',inner[-1],ids[inner[-1]],throat[-1])
    neck=throat+[ids[k] for k in throat[-2:0:-1]]
    for j in (0,):
        a,b=rail[j],rail[j+1]
        fastener([a,ids[a],ids[b],b],3.7,'crestPin'+str(j),fraction=.27 if j==0 else .5)
    # Discard unused construction controls before the body is added.
    used=sorted(set(i for f in F for i in f))
    index={k:j for j,k in enumerate(used)}
    V[:]=[V[k] for k in used]
    F[:]=[tuple(index[i] for i in f) for f in F]
    for k,i in list(marks.items()):
        if i in index:marks[k]=index[i]
        else:del marks[k]
    edges=[(index[i],index[j]) for i,j in creases if i in index and j in index]
    creases.clear()
    creases.update(edges)
    return [index[k] for k in neck]
