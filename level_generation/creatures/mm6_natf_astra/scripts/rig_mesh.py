"""Step 5: the game mesh on its skeleton -> work/rig.npz (v, f, part, w, joints)."""
import skel
from anatomy import lengthen
from limb import *
from scipy.spatial import cKDTree
L = Mesh.load(P / 'work/low.npz'); J, JT = skel.body(); names = [x[0] for x in JT]; ix = {n: i for i, n in enumerate(names)}; JP = {x[0]: x[2] for x in JT}; S0 = Mesh.load(P / 'work/body.npz').p['Body']; sw = np.load(P / 'work/body_rig.npz'); T = Tree(S0[0], tri(S0[1])); W0 = np.zeros((len(S0[0]), len(names)))
def to(b):
    s = b[-1] if b[-2:] in ('.L', '.R') else ''; b = b[:-2] if s else b
    if b in ('root', 'pelvis', 'spine05'): return 'B_Pelvis'
    if b in ('spine04', 'spine03'): return 'B_Spine'
    if b in ('spine02', 'spine01', 'breast'): return 'B_Spine1'
    if b.startswith('neck'): return 'B_Neck'
    if b.startswith('finger') and s: f, k = int(b[6]), int(b[8]); return f'B_{s}_Hand' if f == 1 and k == 1 else f'B_{s}_Finger{f}{k - 1 if f == 1 else min(3, k)}'
    for p, t in (('clavicle', 'Clavicle'), ('shoulder', 'Clavicle'), ('upperarm', 'UpperArm'), ('lowerarm', 'Forearm'), ('wrist', 'Hand'), ('metacarpal', 'Hand'), ('upperleg', 'Thigh'), ('lowerleg', 'Calf'), ('foot', 'Foot'), ('toe', 'Toe0')):
        if b.startswith(p) and s: return f'B_{s}_{t}'
    return 'B_Head'
for i, b in enumerate(sw['bn']): W0[:, ix[to(str(b))]] += sw['W'][:, i]
W0 = smooth(W0 / W0.sum(1)[:, None], edges(tri(S0[1])), 6, .5)
PIT = 26; ARM = {}
for k in 'LR': s, e, w = (J[b + '.' + k][0] for b in ('upperarm01', 'lowerarm01', 'wrist')); A = Limb([s, (s + e) / 2, e, (e + w) / 2, w], (0, -1, 0), T, rmax=.08); A.Le, A.Lw = np.linalg.norm(e - s), np.linalg.norm(e - s) + np.linalg.norm(w - e); ARM[k] = A
def carry(v): _, i, _, w, _ = T.near(v, 1.); return (W0[T.f[i]] * w[..., None]).sum(1)
def only(v, **k): o = np.zeros((len(v), len(names))); [o.__setitem__((slice(None), ix[n]), x) for n, x in k.items()]; return o
def mixw(a, b, t): t = np.broadcast_to(np.asarray(t, float), len(a))[:, None]; return a * (1 - t) + b * t
def limbs(v, w):
    """arms: twist joints share the roll; the elbow bends wide in its crook"""
    for k, sg in (('L', 1), ('R', -1)):
        S = f'B_{k}_'; A = ARM[k]; x, a_, r_ = A.local(v); Le, Lw = A.Le, A.Lw; own = ss(.05, .13, x) * ss(.095, .070, r_) * (v[:, 0] * sg > 0) * ss(Lw + .012, Lw - .022, x); u, f_ = w[:, ix[S + 'UpperArm']].copy(), w[:, ix[S + 'Forearm']].copy(); w[:, ix[S + 'UpperArm']] = 0; w[:, ix[S + 'Forearm']] = 0; w[:, ix[S + 'UpperArmTwist']] += np.where(x < Le, u + f_, 0); w[:, ix[S + 'ForearmTwist']] += np.where(x < Le, 0, u + f_)
        o = only(v); eh = .036 + .050 * ss(-.45, .5, un(v - A.at(x)) @ np.array([-.75 * sg, -.66, 0])); e = ss(-eh, eh, x - Le); tw = np.clip((x - .035) / (Le - .07), 0, 1); o[:, ix[S + 'UpperArmTwist']] = (1 - e) * (1 - tw); o[:, ix[S + 'UpperArm']] = (1 - e) * tw; ft = ss(Le + .06, Lw - .02, x); o[:, ix[S + 'Forearm']] = e * (1 - ft); o[:, ix[S + 'ForearmTwist']] = e * ft; w = mixw(w, o, own)
    return w
def share(u, U):
    u = np.clip(u, U[0], U[-1]); i = np.clip(np.searchsorted(U, u) - 1, 0, len(U) - 2); t = (u - np.asarray(U)[i]) / (np.asarray(U)[i + 1] - np.asarray(U)[i]); o = np.zeros((len(u), len(U))); o[np.arange(len(u)), i] = 1 - t; o[np.arange(len(u)), i + 1] += t; return o
def foot(v, w, k, z1=.095):
    S = f'B_{k}_'; f_ = JP[S + 'Foot']; t_ = JP[S + 'Toe0']; fw = un((t_ - f_) * [1, 1, 0]); fo = (v - f_) @ fw; d = np.linalg.norm((t_ - f_)[:2]); tt = ss(d - .018, d + .016, fo) * (v[:, 2] < z1); lo = ss(.125, .060, v[:, 2] + .25 * np.minimum(fo, 0)) * (v[:, 0] * (1 if k == 'L' else -1) > 0); return mixw(w, only(v, **{S + 'Foot': 1 - tt, S + 'Toe0': tt}), lo)
ARMS = [ix[x] for x in names if x[4:] in ('UpperArm', 'UpperArmTwist', 'Forearm', 'ForearmTwist')]; CLAV = [ix['B_L_Clavicle'], ix['B_R_Clavicle']]
def noarms(w, clav=1.):
    w = w.copy(); q = w[:, ARMS].sum(1); w[:, ARMS] = 0; q += clav * w[:, CLAV].sum(1); w[:, CLAV] *= 1 - clav; w[:, ix['B_Spine1']] += q; return w
Vv, Ff, Pt, Ww, PN = [], [], [], [], []; o = 0
def trim(w):
    q=np.argsort(-w,1)[:,:4]
    z=np.zeros_like(w)
    np.put_along_axis(z,q,np.take_along_axis(w,q,1),1)
    z[z<.01]=0
    return z/z.sum(1)[:,None]
def pelt(v):
    # One rule for the dark under layer and the plumes on it: roots with the hips, tips partly with the thigh below,
    # the long front point with the cloth that hangs behind it.
    x,y,z=v.T
    leg=(.66+.24*ss(.045,.085,x))*ss(.955,.835,z)*ss(.02,.09,abs(x))*ss(.10,.02,y+.02)+.22*ss(.955,.835,z)*ss(.02,.09,abs(x))*ss(.02,.10,y+.02)
    w=only(v)
    side=ss(-.03,.03,x)
    w[:,ix['B_L_Thigh']]=leg*side
    w[:,ix['B_R_Thigh']]=leg*(1-side)
    w[:,ix['B_Pelvis']]=1-leg
    cloth=ss(.110,.012,abs(x))*ss(-.085,-.125,y)*ss(.935,.895,z)
    q=only(v)
    q[:,[ix['B_Loin'+str(k)] for k in range(1,7)]]=share(-z,np.linspace(-.871,-.6295,6))
    w=mixw(w,q,cloth)
    # The roots, a line that dips to the V in front, move with the skin and the belt.
    line=np.where(y<-.03,np.interp(abs(x),[0,.030,.075,.130,.17],[.900,.908,.946,.978,.982]),.982)
    return mixw(w,carry(v),ss(.034,.006,line-z))
SEC=np.load(P/'work/form_sec.npz')
def bysection(w,sec):
    total=np.zeros((sec.max()+1,w.shape[1])); np.add.at(total,sec,w)
    return (total/np.maximum(np.bincount(sec,minlength=len(total)),1)[:,None])[sec]
def plumeOf(sec):
    # vanes and locks have four sections
    assert (sec.max()+1)%4==0
    return sec//4
colours=[]
for n, (v, f, c) in L.p.items():
    v = np.asarray(v, float); f = tri(f); ed = edges(f); b = n.split('.')[0]; k = n[-1]
    if b == 'Skin':
        w = limbs(v, smooth(carry(v), ed, 1, .3))
        for k in 'LR': w = foot(v, w, k)
        w = mixw(w, noarms(w, .5), ss(.165, .120, np.abs(v[:, 0])) * (v[:, 2] > 1.08) * .8); w = smooth(w, ed, 1, .3)
        near = lambda c, a, b: ss(a, b, np.linalg.norm((np.abs(v) * [1, 0, 1] + v * [0, 1, 0] - c) / [1, 1.15, 1.25], axis=1))
        w = mixw(w, smooth(w, ed, 14, .5), near([.190, .012, 1.200], .064, .032)); w = mixw(w, smooth(w, ed, 9, .5), near([.204, .028, 1.268], .046, .020)); w = mixw(w, smooth(w, ed, 12, .5), near([0, -.03, .832], .060, .030))      # the armpit: arm and chest share the skin below it and in the crease
    elif b=='Hair':
        # The lower curls rest on the neck and compress as she looks up.
        skirt=ss(1.557,1.455,v[:,2])*ss(-.085,.019,v[:,1])
        w=mixw(only(v,B_Head=1.),only(v,B_Neck=.32,B_Spine1=.68),skirt)
    elif b in ('Eye','Band','Iris','Pupil'): w=only(v,B_Head=1.)
    elif b=='Loin':
        w=only(v)
        assert len(v)==2*11*9
        w[np.arange(len(v)),np.tile(np.repeat([ix[f'B_Loin{i}'] for i in range(1,12)],9),2)]=1.
    elif b in ('Collar','Necklace'): w=only(v,B_Spine1=1.)
    elif b=='Cap':
        w=mixw(only(v,B_R_Clavicle=1.),only(v,B_R_UpperArmTwist=1.),.18+.82*ss(-.135,-.25,v[:,0]))
    elif b in ('Cuff','Strap'): w=only(v,**{f'B_{k}_ForearmTwist':1.})
    elif b in ('Legging','HipCord','Panel','Edging'):
        # lying on the skin, they follow the skin below them; nothing from the other leg
        w=carry(v)
        if b=='HipCord': w=mixw(w,only(v,**{f'B_{k}_Thigh':1.}),ss(-.090,-.066,v[:,0])*ss(-.05,-.08,v[:,1]))
        for i_,n_ in enumerate(names):
            if n_.startswith('B_'+'LR'['RL'.index(k)]+'_') or 'Loin' in n_: w[:,i_]=0
        own_=only(v,**{f'B_{k}_'+('Calf' if b=='Legging' else 'Thigh'):1.})
        w=w/np.maximum(w.sum(1),1e-6)[:,None]; w[w.sum(1)<.5]=own_[w.sum(1)<.5]
    elif b=='HipFur':
        w=pelt(v)
        if n=='HipFur.Under': w[72:96]=w[24:48]          # the inner wall goes where the outer wall goes, or the shell turns inside out
        else:                                              # the points of one cross section of a tuft move as one
            # and the whole tuft keeps together, or its flat underside turns through the upper side when a leg lifts it.
            w=.35*bysection(w,SEC[n])+.65*bysection(w,SEC[n]//4)
        # Below its root the pelvis share of the fur hangs on the ring of fur joints.
        if n=='HipFur.Under': depth=np.repeat([0,.6,1.,.6],24); turn_=np.arctan2(v[:,0],-(v[:,1]+.041))
        else:
            depth=np.array([0,.55,1.,1.])[SEC[n]%4]; g_=SEC[n]//4; c_=np.zeros((g_.max()+1,3)); np.add.at(c_,g_,v); turn_=np.arctan2(c_[:,0],-(c_[:,1]+.041*np.bincount(g_)))[g_]
        u_=(turn_%(2*np.pi))/(2*np.pi)*10; i_=np.floor(u_).astype(int); hang=w[:,ix['B_Pelvis']]*depth
        w[:,ix['B_Pelvis']]-=hang
        for q_,z_ in ((i_%10,1-(u_-i_)),((i_+1)%10,u_-i_)): w[np.arange(len(v)),np.array([ix[f'B_Pelt{k_+1}'] for k_ in range(10)])[q_]]+=hang*z_
    elif b=='Waist': w=carry(v)
    elif b in ('Rim','Plate'): w=noarms(carry(v))
    else: raise ValueError(n)
    if b=='Skin':
        # What lies under the breast band moves with the band: a raised arm may not pull skin through it.
        w=mixw(w,noarms(w),ss(1.118,1.138,v[:,2])*ss(1.272,1.244,v[:,2])*ss(.206,.182,np.abs(v[:,0])))
        # The same under the torc: neither a raised shoulder nor a turned neck may push through the metal.
        cv_,cf_,_=L.p['Collar']
        w=mixw(w,only(v,B_Spine1=1.),ss(.036,.012,Tree(np.asarray(cv_,float),tri(cf_)).near(v)[0]))
        w=mixw(w,only(v,B_Head=1.),ss(1.43,1.473,v[:,2]+.025*ss(-.06,-.12,v[:,1])))
        # Subdivide each two-bone transition after smoothing. Interpolating across a
        # large single twist would collapse the section halfway along the forearm.
        for side in 'LR':
            prefix = f'B_{side}_'
            for chain in [('UpperArm','ForearmBend','Forearm'),
                          ('Forearm','ForearmRoll1','ForearmRoll2','ForearmRoll3','ForearmTwist')]:
                idx = [ix[prefix+n] for n in chain]
                total = w[:,idx].sum(1)
                u = w[:,idx[-1]] / np.maximum(total, 1e-10)
                w[:,idx] = total[:,None]*share(u,np.linspace(0,1,len(idx)))
        # The lining of the hip piece ends in one smooth line: the skin is cut there, both sides share points and weights.
        def shorts_edge(p):
            x,y,z=p.T
            top=.962+.09*(y+.038)-.066*ss(-.06,-.113,y)*ss(.080,.022,abs(x))-z
            low=z-(.868-.150*ss(.083,.012,abs(x))-.071*ss(.01,.1,y))
            return np.where(abs(x)<.245,np.minimum(top,low),-1.)
        hide=shorts_edge(v)
        # Points near the line slide onto it along the skin: no slivers, few extra triangles.
        nv_=np.zeros_like(v); fn_=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
        for k_ in range(3): np.add.at(nv_,f[:,k_],fn_)
        nv_=nv_/np.maximum(np.linalg.norm(nv_,axis=1),1e-12)[:,None]
        near_=np.abs(hide)<.0070
        for _ in range(3):
            g_=np.stack([(shorts_edge(v+d_*1e-4)-shorts_edge(v-d_*1e-4))/2e-4 for d_ in np.eye(3)],1); g_-=nv_*(g_*nv_).sum(1)[:,None]
            step_=-shorts_edge(v)[:,None]*g_/np.maximum((g_**2).sum(1),.25)[:,None]
            v=v+np.where(near_[:,None],np.clip(step_,-.008,.008),0)
        hide=shorts_edge(v); hide[near_&(np.abs(hide)<.0025)]=0; hide[np.abs(hide)<.0008]=0
        cut={}; add_v,add_w,out_=[],[],[]
        def mid(a_,b_):
            k_=(min(a_,b_),max(a_,b_))
            if k_ not in cut:
                t_=hide[k_[0]]/(hide[k_[0]]-hide[k_[1]])
                cut[k_]=len(v)+len(add_v); add_v.append(v[k_[0]]+(v[k_[1]]-v[k_[0]])*t_); add_w.append(w[k_[0]]+(w[k_[1]]-w[k_[0]])*t_)
            return cut[k_]
        for q in f.tolist():
            h_=hide[q]
            if h_.min()>=0 or h_.max()<=0 or max(hide[q])-min(hide[q])>.5: out_.append(q); continue
            if (h_==0).any():
                k_=int(np.flatnonzero(h_==0)[0]); a_,b_,c_=q[k_],q[(k_+1)%3],q[(k_+2)%3]; e_=mid(b_,c_); out_+=[[a_,b_,e_],[a_,e_,c_]]; continue
            k_=next(k_ for k_ in range(3) if (hide[q[k_]]>0)!=(hide[q[(k_+1)%3]]>0) and (hide[q[k_]]>0)!=(hide[q[(k_+2)%3]]>0))
            a_,b_,c_=q[k_],q[(k_+1)%3],q[(k_+2)%3]; d_,e_=mid(a_,b_),mid(a_,c_); out_+=[[a_,d_,e_],[d_,b_,c_],[d_,c_,e_]]
        print('hip lining edge: skin triangles',len(f),'->',len(out_))
        f=np.array(out_); v=np.vstack([v,add_v]); w=np.vstack([w,add_w]); hide=np.r_[hide,np.zeros(len(add_v))]
        # Material boundaries share the very same skin and weights.
        t=v[f].mean(1)
        x,y,z=t.T
        trunk=abs(x)<np.interp(z,[.76,.97,1.1,1.26,1.34],[.24,.23,.18,.196,.163])
        shorts=hide[f].min(1)>-1e-6                                  # cut along its own smooth edge above
        band=trunk&(z>1.148)&(abs(v[f][:,:,0]).max(1)<.176)&(v[f][:,:,2].min(1)>1.141)&(v[f][:,:,2].max(1)<1.2385)
        plate=trunk&(z>1.17)&(z<1.264)&(y<-.083)&(abs(x)<.136)
        for mask,name,color in [(shorts,'Lining',(.26,.17,.13)),(band&~plate,'Back',(.25,.235,.12)),(plate,'Armour',(.48,.53,.2))]:
            vi,fi=np.unique(f[mask],return_inverse=True)
            Vv.append(v[vi]);Ff.append(fi.reshape(-1,3)+o);Pt.append(np.full(len(vi),len(PN)));Ww.append(trim(w[vi]));PN.append(name);o+=len(vi)
            colours.append(color)
        f=f[~(shorts|band|plate)]
    if n in ('Cap','Cuff.R'):
        # Shared transform across each vane keeps the bowed underside from flipping.
        w=bysection(w,plumeOf(SEC[n]))
    colours.append(c)
    assert np.isfinite(w).all(), n
    vi,fi=np.unique(f,return_inverse=True)
    Vv.append(v[vi]);Ff.append(fi.reshape(-1,3)+o);Pt.append(np.full(len(vi),len(PN)));Ww.append(trim(w[vi]));PN.append(n);o+=len(vi)
V, F, Q, W = map(np.concatenate, (Vv, Ff, Pt, Ww)); assert np.isfinite(V).all() and np.isfinite(W).all(), 'not finite'; Jpos=lengthen(np.array([x[2] for x in JT]))
Jrot=np.array([x[3] for x in JT])
for s in 'LR':
    a,b,c=[ix[f'B_{s}_{n}'] for n in ('Thigh','Calf','Foot')]
    for i,j in [(a,b),(b,c)]: Jrot[i]=skel.limb(Jpos[j]-Jpos[i],np.array([-1.,0,0]))
np.savez_compressed(P / 'work/rig.npz', v=lengthen(V,np.array(PN)[Q]), f=F, part=Q, parts=np.array(PN), w=W, col=np.array(colours), names=np.array(names), parent=np.array([ix[x[1]] if x[1] else -1 for x in JT]), pos=Jpos, R=Jrot, donor=np.array([x[4] for x in JT])); print('RIG', len(names), 'joints', len(F), 'tris', len(V), 'verts')
