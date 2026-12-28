"""Claude round: new skirt with torn hem, sleeve ends, frayed lips, rope and hair for all eight meshes of the Wight; skull, hands, chest, cowl and sleeves stay Astra's.
Writes work/claude/mesh{0..7}.npz: v (m), f, m (labels), j, w (4 influences), uv (own coordinates of the piece), map (which cut map), n (normals).
Label scheme stays readable for Astra's probes: Skirt Lining LTails RTails Belt Knot Ends Hair Underhair; new: Under (back of the hem), LFray RFray, Tuft."""
import sys
from pathlib import Path
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path(__file__).resolve().parents[1]/'scripts')]
import numpy as np
from scipy.interpolate import PchipInterpolator,CubicSpline
import cuts
from bvh import Tree,vnorm
P=Path(__file__).resolve().parents[1];W=P/'work';OUT=W/'claude';OUT.mkdir(exist_ok=True)
A=np.array;pi=np.pi
near0=dict(np.load(W/'Wight0.npz'));names=[str(x) for x in np.load(W/'surface0.npz')['names']];NB=len(names);ix=names.index
def ss(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
def unit(x):return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
H=[0,180,405,670,900,1040]
def skirt_w(v):
    """Astra's rails (shape.py skirt()): five rows of joints, front and back"""
    x,y,z=1000*v.T;hollow=np.sin(pi*np.minimum(z/1040,1).clip(0))**2*np.clip(-y/110,0,1);lift=34*np.exp(-((abs(x)-78)/46)**2)*hollow;t=np.clip(.5+(y+lift)/980,0,1);w=np.zeros((len(v),NB))
    for j,hat in enumerate(np.eye(6)):
        g=np.interp(z,H,hat)
        if j==5:w[:,ix('B_Pelvis')]+=g
        else:w[:,ix(f'Skirt{j}0')]+=g*(1-t);w[:,ix(f'Skirt{j}1')]+=g*t
    return w
# ---------------------------------------------------------------- skirt
ROW=A([3,14,34,78,140,221,330,500,700,900,1037,1070.]) # height of the rows in the bind pose, mm
RX=A([548,484,420,356,308,265,227,205,192,183,152,141.]);RY=A([352,332,306,268,238,210,180,158,151,147,128,111.]);DEP=A([24,34,41,42,38,33,27,20,14,10,6,3.])
fx,fy,fd=[PchipInterpolator(np.arange(12.),q) for q in (RX,RY,DEP)];fz=PchipInterpolator(np.arange(12.),ROW)
FAR=A([.98,2.62,4.61])
# folds one by one: angle, half width (rad), height, starts at, ends at (m), lean (rad per m). No two alike; few reach the rope, some run out before the hem
FOLD=[(.10,.135,1.0,1.02,0,.05),(.52,.10,.75,.62,0,-.10),(.93,.19,1.35,.86,0,.12),(1.42,.12,.7,1.00,.34,.04),(1.62,.15,1.15,.50,0,-.06),(2.12,.20,1.45,.95,0,.10),(2.66,.11,.8,.44,0,.05),(2.98,.15,1.05,1.03,.16,-.12),
      (3.42,.13,1.1,.70,0,.08),(3.88,.21,1.5,.90,0,-.08),(4.40,.11,.7,.58,0,.03),(4.72,.16,1.2,1.01,0,.10),(5.18,.12,.75,.40,0,-.05),(5.52,.19,1.3,.80,0,-.10),(5.98,.11,.7,1.02,.45,.02)]
def folds(a,z):
    w=np.zeros(np.broadcast(a,z).shape)
    for c,wd,h,top,bot,lean in FOLD:x=np.angle(np.exp(1j*(a-c-lean*(top-z))))/(wd*(1+.35*ss(.7,.0,z)));w=w+h*ss(top+.01,top-.24,z)*(1 if bot==0 else ss(bot-.10,bot+.12,z))*(np.exp(-x**2)-.42*np.exp(-((x-1.45)/.75)**2)-.30*np.exp(-((x+1.5)/.8)**2))
    return w
def skirt_pt(a,r):
    """a = angle (0 = front, his left side at 90 degrees), r = row number, may lie between two rows"""
    a,r=np.broadcast_arrays(np.asarray(a,float),np.asarray(r,float));z=fz(r);t=z/1040;d=fd(r)
    low=ss(5.5,1.,r);wave=d*(1.02*folds(a,z/1000)-.12+.16*np.sin(5*a-2*t)+.10*np.cos(18*a+2*t)*(1-.6*low))
    reach=1+low*(.05*np.sin(5*a+2)+.035*np.cos(9*a)+.13*sum(np.exp(-((np.angle(np.exp(1j*(a-c))))/.17)**2) for c in FAR)-.035)
    b=a+.035*np.sin(5*a+3*t);curl=low*(9*np.clip(folds(a,z/1000),0,1.4)+5*(1+np.sin(5*a+1)))*ss(-.2,1.4,r)+(1-low)*np.minimum(18,(1070-z)*.2)*np.sin(3*a+5*t)*ss(11,9,r)
    # the outermost cloth lies on the floor in low ripples
    curl=curl+ss(1.3,0,r)*(2.5*(1+np.sin(31*a)))
    return np.stack([(fx(r)*reach+wave)*np.sin(b),-(fy(r)*reach+wave)*np.cos(b),np.maximum(z+curl,2.)],-1)/1000
def skirt_fine():
    a=np.arange(720)*2*pi/720;r=np.linspace(0,11,111);q=skirt_pt(a[None],r[:,None]);return a,r,q
_a,_r,_q=skirt_fine();_arc=np.r_[np.zeros((1,720)),np.cumsum(np.linalg.norm(np.diff(_q,axis=0),axis=2),0)]
def arc(a,r):
    from scipy.ndimage import map_coordinates
    return map_coordinates(np.c_[_arc,_arc[:,:1]],[np.asarray(r,float)*10,(np.asarray(a,float)%(2*pi))/(2*pi)*720],order=1)
def smooth_pt(a,r,width):
    """mean over a column's own width, so that a coarse level neither jumps between folds nor beats with them"""
    if width<.12:return skirt_pt(a,r)
    o=np.linspace(-.5,.5,9)*width;return np.mean([skirt_pt(np.asarray(a)+k,r) for k in o],0)
EDGE=cuts.hem_edge()
def grid_faces(m,n,closed=False):
    f=[]
    for i in range(m-1):
        for j in range(n-1):
            a,b,c,d=i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j;f+=[(a,b,c),(a,c,d)] if (i+j)%2 else [(a,b,d),(b,c,d)]
    return A(f)
class Mesh:
    def __init__(s):s.p=[]
    def add(s,label,v,f,w,uv=None,mp='',flip=None):
        v=np.asarray(v,float);f=np.asarray(f,int)
        if flip is not None:  # turn the faces so that they look along `flip` (a function of the face centre)
            n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);k=(n*flip(v[f].mean(1))).sum(1)<0;f=f.copy();f[k]=f[k][:,::-1]
        if label in ('Skirt','Under','Lining','Belt','Knot'):from drape import slim;v=slim(v)
        s.p.append((label,v,f,np.asarray(w,float),np.zeros((len(v),2)) if uv is None else np.asarray(uv,float),mp))
    def join(s):
        off=0;V=[];F=[];M=[];Wt=[];U=[];MP=[]
        for l,v,f,w,uv,mp in s.p:V.append(v);F.append(f+off);off+=len(v);M+= [l]*len(f);Wt.append(w);U.append(uv);MP+=[mp]*len(f)
        w=np.vstack(Wt);j=np.argsort(-w,axis=1)[:,:4];q=np.take_along_axis(w,j,1);q/=q.sum(1,keepdims=True)
        return np.vstack(V),np.vstack(F),A(M),j,q,np.vstack(U),A(MP)
radial=lambda c:c*[1,1,0]
def twin(v,f,d):
    n=vnorm(v,f);return v-n*d,f[:,::-1]
JOIN=True   # tube and shell share their edge: no light line inside the raised hem
FOOT=3.6   # row of the robe where the funnel between shell and robe ends: above the deep cuts, so that nothing smooth closes the torn hem (final review, R3-1; was .35, on the floor)
def skirt(M,cols,rows,under,inner,solid=False):
    n=cols;a=np.arange(n+1)*2*pi/n;r=A(rows,float);g=np.repeat(r[:,None],n+1,1)
    if solid:   # no alpha there: the outline itself is torn
        e=np.interp((a%(2*pi))/(2*pi)*len(EDGE),np.arange(len(EDGE)),EDGE);want=np.where(np.arange(n+1)%2==0,np.minimum(e,.075),np.maximum(e,.13));want[-1]=want[0]
        for k in range(n+1):g[0,k]=np.interp(want[k],arc(np.full(111,a[k]),_r),_r);g[1,k]=max(g[1,k],g[0,k]+.45)
    q=smooth_pt(a[None],g,2*pi/n);q[:,-1]=q[:,0];uv=np.stack([np.broadcast_to(a/(2*pi),g.shape),1-arc(np.broadcast_to(a,g.shape),g)/cuts.HEM_H],-1).reshape(-1,2);v=q.reshape(-1,3);f=grid_faces(len(r),n+1)
    out=lambda c:np.c_[c[:,:2],np.where(c[:,2]<.09,.25,0)]
    M.add('Skirt',v,f,skirt_w(v),uv,'hem',out)
    if under>1:
        k=under*(n+1);vv=v[:k];ff=M.p[-1][2];ff=ff[(ff<k).all(1)];nn=vnorm(v,M.p[-1][2]);x=vv-nn[:k]*.0035;x[:,2]=np.maximum(x[:,2],.0012);M.add('Under',x,ff[:,::-1],skirt_w(vv),uv[:k],'hem')
    # inner shell: closes the robe behind holes and slits, dark, always inside the troughs
    m,hz=inner;b=np.arange(m+1)*2*pi/m;rr=[]
    for h in hz:
        lvl=np.interp(h,fz(_r),_r);p=skirt_pt(b[:,None]+np.linspace(-.6,.6,13)[None]*2*pi/m,lvl);rad=np.hypot(p[...,0]/fx(lvl),p[...,1]/fy(lvl)).min(1)
        scale=(rad*1000-(.055 if h<60 else .068 if h<170 else .045))*(.90 if h<60 else 1);rr.append(np.stack([fx(lvl)*scale*np.sin(b),-fy(lvl)*scale*np.cos(b),np.full(m+1,float(h))],-1)/1000)
    rr=A(rr);rr[:,-1]=rr[:,0];q=rr.reshape(-1,3);u=np.stack(np.meshgrid(b/(2*pi),A(hz)/1000,indexing='xy'),-1).reshape(-1,2)
    q=q.copy();q[:,:2]-=.005*unit(q[:,:2])*np.interp(q[:,2],[.06,.13,.62,.75],[0,1,1,0])[:,None]   # clear of the robe where it lies flat on it in the corpse
    M.add('Lining',q,grid_faces(len(hz),m+1),skirt_w(q),u,'',radial)
    if m>20 or under>1:   # from the foot of the shell out to the robe: lies on the floor, but in the corpse one looked between robe and shell into black
        # its outer edge has the hem's own corners, 6 mm in: as a plain ring it kept to the troughs and every outward fold stayed open
        e=smooth_pt(a[None],np.full((1,n+1),FOOT),2*pi/n)[0];e[-1]=e[0];e[:,:2]-=(.006 if m>20 else .010)*unit(e[:,:2]);x=np.vstack([rr[0],e]);g_=[];i_=k_=0
        while i_<m or k_<n:
            if k_>=n or (i_<m and b[i_+1]<=a[k_+1]+1e-9):g_.append((i_,i_+1,m+1+k_));i_+=1
            else:g_.append((i_,m+1+k_+1,m+1+k_));k_+=1
        M.add('Lining',x,A(g_,int),skirt_w(x),np.r_[u[:m+1],np.c_[a/(2*pi),np.full(n+1,.05)]],'',lambda c:np.tile([0,0,-1.],(len(c),1)))
        y_=x+[0,0,.0015]
        if m>20:M.add('Lining',y_,A(g_,int),skirt_w(x),np.r_[u[:m+1],np.c_[a/(2*pi),np.full(n+1,.05)]],'',lambda c:np.tile([0,0,1.],(len(c),1)))   # and its back: pressed flat in the corpse single triangles of it turn over
    # a hollow, not a lid: the inner side of the shell up to its third ring, closed there by a dome
    k=min(2,len(hz)-1) if m>20 else 0;c=rr[k,:-1]*([.985,.985,1] if m>20 or under<=1 else 1)
    if k:o=q[:(k+1)*(m+1)]*[.985,.985,1];o[:m+1]=rr[0] if JOIN else o[:m+1];M.add('Lining',o,grid_faces(k+1,m+1),skirt_w(o),u[:len(o)]*[1,1],'',lambda x:-radial(x))
    top=np.vstack([c,c.mean(0)*[1,1,0]+[0,0,c[0,2]+.18]]);M.add('Lining',top,[(i,(i+1)%m,m) for i in range(m)],skirt_w(top),np.zeros((m+1,2)),'',lambda c:np.tile([0,0,-1.],(len(c),1)))
# ---------------------------------------------------------------- sleeves
def lip(side):
    b=np.unique(near0['f'][near0['m']==side+'Cuff']).reshape(-1,18);return near0['v'][b],near0['w'][b]
def periodic(v,w,k):
    n=len(v);k=np.asarray(k)%n;i=np.floor(k).astype(int);t=(k-i)[:,None]
    c=lambda x:CubicSpline(np.arange(n+1),np.vstack([x,x[:1]]),bc_type='periodic')(k)
    return c(v),w[i]*(1-t)+w[(i+1)%n]*t
SLANT=dict(L=(.04,-.005),R=(.012,.135))   # how far a tail leans outwards and back at .30 m (x outwards)
def tail_dir(side):q=np.array([(1 if side=='L' else -1)*SLANT[side][0],SLANT[side][1],-.30]);return q/np.linalg.norm(q)
def curtain(M,side,cols,rows,back=True,solid=False):
    rv,rw=lip(side);L=rv[-1];s=1 if side=='L' else -1
    # ring order: angle a = i*20 degrees, sin(a)=1 is the lowest point (i=4.5)
    u=np.linspace(0,1,cols);k=4.5+(u-.5)*2*2.1;p,w=periodic(L,rw[-1],k);up,_=periodic(rv[-2],rw[-1],k);mid=L.mean(0);inward=unit((mid-p)*[1,.25,0]);wid=cuts.CUR_W;p=p+unit(up-p)*.010+inward*.0045
    prof=cuts.CUR_H-cuts.curtain_edge(side);uu=u if s>0 else u
    drop=A(rows,float);Q=[];Wt=[];UV=[];sh=ix('Shreds'+side);low=L[:,2].min()
    for d in drop:
        q=p.copy();dd=np.full(cols,d)
        if solid:dd=np.minimum(dd,np.interp(uu,np.linspace(0,1,len(prof)),prof))
        g=dd/.30;q[:,0]=mid[0]+(p[:,0]-mid[0])*(1+(.05 if s>0 else .0)*g)+s*SLANT[side][0]*g;q[:,1]=p[:,1]+(p[:,1].min()*.55+p[:,1].max()*.45-p[:,1])*.55*g+SLANT[side][1]*g+.007*np.sin(9*u*pi+4*g+s)*ss(0,.4,g);q[:,2]=p[:,2]-dd
        free=np.clip(dd/.16,0,1)**.8;x=w*(1-free[:,None]);x[:,sh]+=free;Q.append(q);Wt.append(x);UV.append(np.c_[uu,np.where(solid,0,dd)/cuts.CUR_H])
    v=np.vstack(Q);f=grid_faces(len(drop),cols);away=lambda c:np.tile([0,1.,0],(len(c),1))+ (c-mid)*[3,0,0]
    # the outer side looks away from the body's forearm, i.e. the way the cuff's outside looks there
    out,_=periodic(rv[-2]-rv[-2].mean(0),rw[-1],k);o=out.mean(0)*[1,1,0];M.add(side+'Tails',v,f,np.vstack(Wt),np.vstack(UV),'' if solid else 'curtain'+side,lambda c:np.tile([0,1.,0],(len(c),1)))
    if back:
        fo=M.p[-1][2];x,ff=twin(v,fo,.0016);M.add(side+'Tails',x,ff,np.vstack(Wt),np.vstack(UV),'' if solid else 'curtain'+side)
def fray(M,side,n):
    rv,rw=lip(side);k=np.arange(n+1)*18/n;p,w=periodic(rv[-1],rw[-1],k);q,_=periodic(rv[-2],rw[-2],k);d=unit(p-q);c=rv[-1].mean(0);inw=unit((c-p)-((c-p)*d).sum(1,keepdims=True)*d);a=p-d*.004+inw*.0012;b=p+d*(cuts.FR_H-.004)+inw*.003;v=np.vstack([a,b]);f=grid_faces(2,n+1)
    u=np.r_[np.c_[np.linspace(0,1,n+1),np.zeros(n+1)],np.c_[np.linspace(0,1,n+1),np.ones(n+1)]];ww=np.vstack([w,w]);M.add(side+'Fray',v,f,ww,u,'fray',lambda x:x-c);x,ff=twin(v,M.p[-1][2],.0015);M.add(side+'Fray',x,ff,ww,u,'fray')
def vee(M,base,times=1):
    """short torn threads along the edge of the neckline, lying on the skin"""
    q=np.load(OUT/'drape0.npz');c,d,n=q['ring'];w=q['rw'];k=len(c)
    if times>1:
        i=np.arange(k*times)/times;e=np.floor(i).astype(int);t=(i-e)[:,None];mix=lambda x:x[e]*(1-t)+x[(e+1)%k]*t;c,d,n,w=mix(c),unit(mix(d)),unit(mix(n)),mix(w);k=len(c)
    sk=Tree(base[0],base[1][np.isin(base[2],['Throat','Skull'])]);a=c-n*.0016+d*.003;b=c-d*.014-n*.002;_,_,p,_,m=sk.near(b,.1);b=p+unit(m)*.0020;i=np.r_[np.arange(k),0];L=np.r_[0,np.cumsum(np.linalg.norm(c[i[1:]]-c[i[:-1]],axis=1))];L*=round(L[-1]/cuts.FR_W*2)/2/L[-1]
    v=np.vstack([a[i],b[i]]);uv=np.r_[np.c_[L,np.full(k+1,.46)],np.c_[L,np.ones(k+1)]];f=grid_faces(2,k+1);x=v[f];nn=np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])
    if (nn*np.vstack([n[i],n[i]])[f[:,0]]).sum()<0:f=f[:,::-1]
    M.add('VFray',v,f,np.vstack([w[i],w[i]]),uv,'fray')
# ---------------------------------------------------------------- rope
def tube(path,r,sides,ref=A([0,0,1.]),close=False,caps=True):
    p=A(path,float);n=len(p);t=unit(np.roll(p,-1,0)-np.roll(p,1,0) if close else np.gradient(p,axis=0));V=[];u=None
    for c,d,s in zip(p,t,np.broadcast_to(r,n)):
        u=unit(np.cross(d,ref) if u is None or close else u-d*(u@d));w=np.cross(d,u);V.append([c+s*(np.cos(a)*u+np.sin(a)*w) for a in np.arange(sides+1)*2*pi/sides])
    V=A(V)
    if close:V=np.concatenate([V,V[:1]])
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(V.mean(1),axis=0),axis=1))];uv=np.stack(np.meshgrid(np.arange(sides+1)/sides,L,indexing='xy'),-1).reshape(-1,2);v=V.reshape(-1,3);f=grid_faces(len(V),sides+1)
    n0=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ctr=np.repeat(V[:,:-1].mean(1),sides+1,0)
    if ((n0*(v[f].mean(1)-ctr[f].mean(1))).sum(1)).sum()<0:f=f[:,::-1]
    if caps and not close:
        e=(len(V)-1)*(sides+1);f=np.vstack([f,[(0,i+1,i) for i in range(1,sides-1)],[(e,e+i,e+i+1) for i in range(1,sides-1)]])
        for k in range(len(f)-2*(sides-2),len(f)):
            c=np.cross(v[f[k,1]]-v[f[k,0]],v[f[k,2]]-v[f[k,0]]);side_=-1 if f[k].max()<sides+1 else 1
            if c@t[0 if side_<0 else -1]*side_<0:f[k]=f[k,::-1]
    return v,f,uv
def bone_w(n,**k):
    w=np.zeros((n,NB))
    for b,x in k.items():w[:,ix(b)]=x
    return w
def dense(path,n):
    p=A(path,float);k=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))];return CubicSpline(k,p)(np.linspace(0,k[-1],n))
END={'R':[(-3,-152,1030),(-9,-164,1008),(-14,-181,950),(-17,-190,890),(-19,-197,838),(-20,-201,803)],'L':[(13,-152,1031),(26,-164,1010),(37,-178,968),(40,-186,928),(41,-191,892),(42,-194,866)]}
def rope(M,seg,sides,ends,knot,tufts,flat=False):
    a=np.arange(seg)*2*pi/seg;f_=np.maximum(np.cos(a),0);p=np.c_[(160+1.5*np.sin(5*a))*np.sin(a),-(137+1.5*np.cos(4*a))*np.cos(a),1043+6*np.sin(a)-7*f_**4+1.5*np.sin(3*a+1)]/1000
    v,f,uv=tube(p,.0082,sides,close=True);M.add('Belt',v,f,bone_w(len(v),B_Pelvis=1),uv,'rope')
    if knot:
        # reef knot: two bights that hook into each other, and one turn round both
        for K in ([(-30,-141,1039),(-16,-150,1044),(-1,-158,1048),(12,-161,1043),(15,-160,1033),(6,-157,1026),(-6,-152,1023)],[(36,-140,1040),(24,-149,1035),(10,-153,1031),(-3,-157,1034),(-8,-160,1042),(1,-155,1051),(14,-150,1054),(27,-146,1048)]):
            v,f,uv=tube(dense(K,knot[0])/1000,.0078,knot[1]);M.add('Knot',v,f,bone_w(len(v),B_Pelvis=1),uv,'rope')
        if knot[0]>6:
            a=np.arange(8)*2*pi/8;c=np.c_[4+3*np.sin(a),-151-14.5*np.cos(a),1038+19*np.sin(a)]/1000;v,f,uv=tube(c,.0072,5,A([1.,0,0]),True);M.add('Knot',v,f,bone_w(len(v),B_Pelvis=1),uv,'rope')
    for side,q in END.items():
        c=dense(q,ends[0])/1000;r=np.interp(np.linspace(0,1,len(c)),[0,.08,.9,1],[.0072,.0070,.0068,.0085]);v,f,uv=tube(c,r,ends[1],A([1.,0,0]));z=(1.040-v[:,2])/.05;k=np.clip(z,0,1)
        w=bone_w(len(v));w[:,ix('FrontCord'+side)]=1;M.add('Ends',v,f,w,uv,'rope')
        if tufts:
            e=c[-1];d=unit(c[-1]-c[-2])
            for th in (0,pi/2):
                x=A([np.cos(th),np.sin(th)*.8,0]);v=A([e-x*.012-d*.006,e+x*.012-d*.006,e+x*.016+d*.040,e-x*.016+d*.040]);u=A([[0,0],[1,0],[1,1],[0,1.]]);w=np.zeros((4,NB));w[:,ix('FrontCord'+side)]=1;f=A([[0,1,2],[0,2,3]]);M.add('Tuft',v,f,w,u,'tuft');nn=np.cross(v[1]-v[0],v[2]-v[0]);nn/=np.linalg.norm(nn);M.add('Tuft',v-nn*.0006,f[:,::-1],w,u,'tuft')
# ---------------------------------------------------------------- hair
# side line (behind the ear, down to the back) and back line of the sheet, one row each, metres
SX=A([.078,.087,.093,.099,.104,.105,.104,.103,.099,.090,.077,.061,.042]);SY=A([-.026,.004,.020,.027,.029,.030,.036,.050,.076,.103,.126,.143,.152]);SZ=A([1.712,1.690,1.655,1.627,1.595,1.560,1.525,1.488,1.450,1.411,1.372,1.334,1.300])
BY=A([-.026,.032,.070,.084,.083,.082,.088,.102,.122,.141,.149,.153,.154]);BZ=A([1.775,1.757,1.722,1.678,1.630,1.584,1.541,1.498,1.456,1.413,1.372,1.332,1.294])
_k=np.arange(13.);sx,sy,sz,by,bz=[PchipInterpolator(_k,q) for q in (SX,SY,SZ,BY,BZ)]
def sheet_pt(u,r):
    u,r=np.broadcast_arrays(np.asarray(u,float),np.asarray(r,float));c=np.cos(u*pi/2).clip(0);s=np.sin(u*pi/2);top=ss(2.5,0,r);y=sy(r)+(by(r)-sy(r))*c**(.85+.0*top);z=sz(r)+(bz(r)-sz(r))*c**(.75+.25*(1-top));return np.stack([sx(r)*s,y,z],-1)
def hair_w(v):
    """head turn and nape bend spread over crown, nape, collar and back"""
    t=np.clip((1.690-v[:,2])/.30,0,1);t=np.where(v[:,2]>1.60,t*.75,t);a=np.clip(t,0,1)**1.35;w=np.zeros((len(v),NB))
    for b,q in zip(('LockCrown','LockNape','LockCollar','Lock'),((1-a)**3,3*a*(1-a)**2,3*a*a*(1-a),a**3)):w[:,ix(b)]=q
    return w
class Push:
    """keeps hair outside skull, neck and cowl"""
    def __init__(s,base):
        from drape import is_band
        v,f,m=base[0],base[1],base[2];k=np.isin(m,['Skull','Ear','Wrap','Throat']);c=v[f].mean(1);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);k&=~((m=='Wrap')&(c[:,2]>1.24)&(((n*(c-[0,-.035,0])*[1,1,0]).sum(1)<0)|is_band(v,f)));s.t=Tree(v,f[k])   # not the inner layer of the collar: it pushed the hair into the cloth
    def __call__(s,q,gap):
        q=q.copy();sh=q.shape;x=q.reshape(-1,3)
        for i in range(7):
            d,_,p,_,n=s.t.near(x,.2);sd=np.where(((x-p)*n).sum(1)<0,-d,d);G=np.broadcast_to(gap,sh[:-1]).ravel();k=(sd<G)&(d<.06);x[k]+=(unit(n)*(G-sd)[:,None])[k]
        return x.reshape(sh)
# flat strips beside the jaw: place across from the outer edge (0) to the neck (1), width there, rows from to, forward, column of the map
BESIDE=[(.22,.032,2.7,7.3,.002,.21),(.42,.036,2.9,7.7,.000,.37),(.64,.030,3.1,6.9,.003,.55),(.84,.030,3.3,7.2,.001,.72)]
NECKHOLD=False
NAPE=.012   # how far forward the hair beside the neck reaches (m): the front two thirds of the neck stay bare from the side
TAIL_=7.4   # row from which the map tears the hair
def hair(M,base,sheet,locks,inner,clumps,alpha=True):
    push=Push(base);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(sheet_pt(0,np.linspace(0,12,121)),axis=0),axis=1))]
    def lay(u,r,lift,gap):
        gap=np.interp(np.asarray(r,float),[0,1.5,6,7.5,12],[.0015,.0035,.004,.0065,.0065])+(gap-.004);q=sheet_pt(u,r);h=1e-3;nrm=np.cross(sheet_pt(u+h,r)-sheet_pt(u-h,r),sheet_pt(u,np.minimum(r+h,12))-sheet_pt(u,np.maximum(r-h,0)));nrm=unit(nrm);nrm*=np.where((nrm*[0,1,.4]).sum(-1,keepdims=True)<0,-1,1);return push(q+nrm*np.asarray(lift)[...,None],gap)
    back=lambda c:np.c_[c[:,0]*2,np.full(len(c),1.),np.full(len(c),.2)]
    # the body of the hair: closed, thick, lies on skull and neck. Columns beyond the side line turn in to the neck
    n,rows=sheet;u=np.linspace(-1,1,n);r=A(rows,float);U,R=np.meshgrid(u,r);v=lay(U,R,np.zeros_like(U),.004)
    for _ in range(6):   # no step where the hair comes from the nape onto the collar
        q=v.copy();q[1:-1]=.5*v[1:-1]+.25*(v[2:]+v[:-2]);k=(ss(4.5,5.5,r)*ss(10.5,9.,r))[:,None,None];v=v*(1-k)+q*k
    v=push(v,np.interp(R,[0,1.5,6,12],[.0015,.0035,.004,.0055]))
    # hairline: behind the crown, and no step there: the first rows and the side edge above the ear run into the skull
    bone=Tree(base[0],base[1][base[2]=='Skull']);_,_,q,_,nb=bone.near(v.reshape(-1,3),.3);q=(q-.0012*unit(nb)).reshape(v.shape);t=np.maximum(ss(r[0]+1.5,r[0],R),ss(.70,1.,abs(U))*ss(4.2,2.8,R))[...,None];v=v*(1-t)+q*t
    def close(s):
        e=v[:,0 if s<0 else -1];z=e[:,2];on=ss(2.2,3.6,r)[:,None];low=ss(6.6,7.8,r)[:,None]
        t=np.c_[np.full(len(r),s*.030),np.full(len(r),NAPE),z];c1=e*.42+t*.58+[0,-.003,0];c2=e*.16+t*.84                          # beside the neck
        a1=e+np.c_[np.full(len(r),-s*.010),np.full(len(r),.0),np.full(len(r),0)];a2=a1*[.8,1,1]                          # on the skull: under the skin
        b1=e*[.86,1,1]+[0,-.012,-.010];b2=b1*[.6,1,1]                                                                    # on the back: under the edge
        return [x*(1-on)*(1-low)+y*on*(1-low)+w*low for x,y,w in ((a1,c1,b1),(a2,c2,b2))]
    l1,l2=close(-1);r1,r2=close(1);v=np.stack([l2,l1]+[v[:,k] for k in range(n)]+[r1,r2],1);nc=n+4;uu=np.r_[-1.36,-1.18,u,1.18,1.36];uv=np.stack([np.broadcast_to((uu+1.36)/2.72,(len(r),nc)),np.broadcast_to((np.interp(r,np.linspace(0,12,121),L)/cuts.HAIR_H)[:,None],(len(r),nc))],-1).reshape(-1,2)
    v=v.reshape(-1,3);f=grid_faces(len(r),nc);c=v[f].mean(1);nn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);
    if (nn[:,1]).sum()<0:f=f[:,::-1]
    rr=np.repeat(r,nc);cc=np.tile(np.arange(nc),len(r));f=f[~((rr[f].max(1)<=3.)&((cc[f].min(1)<1)|(cc[f].max(1)>nc-2)))];W_=hair_w(v)
    # the strips that close the body beside the neck sit in the neck, so they move with its skin; with the hair's weights one stood on the throat of the corpse
    from scipy.spatial import cKDTree
    sk=np.unique(base[1][np.isin(base[2],['Throat','Skull'])]);k=((cc==0)|(cc==nc-1))&(rr>=2.6)&(rr<=7.6)&NECKHOLD;W_[k]=base[3][sk[cKDTree(base[0][sk]).query(v[k])[1]]]
    tuv=np.c_[np.tile(np.r_[0,.0,(u+1)/2,1,1.],len(r)),np.repeat(np.interp(r,np.linspace(0,12,121),L)/L[-1],nc)];tail=(rr[f]>=TAIL_).all(1) if alpha else np.zeros(len(f),bool);M.add('Hair',v,f[~tail],W_,uv,'strand')
    if tail.any():M.add('Hair',v,f[tail],W_,tuv,'tail')
    # thin flat strips that hang beside the jaw in front of the closed body, ends torn by the map
    if clumps:
        seg,cs=clumps
        for s in (-1,1):
            for i,(a_,wd,r0,r1,fw,col) in enumerate(BESIDE):
                a_=np.clip(a_+(.05 if s>0 else -.02)*((i%3)-1),0,1);r1=r1-(.5 if (i+(s>0))%2 else 0);t=np.linspace(0,1,seg);rw=r0+(r1-r0)*t;e=lay(np.full(seg,float(s)),rw,np.zeros(seg),.004);T=np.c_[np.full(seg,s*.036),np.full(seg,NAPE),e[:,2]];ac=unit((T-e)*[1,1,0]);L_=np.linalg.norm((T-e)*[1,1,0],axis=1)
                c0=e+ac*(L_*a_)[:,None]+np.c_[np.zeros(seg),-(.004*np.sin(pi*np.clip(a_,.12,.88))+fw)*ss(-.05,.25,t),np.zeros(seg)];half=wd/2*np.interp(t,[0,.2,1],[.55,1,.85]);V=np.stack([c0+ac*(half*c)[:,None]+[0,-.0035*(1-c*c),0] for c in np.linspace(-1,1,cs)],1);V=push(V,.0045+.0004*i)
                C,Tm=np.meshgrid(np.linspace(-1,1,cs),t);ruv=np.c_[(col+C.ravel()*wd/.36*.5*s),Tm.ravel()*(.98 if i%2 else .90)];M.add('Hair',V.reshape(-1,3),grid_faces(seg,cs),hair_w(V.reshape(-1,3)),ruv,'locks' if alpha else '',lambda c:np.tile([0,-1.,0],(len(c),1)))
                x,ff=twin(V.reshape(-1,3),M.p[-1][2],.0006);M.add('Hair',x,ff,hair_w(V.reshape(-1,3)),ruv,'locks' if alpha else '')
    if inner:
        k=(rr[f]>=inner).all(1);x,ff=twin(v,f,.0020);M.add('Underhair',x,ff[k&~tail],W_,uv,'')
        if tail.any():M.add('Underhair',x,ff[k&tail],W_,tuv,'tail')
    for i,(uc,wd,r0,r1,lift,drift,seg,cs) in enumerate(locks):
        r0=max(r0,rows[0]+.35)
        t=np.linspace(0,1,seg);c=np.linspace(-1,1,cs);T,C=np.meshgrid(t,c,indexing='ij');R=r0+(r1-r0)*T;half=wd/2*(1-.25*T);U=uc+drift*T**2+C*half;U=U-np.maximum(0,U.max(1,keepdims=True)-1)-np.minimum(0,U.min(1,keepdims=True)+1)   # past the side line the sheet runs back on itself and the lock folded over
        lf=.55*lift*ss(0,.42,T)*(1-.45*T)+.0045*(1-C**2)*ss(0,.3,T)-.003*ss(.08,0,T);v=lay(U,R,lf,.0055).reshape(-1,3);uv=np.c_[((i+.5+C.ravel()*.44)/max(1,len(LOCKS))),T.ravel()*.98];M.add('Hair',v,grid_faces(seg,cs),hair_w(v),uv,'locks' if alpha else '',back)
        f=M.p[-1][2];k=(T.ravel()[f]>-.01).all(1);x,ff=twin(v,f,.0006);M.add('Hair',x,ff[k],hair_w(v),uv,'locks' if alpha else '')
#        centre width from to   lift  drift rings cols
LOCKS=[(-.96,.26,.1, 8.2,.005,.12,8,3),(.95,.28,.25,8.8,.005,-.10,8,3),(-.80,.34,.6, 9.4,.004,.10,8,3),(-.42,.36,.2,11.2,.007,.05,9,3),(-.08,.30,.5,12.0,.009,-.03,9,3),(.24,.34,.1,10.4,.008,.02,9,3),(.55,.30,.7,11.0,.006,-.12,9,3),(.80,.30,.45,7.8,.004,-.08,7,3),(.04,.20,3.,11.7,.012,.09,7,3)]
# ---------------------------------------------------------------- what stays
MINE='Skirt Lining LTails RTails Belt Knot Ends Hair Underhair Temple'.split()
def bony(v,side):
    """forearms and hands up to the sprite's size (bind pose): wrist a third thicker inside the sleeve, free hand 12 % larger, fist 20 % higher along the grip and unchanged across it"""
    x,y,z=np.asarray(v,float).T;s=1 if side=='L' else -1;k=[-.26,-.2,-.12,0]
    if s>0:fx=fz=np.interp(y,k,[1.12,1.20,1.32,1.32]);y=y+.12*np.minimum(0,y+.253);zc=1.093
    else:fx,fz=np.interp(y,k,[1.,1.2,1.32,1.32]),np.interp(y,k,[1.2,1.22,1.32,1.32]);zc=1.096
    return np.stack([s*.171+(x-s*.171)*fx,y,zc+(z-zc)*fz],-1)
SKIN='Skull Ear Socket Nose Lips Mouth Throat Ribs Tendon Teeth'.split();ROBE='Wrap LSleeve RSleeve'.split()
def hang(v,ids):
    """the sleeve hangs from elbow to mouth in one line: Astra's underside ran level to the cuff and dropped there (a bag, then a flare). ids = points of sleeve, cuff and cuff lining"""
    from scipy.spatial import cKDTree
    v=v.copy()
    for s,g in (('L',1),('R',-1)):
        ring=near0['v'][np.unique(near0['f'][near0['m']==s+'Cuff'])].reshape(-1,18,3);k=ids[v[ids,0]*g>0];x=v[k];lip_=cKDTree(ring[-1]).query(x)[0];seam=cKDTree(ring[0]).query(x)[0];y=x[:,1];front=(y<ring[0][:,1].min()-.0005)|(lip_<1e-5)
        t=np.where(front,lip_/(lip_+seam+1e-9),np.interp(y,[-.135,-.08,-.02,.04,.08],[1,.80,.42,.10,0] if s=='L' else [1,1.0,.95,.75,.15]));v[k,2]-=.078*t*ss(1.10,.98,x[:,2])
    return v
CONE=0.   # how deep the closing cone goes (0: flat at the seam of cuff and sleeve): deeper the sleeve of the corpse, pressed flat, came through it
def line_cuffs(v,f,m,w):
    """the inside of a cuff is the cuff's own back (same corners, same weights, 3 mm in, joined at the lip), closed by a fan that ends inside the forearm. The former lining was a funnel with weights of its own: with the arm raised it lay up to 40 mm behind the cuff and one looked into a dark pocket"""
    from scipy.spatial import cKDTree
    for s in 'LR':
        c=f[m==s+'Cuff'];old=f[m==s+'Inside'];k=np.unique(c);r=np.zeros(len(v),int);r[k]=np.arange(len(k));nn=vnorm(v[k],r[c]);b=hang(near0['v'],np.unique(near0['f'][np.isin(near0['m'],[s+'Cuff',s+'Inside'])]))
        ring=lambda l:np.unique(near0['f'][near0['m']==s+l]).reshape(-1,18);lip=b[ring('Cuff')[-1]];seam=b[ring('Cuff')[0]];end=ring('Inside')[-1]
        x=v[k]-nn*.003*np.minimum(1,cKDTree(lip).query(v[k])[0]/.012)[:,None];d,i=cKDTree(v[k]).query(seam);assert d.max()<1e-4,d.max();n0=len(v);e=np.arange(18);e2=(e+1)%18;mid=(seam.mean(0)*(1-CONE)+(b[end].mean(0)+[0,.02,0])*CONE)[None];o=np.full(18,n0+len(k))
        g=np.vstack([r[c][:,::-1]+n0,np.c_[n0+i[e],n0+i[e2],o]]);V=np.vstack([v,x,mid]);t=g[-18:];N=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]])  # the closing fan ends inside the forearm and looks out of the opening
        if N[:,1].sum()>0:g[-18:]=t[:,::-1]
        # both sides of the closing cone: flattened in the corpse it turns over, and one looked through it into black. The back stands 1.5 mm behind the front: in the same place the two flicker
        t=g[-18:];nc=vnorm(V,t);o0=len(V);kc=np.unique(t);rc=np.zeros(o0,int);rc[kc]=o0+np.arange(len(kc));V=np.vstack([V,V[kc]-nc[kc]*.0015]);cone=kc;g=np.vstack([g,rc[t][:,::-1]])
        z=m!=s+'Inside';f=np.vstack([f[z],g]);m=np.r_[m[z],np.full(len(g),s+'Inside').astype(m.dtype)];w=np.vstack([w,w[k],near0['w'][end].mean(0)[None]]);w=np.vstack([w,w[cone]]);v=V
    return clean(v,f,m,w)
def kept(level):
    """without triangles of no area: build() drops them, and hidden.py counts on both lists being the same"""
    v,f,m,w=kept_all(level);k=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)>2e-9;return clean(v,f[k],m[k],w)
def kept_all(level):
    """hands and cuffs of Astra; head, neck and chest from skin.py; upper robe from drape.py"""
    v,f,m,w=kept_(level)
    v=hang(v,np.unique(f[np.isin(m,['LCuff','RCuff','LInside','RInside']+([] if level<4 else ['LSleeve','RSleeve']))]))
    if level<4:
        k=~np.isin(m,SKIN+ROBE);parts=[clean(v,f[k],m[k],w)]
        for n in ('drape','skin'):q=np.load(OUT/f'{n}{level}.npz');parts.append((q['v'],q['f'],q['m'].astype('U12'),q['w']))
        off=0;V=[];F=[]
        for q in parts:V.append(q[0]);F.append(q[1]+off);off+=len(q[0])
        v,f,m,w=np.vstack(V),np.vstack(F),np.concatenate([q[2] for q in parts]),np.vstack([q[3] for q in parts])
    if level==0:v,f,m,w=line_cuffs(v,f,m,w)
    for s in 'LR':k=np.unique(f[np.isin(m,[s+q for q in ('Wrist','Palm','Digit','Nail')])]);v[k]=bony(v[k],s)
    return v,f,m,w
def kept_(level):
    if level<4:
        from retouch import revised
        q=np.load(W/f'surface{level}.npz');v=revised(level,q).astype(float);k=~q['gear']&~np.isin(q['labels'],MINE);w=np.zeros((len(v),NB));np.put_along_axis(w,q['j'].astype(int),q['w'],1);return clean(v,q['f'][k],q['labels'][k],w)
    import importlib.util as iu;sp=iu.spec_from_file_location('astra_export',W.parent.parent/'scripts/export.py' if (W.parent.parent/'scripts/export.py').exists() else Path(__file__).resolve().parents[1]/'scripts/export.py');ex=iu.module_from_spec(sp);sp.loader.exec_module(ex);chest_fit=ex.chest_fit   # claude/export.py has the same name
    q=np.load(W/f'Wight{level}.npz');v,f,m,w=[q[k].copy() for k in 'vfmw'];skin=np.unique(f[np.isin(m,'Skull Ear Socket Nose Lips Mouth Throat Ribs Tendon'.split())]);v[skin]=chest_fit(v[skin]);t=np.unique(f[m=='Wrap']);y,z=v[t,1],v[t,2];v[t,2]-=.033*np.clip((y+.015)/.08,0,1)*np.clip((z-1.473)/.062,0,1);k=~np.isin(m,MINE);return clean(v,f[k],m[k],w)
def clean(v,f,m,w):
    u,inv=np.unique(f,return_inverse=True);return v[u],inv.reshape(-1,3),m.astype('U12'),w[u]
FAR={1:2270,2:860,3:480};DEAR=dict(Skull=9.,Socket=6.,Nose=6.,Mouth=5.,LDigit=6.,RDigit=5.,LPalm=2.,LCuff=2.,RCuff=2.)
def melt(v,f,m,w,d):
    """points of the throat closer than d become one: half of its triangles were slivers along folded edges, which reduce() refuses"""
    from scipy.cluster.hierarchy import fcluster,linkage
    t=np.unique(f[m=='Throat']);other=np.isin(t,np.unique(f[m!='Throat']));c=fcluster(linkage(v[t],'complete'),d,'distance');to=np.arange(len(v))
    for i in np.unique(c):g=t[c==i];h=t[(c==i)&other];to[g]=h[0] if len(h) else g[0]
    f=to[f];k=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0]);f,m=f[k],m[k];n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);k=np.linalg.norm(n,axis=1)>2e-7;f,m=f[k],m[k]
    _,i,c=np.unique(np.sort(f,1),axis=0,return_index=True,return_counts=True);f,m=f[np.sort(i)],m[np.sort(i)];return clean(v,f,m,w)
def collar(v,f,m,w):
    """cone of skin from the edge of the collar into the neck: throat and robe are reduced apart, and one looked past the skin into the hollow robe"""
    g=f[m=='Wrap'];e=np.vstack([g[:,[0,1]],g[:,[1,2]],g[:,[2,0]]]);al={(a,b) for a,b in np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]).tolist()};E=[(a,b) for a,b in e.tolist() if (b,a) not in al and v[[a,b],2].min()>1.28];ids=np.unique(E);c=v[ids].mean(0);top=A([0,c[1]*.5+.0,1.505]);n0=len(v);to={i:n0+k for k,i in enumerate(ids)}
    x=v[ids].copy();t=A([(to[b],to[a],n0+len(ids)) for a,b in E]);V=np.vstack([v,x,top[None]]);o=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]);k=(o*(V[t].mean(1)-[0,c[1],1.30])).sum(1)<0;t[k]=t[k][:,::-1];wt=np.zeros((1,NB));wt[0,ix('B_Neck')]=.5;wt[0,ix('B_Spine2')]=.5
    print('collar closed with',len(t),'triangles');return V,np.vstack([f,t]),np.r_[m,np.full(len(t),'Throat').astype(m.dtype)],np.vstack([w,w[ids],wt])
def cuff_seam(v,f,m,w):
    """the sleeve ends in a ring of 18 points, the reduced cuff has fewer: every ring point goes on to the cuff's edge, with its weights, or sky shows between the two lines"""
    v,w=v.copy(),w.copy();e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);L=np.r_[m,m,m];u,i,c=np.unique(e,axis=0,return_index=True,return_counts=True);op=u[c==1];ol=L[i[c==1]]
    for s in 'LR':
        c=op[ol==s+'Cuff'];r=np.unique(op[ol==s+'Sleeve']);a,b=v[c[:,0]],v[c[:,1]];ab=b-a;t=np.clip(((v[r][:,None]-a)*ab).sum(2)/(ab*ab).sum(1),0,1);p=a+ab*t[:,:,None];d=np.linalg.norm(p-v[r][:,None],axis=2);k=d.argmin(1);n=np.arange(len(r));near=d[n,k]<.07;t=t[n,k][:,None];wt=w[c[k,0]]*(1-t)+w[c[k,1]]*t
        v[r[near]]=p[n,k][near];w[r[near]]=wt[near];print('cuff seam',s,'points',int(near.sum()),'of',len(r),'moved by mm up to',round(d[n,k][near].max()*1000,1) if near.any() else 0)
    return v,f,m,w
def hair_out(M,v,rf,gap,rounds=25):
    """the coarse robe came up through the coarse hair at the nape and cut it with a straight line: hair points go back until the hair lies over the robe, measured on a grid seen from behind"""
    from bvh import Tree
    T=Tree(v,rf);X,Z=np.meshgrid(np.arange(-.12,.1201,.006),np.arange(1.26,1.53,.006));O_=np.stack([X,np.full(X.shape,.6),Z],-1).reshape(-1,3);D=np.tile([0,-1.,0],(len(O_),1));d,j,_=T.ray(O_,D,.75);robe_=np.where(np.asarray(j)>=0,.6-np.nan_to_num(np.asarray(d),nan=9),-9.)
    ids=[k for k,p in enumerate(M.p) if p[0]=='Hair'];most=0.
    for _ in range(rounds):
        worst=0.
        for k in ids:
            l,h,g,w,uv,mp=M.p[k];a=Tree(h,g);d,j,b=a.ray(O_,D,.75)[:3];j=np.asarray(j);hy=.6-np.nan_to_num(np.asarray(d),nan=9);z=np.flatnonzero((j>=0)&(robe_>-1)&(hy<robe_+gap)&(hy>robe_-.09))
            if not len(z):continue
            need=robe_[z]+gap-hy[z];up=np.zeros(len(h))
            for c in range(3):np.maximum.at(up,g[j[z],c],need*.6)
            n=np.unique(np.round(h*1e5),axis=0,return_inverse=True)[1].ravel();t=np.zeros(n.max()+1);np.maximum.at(t,n,up);h=h.copy();h[:,1]+=t[n];M.p[k]=(l,h,g,w,uv,mp);worst=max(worst,need.max());most=max(most,t.max())
        if worst<.001:break
    print('hair over the robe: rounds',_+1,'left mm',round(worst*1000,1))
def claws(M,level):
    """the five claws of the near model, three faces each"""
    q=np.load(OUT/'mesh0.npz');f=q['f'][-45:];assert (q['m'][-45:]=='LNail').all()
    for d in range(5):
        i=np.unique(f[d*9:d*9+9]);x=q['v'][i];w=np.zeros((4,NB));w[:,ix(f'B_L_Finger{d}2')]=1;g=(1.0,1.25,1.5)[level-1];c=x[:3].mean(0);y=np.vstack([c+(x[:3]-c)*g,x[6:]]);t=A([(0,1,3),(1,2,3),(2,0,3)]);o=y.mean(0)
        if np.dot(np.cross(y[1]-y[0],y[3]-y[0]),y[[0,1,3]].mean(0)-o)<0:t=t[:,::-1]
        M.add('LNail',y,t,w)
def build(level):
    base=kept(level);M=Mesh();v,f,m,w=base
    if level==3:   # its own skin had 20 triangles for the whole skull: skin of level 2, reduced below
        z=~np.isin(m,SKIN);a=clean(v,f[z],m[z],w);b=kept(2);z=np.isin(b[2],SKIN);b=clean(b[0],b[1][z],b[2][z],b[3]);v,f,m,w=np.vstack([a[0],b[0]]),np.vstack([a[1],b[1]+len(a[0])]),np.r_[a[2],b[2]],np.vstack([a[3],b[3]])
    if level in (6,7):
        from reduce import reduce
        t=len(f)-(36 if level==6 else 28);v,f,m,w=melt(v,f,m,w,.010 if level==6 else .014);print('throat merged to',len(f));base=(v,f,m,w)
        a,b,c,k=reduce(v,f,m,min(t,len(f)),None,np.ones(len(v)),border=30.,label=1.);v,f,m,w=a,b,c,w[k];base=(v,f,m,w)
    if level in FAR:   # far levels, 27 December: fewer triangles in body and upper robe; face, fingers and fist cost more to take away
        from reduce import reduce
        z=m!='LNail';v,f,m,w=clean(v,f[z],m[z],w);v,f,m,w=melt(v,f,m,w,{1:.004,2:.009,3:.016}[level]);dear=np.ones(len(v));n0=vnorm(v,f)
        for l,x in (DEAR if level<3 else {**DEAR,'LDigit':20.}).items():dear[np.unique(f[m==l])]=np.maximum(dear[np.unique(f[m==l])],x)
        e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1);u,x=np.unique(e,axis=0,return_counts=True);lock=np.zeros(len(v),bool);lock[np.unique(u[x==1])]=True   # sleeve heads, collar and cuff lips only lie in each other: their edges stay, or daylight shows
        a,b,c,k=reduce(v,f,m,FAR[level],lock,dear,border=30.,label=6.);w=w[k];v,f,m,w=collar(*cuff_seam(a,b,c,w));base=(v,f,m,w)
    if level==0:
        hid=OUT/'hidden0.npy'
        if hid.exists() and len(np.load(hid))==len(f):k=~np.load(hid);f,m=f[k],m[k];v,f,m,w=clean(v,f,m,w);base=(v,f,m,w)
    for l in np.unique(m):
        k=m==l;u,inv=np.unique(f[k],return_inverse=True);M.add(l,v[u],inv.reshape(-1,3),w[u])
    full=kept(0) if level else base
    if level==0:
        skirt(M,64,[0,1,2,3,4,5,6,7,8,9,10,11],5,(26,[165,240,340,470,610]))
        for s in 'LR':curtain(M,s,8,[0,.045,.10,.155,.215,.262,.305]);fray(M,s,18)
        vee(M,base);rope(M,30,6,(9,6),(8,6),True);hair(M,full,(13,[.5,1.2,1.9,2.6,3.2,4,5,6,6.8,7.5,8.2,8.9,9.6,10.4,11.6]),LOCKS,2.6,(5,3))
    elif level==1:
        skirt(M,36,[0,1.6,3,4.6,6.4,8.4,10,11],4,(14,[165,260,420,600]))
        for s in 'LR':curtain(M,s,5,[0,.08,.17,.25,.305])
        rope(M,18,4,(5,4),(5,4),False);hair(M,full,(9,[.5,2.1,3.2,4.5,6,7.5,9,10.5,12]),[(q[0],q[1],q[2],q[3],q[4],q[5],5,3) for q in LOCKS[2:6]],0,None)
    elif level==2:
        skirt(M,22,[0,2.2,4,6.2,8.6,11],3,(9,[165,330,600]))
        for s in 'LR':curtain(M,s,3,[0,.12,.22,.305])
        rope(M,12,3,(3,3),(4,3),False);hair(M,full,(6,[.5,2.6,4,6,8,10,12]),[],0,None)
    elif level==3:
        skirt(M,16,[0,2.2,4.6,7.6,11],3,(7,[165,560]),True)
        for s in 'LR':curtain(M,s,3,[0,.15,.305],True,True)
        rope(M,10,3,(2,3),None,False);hair(M,full,(5,[.5,2.6,5,8,12]),[],0,None,False)
    else:
        n,c,b=[(28,5,14),(24,4,10),(18,3,8),(12,2,0)][level-4]
        skirt(M,n,[[0,2,4,6.4,8.6,11],[0,2,4.4,7.6,11],[0,2.4,5.4,11],[0,3,11]][level-4],0,(6,[8,300]),True)
        for s in 'LR':curtain(M,s,max(3,c),[0,.13,.305] if level<6 else [0,.305],level<7,True)
        if b:rope(M,b,3,(3,3),None,False)
        hair(M,full,(5 if level<6 else 4,[.5,2.6,5,8,12] if level<6 else [.5,4,8,12]),[],0,None,False)
    if level in FAR:hair_out(M,v,f[np.isin(m,['Wrap','LSleeve','RSleeve'])],{1:.006,2:.016,3:.013}[level])
    if level in (1,2):claws(M,level)   # under 80 pixels a claw is less than one: LOD3 has dark finger ends only
    v,f,m,j,w,uv,mp=M.join()
    area=np.linalg.norm(np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),axis=1)
    k=area>1e-9;f,m,mp=f[k],m[k],mp[k]
    # normals: same place and same part share one, the back of the hem never with its front
    grp=A([{'Under':1,'Tuft':2}.get(l,3 if l in ('Skirt',) else 4 if l=='Lining' else 5 if l=='Hair' else 6 if l=='Underhair' else 8 if l=='Teeth' else 7 if 'Tails' in l or 'Fray' in l else 9 if 'Inside' in l else 0) for l in m]);vg=np.zeros(len(v),int);vg[f]=grp[:,None]
    fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);n=np.zeros_like(v)
    key=np.unique(np.c_[np.round(v*1e5),vg],axis=0,return_inverse=True)[1].ravel();acc=np.zeros((key.max()+1,3))
    for i in range(3):np.add.at(acc,key[f[:,i]],fn)
    n=unit(acc[key])
    if level<4:   # Astra's fitted normals for what stays
        from scipy.spatial import cKDTree
        nn=n.copy();vl=np.empty(len(v),'U12');vl[f]=m[:,None];hands=np.isin(vl,[a+b for a in 'LR' for b in ('Wrist','Palm','Digit','Nail')])
        for file,sel,lim in ((W/f'surface{level}.npz',hands,.0045),(OUT/f'drape{level}.npz',np.isin(vl,ROBE),1e-6),(OUT/f'skin{level}.npz',np.isin(vl,SKIN),1e-6)):
            q=np.load(file);d,i=cKDTree(q['v']).query(v[sel]);ok=(d<lim)&((q['n'][i]*n[sel]).sum(1)>.3);e=np.flatnonzero(sel)[ok];nn[e]=q['n'][i][ok];n=np.where((np.linalg.norm(nn,axis=1)>.5)[:,None],nn,n)
    bad=np.linalg.norm(n,axis=1)<.5
    for i in range(3):n[f[bad[f[:,i]],i]]=unit(fn)[bad[f[:,i]]]
    np.savez(OUT/f'mesh{level}.npz',v=v,f=f,m=m,j=j,w=w,uv=uv,map=mp,n=unit(n))
    u,c=np.unique(m,return_counts=True);print(level,len(f),dict(zip(u.tolist(),c.tolist())),flush=True)
if __name__=='__main__':
    for l in ([int(x) for x in sys.argv[1:]] or range(8)):build(l)
