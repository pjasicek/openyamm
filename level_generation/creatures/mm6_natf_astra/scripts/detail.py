"""High mesh in the original rest and socket spaces. No UVs or image data."""
from geo import *
from anatomy import limb_fit,rib_fit,lengthen,lid_move
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.ndimage import map_coordinates
D=P/'work'
rng=np.random.default_rng(501)
field=rng.normal(size=(64,64,64))
def noise(v,span):
    return map_coordinates(field,v.T/span,mode='grid-wrap',order=1)

def skin():
    v,f,c=Mesh.load(D/'head.npz').p['Skin']       # body and face sculpt, the same source as the low skin
    v=limb_fit(v)
    rib_fit(v)
    v=v+lid_move(v)
    v,f=subdiv(v,tri(np.asarray(f)),1,.24)
    N=vnorm(v,f)
    x,y,z=v.T
    x=np.abs(x)
    front=ss(-.082,-.126,y)
    back=ss(.007,.041,y)
    # Paths and widths in mm. Fade the corners and the ends of fold lines.
    def stroke(points,width,height):
        p=spline(np.array(points)*.001,100)
        d,i=cKDTree(p).query(np.c_[x,z])
        return height*ss(width,0,1000*d)*np.maximum(0,np.sin(i*np.pi/(len(p)-1)))**.62
    def bulge(cx,cz,rx,rz):
        return np.exp(-((x-cx*.001)/(.001*rx))**2-((z-cz*.001)/(.001*rz))**2)
    # Linea alba, serratus, raised ridges above kneecap and shin.
    torso=-1.52*bulge(0,1094,5,61)-2.65*bulge(0,1045,7,5)
    for z0 in (1045,1090,1130):
        torso+=2.95*bulge(35,z0,31,20)
        torso+=stroke([(63,z0-18),(90,z0+4),(113,z0+12)],10,1.85)
    torso+=stroke([(84,1144),(73,1103),(74,1063),(90,1016)],8,-2.05)
    torso+=stroke([(18,1369),(93,1374),(197,1368)],13,3.8)
    spine=-3.6*bulge(0,1203,10,153)+2.25*bulge(33,1118,19,104)
    spine+=stroke([(88,1358),(60,1327),(73,1273),(111,1239)],12,-2.1)
    spine+=stroke([(58,1314),(126,1324),(159,1305)],33,4.7)
    leg=stroke([(117,731),(153,601),(163,488)],36,5)
    leg+=stroke([(115,661),(92,533),(106,464)],23,4)
    leg+=stroke([(110,426),(135,413),(162,426)],10,-1.45)
    leg+=stroke([(151,385),(158,306),(162,171)],9,2.1)
    arm=stroke([(190,1342),(222,1294),(257,1230)],32,4)
    arm+=stroke([(208,1232),(242,1162),(288,1082)],27,4.5)
    arm+=stroke([(319,1075),(333,1019),(385,928)],14,2)
    mm=front*torso+back*spine+ss(.002,-.059,y)*(leg+arm)
    mm+=.065*noise(v,.002)*ss(1.52,1.42,z)
    v=v+mm[:,None]*N*.001
    assert np.isfinite(v).all()
    return v,f

def subdiv(v,f,steps,bend):
    # Split the edges in the tangent planes, preserving authored ridges on thin parts.
    for j in range(steps):
        ab=np.stack((f,np.roll(f,-1,1)),axis=2).reshape(-1,2)
        a,b=np.sort(ab,axis=1).T
        code,remap=np.unique(a.astype('int64')*len(v)+b,return_inverse=True)
        a,b=code//len(v),code%len(v)
        mid=(v[a]+v[b])*.5
        if j<2 and bend:
            n=vnorm(v,f)
            for i in [a,b]:
                mid-=.5*bend*np.sum((mid-v[i])*n[i],axis=1)[:,None]*n[i]
        l,r,t=remap.reshape(-1,3).T+len(v)
        v=np.vstack((v,mid))
        a,b,c=f.T
        f=np.vstack([np.c_[a,l,t],np.c_[l,b,r],np.c_[t,r,c],np.c_[l,r,t]])
    return v,f

def curls(v,n):
    # Coils around small locks combed away from the crown. Each ridge curls in its own tangent plane.
    seeds=v[rng.choice(len(v),1800,replace=False)]
    tree=cKDTree(seeds)
    dist,k=tree.query(v,k=2)
    delta=v-seeds[k[:,0]]
    ref=un(np.cross(n,[.13,.21,1]))
    a=(ref*delta).sum(1)
    b=(np.cross(n,ref)*delta).sum(1)
    r=np.hypot(a,b)
    phi=np.arctan2(b,a)+k[:,0]*1.3
    coil=np.sin(1160*r+phi*2+.38*np.sin(3*phi)+noise(v,.005))
    crown=ss(.0,.009,dist[:,1]-dist[:,0])
    ridge=.85*coil+.42*np.sin(2170*r+4*phi)
    return .95+3.45*crown+ridge*ss(0,.002,dist[:,1]-dist[:,0])+.79*noise(v,.0038)

def islands(v,f):
    ed=edges(f)
    return connected_components(coo_matrix((np.ones(len(ed)),ed.T),shape=(len(v),len(v))),directed=False)

def vane(v,f):
    count,g=islands(v,f)
    mm=np.zeros(len(v))
    for j in range(count):
        ok=g==j
        a=v[ok]-v[ok].mean(0)
        _,frame=np.linalg.eigh(a.T@a)
        y,x,t=(a@frame).T
        if t[np.argmax(abs(t))]<0:t=-t
        x-=.002*np.sin(52*t+2*j)
        shaft=1.95*ss(.0042,.0002,abs(x))
        grain=1220*(t-.79*abs(x)-2.65*x*x)+1.4*np.sin(t*112)+.3*j
        barbs=(.41*np.sin(grain)+.19*np.sin(grain*.47)) *ss(0,.005,abs(x))
        mm[ok]=shaft+barbs+.21*noise(v[ok],.0035)
    return mm
def fur(v,f):
    """Shaggy fur: every strand is a bundle of hairs, with grooves of uneven depth that follow it and split near its point."""
    count,g=islands(v,f); mm=np.zeros(len(v))
    for j in range(count):
        ok=g==j; a=v[ok]-v[ok].mean(0); _,fr=np.linalg.eigh(a.T@a); y,x,t=(a@fr).T; w=max(abs(x).max(),1e-4); u=x/w+.18*np.sin(38*t+1.7*j)
        mm[ok]=1.35*np.sin(6.1*u+.9*j+1.2*np.sin(21*t))+.75*np.sin(13.7*u+2.3*j+14*t)+.38*np.sin(27*u-1.1*j+31*t)+.30*noise(v[ok],.004)
    return mm
def detail(name,v,f):
    b=name.split('.')[0]
    feather=b in ('HipFur','Cap','Cuff')
    steps=5 if b=='Hair' else 4 if feather or b in ('Loin','Panel','Hide','Green','Tan','Plate') else 3 if b in ('Waist','Strap','Band','Grip','Ivory','HipCord','Collar') else 2
    bend=.59 if b in ('Rim','HipCord','Legging','Waist','Necklace','Ring','Strap','Grip','Edging','Hair') else .24 if b in ('Plate','Panel','Loin') else .08
    v,f=subdiv(v,tri(f),steps,bend)
    # Round off the shoulders of the quills and soften the tooling on the moulded plate.
    if feather: return v,f          # their relief comes with their pictures (plume_paint.py); a smoothed sculpt shrank away from the edges
    if b=='Plate':
        v=smooth(v,edges(f),20,.52)
    n=vnorm(v,f)
    x,y,z=v.T
    grain=noise(v,.005)
    mm=.09*grain
    if b=='Hair':
        mm=curls(v,n)
    elif b=='HipFur':
        mm=fur(v,f) if name=='HipFur' else 1.6*np.sin(260*np.arctan2(x,-(y+.041))/6+30*z)+.6*noise(v,.004)
    elif feather:
        mm=vane(v,f)
    elif b=='Loin':
        fold=90*x+.4*np.sin(28*z)+5*z
        tuck=np.exp(-((z-.838)/.12)**2)
        droop=np.sin(84*z+140*x*x-14*x)
        v[:,1]+=.0034*np.sin(fold)+.0023*tuck*droop
        mm+=.43*ss(.006,.001,abs(abs(x)-(.051+.037*(.92-z))))
    elif b=='Panel':
        mm+=1.45*np.sin(87*y+6*z)+.92*np.sin(117*z+26*y+39*y*y)
    elif b in ('Hide','Tan','Green'):
        # Hide pulled from the spine out to the leaf edges, compressed round the bindings.
        edge=x-.108+.049*(y+.213)/.735
        t=np.clip(abs(edge)/.17,0,1)
        mm+=.55*np.sin(139*y+43*t+noise(v,.024))*t**2+.46*noise(v,.009)+.21*noise(v,.003)
        mm-=.9*np.exp(-((abs(edge)-.019)/.0038)**2)
    elif b=='Plate':
        if name=='Plate': return v,f
        mm+=.075*noise(v,.015)
        if name.endswith('.Back'):
            mm+=.68*np.sin(157*z+12*x+4*np.sin(y*31))+.32*noise(v,.011)
    elif b in ('Waist','HipCord','Legging'):
        mm+=.39*np.sin(440*x+488*y+298*z)
    elif b in ('Band','Grip','Strap'):
        mm+=.38*noise(v,.009)
    elif b in ('Eye','Iris','Pupil'):
        return v,f
    return v+np.clip(mm,-2,6)[:,None]*n*.001,f

if __name__=='__main__':
    with (P/'review/claude/gates/sculpt.txt').open('w') as log:
        for path in ('low','blade','shield'):
            m=Mesh.load(D/(path+'.npz'))
            out=Mesh()
            for name,(v,f,c) in m.p.items():
                a,t=skin() if name=='Skin' else detail(name,v,f)
                assert np.isfinite(a).all() and t.min()>=0 and t.max()<len(a)
                assert len(t)>len(f)
                if path=="low": lengthen(a,name)
                out.add(name,a.astype('f4'),t,c)
                print(path,name,len(t),file=log,flush=True)
            out.save(D/('detail_'+path+'.npz'))
            print('total',path,sum(len(x[1]) for x in out.p.values()),file=log,flush=True)
