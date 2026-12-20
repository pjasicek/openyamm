"""One continuous hood and cowl. Stations run from the circlet down to the shoulders."""
from mesh import *

# Crown, temple, cheek and throat, in mm down from the crown.
edge=np.array([(0,-15,10.4),(24,-11,13.2),(46,-6,26),(61,-5,37),(70,-4,53),(75,-5,81),
               (75,-10,114),(70,-16,146),(63,-22,172),(55,-31,196),(45,-40,215),
               (33,-50,229),(17,-60,239),(0,-67,242)],float)

def curve(points,n):
    p=np.asarray(points)
    a=np.linspace(0,len(p)-1,n+1)
    j=np.minimum(a.astype(int),len(p)-2)
    s=(a-j)[:,None]
    u=np.gradient(p,axis=0)
    u[[0,-1],1:]=0
    return (p[j]*(1+2*s)+u[j]*s)*(1-s)**2+(p[j+1]*(3-2*s)-u[j+1]*(1-s))*s*s

def veil():
    # The upper arch lies nearly vertical. It gradually becomes a horizontal ring as it falls.
    back=[
    [(0,3,6),(40,7,17),(68,9,47),(81,7,94),(82,2,134),(73,-8,179),(58,-25,218),(32,-45,243),(0,-70,255)],
    [(0,43,9),(43,41,20),(75,36,55),(88,30,103),(89,24,148),(83,8,189),(66,-15,229),(36,-45,253),(0,-76,259)],
    [(0,77,34),(46,72,47),(77,62,81),(94,55,128),(97,43,169),(95,17,204),(77,-19,240),(42,-53,259),(0,-78,264)],
    [(0,99,75),(46,96,81),(80,83,115),(99,70,153),(105,49,188),(104,18,218),(86,-25,248),(47,-59,264),(0,-81,269)],
    [(0,119,145),(45,114,148),(87,96,161),(108,73,188),(116,48,210),(114,7,226),(96,-29,246),(53,-58,267),(0,-77,273)],
    [(0,143,225),(53,131,213),(94,110,211),(116,75,217),(122,35,221),(117,-6,234),(98,-35,248),(53,-65,266),(0,-82,276)]]
    hem=np.array([(0,141,406),(50,133,393),(96,106,337),(136,69,279),
        (145,12,249),(134,-32,259),(103,-65,288),(55,-80,312),(0,-97,326)],float)
    start,first=len(V),len(F)
    rows=[]
    def add(pts,n,tag,fold=0):
        points=curve(pts,n)
        u=np.linspace(0,pi,n+1)
        points[:,1]+=fold*(np.cos(8*u+.3)-.44*np.cos(13*u))*np.maximum(0,np.cos(u))
        rail=[pt(*p) for p in points]
        if rows:join(rows[-1],rail,tag)
        rows.append(rail)
    # Rolled edge turns toward the face on the inside.
    rim=edge.copy()
    rim[:,0]*=.974
    rim[:,1]+=3
    rim[:,2]+=np.linspace(3,-1,len(rim))
    add(rim,16,'Roll')
    add(back[0],16,'Roll')
    for j,p in enumerate(back[1:]):add(p,16,'Veil',[0,1.5,4,7,8][j])
    for j,(t,out) in enumerate([(0.12,6),(.21,2),(.27,-3),(.37,2),(.45,8),(.55,7),(.64,0),
                                (.72,-1),(.82,6),(.94,6),(1,1)]):
        u=np.linspace(0,pi,9)
        p=np.array(back[-1])*(1-t)+hem*t
        p[:,1]+=out*np.cos(u)
        p[:,0]+=out*.52*np.sin(u)
        p[:,2]-=out*.32*np.sin(u)**4
        p[:,2]+=sin(t*pi)*(1.7*np.sin(u*4+8*t)+5*np.sin(u*2))
        add(p,13,'Veil',4*(1-t))
    bottom=len(rows)-1
    under=hem.copy()
    under[:,1]-=7*np.cos(u)
    under[:,2]-=4*np.cos(u)**2
    under[:,0]-=5*np.sin(u)
    under[:,2]+=5*np.sin(u)**4
    add(under,13,'Roll')
    for j in [5,3,1]:
        p=np.array(back[j],float)
        p[:,0]*=.87 if j==5 else .86
        p[:,1]=p[:,1]*.89+1+np.maximum(0,-np.cos(u))**2*(10 if j==1 else 3)
        p[:,2]+=(9 if j<5 else 22)*(1-.59*np.cos(u)**2)
        add(p,14 if j==1 else 10,'Veil inside')
    join(rows[-1],rows[0],'Veil inside')
    # Let the hem settle over the outer shoulder.
    for i in range(start,len(V)):
        x,y,z=V[i]
        V[i].z-=23*exp(-((x-140)/32)**2-((z-1440)/55)**2)
    ids=mirror(start,first)
    sections['hood']=[r+[ids[k] for k in r[-2:0:-1]] for r in rows]
    sections['hood_hem']=bottom
    # Draped front profile, in mm forward and down. Ease the three returns independently across the chest.
    front=[(64,242),(72,243),(83,245),(94,249),(103,256),(96,262),(81,267),
           (96,270),(105,272),(111,277),(111,283),(106,288),(87,293),
           (104,295),(112,299),(120,305),(120,313),(110,320),(96,320)]
    for j,(reach,drop) in enumerate(front):
        r=sections['hood'][j]
        for k,i in enumerate(r):
            theta=tau*k/len(r)
            c=-cos(theta)
            side=sin(theta)
            f=np.clip((c-.40)/.56,0,1)
            f=f*f*(3-2*f)
            v=V[i]
            if j:
                bias=np.interp(j,[1,5,8,11,16,18],[0,9,7,-5,6,6])
                rise=np.interp(j,[1,4,9,16,18],[36,61,72,80,74])
                v.z+=(H-drop+side**2*rise+side*bias*1.6-v.z)*f
                v.y+=(-reach+side**2*40-v.y)*f
            if j>=4 and c<0:
                v.y+=(-c)**2*(-10*cos(theta*8)+3*cos(4*theta))*min(1,(j-3)/3)
            if 6<=j<=17 and c<.22:
                wave=np.interp(j,[6,8,10,12,14,16,17],[0,10,-8,12,-7,7,0])
                v.y+=wave*max(0,-c)
                v.x+=wave*.31*side
        if j in (6,12):
            # Tucked-under crease where the cloth doubles back.
            sharp(r[len(r)//4:3*len(r)//4+1])
    path=[Vector((x,y,H-d)) for x,y,d in list(edge)+list(edge[-2:0:-1]*[-1,1,1])]
    sections['face_wire']=tube(path[::2],3.05,loop=True,n=3)
    for i,c in enumerate(path):
        gap=min((c-path[i-1]).length,(c-path[(i+1)%26]).length)
        pearl(c,min(max(10.4,.375*gap),.499*gap),'Bead')
        marks[f'bead{i}']=list(c)
