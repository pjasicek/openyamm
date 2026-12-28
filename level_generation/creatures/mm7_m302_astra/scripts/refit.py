"""Adjust the bind surfaces on the settled triangulation, before baking. Run by shape.py."""
from mathutils.bvhtree import BVHTree
import sys
sys.path.insert(0,str(P/'scripts'))
from glblib import Glb
V=np.array(V)
keys=np.asarray(tags)
def wrap():
    club=Glb(P.parents[2]/'assets_source/worlds/mm7/models/mm7_m302_club.glb')
    prim=club.d['meshes'][0]['primitives'][0]
    shaft=club.acc(prim['attributes']['POSITION'])@np.array([[1,0,0],[0,0,1],[0,-1,0]])*1000
    tree=BVHTree.FromPolygons(shaft.tolist(),club.acc(prim['indices']).reshape(-1,3).tolist(),all_triangles=True,epsilon=.025)
    grip=bones['Sword'][1]
    sel=(keys=='Rpalm')|np.char.startswith(keys,'Rdigit')
    hand=V[sel]-grip
    k=mp['Rb']
    faces=mp['Rf']
    # Curl from the middle joint round the actual polygonal section of the haft.
    for digit in range(4):
        select=(k>=digit*3+1)&(k<=digit*3+3)
        x,y,z=hand[select].T
        a=np.arctan2(y,x)
        t=np.clip((a+1.69)/1.16,0,1)
        radius=np.hypot(x,y)
        d=[.39,.38,.53,.74][digit]*t**1.4
        r=radius-t*[2,1.8,7.3,3][digit]
        hand[select]=np.c_[r*np.cos(a+d),r*np.sin(a+d),z]
    # The thumb crosses the web, comes down on the index and curls back towards the shaft.
    selthumb=k>=13
    x,y,z=hand[selthumb].T
    bend=np.clip((x+14)/34,0,1)*np.clip((56-y)/25,0,1)
    tip=np.clip((13-y)/33,0,1)*bend
    hand[selthumb]=np.c_[x+4*bend-9*tip**2,y+10.5*bend+7*tip,z+7*tip+3*bend]
    # Seat the inner surface of the proximal phalanx. The outside keeps the knuckle.
    x,y,z=hand.T
    radius=np.hypot(x,y)
    seat=np.exp(-((radius-28)/10)**2-((y-24)/14)**2)
    hand[selthumb,:2]*=(1-.31*seat[selthumb,None])
    def bvh(verts,faces):
        return BVHTree.FromPolygons(verts.tolist(),faces.tolist(),all_triangles=True)
    # Bend across the grip as well as around it. Stop at the finger outline from above.
    xx,yy,zz=hand.T.copy()
    hand[:,0]-=np.maximum(0,xx-25)*.58*(k>=14)
    hand[:,0]-=.38*np.maximum(0,xx-39)*(k==15)
    hand[:,1]+=np.clip((2-yy)/7,0,1)*(2.6-.99*np.clip((zz-37)/3,0,1))*(k==15)
    hand[:,2]+=(k>=14)*(-9*np.exp(-((xx-8)/16)**2)+np.clip((xx-18)/13,0,1)*4.5)
    dr=hand.copy()
    dr[:,2]=0
    dr/=np.linalg.norm(dr,axis=1,keepdims=True)
    for i,(p,d) in enumerate(zip(hand,dr)):
        if not k[i]:continue
        hit,_,_,gap=tree.ray_cast(p+60*d,-d,100)
        if hit is not None and gap<62:hand[i]=np.array(hit)+d*(.08+.36*max(0,gap-60))
    for step in range(100):
        overlap=tree.overlap(bvh(hand,faces))
        if not overlap:break
        affected=np.unique(faces[np.array(overlap)[:,1]])
        # Limit the movement of the web to 0.49 mm. Finish seating with the fingers.
        if step>=7:affected=affected[k[affected]>0]
        hand[affected]+=.07*dr[affected]
    assert not overlap
    skin=bvh(hand,faces)
    cross=[(a,b) for a,b in skin.overlap(skin) if a<b and not set(faces[a])&set(faces[b])]
    print('wrap crossings',len(cross))
    for a,b in cross[:3]:
        print(k[faces[[a,b]]],hand[faces[[a,b]]].round(1))
    digits=bvh(hand,faces[(k[faces]<=6).all(1)])
    print('distal thumb to fingers',min(digits.find_nearest(p)[-1] for p in hand[k==15]))
    print('finger tips to wood', [min(tree.find_nearest(p)[-1] for p in hand[k==i]) for i in [3,6,9,12,15]])
    print('outer points',hand[k==15].max(0),hand[(k>0)&(k<=12)].max(0))
    assert hand[k==15,0].max()<=hand[(k>0)&(k<=12),0].max()
    assert min(digits.find_nearest(p)[-1] for p in hand[k==15])<.5
    assert not cross
    V[sel]=hand+grip
wrap()

# A rolled band running in a smooth arc from the two lapels round the back.
edge=V[keys=='edge'].reshape(-1,6,3)
for j,s in enumerate((-1,1)):
    for i,(cx,cy,cz,angle,rx,ry) in enumerate([
        (41,990,115,73,21,24),(49,1008,93,70,19,23),(59,1017,80,58,19,21),
        (71,1020,66,54,19,21),(82,1023,49,66,21,23),(87,1026,31,82,22,25)]):
        a=np.radians(angle)
        ring=edge[22+i if j==0 else 42-i]
        # Angular origin varies continuously around the bend.
        u=i/5
        for l,t in enumerate(angles(6)):
            phase=t+np.interp(i,[0,1,2,3,4,5],[-.96,-.73,-.37,-.13,0,0])
            outward=np.sin(phase)*rx
            ring[l]=(s*(cx+outward*sin(a)),cy+ry*cos(phase),cz+outward*cos(a))
for i in range(22,43):
    if i>=28 and i<=36:
        edge[i]=.45*edge[i]+.275*(edge[i-1]+edge[i+1])
V[keys=='edge']=edge.reshape(-1,3)

# Flatten the temple, then fan each side over the corner of the jaw.
for j,s in enumerate((-1,1)):
    sel=(keys=='burn')&(V[:,0]*s>0)
    rows=V[sel].reshape(6,7,3)
    for i,(cx,cy,cz,rx,rz,slope) in enumerate([
        (99,1186,72,5,8,0),(99,1136,77,8,15,.08),(95,1101,95,11,30,.28),
        (81,1072,114,19,47,.38),(68,1050,143,28,44,.39),(67,1023,167,20,29,.26)]):
        for l,t in enumerate(angles(7)):
            if s>0:t=(3-l)*2*pi/7
            rows[i,l]=(s*(cx+rx*cos(t)-.28*rz*sin(t)),cy+slope*rz*sin(t),cz+rz*sin(t))
            if i>=2:
                rows[i,l,2]+=max(0,-sin(t))*[0,0,-7,-4,4,2][i]
                rows[i,l,1]+=max(0,-sin(t))*[0,0,1,11,12,2][i]
    V[sel]=rows.reshape(-1,3)
    for index in np.where(sel)[0]:
        y=V[index,1]
        weights[index]=mix('LockR0' if s<0 else 'LockL0',h,(y-1049)/48)
        back=.40*np.clip((1130-y)/64,0,1)*np.clip((140-V[index,2])/60,0,1)
        weights[index]={b:(1-back)*w for b,w in weights[index].items()}
        weights[index]['B_Spine2']=back
# Let the front locks ride the hand down to the chest. Shape the reverse over the two
# lapels, then taper both surfaces together across the narrowing waist.
beard=V[keys=='beard'].reshape(12,44,3)
base=np.flatnonzero(keys=='beard')[0]
front=np.linspace(-1,1,35)
rear=np.linspace(1,-1,9)
for i,r in enumerate(beard):
    center=prof[i][2]-prof[i][3]*front**2
    r[:35,2]-=.51*np.maximum(0,r[:35,2]-center)
    if i<4:
        r[35:,2]-=[1,16,30,37][i]*(1-.30*rear**2)
        r[35:,0]*=.90
        if i==3:r[35:,1]+=5*(1-rear**2)
        continue
    y,width,back,depth,bow,free=[
        (1013,96,143,92,37,.33),(976,102,181,70,43,.52),
        (925,107,203,66,51,.22),(862,98,185,89,46,.21),
        (817,87,164,78,38,.19),(761,64,156,48,22,.14),
        (711,39,162,22,6,.095),(671,16,156,8,2,.08)][i-4]
    # Keep the fluting along the free face. The curled tips finish at different heights.
    if i in (6,7):
        r[:35,2]+=(1.1 if i==6 else 1.8)-2*front**4
        if i==7:r[:35,1]+=5+4*np.sin(7*front)
    if i>=8:
        groove=r[:35,2]-center
        r[:35,2]=back+depth-bow*front**2+groove*[.84,.77,.6,.35,.15][i-7]
        r[:35,0]=width*front+2*np.sin(3*front+i*.88)
        r[:35,1]=y+[-5,1,6,10,19][i-7]*front**2
        r[:35,1]+=[0,1.3,2,2,0][i-7]*(np.sin(11*front+.6)+.47*np.cos(17*front))
    r[35:,0]=width*.91*rear
    r[35:,1]=y+np.interp(i,[4,7,9,11],[-6,-5,6,19])*rear**2
    if i==6:r[35:,1]-=17*(1-rear**6)
    r[35:,2]=back+(depth-bow)*(.46*rear**4-.25*rear**2)
    if i>=10:
        # Keep the last triangle fan convex when seen along the locks.
        r[:35,0]=width*front
        r[:35,2]=back+depth-bow*front**2
        r[35:,2]=back+(.21*depth)*rear**2
        r[35:,1]=np.interp(.91*rear,front,r[:35,1])
        if i==11:
            r[:,1]=y+5*(r[:,0]/width)**2+4*np.sin(.39*r[:,0]+.5)+2*np.sin(.61*r[:,0])
            r[:,2]+=.19*(r[:,1]-y)
    for k,(x0,y0,z0) in enumerate(r):
        # The inside rides with the coat. Blend towards the free-moving lock chains outside.
        if k<35 and i<6:continue
        fraction=free
        if k<35:
            fraction=[.89,.74,.57,.37,.18,.08][i-6]-(front[k]**2)*[.26,.29,.26,.18,.06,0][i-6]
        a0=np.clip(.5+x0/72,0,1)
        level=[0,0,1,1,2,2,3,3][i-4]
        d=trunk(i,k,x0,y,z0)
        weights[base+44*i+k]={**{name:(1-fraction)*value for name,value in d.items()},
                              'LockL'+str(level):fraction*a0,'LockR'+str(level):fraction*(1-a0)}
V[keys=='beard']=beard.reshape(-1,3)
nape=V[keys=='nape'].reshape(5,16,3)
for j,t in enumerate(angles(16)):
    nape[0,j,1]+=3+7*sin(5*t+.3)+4*cos(7*t)
    nape[0,j,2]-=6*max(0,-cos(t))
    nape[1,j,1]+=5*cos(6*t+.6)
V[keys=='nape']=nape.reshape(-1,3)
# Tuck the construction cord fully under the knit, retaining the settled index order at every distance.
V[keys=='cap']=[0,1210,24]+(V[keys=='cap']-[0,1210,24])*.83
for s in (-1,1):
    sel=(keys=='brow')&(V[:,0]*s>0)
    b=V[sel].reshape(-1,7,3)
    b=b.mean(1,keepdims=True)+(b-b.mean(1,keepdims=True))*np.array([.42,.84,.83,.76,.58,.35])[:,None,None]
    V[sel]=b.reshape(-1,3)
for s in ('R','L'):
    sel=keys==s+'cuff'
    hem=V[sel].reshape(6,14,3)
    for i,t in enumerate(angles(14)):
        hem[:,i,1]+=3.3*sin(6*t+.6)+1.8*cos(4*t)
        hem[1:5,i,0]+=2.8*sin(5*t+.3)*sin(t)
        hem[1:5,i,2]+=2.8*sin(5*t+.3)*cos(t)
    V[sel]=hem.reshape(-1,3)
tri=np.array([p.vertices[:] for p in mesh.polygons])
for s in (-1,1):
    sel=(keys=='burn')&(V[:,0]*s>0)
    a,b,c=V[tri[sel[tri].all(1)]].transpose(1,0,2)
    assert (np.cross(a,b)*c).sum()>0
mesh.vertices.foreach_set('co',(V*.001).astype('f').ravel())
mesh.update()
