"""Height stations in mm from crown. Bust origin below the crown, forward of the chest."""
from mesh import *

Y=-9
def point(x,y,d):
    return pt(x,Y+y,d)

def pin(quad,name):
    a,b,c,d=[V[i] for i in quad]
    axis=(b-a+c-d).normalized()
    normal=axis.cross(d-a+c-b).normalized()
    centre=(a+b+c+d)*.25
    if name=='Crest' and centre.y<Y-54 and 1830<centre.z<1850:
        centre+=.12*(c+d-a-b)
    if name=='Crest' and abs(centre.x)>54 and 1830<centre.z<1850:
        centre-=.075*(c+d-a-b)
    if normal.dot(centre-Vector((0,Y,1740)))<0: normal.negate()
    up=(d-a+c-b).normalized()
    size=4.75 if name=='Rim' else 4.35
    rim=ring(7,lambda t:centre+size*(axis*cos(t-3*pi/4)+up*sin(t-3*pi/4)))
    join(quad,rim,name,True)
    sharp(rim,True)
    apex=xyz(centre+normal*3.35)
    for i,k in enumerate(rim):face('Rivet',apex,k,rim[i-1])
    return apex

def helm():
    # The four spangen widen from the apex, then hold their width on the bowl.
    prev=None
    for j,t in enumerate([.21,.411,.603,.786,.898,1.135,1.35,1.513]):
        row=[]
        w=min(.55,11.9/(103*sin(t)))
        for quadrant in range(4):
            for i in range(10):
                h=w if i<2 else w+min(.055,.023/sin(t))
                a=quadrant*pi/2+(-h if i==0 else h if i==1 else h+(pi/2-2*h)*(i-2)/7)
                relief=2.35 if i<2 else 0
                row.append(point((103+relief)*sin(t)**1.105*sin(a),-(106+relief)*sin(t)**1.105*cos(a),
                                 123-(116+relief)*cos(t)))
        if not j: crown=row
        else:
            for i in range(40):
                k=(i+1)%40
                quad=[prev[i],prev[k],row[k],row[i]]
                if i%10==0 and j in (1,3,5,6,7):
                    marks[f'stud{j}_{i//10}']=pin(quad,'Crest')
                else: face('Crest' if i%10 in (0,1,9) else 'Dome',*quad)
                if i%10 in (0,1,2,9): sharp([prev[i],row[i]])
        prev=row
    loop=crown
    for n,r,d in [(16,13,7),(12,10,6),(8,7,2)]:
        phases=[j*pi/2+t for j in range(4) for t in ([-.58,.58,.72,.851] if n==16 else [-.5,.5,.7854] if n==12 else [-.4,.4])]
        row=[point(r*sin(t),-r*cos(t),d) for t in phases]
        join(loop,row,'Crest' if r>7 else 'Rivet',True)
        loop=row
    apex=point(0,0,0)
    marks['top']=apex
    for i,k in enumerate(loop):face('Rivet',k,loop[i-1],apex)
    # Rim with rolled lips and a projecting nasal grown from the front panel.
    angles=[]
    for q in range(4):
        angles.extend([radians(90*q+k) for k in (-6.25,6.25,14,24,34,41,49,56,66,76)])
    for j,(r,d) in enumerate([(107,117.6),(108,119.6),(108,141),(106,143)]):
        row=[point(r*sin(a),-(r+3)*cos(a),d+2*(1-cos(a))) for a in angles]
        if j==2:
            for i in range(40):
                k=(i+1)%40
                quad=[prev[i],prev[k],row[k],row[i]]
                if i==0: nose(quad)
                elif i in (1,4,7,9,11,13,16,18,20,22,24,27,29,31,33,36,39):
                    marks[f'band{i}']=pin(quad,'Rim')
                else:face('Rim',*quad)
        else:join(prev,row,'Rim',True)
        if j in (0,1,3):sharp(prev,True)
        if j in (0,3):
            for i,k in enumerate(row):
                marks[f'rim{j}_{i}']=k
        prev=row
    sharp(prev,True)
    return prev

def nose(socket):
    # A closed U around the front. The fourth edge of the socket turns into the back of the bar.
    a,b,c,d=socket
    top=[point(s*12,-114,117) for s in (-1,1)]
    face('Nasal',a,b,*top[::-1])
    sharp(top)
    last=[*top,b,a]
    for j,(z,x,y) in enumerate([(142,12,-112.5),(184,11.9,-117),(213,12,-115),(217,10,-115),(219,6,-115)]):
        row=[point(s*x,y,z) for s in (-1,1)]
        row+=([c,d] if not j else [point(s*x,y+5.8,z) for s in (1,-1)])
        if not j:marks['nose_pin']=pin(last[:2]+row[1::-1],'Nasal')
        else:face('Nasal',*last[:2],*row[1::-1])
        for k in (1,2,3):
            l=(k+1)%4
            if j or k!=2:face('Nasal',last[k],last[l],row[l],row[k])
        for k in range(4):sharp([last[k],row[k]])
        if j in (1,2,4):
            marks[f'bar{j}L'],marks[f'bar{j}R']=row[:2]
            marks[f'back{j}R'],marks[f'back{j}L']=row[2:]
        last=row
    face('Nasal',*row)
    sharp(row,True)


def eye(border):
    # Recessed canthi, tilted lid arcs and a convex cornea clipped by the margins.
    rim=[]
    for i in range(24):
        t=i*pi/12
        u=-cos(t)
        x=34+15.2*u
        d=158-1.75*u-(5.52 if i<=12 else 4.5)*sin(t)*(1-.14*abs(u))
        y=-76+4.8*u+5.1*u*u
        rim.append(point(x,y,d))
    marks.update(inner=rim[0],outer=rim[12],upper=rim[6],lower=rim[18])
    prev=None
    for rad,n in [(2.62,12),(5.45,24),(6.14,24)]:
        row=[]
        for i in range(n):
            t=tau*i/n
            u=-rad*cos(t)
            v=rad*sin(t)
            if rad>3:
                # The limbus ends just inside the curved lid margins.
                v=np.clip(v,-(4.5-.10*u-.021*u*u),4.17+.097*u-.022*u*u)*(.935 if rad<6 else 1)
            row.append(point(34+u,-78.3+.095*u+.047*(u*u+v*v),157.2-v))
        if not prev:
            cap(row,'Pupil')
            marks['iris']=row[9]
        else: join(prev,row,'Iris' if rad<6 else 'Limbus',True)
        prev=row
    join(prev,rim,'Eye',True)
    sharp(rim,True)
    prev=rim
    for j,(dx,dz,dy,dy2) in enumerate([(.6,.65,1.9,1.5),(1.2,1.6,2.4,1.85),(2.6,3.8,-.25,.25),
                                        (3.4,5.1,1.2,1.6),(6,8.5,9.3,5.1),(8,11.3,8.35,7.4)]):
        row=[]
        for i,k in enumerate(rim):
            t=i*pi/12
            x,y,z=V[k]
            row.append(xyz((x-dx*cos(t),y-(dy if i<12 else dy2)*abs(sin(t))-dx*.6*cos(t),
                            z+dz*sin(t))))
        join(prev,row,'Face',True)
        if j==1:
            parts[-24:-12]=['Lash']*12
            sharp(row[:13])
        if j==2:marks['crease']=row[6]
        if j in (4,5):
            for i,k in enumerate(row[:13]):
                V[k].z-=2.2*(1-i/12)
        if j==5:
            marks.update(brow=row[7],browIn=row[3],browOut=row[10])
            # Brow colour belongs to the skin texture.
        prev=row
    join(prev,border,'Face',True)
    fair(prev,.16)
    fair(border[3:10],.18)

def coif(rim):
    start,first=len(V),len(F)
    # Seated beneath the brim, with a narrow turned hem around the cheek opening.
    top=[point(x,-y,139+2*(x/72)**2) for x,y in
         [(0,99),(11,96),(20,94),(29,92),(39,89),(49,84),(58,75),(65,62),(68,49),(69,42)]]
    side=[point(69,-42,151),point(69,-42,161)]
    low=[point(x,-y,d) for x,y,d in [(0,101,187),(10,97,186),(20,91,186),(31,89,185),
         (43,86,183),(53,76,180),(61,68,176),(65,58,172),(68,49,167)]]
    seam=[point(0,-96,150),point(0,-100,159),point(0,-104,169),point(0,-105,178)]
    border=seam[2::-1]+top+side+low[::-1]+seam[-1:]
    # Start on the inner corner rather than above the nose.
    eye(border[1:]+border[:1])
    marks.update(bridge=seam[1],bridgeLow=seam[3],cheek=low[5],temple=side[1])
    edge=low+side[::-1]+top[-1:]
    sharp(edge)
    for k in (0,1):
        row=[]
        for i,h in enumerate(edge):
            x,y,z=V[h]
            row.append(xyz((x*(1.053 if not k else 1.016),y-(4 if not k else 1.3)*(1-i/14),
                            z-(.4 if not k else 2.0)*min(1,(11-i)/3))))
        join(edge,row,'Window')
        if not k:
            sharp(row)
            lip=row[-1]
        edge=row
    sharp(edge)
    marks.update(window=edge[0],windowL=edge[3],windowCorner=edge[8],windowEnd=edge[11])
    # Full rear curtain. Vertical rails cut the front panel back from the temples.
    def back(w,b,y,d):
        return [point(w*sin(a),y-(b-y)*cos(a),d) for a in np.linspace(1.205,pi,13)]
    # Station order front to rear. Travel up the return to meet the helmet.
    rear=[]
    for z in (144,153,163,187):
        row=back(101,105,1,z+2)
        if rear:join(rear[-1],row,'Coif')
        rear.append(row)
    sharp([row[0] for row in rear])
    for j in range(3):face('Coif',edge[11-j],edge[10-j],rear[j+1][0],rear[j][0])
    face('Coif',edge[8],rear[3][0],edge[7])
    under=top+[lip,edge[-1]]+rear[0]
    prev=edge[:8]+rear[-1]
    piping=[edge[6]]
    panel=[]
    for d,w,f,b in [(202,100,106,103),(224,98,104,101),(249,94,101,97),(270,91,95,96),
                    (286,97,87,98),(305,100,87,94),(318,110,82,109),(330,135,72,130)]:
        row=[]
        for i in range(21):
            a=1.205*i/8 if i<8 else 1.205+(pi-1.205)*(i-8)/12
            x=w*sin(a)
            y=-(f if a<pi/2 else b)*cos(a)
            if i<8:
                # The hanging cheek guards sit proud of the mail drawn across the chin.
                t=min(1,(d-187)/46)
                px,py=[(0,-106),(12,-101),(24,-96),(38,-93),(51,-87),(63,-79),(74,-68),(84,-54)][i]
                x=px*(1-t)+x*t
                y=py*(1-t)+y*t
            x*=1-.09*max(0,(d-215)/103)*max(0,cos(a))
            t=max(0,(d-202)/116)
            # Fold the lower edge around the jaw, dropping the bib in the centre.
            fall=t*t*(5*cos(5*a)+2*cos(8*a)+3*cos(a)-1*sin(a)**2)
            if d>=286:
                q=max(0,(d-301)/29)**2
                y+=q*(17*max(0,cos(a))**4+7)
                fall+=q*(-13*max(0,cos(a))**4+5*max(0,-cos(a)))
            row.append(point(x,y,d+fall))
        panel.append(len(F)+5)
        join(prev,row,'Coif')
        piping.append(row[6])
        marks['chin'+str(d)]=row[0]
        marks['nape'+str(d)]=row[-1]
        marks['side'+str(d)]=row[10]
        prev=row
    # Turned seam on either side of the bib, dropping from the edge of the opening.
    def welting(rail):
        ids={}
        for i,k in enumerate(rail[1:-1],1):
            v=V[k]
            d=Vector((.79,-.61,0))
            across=Vector((.61,.79,0))
            ids[k]=[xyz(v+across*w+d*z) for w,z in ((-5.4,-2.7),(-3.7,1.3),(.8,2.6),(3.2,1.7))]
            V[k]+=across*4.8
        # The front of the coif returns over the edge of the cheek guard.
        for j in panel:
            F[j]=tuple(ids[k][0] if k in ids else k for k in F[j])
        prev=[rail[0]]*5
        for k in rail[1:]:
            cur=ids[k]+[k] if k in ids else [k]*5
            join(prev,cur,'Coif trim')
            sharp([prev[0],cur[0]])
            sharp([prev[-1],cur[-1]])
            prev=cur
    # Carry the overlap up to the face opening and down to the binding.
    for k in piping:
        V[k]+=Vector((3,-2.5,0))
    welting(piping)
    ids=mirror(start,first)
    for k,i in list(marks.items()):
        if i in ids:marks[k+'R']=ids[i]
    head=under+[ids[i] for i in under[-2:0:-1]]
    for a,b in [(rim[1:21],under),([rim[-i] for i in range(20)],[ids[k] for k in under])]:
        join(a[:8],b[:13],'Rim')
        join(a[7:],b[12:],'Rim')
    face('Rim',rim[0],rim[1],top[0])
    face('Rim',rim[20],rim[21],under[-1])
    sharp(head,True)
    end=prev+[ids[i] for i in prev[-2:0:-1]]
    sharp(end,True)
    return end
