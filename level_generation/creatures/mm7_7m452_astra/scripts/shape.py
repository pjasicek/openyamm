"""Game mesh, Blender-space metres. Closed swept sections except the MPFB cage.
Rest hand frames use X along the shaft towards the hook and Y towards the knuckles.
"""
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation as Rot
from math import sin,cos,pi
P=Path(__file__).resolve().parents[1]
A=np.array
I=np.eye(3)
X,Y,Z=I
def unit(a): return a/max(1e-10,np.linalg.norm(a))
def frame(x,y):
    x=unit(x)
    z=unit(np.cross(x,y))
    return np.stack([x,np.cross(z,x),z],1)
def turn(ax,d): return Rot.from_rotvec(np.radians(d)*unit(ax)).as_matrix()
def S(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)
names=[];B={};R={};parents=[]
def bone(n,p,v,r=I):
    parents.append(names.index(p) if p else -1)
    names.append(n);B[n]=A(v,dtype=float);R[n]=r
    return n
def mix(a,b,x): return {a:1-x,b:x}
pel=bone('B_Pelvis',None,[0,0,.922])
sp=bone('B_Spine',pel,[0,0,1.005])
mid=bone('B_Spine1',sp,[0,0,1.116])
ch=bone('B_Spine2',mid,[0,0,1.235])
neck=bone('B_Neck',ch,[0,-.013,1.424])
head=bone('B_Head',neck,[0,-.052,1.532])
hair=bone('HairRoot',head,[0,.012,1.726])
tip=bone('HairTip',hair,[0,.094,1.747])
weapon=bone('Sword',sp,[.172,-.279,.945])
sides=[('L',1),('R',-1)]
for s,k in sides:
    n='B_'+s+'_'
    cl=bone(n+'Clavicle',ch,[.05*k,-.01,1.35])
    sh=bone(n+'UpperArm',cl,[.205*k,-.019,1.349])
    el=bone(n+'Forearm',sh,[.391*k,-.017,1.12])
    bone(n+'ForearmHinge',el,B[el])
    tw=bone(n+'ForearmTwist',el,B[el])
    wr=A([.545*k,-.056,.898])
    bone(n+'Hand',tw,wr,frame(-Y+unit(wr-B[el])*(Y@unit(wr-B[el])),wr-B[el]))
    th=bone(n+'Thigh',pel,[.099*k,0,.922])
    kn=bone(n+'Calf',th,[.133*k,-.018,.483])
    ft=bone(n+'Foot',kn,[.16*k,0,.084])
    bone(n+'Toe0',ft,[.16*k,-.141,.035])
    for panel in ['Skirt','Apron','Vent']:bone(panel+s,pel,B[th])
bone('Front',pel,[0,-.116,.925])
bone('SkirtBack',pel,[0,.118,.925])
pieces=[]
def mesh(tag,v,f,w,orient=True):
    v=np.asarray(v,float); f=A(f,int)
    if orient:
        a,b,c=v[f].transpose(1,0,2)-v.mean(0)
        if np.sum(np.cross(a,b)*c)<0:f=f[:,::-1]
    if callable(w):w=[w(x) for x in v]
    if isinstance(w,(str,dict)):w=[w]*len(v)
    pieces.append((tag,v,f,w))
def loft(tag,rows,w,loop=False):
    a=np.asarray(rows);m,n=a.shape[:2];v=a.reshape(-1,3)
    f=[]
    for i in range(m if loop else m-1):
        for j in range(n):
            l=(j+1)%n;h=(i+1)%m
            b,c,d,e=i*n+j,i*n+l,h*n+l,h*n+j
            if np.linalg.norm(v[b]-v[d])<np.linalg.norm(v[c]-v[e]):f.extend([(b,c,d),(b,d,e)])
            else:f.extend([(c,d,e),(c,e,b)])
    if not loop:
        for i in [0,m-1]:
            q=list(range(i*n,i*n+n))
            if not i:q.reverse()
            while len(q)>2:
                f.append([q[-1],q[0],q[1]]);q.pop(0)
                if len(q)>2:f.append([q[-2],q[-1],q[0]]);q.pop()
    mesh(tag,v,f,w)
def angles(n):return np.arange(n)*2*pi/n
def ring(c,x,y,n):return c+np.outer(np.cos(angles(n)),x)+np.outer(np.sin(angles(n)),y)
def tube(tag,path,r,w,n=9,axis=X,loop=False,tuft=0):
    p=A(path);d=np.roll(p,-1,0)-np.roll(p,1,0)
    if not loop:d[0]=p[1]-p[0];d[-1]=p[-1]-p[-2]
    rows=[]
    for j,(c,b) in enumerate(zip(p,d)):
        y=unit(np.cross(b,axis));x=unit(np.cross(y,b))
        rx,ry=np.broadcast_to(r[j],(2,))
        z=ring(c,x*rx,y*ry,n)
        if tuft:
            z+=(z-c)*np.sin(angles(n)*3+j*2.7)[:,None]*tuft
        rows.append(z)
    loft(tag,rows,w,loop)
def skin_weight(v):
    x,y,z=v;k=1 if x>0 else -1;n='B_L_' if k==1 else 'B_R_'
    x=abs(x)
    if z>1.396 and x<.15:
        if z>1.49 or y<-.10:return head
        if z>1.445:return mix(neck,head,S(1.445,1.495,z))
        return mix(ch,neck,S(1.396,1.445,z))
    sh=n+'UpperArm';el=n+'Forearm';hinge=n+'ForearmHinge'
    t=(v-B[sh])@unit(B[el]-B[sh])
    d=(v-B[el])@unit(B[n+'Hand']-B[el])
    if x>.29 and d>-.062:
        if d<0:return mix(sh,hinge,S(-.062,0,d))
        # The leather covers the transition to the rolling wrist.
        return mix(hinge,el,S(0,.066,d))
    a=S(.124,.229,x)*S(-.096,.088,t)
    # The lower armpit stays with the ribs as the humerus comes up.
    a*=1-S(1.268,1.209,z)*S(.213,.18,x)
    b=S(.078,.19,x)*S(1.17,1.34,z)
    return {ch:(1-a)*(1-b),n+'Clavicle':(1-a)*b,sh:a}
def skull(v,faces):
    # Cut the reduced cage below the old jaw. Bridge its neck loop directly
    # to the new mandible in front and the occiput behind the ears.
    keep=v[:,2]<=1.507+.52*(v[:,1]+.06)
    f=np.array(faces)
    f=f[keep[f].all(1)]
    used,f=np.unique(f,return_inverse=True)
    v=v[used];f=f.reshape(-1,3)
    edges=set((i,j) for row in f for i,j in zip(row,np.roll(row,-1)))
    nxt={j:i for i,j in edges if (j,i) not in edges and v[i,2]>1.44}
    assert len(nxt)==20
    base=[min(nxt,key=lambda i:v[i,1])]
    while nxt[base[-1]]!=base[0]:base.append(nxt[base[-1]])
    assert len(base)==20 and abs(v[base[0],0])<.001
    # Half sections, mm. Front to side: centre, philtrum, nostril, crease,
    # pupil, outer canthus, cheekbone, temple, ear. Rise at the angle of
    # the jaw is independent of the lip loops.
    rings=[np.zeros((24,3)) for _ in range(21)]
    rings[20][:13]=A([[0,-178,1640],[9,-177,1640],[18,-176,1641],[27,-174,1641],
                      [37,-170,1644],[51,-159,1646],[64,-138,1648],[74,-107,1652],
                      [77,-66,1662],[70,-30,1668],[54,5,1671],[29,27,1673],[0,36,1673]])*.001
    # Elliptical sections roll over the vault. The occipital bulge is lower
    # than the front of the crown.
    for z,w,b,a,d in [(1665,78,25,-164,15),(1689,71,16,-149,6),(1709,58,4,-127,1),(1724,38,-17,-100,0),(1731,14,-40,-67,0)]:
        u=np.radians([0,8,15,23,33,45,59,75,90,112.5,135,157.5,180]);t=np.r_[u,-u[-2:0:-1]]
        rings.append(np.c_[w*np.sin(t),.5*(a+b)+.5*(a-b)*np.cos(t),z+d*(1-np.cos(t))*.5]*.001)
    rings=A(rings)
    # Recut the angle of the jaw under the ear. The last three columns
    # continue the neck behind the jaw instead of curling under the skull.
    # Each row follows a contour from mid-chin to ear to nape.
    jaw={
      0:([0,10,19,29,39,48,56,60,65,66,54,30,0],
         [-139,-139,-137,-134,-129,-119,-105,-85,-58,-29,6,27,36],
         [1452,1452,1453,1455,1459,1465,1482,1506,1513,1516,1518,1521,1524]),
      1:([0,11,22,32,42,52,61,68,70,68,55,31,0],
         [-160,-160,-158,-155,-148,-139,-120,-92,-61,-28,7,28,37],
         [1437,1437,1438,1439,1444,1450,1473,1503,1519,1521,1524,1527,1530]),
      2:([0,11,22,33,45,55,64,74,75,70,55,31,0],
         [-177,-177,-175,-172,-165,-151,-124,-96,-65,-29,7,30,39],
         [1441,1441,1442,1443,1447,1455,1482,1514,1525,1527,1530,1534,1537]),
      3:([0,11,22,34,46,57,68,76,77,71,55,31,0],
         [-187,-187,-186,-182,-174,-159,-132,-99,-66,-30,8,31,41],
         [1454,1454,1455,1456,1460,1468,1493,1522,1532,1534,1537,1541,1544]),
      6:([0,10,20,30,41,54,69,77,81,75,58,32,0],
         [-189,-189,-189,-187,-180,-167,-144,-106,-66,-27,12,36,47],
         [1485,1485,1485,1485,1486,1494,1509,1530,1543,1550,1557,1561,1564]),
      11:([0,10,19,28,39,53,70,81,84,78,61,33,0],
          [-185,-185,-184,-182,-179,-174,-152,-114,-63,-23,14,43,56],
          [1523,1523,1523,1523,1524,1533,1549,1568,1578,1585,1590,1594,1597]),
      15:([0,10,19,27,37,51,68,80,84,78,60,33,0],
          [-195,-191,-178,-170,-169,-171,-158,-117,-62,-22,14,44,56],
          [1575,1575,1575,1575,1575,1576,1580,1593,1606,1613,1618,1620,1622])}
    for lo,hi in zip(jaw,[1,2,3,6,11,15,20]):
        a=A(jaw[lo]).T*.001
        b=A(jaw[hi]).T*.001 if hi in jaw else rings[hi,:13]
        for j in range(lo,hi):
            q=a+(b-a)*((j-lo)/(hi-lo))
            rings[j,:13]=q
    # A quiet upper plane runs straight into the seam. The lower lip
    # catches light, with the recess above the broad chin kept shallow.
    for j,z0,depth in [(4,1469,[185,185,185,183,178]),(5,1477,[184,184,184,182,178]),
                         (7,1494,[191,191,191,189,181]),(8,1497,[182,182,182,181,180]),
                         (9,1500,[187,187,187,186,181]),(10,1510,[186,186,185,184,180])]:
        rings[j,:5,2]=z0*.001
        rings[j,:5,1]=-A(depth)*.001
    # Narrow the bridge between the eyes, leave a break below each
    # nostril, and pick up the cheekbone beyond the nasolabial fold.
    for j,z0,depth in [
            (12,[1535,1536,1539,1537,1533,1541,1557],[188,184,177,181,173,170,155]),
            (13,[1541,1542,1545,1544,1544,1551,1565],[201,193,184,190,170,175,158]),
            (14,[1553,1554,1552,1551,1555,1562,1572],[206,202,191,191,172,181,161]),
            (15,[1570,1570,1568,1567,1572,1576,1584],[199,193,178,171,174,179,161]),
            (16,[1586,1585,1583,1582,1584,1591,1600],[189,183,165,161,164,168,158])]:
        rings[j,:7,1]=-A(depth)*.001
        rings[j,:7,2]=A(z0)*.001
    rings[11,:6,1]=-A([185,185,184,182,175,169])*.001
    rings[7:10,4,0]=.035
    rings[8,:4,1]=-.178
    rings[9,:4,2]=1.499
    rings[6:11,4,2]-=.001
    # Carry the cheek plane cleanly down the side of the muzzle.
    for _ in range(4):
        rings[4:14,5:7]+=.26*(rings[3:13,5:7]+rings[5:15,5:7]-2*rings[4:14,5:7])
    # Strong inner arch with a steep underside and a short tail at the temple.
    for j,z0,depth in [
            (17,[1592,1591,1592,1594,1597,1604,1614],[188,181,163,156,154,153,154]),
            (18,[1597,1597,1598,1602,1608,1617,1626],[188,192,188,186,183,176,154]),
            (19,[1610,1617,1621,1625,1631,1636,1638],[183,189,187,185,182,176,155])]:
        rings[j,:7,1]=-A(depth)*.001
        rings[j,:7,2]=A(z0)*.001
    # Round off the vault above the temple without smoothing the lids.
    for j in [17,18,19]:
        rings[j,:7,0]=.001*A([0,10,18,26,36,52,66])
    rings[:,13:]=rings[:,11:0:-1]*[-1,1,1]
    # Continue both neck tendons up behind the ears, blending the coarse
    # ring on the cage into the hyoid and back of the head.
    x,y,z=v.T
    v[:,1]+=.017*S(1.452,1.51,z)*S(-.045,.012,y)
    v[:,0]*=1+.168*S(1.46,1.503,z)*S(-.091,-.019,y)
    # Round the parietal curve above the ear.
    for _ in range(3):
        q=rings[1:-1]
        a=S(-.144,-.078,q[:,:,1])*S(1.57,1.62,q[:,:,2])
        q+=.61*a[...,None]*((rings[2:]+rings[:-2]+np.roll(q,1,1)+np.roll(q,-1,1))*.25-q)
    # Blend out the tension in the back rows of the jaw.
    for _ in range(5):
        q=rings[1:-1]
        a=S(-.16,-.108,q[:,:,1])*S(1.497,1.54,q[:,:,2])
        q+=.29*a[...,None]*(rings[2:]+rings[:-2]-2*q)
    # Full temples and a round cap over the brow.
    for ring_,width in zip(rings[16:],[84.5,85,85,85,85,82,76,64,46,22]):
        ring_[:,0]*=1+(width*.001/ring_[:,0].max()-1)*S(.012,.065,abs(ring_[:,0])) if width>=82 else width*.001/ring_[:,0].max()
    # Loft the nape into the cage along meridians, leaving the chin rigid.
    for j in range(8,17):
        b=v[base[round(j*20/24)]]
        for i in range(6):
            w=(1-i/6)**1.4
            rings[i,j]=(1-w)*rings[i,j]+w*(b+(rings[6,j]-b)*((i+1)/7))
    # Pair front and rear midlines, advancing twice where the head has
    # extra samples at the temple and behind the ear.
    offset=len(v)
    v=np.vstack([v,*rings])
    faces=f.tolist()
    for i in range(-1,len(rings)-1):
        m=20 if i==-1 else 24
        low=base if i==-1 else list(range(offset+i*24,offset+i*24+24))
        hi=np.arange(24)+offset+(i+1)*24
        for j in range(24):
            u,h=round(j*m/24)%m,round((j+1)*m/24)%m
            a,b,c,d=low[u],low[h],hi[(j+1)%24],hi[j]
            if u==h:faces.append((a,c,d))
            elif np.linalg.norm(v[a]-v[c])<np.linalg.norm(v[b]-v[d]):faces.extend([(a,b,c),(a,c,d)])
            else:faces.extend([(a,b,d),(b,c,d)])
    faces.extend((hi[0],hi[j],hi[j+1]) for j in range(1,23))
    # Area-weighted relaxation across the coarse-to-fine nape join.
    tri=A(faces)
    for _ in range(5):
        h=v[tri]
        area=np.linalg.norm(np.cross(h[:,1]-h[:,0],h[:,2]-h[:,0]),axis=1)
        w=S(-.089,-.036,v[:,1])*S(1.43,1.49,v[:,2])*S(1.58,1.53,v[:,2])
        weights=np.repeat(area,3)
        centroid=np.zeros_like(v)
        np.add.at(centroid,tri.ravel(),np.repeat(h.mean(1),3,axis=0)*weights[:,None])
        v+=.26*w[:,None]*(centroid/np.bincount(tri.ravel(),weights)[:,None]-v)
    weights=[skin_weight(p) for p in v[:offset]]+[head]*(len(v)-offset)
    mesh('Skin',v,faces,weights,False)

def upper():
    g=np.load(P/'work/skin.npz')
    v=g['v']
    x,y,z=abs(v[:,0]),v[:,1],v[:,2]
    # Blend the deltoid into the long head of the biceps. Leave the top
    # outline and the wrist inside the cuff alone.
    t=(x-.206)*.615-(z-1.345)*.79
    r=(x-.206)*.79+(z-1.345)*.615
    bell=lambda t,w:np.exp(-(t/w)**2)
    a=S(.196,.249,x)
    taper=.155*bell(t-.114,.037)-.125*bell(t-.177,.054)+.118*bell(t-.26,.05)-.079*bell(t-.348,.046)
    sweep=bell(y+.01,.038)*bell(t-.102,.041)*S(0,.05,r)
    fill=a*(taper+.074*sweep)*(.18+.82*S(.054,.103,t))
    v[:,1]+=(y+.02)*fill
    v[:,0]+=np.sign(v[:,0])*fill*r*.79
    v[:,2]+=fill*r*.615
    v[:,1]*=1-.19*S(1.33,1.23,z)*S(.238,.168,x)
    v[:,1]*=1-.091*S(1.38,1.33,z)*S(.168,.126,x)
    for s,k in sides:
        a=B['B_'+s+'_Forearm']
        d=unit(B['B_'+s+'_Hand']-a)
        t=(v-a)@d
        factor=S(.106,.182,t)*S(.306,.371,v[:,0]*k)
        cen=a+t[:,None]*d
        v-=factor[:,None]*(v-cen)*.44
        # The palm includes the wrist. End the covered cage inside the bracer.
        v-=factor[:,None]*np.maximum(0,t-.15)[:,None]*d*.58
    # Take the corners off the skull and lip transitions after reduction.
    weight=(.55*S(1.662,1.695,z)+.39*S(-.138,-.172,y)*np.exp(-((z-1.534)/.023)**2)
            +.24*np.exp(-((x-.027)/.045)**2-((z-1.484)/.017)**2)
            +.28*S(.184,.251,x)*np.exp(-((t-.05)/.10)**2))
    nbr=np.zeros_like(v)
    for a,b in [(0,1),(1,2),(2,0)]:
        np.add.at(nbr,g['f'][:,a],v[g['f'][:,b]])
    v+=weight[:,None]*(nbr/np.bincount(g['f'].ravel())[:,None]-v)
    v[:,1]-=.005*np.exp(-(x/.017)**2-((z-1.572)/.022)**2)*S(-.11,-.16,y)
    # Close all three cut rings after reduction. Keeping the centre in the
    # same frame as the rim prevents a grazing ray seeing the upper arm from below.
    from collections import Counter
    e=Counter((a,b) for row in g['f'] for a,b in zip(row,np.roll(row,-1)))
    boundary={(a,b) for (a,b),m in e.items() if not e[b,a]}
    faces=g['f'].tolist()
    while boundary:
        a,b=boundary.pop()
        ring_ids=[a,b]
        while ring_ids[-1]!=a:
            q=next(l for l in boundary if l[0]==ring_ids[-1])
            boundary.remove(q)
            ring_ids.append(q[1])
        faces.extend([j,i,len(v)] for i,j in zip(ring_ids,ring_ids[1:]))
        v=np.vstack([v,v[ring_ids[:-1]].mean(0)])
    skull(v,faces)
    for s,k in sides:
        center=[.034*k,-.155,1.596]
        for tag,rings in [('Eye',[(.018,-.012),(.018,.006),(.01,.009)]),
                          ('Iris',[(.0065,.008),(.0061,.0096)]),
                          ('Pupil',[(.0037,.0094),(.0032,.010)])]:
            row=[]
            for r,h in rings:
                q=ring(center-Y*h,X*r,Z*r*(.232 if tag=='Eye' else .79),8)
                q[:,1]+=(q[:,0]-.034*k)*k*.18
                q[:,2]+=(q[:,0]-.034*k)*k*.34
                row.append(q)
            loft(tag,row,head)
        # Ear seen edge-on in front, with a swept helix and a deep concha.
        contour=A([[0,-15,-41],[6,-16,1],[9,-11,23],[16,11,46],[18,12,27],[16,13,-8],[13,11,-45],[6,4,-58]])
        rows=[]
        for scale,depth in [(.57,-17),(1,-5),(.92,2),(.69,4),(.51,-4),(.22,-6)]:
            q=contour*scale+[86+depth,-64+depth*-.51,1598]
            rows.append(q*[.001*k,.001,.001])
        loft('Skin',rows,head)
    tube('Tie',[[0,-.017,1.699],[0,-.006,1.72],[0,.001,1.733],[0,.003,1.735]],
         [.014,.017,.017,.015],head,9)
    # Flatten the bend and break the end of one narrow ribbon of hair.
    path=[[0,-.003,1.725],[0,.010,1.76],[0,.036,1.781],[0,.062,1.783],
          [-.001,.085,1.764],[-.003,.100,1.729],[-.006,.108,1.686],
          [-.006,.117,1.633],[-.003,.127,1.58]]
    rows=[]
    for i,(p,(w,h)) in enumerate(zip(A(path),[(15,13),(19,12),(21,15),(22,16),(22,13),(20,13),(17,11),(13,8),(8,3)])):
        d=A(path[min(i+1,8)])-path[max(i-1,0)]
        row=ring(p,X*w*.001,unit(np.cross(d,X))*h*.001,10)
        rows.append(row)
    rows[8][:,0]*=.58
    loft('Lock',rows,lambda v:mix(hair,tip,S(1.77,1.69,v[2])*S(.043,.09,v[1])))
    for k in (-1,1):
        tube('Lock',A([[-6+7*k,113,1656],[-6+11*k,116,1628],
                       [-4+14*k,119+4*k,1606],[-1+16*k,119+7*k,1583+12*k]])*.001,
             [.006,.0058,.004,.0013],tip,6)
def clothes():
    def torso(v):
        z=v[2]
        return mix(pel,sp,S(.988,1.07,z)) if z<1.07 else mix(sp,mid,S(1.07,1.136,z)) if z<1.136 else mix(mid,ch,S(1.136,1.238,z))
    rows=[]
    # Anatomical sections. Paired pectorals terminate above the costal arch.
    for z,rx,ry,dy in [(.952,.157,.109,0),(1.008,.145,.105,0),(1.033,.143,.112,0),
                       (1.066,.15,.105,0),(1.094,.157,.118,0),(1.124,.164,.113,0),
                       (1.153,.184,.128,0),(1.183,.198,.118,0),(1.197,.205,.135,-.004),
                       (1.223,.212,.145,-.009),(1.275,.221,.153,-.012),(1.318,.211,.141,-.01),
                       (1.34,.192,.13,-.01),(1.34,.143,.071,-.014)]:
        row=ring([0,dy,z],rx*X,ry*Y,32)
        x,y,_=row.T
        chest=S(1.176,1.215,z)
        rowsided=S(.121,.211,abs(x))
        row[:,0]*=1-.13*rowsided*S(1.195,1.27,z)
        # A shallow lower edge to the pectorals, then one continuous abdominal plane.
        front=np.interp(z,[.952,1.008,1.033,1.066,1.094,1.124,1.153,1.183,1.197,1.223,1.275,1.318,1.34],
                      [.109,.108,.112,.114,.119,.122,.127,.129,.135,.142,.144,.144,.140])
        if ry>.10:
            back=np.interp(z,[.952,1.008,1.09,1.18,1.223,1.275,1.318,1.34],
                              [.109,.106,.114,.126,.136,.141,.131,.12])
            row[:,1]+=S(-.018,-.089,y)*(ry-dy-front)+S(.023,.082,y)*(back-ry-dy)
        row[:,1]+=S(-.025,-.091,y)*(.010*np.exp(-(x/.019)**2)
            -.011*np.exp(-((abs(x)-.101)/.075)**2)*chest
            +.007*np.exp(-((abs(x)-.088)/.018)**2)*(1-chest)
            -.002*np.exp(-((abs(x)-.048)/.033)**2)*(1-chest)*(.5+.5*cos((z-1.094)*103)))
        row[:,1]+=S(.029,.086,y)*(-.026*np.exp(-(x/.022)**2)+.012*np.exp(-((abs(x)-.088)/.041)**2)*chest)
        row[:,2]+=.030*S(1.235,1.335,z)*S(-.07,.08,y)-.082*rowsided*S(1.2,1.34,z)
        row[:,2]+=.024*(x/.20)**2*np.exp(-((z-1.185)/.072)**2)
        rows.append(row)
    # One continuous raised binding, including the underside of the lip.
    rows.insert(-2,.90*rows[-3]+.10*rows[-2]+[0,0,.001])
    rows[-3]*=[1.021,1.027,1]
    rows[-2]*=[1.019,1.024,1]
    loft('Doublet',rows,torso)
    loft('Belt',[ring([0,0,z],x*X,y*Y,24) for z,x,y in [(.925,.176,.129),(.93,.18,.134),(.997,.18,.134),(1.001,.168,.117)]],pel)
    for x,z,dx,dz in [(-.046,.966,.007,.041),(.046,.966,.007,.041),(0,.93,.046,.006),(0,1.002,.046,.006),(-.019,.966,.031,.004)]:
        loft('Buckle',[[[x+dx*u,y,z+dz*v] for u,v in [(1,1),(-1,1),(-1,-1),(1,-1)]] for y in [-.143,-.122]],pel)
    for s,k in sides:
        path=[]
        for i,t in enumerate(angles(26)):
            x=.183+.013*cos(t)-.009*sin(t)**2+.008*S(-.3,-1,cos(t))
            path.append([k*x,.098*sin(t)-.014,1.332+.086*cos(t)+.011*sin(t)])
        tube('Fleece',path,[(.031+.003*sin(i*2.7),.027+.004*cos(i*2.12)) for i in range(26)],
             lambda v:mix('B_'+s+'_Clavicle','B_'+s+'_UpperArm',S(.155,.22,k*v[0])*.23),7,loop=True,tuft=.106)
    for j,ang in enumerate([-pi/2,pi/2,0,pi]):
        joint=['Front','SkirtBack','SkirtL','SkirtR'][j]
        rows=[]
        for u in [0,.49,1]:
            arc=np.linspace(-1,1,9)*((.616 if j<2 else pi/2-.616)-(.007+.034*u))+ang
            r=np.c_[np.cos(arc),np.sin(arc),np.zeros(len(arc))]
            scallop=(.003*np.cos(arc*11+.5)+.002*np.cos(arc*6))*u
            row=r*([.167,.121,0]+A([.041,.010,0])*(1-(1-u)**1.55)+scallop[:,None])
            row[:,2]=.96-.155*u+.003*np.cos(arc*4+.4)*u
            if u==0 and j!=1:
                # The front panels turn out below the buckle, under the belt lip.
                row[:,2]-=.027*S(.04,-.09,row[:,1])
            rows.append(np.vstack([row,(row-r*.008)[::-1]]))
        def w(v):
            u=0 if v[2]>.93 else S(.944,.824,v[2])
            side='L' if v[0]>0 else 'R'
            adj=('Apron' if v[1]<0 else 'Vent')+side
            h=S(.008,.102,abs(v[0])) if j<2 else S(.018,.09,abs(v[1]))
            return {pel:1-u,joint:u*(1-h),adj:u*h}
        loft('Panels',rows,w)
        path=rows[-1][:9]
        tube('Hem',path,[(.015+.002*sin(i*2.42),.009) for i in range(9)],w,6,Z,tuft=.095)
def legs():
    for s,k in sides:
        n='B_'+s+'_';th=n+'Thigh';kn=n+'Calf';ft=n+'Foot'
        rows=[]
        for z,rx,ry,y in [(.374,.054,.057,0),(.43,.06,.062,0),(.467,.062,.07,-.009),(.491,.065,.074,-.014),(.521,.071,.074,-.008),(.567,.08,.094,-.003),(.645,.098,.106,0),(.736,.093,.098,0),(.823,.067,.068,.003),(.9,.053,.057,.003),(.937,.04,.05,0)]:
            x=.099+(.92-z)*.08
            row=ring([k*x,y,z],rx*X,ry*Y,12)
            row[:,1]-=.007*np.sin(angles(12)*3+k*z*12)*S(.53,.73,z)
            rows.append(row)
        loft('Hose',rows,lambda v:mix(th,pel,.73*S(.674,.859,v[2])) if v[2]>.6 else mix(kn,th,S(.421,.542,v[2])))
        rows=[]
        for z,rx,ry,dy in [(.062,.035,.041,0),(.1,.046,.054,0),(.135,.043,.05,0),(.162,.047,.055,.003),(.19,.045,.054,.006),(.252,.063,.078,.013),(.31,.079,.087,.011),(.369,.081,.082,.004),(.388,.078,.081,0),(.387,.055,.057,0)]:
            row=ring([k*(.16-(z-.084)*.065),dy,z],X*rx,Y*ry,12)
            row[:,2]+=S(.29,.385,z)*(.069*np.maximum(0,-np.sin(angles(12)))**5-.020)
            row[:,2]+=.009*np.sin(angles(12)+z*43)*np.exp(-((z-.167)/.053)**2)
            rows.append(row)
        loft('Boot',rows,lambda v:mix(ft,kn,S(.067,.153,v[2])))
        def shoe(z,rx,ry,dy):
            row=ring([k*.16,dy,z],rx*X,ry*Y,12)
            toe=np.maximum(0,-np.sin(angles(12)))
            row[:,0]+=k*.009*toe
            row[:,0]+=(row[:,0]-.16*k)*(.13*toe-.11*np.maximum(0,np.sin(angles(12))))
            row[:,2]+=.012*toe**6
            return row
        loft('Instep',[shoe(*q) for q in [(.007,.062,.141,-.077),(.032,.065,.143,-.077),(.058,.061,.14,-.076),(.072,.059,.127,-.065),(.094,.049,.081,-.023),(.13,.043,.049,0)]],ft)
        loft('Sole',[shoe(z,x,y,-.077) for z,x,y in [(0,.063,.144),(.008,.066,.147),(.013,.065,.145)]],ft)
    loft('Hose',[ring([0,0,z],X*x,Y*y,18) for z,x,y in [(.779,.038,.049),(.805,.120,.086),(.84,.144,.097),(.916,.141,.094),(.942,.129,.090)]],pel)

GRIP=.077
PAD=.048
def hands():
    for s,k in sides:
        n='B_'+s+'_';tw=n+'ForearmTwist';hand=n+'Hand'
        a=B[hand];v=unit(a-B[tw]);u=unit(np.cross(v,X));w=np.cross(v,u)
        loft('Cuff'+s,[ring(a-v*d,u*x,w*x,10) for d,x in [(.014,.036),(.018,.040),(.031,.040),(.121,.052),(.148,.057),(.155,.052)]],tw)
        for j in range(3):
            depth=.041+.046*j
            for t in angles(7)+.21*j:
                d=u*cos(t)+w*sin(t)
                q=a-v*depth+d*(.035+.13*depth)
                loft('Stud'+s,[ring(q-.003*d,v*.009,np.cross(d,v)*.009,7),
                               ring(q+.007*d,v*.0045,np.cross(d,v)*.0045,7)],tw)
        palm=-k*Z
        to=lambda p:a+A(p)@R[hand].T
        base=bone(n+'FingerBase',hand,to(.018*Y),R[hand]) if k<0 else hand
        bones=[]
        for l in range(5):
            if l:
                x=[0,.035,.011,-.013,-.035][l]
                r=[0,.0117,.012,.0113,.010][l]
                ts=np.radians([26,60,92,124,156,182,200,208])*[0,1,1.04,.986,.89][l]
                pts=[to(x*X+(GRIP+.0468*sin(t))*Y+(PAD-.0468*cos(t))*palm) for t in ts]
                ref=R[hand][:,0]
            else:
                r=.014
                pts=to([[x,y,-k*z] for x,y,z in [(.019,.017,.001),(.04,.029,.025),(.051,.027,.042),(.055,.030,.062),(.054,.038,.086)]])
                ref=R[hand][:,0]
            js=[base]
            for j,i in enumerate([0,2,4]):
                js.append(bone(n+'Finger'+str(l)+str(j+1),js[-1],pts[i],R[hand]))
            bones.append(js)
        from knuckles import surface
        pv,pf,pw=surface(bones,base,tw,k)
        if k<0:
            # Keep the wrist still. Blend the knuckle roll across the palm heel.
            for i,(point,weights) in enumerate(zip(pv,pw)):
                if isinstance(weights,dict) and base in weights and point[1]<.04:
                    pw[i]=weights=weights.copy()
                    w=weights[base]
                    weights[base]*=S(0,.039,point[1])
                    weights[hand]=w-weights[base]
        mesh('Palm'+s,to(pv),pf,pw)
def bill():
    # +X from the left grip to blade, +Y towards the cutting edge
    loft('Haft',[ring(X*t,r*Y,r*Z,14) for t,r in [(-.148,.033),(-.143,.041),(-.124,.043),(-.091,.036),(-.063,.032),(.47,.032),(.721,.030),(.735,.025)]],weapon)
    for t in [.467,.687]:
        loft('Bands',[ring(X*(t+h),Y*r,Z*r,14) for h,r in [(-.034,.032),(-.029,.038),(.029,.038),(.034,.032)]],weapon)
    rows=[(.408,.063,.002,.001),(.457,.055,.024,.009),(.50,.055,.026,.01),(.562,.056,.029,.012),(.582,.059,.025,.01),
          (.59,.055,.03,.011),(.649,.055,.029,.012),(.721,.051,.030,.012),(.758,.046,.034,.011),(.777,.048,.03,.010),
          (.793,.045,.034,.012),(.841,.049,.033,.012),(.878,.066,.029,.010),(.895,.098,.021,.009),
          (.89,.13,.016,.006),(.86,.167,.010,.004),(.823,.195,.001,.001)]
    profile=[]
    for i,(x,y,b,d) in enumerate(rows):
        normal=unit(np.cross(Z,A([*rows[min(len(rows)-1,i+1)][:2],0])-A([*rows[max(i-1,0)][:2],0])))
        profile.append([x*X+y*Y+b*u*normal+d*v*Z for u,v in [(-1,-.4),(-.74,-1),(.1,-.87),(1,-.05),(1,.05),(.1,.87),(-.74,1),(-1,.4)]])
    loft('Hook',profile,weapon)
colors={'Tie':(.46,.29,.12),'Skin':(.265,.31,.122),'Eye':(.17,.14,.075),'Pupil':(.008,.006,.003),'Iris':(.196,.083,.025),'Lock':(.44,.45,.45),
        'Fleece':(.75,.71,.62),'Hem':(.75,.71,.62),'Doublet':(.38,.17,.155),'Panels':(.38,.17,.155),
        'Belt':(.35,.207,.059),'Buckle':(.77,.49,.136),'Hose':(.19,.239,.327),'Boot':(.208,.118,.074),
        'Sole':(.49,.29,.08),'Instep':(.208,.118,.074),'Haft':(.46,.26,.127),'Bands':(.13,.129,.125),'Hook':(.49,.51,.525)}
for s,k in sides:
    for m in ['Digits','Thumb','Palm']: colors[m+s]=colors['Skin']
    colors['Cuff'+s]=colors['Boot'];colors['Stud'+s]=colors['Fleece']
    
def make():
    upper();clothes();legs();hands();bill()
    print('BONES',len(B))
    assert len(B)<=110
    for product,prop in [('rig',False),('bill',True)]:
        v=[];f=[];w=[];mat=[]
        for tag,V,F,W in pieces:
            if (tag in ['Haft','Bands','Hook'])!=prop:continue
            if prop:
                V[:,0]+=.09*S(.32,.71,V[:,0])
            f.extend(F+len(v));v.extend(V);mat.extend([tag]*len(F))
            for z in W:
                wt=np.zeros(len(B))
                for n,h in ({z:1} if isinstance(z,str) else z).items():wt[names.index(n)]=h
                w.append(wt)
        labels,mi,count=np.unique(mat,return_counts=True,return_inverse=True)
        print(product,len(f),dict(zip(labels.tolist(),count.tolist())))
        assert np.allclose(A(w).sum(1),1) and np.max(np.count_nonzero(w,axis=1))<=4
        np.savez(P/f'work/{product}.npz',v=v,f=f,w=w,mat=mi,mats=labels,names=names,pos=list(B.values()),R=list(R.values()),parent=parents)
if __name__=='__main__':make()
