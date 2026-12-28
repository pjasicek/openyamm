"""Shared fit for the game cage and the more detailed surface."""
from geo import ss, un, np

def face_fit(V):
    x,y,z=V.T
    depth=-y
    # Taper below the zygoma. Lift the underside toward the jaw hinge.
    blend=ss(.045,.109,depth)
    z+=blend*(.003+.009*ss(.007,.055,abs(x)))*ss(1.530,1.467,z)*ss(1.42,1.459,z)
    x*=1+ss(.018,.049,abs(x))*ss(.016,.064,depth)*ss(1.435,1.480,z)*(
        .032*np.exp(-((z-1.552)/.025)**2)-.119*ss(1.557,1.505,z)-.059*ss(1.51,1.48,z))
    # Tuck ear lobes under the shorter sides of the hair.
    ear=ss(1.49,1.52,z)*ss(.065,.083,abs(x))*ss(-.075,-.04,y)*ss(1.59,1.56,z)
    z+=.011*ear
    x*=1-.062*ear
    # Wide alae, short tip, relaxed lid margins.
    nose=ss(.131,.155,depth)*ss(1.571,1.547,z)*ss(1.515,1.532,z)
    x*=1+.11*nose*ss(.027,.016,abs(x))
    z+=.003*nose
    y+=.004*nose
    eye=np.exp(-((abs(x)-.033)/.016)**4)*ss(.102,.132,depth)
    z+=eye*(-.00035*np.exp(-((z-1.583)/.0048)**2)-.00092*np.exp(-((z-1.570)/.004)**2))

def bow(x):
    return 1515.6+0.35*(x/26)**2+.55*np.exp(-((abs(x)-6)/5)**2)

def muzzle(v):
    # A common sagittal curve (mm) from chin to subnasale. Let both lips
    # disappear into the same cheek surface well inside the stitching.
    from scipy.interpolate import CubicSpline
    mask=(v[:,2]>1.46)&(v[:,2]<1.56)&(v[:,1]<-.086)
    x,d,z=v[mask].T*1000
    x=abs(x)
    depth=CubicSpline([1461,1467,1476,1484,1495,1503,1516,1528,1537],
                      [136,146.5,152,152.8,152,153.4,155.1,155.8,154])(z)
    curvature=.007+.004*ss(1543,1493,z)+.002*ss(1494,1465,z)
    depth-=curvature*x*x+.0000008*x**4
    depth+=2.8*np.exp(-((x-40)/24)**2-((z-1545)/22)**2)
    span=ss(27,4,x)
    t=(z-bow(x))/(.73+.5*span)
    depth+=span*(4.55*np.exp(-((t-3.6)/4.9)**2)+4.5*np.exp(-((t+4.4)/5.1)**2)
                 -3.65*np.exp(-(t/1.3)**2))
    w=ss(1465,1484,z)*ss(111,145,-d)*ss(58,30,x)*ss(1533+ss(13,32,x)*28,1524+ss(13,32,x)*3,z)
    v[mask,1]-=.001*(d+depth)*w

def close_lips(v,f,detailed=False):
    # Both original cages fold into the mouth. Replace that pocket with one
    # continuous patch, running the same courses through the corners on both.
    from geo import edges,grid,compact,tri
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    rim=np.array([343,342,341,314,313,285,333,360,358,288,5136,5330,5258,5145,711,3739,712,379,380,361,403,3702,404,405,406,478,484,490,496,7245,7239,7233,7166,7165,7164,10370,7163,7122,7140,7139,7435,10407,7434,11759,11866,11934,11750,7057,7119,7055,7095,7054,7076,7077,7103,7104] if detailed else
                 [1612,52,59,66,64,60,1305,211,1310,1312,803,62,83,77,1637,1640,1633,2330,2338,1621,1620,2821,1609,1618,1616])
    f=np.asarray(f)
    e=edges(f)
    e=e[~np.isin(e,rim).any(1)]
    count,comp=connected_components(coo_matrix((np.ones(len(e)),e.T),shape=(len(v),len(v))),directed=False)
    keep=np.bincount(comp).argmax()
    outside=(comp==keep)
    patch=~outside & ~np.isin(np.arange(len(v)),rim)
    assert 180<patch.sum()<1600
    f=f[~patch[f].any(1)]
    rows=[]
    u=np.linspace(-1,1,13)
    for d in [-10,-6,-3.6,-1.4,0,1.4,3.8,6,8.4]:
        x=u*(26-.036*d*d)
        z=bow(x)+d*(1-.54*u**4)
        rows.append(np.c_[x,-155+.008*x*x,z]*.001)
    a,cells=grid(rows,False)
    r=np.arange(len(a)).reshape(len(rows),len(u))+len(v)
    inner=np.r_[r[-1,6::-1],r[-2::-1,0],r[0,1:],r[1:,-1],r[-1,-2:6:-1]]
    v=np.vstack((v,a))
    # Minimise the whole seam. A greedy walk can fan the entire lower lip
    # onto a single vertex when it reaches the concave fold under the nose.
    p=v[:,[0,2]]*1000
    if detailed:
        for _ in range(3):
            p[rim]=.5*p[rim]+.25*(np.roll(p[rim],1,0)+np.roll(p[rim],-1,0))
        v[rim[:,None],[0,2]]=p[rim]*.001
    u,w=np.r_[rim,rim[0]],np.r_[inner,inner[0]]
    cost=np.full((len(u),len(w)),np.inf)
    path={}
    cost[0,0]=0
    for i,a in enumerate(u):
        for j,b in enumerate(w):
            for h,k,c in [(i+1,j,u[(i+1)%len(u)]),(i,j+1,w[(j+1)%len(w)])]:
                if h==len(u) or k==len(w): continue
                x,y=p[c]-p[a]
                dx,dy=p[b]-p[a]
                value=cost[i,j]+np.sum((p[a]-p[b])**2)+max(0,.1-x*dy+y*dx)*1000
                if value<cost[h,k]:
                    cost[h,k]=value
                    path[h,k]=((i,j),[a,c,b])
    stitch=[]
    node=len(rim),len(inner)
    while node!=(0,0):
        node,face=path[node]
        stitch.append(face)
    v,f=compact(v,f.tolist()+stitch+(np.array(cells)+r[0,0]).tolist())
    t=tri(f)
    assert len(edges(t))*2==3*len(t)
    from geo import smooth
    x,y,z=v.T
    cheeks=ss(.035,.099,-y)*ss(1.432,1.469,z)*ss(1.582,1.556,z)
    cheeks*=1-ss(.042,.021,abs(x))*ss(1.493,1.508,z)
    boundary=ss(.016,.029,abs(x))*ss(.043,.029,abs(x))*ss(1.539,1.523,z)*ss(1.486,1.507,z)*ss(-.124,-.142,y)
    v=smooth(v,edges(t),5,.22 if not detailed else .41,np.maximum(cheeks,boundary))
    alae=ss(.009,.021,abs(x))*ss(.034,.024,abs(x))*ss(-.12,-.14,y)*ss(1.524,1.535,z)*ss(1.56,1.545,z)
    v=smooth(v,edges(t),5,.43,alae)
    muzzle(v)
    if detailed: return v,f
    # Add short edges along the turn under the jaw and between cheek and eye.
    # Split both faces of an edge, then project to the matching full cage.
    from geo import Mesh,Tree,P,cc
    a,b=edges(t).T
    x,y,z=((v[a]+v[b])*.5).T
    sel=(z>1.457)&(z<1.574)&(y<-.076)&((z<1.49)|(abs(x)>.031))
    split=np.where(sel,np.linalg.norm(v[a]-v[b],axis=1),0).argsort()[-66:]
    mesh=t.tolist()
    for i in split:
        p,q=a[i],b[i]
        mid=len(v)
        v=np.vstack((v,(v[p]+v[q])/2))
        for j,face in enumerate(mesh):
            if p in face and q in face:
                c=next(k for k in face if k not in (p,q))
                d,e=np.roll(face,-face.index(c))[1:]
                mesh[j]=[c,d,mid]
                mesh.append([c,mid,e])
    src,polys,_=Mesh.load(P/'work/body.npz').p['Body']
    face_fit(src)
    src,polys=close_lips(src,polys,True)
    src,polys=cc(src,polys)
    muzzle(src)
    x,y,z=v.T
    weights=ss(1.448,1.467,z)*ss(1.587,1.562,z)*ss(-.056,-.109,y)
    weights*=1-ss(.036,.024,abs(x))*ss(1.49,1.504,z)*ss(1.55,1.538,z)
    sel=weights>0
    q=Tree(src,polys).near(v[sel])[2]
    v[sel]+=(q-v[sel])*weights[sel,None]
    cheeks=ss(.018,.040,abs(x))*ss(1.576,1.558,z)*ss(-.06,-.123,y)*ss(1.45,1.475,z)
    nostril=ss(-.115,-.14,y)*ss(.004,.016,abs(x))*ss(.036,.024,abs(x))*ss(1.520,1.53,z)*ss(1.56,1.542,z)
    v=smooth(v,edges(np.array(mesh)),3,.29,np.maximum(cheeks,.88*nostril))
    return v,np.array(mesh)

def lift_chin(v):
    x,y,z=v.T
    z+=.013*ss(-.06,-.12,y)*ss(1.412,1.46,z)*ss(1.522,1.465,z)
    chin=ss(1.510,1.486,z)*ss(1.428,1.473,z)*ss(-.06,-.12,y)
    x*=1-.072*chin
    y+=chin*.0038*ss(.004,.036,abs(x))

def rib_fit(V):
    x,y,z=V.T
    press=ss(.085,.135,abs(x))*ss(.19,.168,abs(x))*ss(-.092,-.041,y)
    press*=ss(1.11,1.17,z)*ss(1.28,1.229,z)
    V[:,:2]-=.013*press[:,None]*un(V[:,:2]+[0,.045])

def lengthen(v,part=None):
    """Raise the knees and belt, then the shoulder girdle, arms and bust.
    The second step stands 2.4 % of the height above Astra's (limbs.py, heights table); collar, neck, head, waist
    and legs keep their place. part: one name, or a name per point, for the pieces that must keep their own shape."""
    x,y,z=v.T
    dz=np.interp(z,[.15,.45,.86,1.02,1.17,1.32],[0,.029,.036,.044,.002,-.0235])
    # the arm test follows the slanting arm of the rest pose
    arm=ss(0,.045,abs(x)-.213-.55*np.maximum(1.10-z,0))*ss(.15,.37,z)
    girdle=ss(.122,.180,abs(x))*ss(1.08,1.22,z)*ss(1.60,1.50,z)
    bust=ss(1.075,1.142,z)*ss(1.385,1.310,z)
    own=(1-arm)*(1-girdle)
    # the original has a longer upper arm and a shorter forearm: the elbow comes down between shoulder and wrist
    up=.040-.022*ss(.935,1.105,z)*ss(1.325,1.125,z)*ss(.200,.255,abs(x))
    lift=up*(1-own)+.042*bust*own
    drag=ss(.213,.264,abs(x))*ss(.15,.37,z)
    if part is not None:
        part=np.broadcast_to(np.asarray(part,str),z.shape)
        lift=np.where(np.isin(part,['Cap','Cap.Down']),.031*ss(.05,.15,abs(x)),lift)
        lift=np.where(part=='Collar',.009*ss(.080,.122,abs(x)),lift)
        lift=np.where(part=='Waist',0,lift)
        cuff=np.isin(part,['Cuff.R','Cuff.Down.R'])
        lift=np.where(cuff,up,lift)
        drag=np.where(cuff,1,drag)
    z+=dz+drag*(-.0235-dz)+lift
    return v

def unlengthen(v):
    """The point that lengthen() brings to v."""
    lo,hi=v[:,2]-.12,v[:,2]+.12
    for _ in range(40):
        mid=(lo+hi)/2
        low=lengthen(np.c_[v[:,:2],mid])[:,2]<v[:,2]
        lo,hi=np.where(low,mid,lo),np.where(low,hi,mid)
    return np.c_[v[:,:2],(lo+hi)/2]

def limb_fit(v):
    """Legs and neck brought to the thickness of the original picture (limbs.py): calf and ankle fuller, thigh and knee slimmer from the front."""
    from geo import P
    d=np.load(P/'work/body_rig.npz')
    J={str(n):p for n,p in zip(d['bn'],d['J'])}
    v=v.copy()
    x,y,z=v.T
    share=(z+np.interp(z,[.15,.45,.86,1.02,1.17,1.32],[0,.029,.036,.044,.002,-.0235]))/1.713
    fx=np.interp(share,[.035,.065,.103,.186,.235,.289,.383,.45,.505],[0,.09,.185,.150,.02,-.080,-.145,-.08,0])
    fy=np.interp(share,[.035,.065,.103,.186,.240,.289,.383],[0,.09,.215,.165,.05,.0,0])
    for s,k in (('L',1),('R',-1)):
        a,b,c=(J[n+'.'+s] for n in ('upperleg01','lowerleg01','foot'))
        zz=np.array([c[2]-.1,c[2],b[2],a[2],a[2]+.2])
        axis=lambda i:np.interp(z,zz,[c[i],c[i],b[i],a[i],a[i]])
        w=ss(.012,.03,k*x)*ss(1.02,.86,z)*(abs(x)<.30)
        ox,oy=x-axis(0),y-axis(1)
        near=ss(.17,.13,np.hypot(ox,oy))
        x+=ox*fx*w*near
        y+=oy*fy*w*near
    q=np.c_[x,y,z]
    for s in 'LR':
        a,b,c=(J[n+'.'+s] for n in ('upperarm01','lowerarm01','wrist'))
        for p0,p1,prof,depth_only in ((a,b,([.25,.5,.75,1.],[0,-.045,-.04,0]),True),(b,c,([.6,.9,1.05,1.2],[0,.08,.08,0]),False)):
            u=(p1-p0)/np.linalg.norm(p1-p0)
            t=(q-p0)@u/np.linalg.norm(p1-p0)
            r=q-p0-np.outer((q-p0)@u,u)
            k=np.interp(t,*prof,left=0,right=0)*ss(.11,.08,np.linalg.norm(r,axis=1))
            q=q+(r*[-1.0,1,0] if depth_only else r)*k[:,None]        # upper arm: a little broader from the front, less deep
    x,y,z=q.T.copy()
    neck=np.exp(-((z-1.440)/.028)**4)*ss(.085,.060,abs(x))*ss(-.105,-.075,y)
    x*=1+.47*neck
    # The face of the original is broad: fuller cheeks and jaw, the features between them stay.
    side_=ss(-.066,-.056,y)*ss(1.498,1.508,z)*ss(1.632,1.618,z)          # the ears lie flat under the hair
    x[:]=np.sign(x)*(abs(x)-side_*np.maximum(abs(x)-np.interp(z,[1.50,1.56,1.60],[.0655,.0695,.0740]),0)*.95)
    x*=1+np.interp(z,[1.452,1.475,1.495,1.512,1.545,1.575,1.60,1.63],[0,.030,.088,.112,.066,.045,.025,0])*ss(np.interp(z,[1.545,1.565],[.034,.047]),np.interp(z,[1.545,1.565],[.060,.070]),abs(x))*ss(.035,-.005,y)
    return np.c_[x,y,z]

def lid_move(v,eye=1.5760):
    """How far the upper lid comes down (sculpt frame; the finished head stands .0235 lower: eye=1.5525). It covers the top of the iris: a calm look instead of a startled one."""
    v=np.asarray(v,float); x=np.abs(v[:,0])-.0333; z=v[:,2]-eye
    w=np.clip(1-(x/.0148)**2,0,1)*ss(.0002,.0036,z)*ss(.0140,.0058,z)*ss(-.112,-.122,v[:,1])
    return np.c_[0*w,-.00065*w,-.0019*w]
def unlid(v,eye=1.5525):
    """the place on the painted and sculpted face that a point of the finished face came from"""
    v=np.asarray(v,float); q=v.copy()
    for _ in range(12): q=v-lid_move(q,eye)
    return q
