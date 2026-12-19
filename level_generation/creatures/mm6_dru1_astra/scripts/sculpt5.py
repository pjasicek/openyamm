"""Round 5a. Deform the accepted surface in millimetres and preserve the original GLB layout."""
from study5 import *
from scipy.spatial.transform import Rotation
from hashlib import sha256
from scipy.interpolate import PchipInterpolator

base=(fit['v']+np.load(job/'offset.npy'))*1000
tri,tags=fit['tri'],fit['tag']
sides=[(1,7),(-1,36)]
archive='a1a650c3f5625688eec10fca37fb59c6def37c12f6bac0043dee9059c4ec4d0e'
def sha(path):return sha256(path.read_bytes()).hexdigest()
def smooth(x):
    u=np.clip(x,0,1)
    return u*u*(3-2*u)

def arms(v):
    # Both pieces of jewellery are built into the skin. Each exposed lip shares a
    # centre, plane and radial spokes with the inner rim on that same cross section.
    profile={5:(92,34,36),6:(92,39,41),7:(100,38.5,40.5),8:(134,36,38),9:(143,35.5,37),
             10:(143,30.5,32),11:(170,28.8,30),12:(0,29.3,30),13:(19,30.5,31.5),14:(38.5,33.6,35.3),
             15:(60,33,34),16:(83,29.3,31.3),17:(83,34.3,36.3),18:(95,33.2,35.2),
             19:(204,24.5,27.5),20:(216,23.5,26.5),21:(216,18.5,21.5)}
    for rows,(sign,i) in zip(section['arms'],sides):
        shoulder,elbow,wrist=1000*H[i:i+3]
        upper=unit(elbow-shoulder)
        lower=unit(wrist-elbow)
        for j,row in enumerate(rows):
            if j==0:continue
            if j<=4:
                # The inner shoulder rows converge toward the armpit. Distribute
                # the centring correction over the cap to keep those quads open.
                origin=base[rows[3]].mean(0)-shoulder
                radial=np.cos(np.arange(12)*np.pi/6)
                taper=1-.80*np.maximum(-radial,0)**3
                shift=(origin-upper*(origin@upper))*[0,.25,.58,1.14,.57][j]
                v[row]-=taper[:,None]*shift
                v[row,1]-=np.maximum(0,np.sin(np.arange(12)*np.pi/6))*[0,1.2,4.6,5.1,2.4][j]
                # Clear the rear edge of the shoulder wrap through the arm swing.
                v[row,0]+=sign*np.array([0,0,0,1,1,1,0,0,0,0,0,0])*[0,0,2.3,5.,2.8][j]
                v[row,1]-=np.array([0,0,0,.4,1,.6,0,0,0,0,0,0])*[0,0,1,2.2,1.5][j]
                v[row,2]-=[0,.5,1.1,2.4,1.2][j]*np.maximum(0,-radial)**2
                continue
            distance,radius,depth=profile[j]
            axis=upper if j<12 else lower
            origin=shoulder if j<12 else elbow
            axis=unit((1-smooth((j-10)/4))*upper+smooth((j-10)/4)*lower)
            across=unit(np.cross(axis,[0,1,0]))*sign
            back=np.cross(across,axis)*sign
            a=np.arange(len(row))*2*np.pi/len(row)
            c,s=np.cos(a),np.sin(a)
            x,y=c*radius,s*depth
            if j==12:
                x+=1.25*c**7
                y+=5*np.maximum(0,s)**5+2*np.maximum(0,-s)**5
            if j in (13,14,15):
                x+=np.array([1.,2.,1.])[j-13]*np.maximum(0,c)**3
            if j==11:y+=1.2*np.maximum(0,s)**3
            v[row]=origin+(upper if j<12 else lower)*distance+x[:,None]*across+y[:,None]*back

def face(v):
    ids=part('Face','Lip','Neck')
    x,y,z=base[ids].T
    r=abs(x)
    around=smooth((45-r)/22)*smooth((z-1461)/16)*smooth((1507-z)/13)
    v[ids,0]+=x*.205*around
    v[ids,2]+=around*(.38*smooth(r/20)+.35)
    # Reshape the full profile while retaining the Cupid's bow, commissures and nostril folds.
    profile=[(1439,2.4,1),(1450,3.2,5),(1454.66,1,-3.3),(1455.28,5.1,-3.4),
             (1459.52,3.75,-1.0),(1466.83,2.25,-1.0),(1472.81,.1,-.3),
             (1474.8,.4,-.25),(1476.81,1.3,0),(1481.9,1.6,0),(1485.5,1.45,0),
             (1486.8,2.5,0),(1487.9,1.4,0),(1489.9,.15,0),(1493,-1.10,0),
             (1494.6,-1.3,0),(1498,-.85,0),(1504,.4,0),(1515.45,2.4,0),(1533,0,0)]
    a=np.array(profile)
    dy,dz=PchipInterpolator(a[:,0],a[:,1:])(np.clip(z,a[0,0],a[-1,0])).T
    fade=smooth((z-1414)/23)*smooth((47-r)/32)*smooth((-y-12)/32)
    nose=smooth((1504-z)/7)
    v[ids,1]-=dy*fade*(nose+(1-nose)*smooth((25-r)/17))
    v[ids,2]+=dz*fade
    # Blend the vermilion border into the cheeks without a raised shelf at the corners.
    v[ids,1]+=smooth((r-10)/12)*smooth((40-r)/8)*smooth((z-1474)/9)*smooth((1504-z)/7)*dy*.86
    # The inner throat loop turns up independently of the chin loop.
    for i in np.r_[340:355,1077:1091]:
        v[i,1]=base[i,1]-3.2*smooth((35-abs(base[i,0]))/23)
        v[i,2]=1455.4+8.8*smooth(abs(base[i,0])/36)
    jaw=smooth((r-12)/23)*smooth((1504-z)/26)*smooth((z-1442)/17)
    v[ids,0]+=np.sign(x)*jaw*1.9
    v[ids,1]-=smooth((39-r)/18)*smooth((z-1452)/13)*smooth((1487-z)/14)*smooth((-y-40)/30)*.55
    # Tuck the pale horizontal hair bridge behind the jaw. Continue the
    # first hanging lock forward round it on each side.
    for q,sign in enumerate([-1,1]):
        wave=section['waves'][q]
        for j in (9,10,11):
            a=wave[j]
            t=np.minimum(np.arange(18),18-np.arange(18))
            amount=smooth((6-t)/5)
            v[a,0]-=sign*amount*[-1.,-2.,1.][j-9]
            v[a,1]-=amount*([7,10,5] if q else [4,5,3])[j-9]
            v[a,2]+=amount*[1,1,0][j-9]
        v[wave[9][-1]]=[sign*40.7,-3.3,1467.5]
        v[wave[9][0]]=[sign*41.7,-28,1466.5]
        v[wave[9][1]]=[sign*49.7,-30,1466.5]
        v[wave[10][0],0]=sign*36
        v[wave[10][-1],0]=sign*35.7
        v[wave[10][1],0]=sign*45.4


def chest(v):
    ids=part('Skin','Bodice','Leather edge')
    x,y,z=base[ids].T
    r=abs(x)
    # Lift the volume above the waist, retaining the V and both armholes.
    levels=[1144,1160,1177,1208,1241,1278,1310,1336,1367]
    delta=np.array([[1.7,1.5,1.0,0,0,0,0],[3,3,2,1,0,0,0],
                    [-3,-2,-1,0,1,0,0],[-17,-13,-8,-6.5,-5.5,0,0],
                    [-20,-9,-3,2.7,6,2,0],[-19,-12,-4,6,6,2,0],[-5,-3,-1,2,3,0,0],
                    [0,0,1,1,0,0,0],[0,0,0,0,0,0,0]])
    knots=[0,16,32,55,78,95,108]
    change=PchipInterpolator(levels,delta,axis=0)(np.clip(z,1144,1367))
    depth=np.array([np.interp(u,knots,a) for u,a in zip(r,change)])
    v[ids,1]-=depth*smooth((-y-38)/39)*smooth((1340-z)/30)
    # Narrow taper at the left shoulder seam.
    v[1659,1]-=.4
    v[1627,1]-=.18

def support(v):
    weights=W.copy()
    for rows,(sign,i) in zip(section['arms'],sides):
        weights[rows[3],i]=.98
        weights[rows[3],idx('B_'+('L' if sign==1 else 'R')+'_Cap')]=.02
        # The free ends flatten onto the floor in Death. Transfer part of
        # that displacement into the bind so the locks rest closer to the mail.
        b=i+27
        ids=np.where((W[:,b]>0)&(base[:,2]<1355))[0]
        r=d['DeathR'][-1,3]
        delta=((d['DeathX'][-1,b]-d['DeathX'][-1,3])@r+H[3]-H[b])*1000
        take=W[ids,b]*smooth((1355-base[ids,2])/80)*(.745 if sign<0 else .69)
        take*=1-.31*smooth((1275-base[ids,2])/24)
        v[ids]+=take[:,None]*delta
        # Ease the arc off the collar so the centre of each lock follows
        # the upper chest instead of casting a long, detached shadow.
        sweep=part('Hair')
        sweep=sweep[base[sweep,0]*sign>0]
        bow=smooth((1410-base[sweep,2])/64)*smooth((base[sweep,2]-1270)/58)
        v[sweep,1]+=bow*(4+7*smooth((-base[sweep,1]-105)/55))
        weights[ids,b]-=take
        weights[ids,3]+=take
        # Fit the undersurface to the clearance above the floor when prone.
        level=d['DeathX'][-1,3,2]*1000-H[3,1]*1000+v[ids,1]+weights[ids,b]*delta[1]
        slack=smooth((1335-base[ids,2])/65)*np.minimum(weights[ids,b],np.maximum(0,(level-1.6)/delta[1]))
        weights[ids,b]-=slack
        weights[ids,3]+=slack
    for i in [1697,1808]:
        weights[i,2:4]=[.85,.15]
    return weights

def seats(v,weights,l):
    # The simplified levels omit different parts of the breastplate. Fit the
    # inside of each lock onto its own supporting triangle in each mesh.
    if l<2:
        pins=[(5069,[1808,1794,1795],[.08,.86,.06]),(5411,[5974,1697,1681],[.12,.01,.87])]
    else:
        if l==2:
            pins=[(6044,[6001,1792,1794],[.17,.09,.74]),(5430,[5971,1711,1698],[.47,.08,.45])]
            shift=1,3
            v[[5249,5252,5271],0]+=6
            v[[138,236,315,642,1405],0]+=[3,3,3,2,-3]
        else:
            pins=[(6044,[6001,5992,1784],[.30,.65,.05]),(5430,[5954,5977,1698],[.29,.25,.46])]
            shift=10,10
            v[[4892,4869],0]-=5
            v[[5229,5265,5271],0]+=7
        ids=part('Hair')
        v[ids,1]+=smooth((1350-base[ids,2])/85)*np.where(base[ids,0]<0,*shift)
    if l==1:
        v[[6001,5980],1]-=1.6
        v[4893,0]-=5.0
        v[4875,0]-=2.0
        v[[618,1351],0]+=[1.55,-1.55]
        v[[6044,6058,6050,6041,6055,6053],1]-=1.8
    for pin,t,b in pins:
        v[pin]=np.array(b)@v[t]-[0,(2.7 if l<2 else 3.2),0]
        weights[pin]=np.array(b)@weights[t]
        if pin==6044 and l==3:
            # This long triangle spans three joints. Balance the residual
            # across Attack, Cast and Hit rather than just the bind.
            weights[pin,2:5]=[.217,.662,.121]
            v[pin,1]+=.4

def put(g,k,values):
    a=g.json['accessors'][k]
    desc=g.json['bufferViews'][a['bufferView']]
    ptr=desc.get('byteOffset',0)
    arr=np.ascontiguousarray(values,{5126:'<f4',5123:'<u2'}[a['componentType']])
    assert arr.nbytes==desc['byteLength'] and a.get('byteOffset',0)==0
    g.bin[ptr:ptr+arr.nbytes]=arr.tobytes()
    if 'min' in a:a.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())

def carrying(g):
    # The v4 wrist actually turns in. Correct the two elbow rotations at
    # Standing and its transitions, leaving the full attack and cast intact.
    for anim in g.json['animations']:
        k=anim['name']
        if k not in ('Standing','Attack','Cast','Hit','Fidget','Death'):continue
        for sign,i in sides:
            node=i+1
            ch,=[c for c in anim['channels'] if c['target']==dict(node=node,path='rotation')]
            slot=anim['samplers'][ch['sampler']]['output']
            q=g.accessor(slot)
            f=np.arange(len(q))
            factor=1-smooth((f if k=='Death' else np.minimum(f,f[::-1]))/12)
            if k=='Standing':factor[:]=1
            # 7 degrees out from vertical with a 14-degree bend in side view.
            p=d['StandingX'][0]
            slope=np.arctan2(p[i+1,1]-p[i,1],p[i,2]-p[i+1,2])
            old=unit(p[i+2]-p[i+1])
            goal=unit(np.array([sign*np.tan(np.radians(7.5)),np.tan(slope-np.radians(14.5)),-1]))
            axis=unit(np.cross(old,goal))*np.arccos(old@goal)
            local=d['StandingR'][0,i].T@axis
            fix=Rotation.from_rotvec(factor[:,None]*local[[0,2,1]]*[1,1,-1])
            # Keep the crossing hand clear of the other wrist in wind-up
            # and just below the opposite bracer in the folded hold.
            cross={'Attack':(1,7,11,19,[-1,3,-2.5]),'Cast':(17,24,30,38,[-1,-1,-1]),
                   'Fidget':(13,24,85,96,[-4,-4.5,6.5])}
            if sign==1 and k in cross:
                start,a,b,end,axis=cross[k]
                ramp=smooth((f-start)/(a-start))*smooth((end-f)/(end-b))
                local=np.einsum('fij,i->fj',d[k+'R'][:,i],np.radians(axis))
                adjust=Rotation.from_rotvec(ramp[:,None]*local[:,[0,2,1]]*[1,1,-1])
                fix=adjust*fix
                factor+=ramp
            updated=(fix*Rotation.from_quat(q)).as_quat()
            q[factor>0]=updated[factor>0]
            put(g,slot,q)

def attributes(g,old):
    for l in range(4):
        for pr in g.json['meshes'][l]['primitives']:
            a,t,ids=geometry(g,pr)
            yield l,pr,a,t,ids
        # The merged shadow still uses the original pre-cloth-split face order.
        pr=g.json['meshes'][l+4]['primitives'][0]
        a={k:g.accessor(x) for k,x in pr['attributes'].items()}
        t=g.accessor(pr['indices']).astype(int).reshape(-1,3)
        corners=np.vstack([i[u] for _,u,i in (geometry(old,p) for p in old.json['meshes'][l]['primitives'])])
        ids=np.full(len(a['POSITION']),-1)
        ids[t]=corners
        assert np.all(ids>=0) and np.array_equal(ids[t],corners)
        assert np.max(norm(blender(a['POSITION'])-fit['v'][ids],axis=1))<.00701
        yield l+4,pr,a,t,ids

def move(g,levels):
    # Transport each smooth normal with its local fan. Split normals keep their original bevel.
    for l,pr,a,t,ids in attributes(g,Glb(backup)):
        v,weights=levels[l%4]
        delta=v-base
        active=(delta[ids]!=0).any(1)
        if not active.any():continue
        j=a['JOINTS_0'].astype(int)
        aa=a['WEIGHTS_0'].copy()
        changed=(weights[ids]!=W[ids]).any(1)
        if changed.any():
            take=weights[ids[changed]]
            joint=np.argsort(-take)[:,:4]
            aa[changed]=np.take_along_axis(take,joint,axis=1)
            j[changed]=joint
            assert abs(aa.sum(1)-1).max()<1e-6
            put(g,pr['attributes']['JOINTS_0'],j)
            put(g,pr['attributes']['WEIGHTS_0'],aa)
        before=a['POSITION'].astype(float)
        after=before+delta[ids][:,[0,2,1]]*[.001,.001,-.001]
        normals=a['NORMAL']
        _,group=np.unique(np.c_[ids,normals],axis=0,return_inverse=True)
        groups=group.ravel()[t]
        def fan(x):
            p,q,r=x[t].transpose(1,0,2)
            fn=unit(np.cross(q-p,r-p))
            total=np.zeros((groups.max()+1,3))
            for col in groups.T:np.add.at(total,col,fn)
            return unit(total[group.ravel()])
        old=fan(before)
        dest=fan(after)
        axis=np.cross(old,dest)
        angle=np.arctan2(norm(axis,axis=1),(old*dest).sum(1))
        take=angle>1e-6
        normals[take]=unit(Rotation.from_rotvec(unit(axis[take])*angle[take,None]).apply(normals[take]))
        put(g,pr['attributes']['NORMAL'],normals)
        put(g,pr['attributes']['POSITION'],after)

def build():
    assert sha(target)==sha(v4)==archive
    v=base.copy()
    arms(v)
    face(v)
    chest(v)
    g=Glb(v4)
    weights=support(v)
    levels=[]
    for l in range(4):
        vl,wl=v.copy(),weights.copy()
        seats(vl,wl,l)
        levels.append((vl,wl))
        np.savez(cache/f'level{l}.npz',v=vl,w=wl)
    move(g,levels)
    carrying(g)
    g.write(new)
    np.save(cache/'shape.npy',levels[0][0])
    print(new,sha(new),flush=True)
if __name__=='__main__':build()
