"""Transplant the accepted facial loops. The fringe, temple hair and nape share their boundaries."""
from mesh import *

def portrait():
    src=P.parent/'mm6_pfem_astra/work'
    donor=np.load(src/'bound.npz')
    mesh=json.loads((src/'mesh.json').read_text())
    v=donor['v']*1000
    use=np.isin(donor['tag'],'Brow Face Eye Iris Lash Limbus Lip Pupil'.split())
    # Exclude the other island of skin above the peasant's band.
    use &= ~np.isin(donor['tri'],[ *range(907,943), *range(1910,1944)]).any(1)
    ids={}
    for i in np.unique(donor['tri'][use]):
        x,y,z=v[i]
        u=abs(x)
        d=117.1+(1530.45-z)*.957
        def spot(a,b,w,h):
            return exp(-((u-a)/w)**2-((d-b)/h)**2)
        # Cheek plane high and forward, jaw tapering over a rounded chin.
        x*=.96+.044*spot(57,147,28,21)+.034*spot(47,176,26,17)-.074*spot(33,203,22,12)-.065*spot(19,178,14,12)
        y+=3.8-4.8*spot(47,142,24,17)-2.5*spot(42,170,23,21)
        d-=2.2*spot(47,142,20,16)
        y-=5.9*spot(0,151,12,15)+3.6*spot(0,128,8,22)
        d+=1.3*spot(0,148,19,14)
        y-=2.6*spot(0,184,17,5)+1.4*spot(0,203,22,10)
        d+=1.1*spot(0,184,14,4)+.48*spot(24,178,4,5)
        d-=2.6*spot(14,104,11,7)
        if i in range(11) or 1052<=i<=1061:
            d=81+.7*cos(.21*u)+.45*cos(.41*u)+.001*u*u
        if 110<d<182 and y>-29 and u>56:
            y-=13*spot(63,143,12,22)
        d+=3.8*spot(0,215,22,9)
        if i in (805,1813):y-=9
        if i in (816,1823):y+=3
        ids[i]=pt(x,y,d)
    for t,name in zip(donor['tri'][use],donor['tag'][use]):
        face(str(name),*(ids[i] for i in t))
    for k,i in mesh['landmark_vertices'].items():
        if i in ids:marks[k]=ids[i]
    for suffix in ('','_R'):
        centre=marks['eye'+suffix]
        sign=-1 if suffix else 1
        # Round iris truncated at the two lid margins. The pupil remains circular.
        for j in range(24):
            a=pi*j/12
            for k,radius in enumerate((2.54,5.48,6.04)):
                dx=-radius*cos(a)
                dz=radius*sin(a)
                if k:
                    dz=min(dz,3.8-.026*dx*dx-(2-k)*.37)
                    dz=max(dz,-4.05+.025*dx*dx+(2-k)*.38)
                V[centre+1+j+k*24]=V[centre]+Vector((sign*dx,.12*dx+.078*(dx**2+dz**2),dz))
        # Set the cornea into a slightly heavier upper lid.
        rim=[ids[i] for i in range(361 if not suffix else 1390,385 if not suffix else 1414)]
        sharp(rim,True)
        sharp([ids[i] for i in range(602,612)] if not suffix else [ids[602]]+[ids[i] for i in range(1631,1640)])
    for i in (marks['nostril'],marks['nostril_R']):
        # The recessed floor sits above the curled-in lower edge of the ala.
        for j,f in enumerate(F):
            if i in f:
                parts[j]='Nostril'
                sharp(list(f),True)
    # A strip of extra edges across the long triangles at the cheek and jaw turn.
    split={}
    old=list(zip(F,parts))
    skin_edges=Counter(tuple(sorted((a,b))) for tri,label in old if label=='Face'
                       for a,b in zip(tri,tri[1:]+tri[:1]))
    F.clear()
    parts.clear()
    for tri,label in old:
        poly=[]
        for a,b in zip(tri,tri[1:]+tri[:1]):
            poly.append(a)
            point=V[a].lerp(V[b],.5)
            if label!='Face' or not (1490<point.z<1570 and -63<point.y<-36 and abs(point.x)>41):continue
            if abs(V[a].y-V[b].y)<14 or abs(V[a].z-V[b].z)>12:continue
            key=tuple(sorted((a,b)))
            if skin_edges[key]!=2:continue
            if key not in split:
                point.x+=.38*np.sign(point.x)
                split[key]=xyz(point)
            poly.append(split[key])
        if len(poly)>3:
            # Join neighbouring midpoints with a new edge along the face.
            while len(poly)>3:
                j=next(j for j,k in enumerate(poly) if k<len(ids) and poly[j-1]>=len(ids)
                       and (len(poly)==4 or poly[(j+1)%len(poly)]>=len(ids)))
                face(label,poly[j-1],poly[j],poly[(j+1)%len(poly)])
                poly.pop(j)
        face(label,*poly)
    sections['skin_end']=len(V)
    # Continuous cranial cap from the forehead over the crown, returning behind the jaw.
    other={ids[i]:ids[j] for i,j in zip(
         [*range(1,11),25,41,50,59,68,83,98,114,130,146,162,178,194,210,225,240,772,773,783,794,805,816],
         [*range(1052,1062),1075,1090,1098,1106,1114,1128,1142,1157,1172,1187,1202,1217,1232,1247,
          1261,1275,1783,1784,1793,1803,1813,1823])}
    start,first=len(V),len(F)
    base=[ids[i] for i in range(11)]
    sharp(base)
    # Each station sweeps from the hairline, across the temple, to the back centre.
    prev=None
    for j,(d,w,f,b) in enumerate([(15,22,44,21),(29,52,84,54),(46,65,104,68),
                                 (70,70,108,75),(82,70,106,76)]):
        arow=[]
        # Half of the fringe has six shallow channels. Spend the samples on the exposed arc.
        angles=np.r_[np.linspace(0,1.08,13),np.linspace(1.08,pi,6)[1:]]
        for k,a in enumerate(angles):
            ridge=(-1)**k*min(1,(j+.25)/2)*max(0,1-(a/1.26)**6)
            x=(w+.69*ridge)*sin(a)
            y=(b-f)/2-(f+b)/2*cos(a)-.69*ridge
            z=d+max(0,cos(a))*min(j/4,1)*(.87*cos(.27*x)+.65*cos(.5*x))
            arow.append(pt(x,y,z))
        if prev is None:
            pole=pt(0,-14,13)
            for x,y in zip(arow,arow[1:]):face('Hair',pole,x,y)
        else:join(prev,arow,'Hair')
        if j==3:marks['bang']=arow[0]
        prev=arow
    join(base,prev[:11],'Hair')
    sections['fringe']=prev[:11]
    sections['forehead']=base
    marks['fringe']=prev[0]
    prev=prev[10:]
    edge=[10,25,41,50,59,68,83,98,114,130,146,162,178,194,210,225,240,772,773,783,794,805,816]
    sharp([ids[i] for i in edge[:4]])
    for a,b,w,rear,n in [(0,1,71,76,8),(1,3,72,76,7),(3,7,71,73,6),
                         (7,17,66,68,5),(17,19,61,65,5),(19,21,54,60,4),(21,22,44,57,4)]:
        k=ids[edge[b]]
        p=V[k]
        phase=np.arcsin(min(.995,p.x/w))
        rail=[k]
        for j in range(1,n+1):
            t=j/n
            angle=phase+(pi-phase)*t
            x=(w+1.3*sin(24*angle+.1*b))*sin(angle)
            y=p.y+(rear-p.y)*(cos(phase)-cos(angle))/(cos(phase)+1)
            rail.append(xyz((x,y,p.z+sin(t*pi)*(3 if b<19 else 1))))
        join([ids[i] for i in edge[(a+1 if a else 0):b]][::-1]+prev,rail,'Hair' if b<=3 else 'Face')
        prev=rail
    mirrors=mirror(start,first,other)
    neck=[ids[i] for i in range(340,355)]+[ids[i] for i in range(812,816)]+prev
    neck+= [mirrors[i] for i in prev[-2::-1]]+[ids[i] for i in [1822,1821,1820,1819,*range(1383,1369,-1)]]
    sections['head']=len(V)
    # A thin brow circlet nestled into the fringe, and a central mounting.
    arc=[(72*sin(a),-102*cos(a)-7, H-85.2+2*sin(a)**2) for a in np.linspace(-1.54,1.54,14)]
    tube(arc,2.45,n=3)
    bead((0,-110,H-85.2),4.8,'Gold',(0,-1,0))
    return neck
