"""Last round, 27 December (review/final/merged_1.md, points 8 to 11): moves points of the finished model, no new faces or UVs, so the paint stays where it is.
Starts from work/last_in/ (the accepted STOP B2 state) and writes work/{rig,rig_full}.npz, work/frozen/{rig,geo_Body,geo_Head}.npz and the manifest. Can be run again."""
from geo import *
import hashlib,json,sys
from scipy.spatial import cKDTree
W=P/'work'; Z=W/'frozen'; I=W/'last_in'
def ss(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
rig=dict(np.load(I/'rig.npz',allow_pickle=True)); full=dict(np.load(I/'rig_full.npz',allow_pickle=True)); V0=rig['v']; assert np.array_equal(V0,full['v']); V=V0.copy()
pn=rig['parts'].astype(str); part=pn[rig['part']]; N=[str(x) for x in rig['names']]; pos=rig['pos'].copy(); w=rig['w']; F0=full['f']; ix=N.index
bone=lambda *k: w[:,[i for i,x in enumerate(N) if x.startswith(k)]].sum(1)
arm={s:bone(f'B_{s}_UpperArm',f'B_{s}_Forearm',f'B_{s}_Hand',f'B_{s}_Finger') for s in 'LR'}; armall=arm['L']+arm['R']
T=json.loads((P/'scripts/last_shape.json').read_text())
# feet, ankles and their cords: wider about the leg's own middle, longer about the ankle; soles stay on the floor
def foot(X,sg):
    x,y,z=X.T; q=1-ss(.16,.31,z); c=sg*np.interp(z,[0,.03,.08,.20,.31],[.197,.195,.179,.183,.186]); sx=1+(T['foot_wide']+(T['ankle_wide']-T['foot_wide'])*ss(.045,.09,z))*q
    sy=1+T['foot_long']*(1-ss(.055,.115,z))+T['ankle_deep']*ss(.055,.115,z)*q; return np.c_[c+(x-c)*sx,-.004+(y+.004)*sy,z]
for s,sg in (('L',1),('R',-1)):
    m=((part=='Skin')|(part=='Legging.'+s))&(V0[:,2]<.32)&(V0[:,0]*sg>0); V[m]=foot(V0[m],sg)
    # each cord: ten sections of three points (upper, outer, lower); laid round the new ankle, evenly deep in the skin all the way round
    k=np.flatnonzero(part=='Legging.'+s).reshape(3,10,3); ts=Tree(V,F0[(part[F0]=='Skin').all(1)]); c=np.array([sg*.180,-.002])
    for lp in k:
        d=V[lp[:,1],:2]-c; d/=np.linalg.norm(d,axis=1)[:,None]; zz=V[lp[:,1],2]; an=np.arctan2(d[:,1],d[:,0]); hs=[]
        # from outside in, so that a tendon or heel bone counts; and the straight piece between two sections must clear the skin as well
        far=lambda an_,z_: (lambda e_: np.nan_to_num(.12-ts.ray(np.c_[c+e_*.12,z_],np.c_[-e_,0*z_],.12)[0],nan=0,posinf=0,neginf=0))(np.c_[np.cos(an_),np.sin(an_)])
        for da in np.radians(np.arange(-18,19,3)):
            for dz in (-.007,-.0035,0,.0035,.007): hs.append(far(an+da,zz+dz)*np.cos(da))
        h=np.max(hs,0); step=(np.roll(an,-1)-an+np.pi)%(2*np.pi)-np.pi
        for it in range(6):
            for g_ in (.25,.5,.75):
                A_,B_=d*(h+T['cord_out'])[:,None],np.roll(d*(h+T['cord_out'])[:,None],-1,0); M_=A_*(1-g_)+B_*g_; zm=zz*(1-g_)+np.roll(zz,-1)*g_; r_=np.linalg.norm(M_,axis=1); need=np.max([far(np.arctan2(M_[:,1],M_[:,0]),zm+dz) for dz in (-.004,0,.004)],0)+.0045-r_; need=np.maximum(need,0); h+=np.maximum(need,np.roll(need,1))*.6
        for q_,o_ in ((0,-.0015),(1,T['cord_out']),(2,-.0015)): V[lp[:,q_],:2]=c+d*(h+o_)[:,None]
    j=ix(f'B_{s}_Toe0'); pos[j]=foot(pos[j][None],sg)[0]; 
# upper arms: slimmer from the armpit to the middle
for s in 'LR':
    a,b=pos[ix(f'B_{s}_UpperArm')],pos[ix(f'B_{s}_Forearm')]; l=np.linalg.norm(b-a); ax=(b-a)/l; m=(part=='Skin')&(arm[s]>.1); d=V[m]-a; u=d@ax/l; q=a+np.outer(u*l,ax); k=1-T['arm_slim']*ss(.08,.30,u)*(1-ss(.55,.82,u))*ss(.15,.6,arm[s][m]); V[m]=q+(V[m]-q)*k[:,None]
# feather cuff: the lower rows stand out towards the ring; least on the side where the blade lies
a,b=pos[ix('B_R_Forearm')],pos[ix('B_R_Hand')]; ax=un(b-a); bl=pos[ix('ForearmBlade')]-a; bl=un(bl-ax*(bl@ax))
for n,g in (('Cuff.R',1.),('Cuff.Down.R',T['cuff_under'])):
    m=part==n; d=V[m]-a; u=d@ax; r=d-np.outer(u,ax); rl=np.linalg.norm(r,axis=1); r/=rl[:,None]; t=(u-T['cuff_from'])/(T['cuff_to']-T['cuff_from']); side=1-T['cuff_blade']*ss(.2,.85,r@bl); V[m]+=r*(g*T['cuff_fan']*ss(0,1,t)*(1-T['cuff_tip']*ss(1.0,1.45,t))*side)[:,None]
# waist: a little deeper in profile, everything on it goes along
m=(armall<.15)&(abs(V[:,0])<.25)&~np.char.startswith(part,'Cuff')&~np.char.startswith(part,'Cap')&(V0[:,2]>.95)&(V0[:,2]<1.27); z=V[m,2]; V[m,1]=-.035+(V[m,1]+.035)*(1+T['waist_deep']*ss(.97,1.05,z)*(1-ss(1.13,1.26,z)))
# hip pelt: lies closer at the sides, and falls to a clear point at the front middle
solid=F0[(np.isin(part,['Skin','Lining','Panel.L','HipCord.R'])&(armall<.1)&(V0[:,2]<1.15)&(V0[:,2]>.55))[F0].all(1)]; t=Tree(V,solid)
sec=np.load(W/'form_sec.npz')
for n in ('HipFur','HipFur.Under'):
    k=np.flatnonzero(part==n); X=V[k]; c=np.array([0,-.030]); dr=X[:,:2]-c; r=np.linalg.norm(dr,axis=1); dr/=r[:,None]; ph=np.degrees(np.arctan2(abs(dr[:,0]),-dr[:,1]))      # 0 front, 90 side, 180 back
    D=np.c_[-dr,np.zeros(len(k))]; h=t.ray(X+np.c_[dr,np.zeros(len(k))]*.0,D,.12)[0]; out=np.where(np.isfinite(h),h,0.); keep=T['pelt_min']
    c_=1-(1-T['pelt_close'])*ss(25,65,ph)*(1-.55*ss(115,165,ph)); new=np.where(out>keep,keep+(out-keep)*c_,out); X[:,:2]-=dr*(out-new)[:,None]
    # her left side: the locks end above the side cloth, or their tips come through it when she runs
    if n=='HipFur': tp=sec['at|HipFur'][:,1]; sg=np.sign(X[:,0]); X[:,0]-=sg*np.minimum(abs(X[:,0]),T['pelt_v']*tp*ss(8,28,ph)*(1-ss(50,80,ph))); X[:,2]+=tp*(np.where(X[:,0]>0,T['pelt_short']*ss(8,16,ph)*(1-ss(22,34,ph))+T['pelt_panel']*ss(26,38,ph),T['pelt_short']*ss(12,32,ph))*(1-ss(100,140,ph))-T['pelt_long']*(1-ss(8,30,ph)))
    if n=='HipFur': X[:,2]+=(1-tp)*T['pelt_front_up']*(1-ss(18,45,ph))      # the deeper waist must not show more belly between belt and pelt
    if n=='HipFur': w_=np.exp(-(np.linalg.norm(X-T['pelt_tuck_at'],axis=1)/.014)**2)[:,None]; X-=w_*np.array([.0055,.0015,0]); print('lock tucked under the side cloth, points',int((w_>.3).sum()))      # it came through the cloth by 2 mm in the lift of the attack
    V[k]=X
# upper edge of the back band at the right armpit, where the slimmer arm frees the view
def rise(k):      # 0 at the lower edge of the garment, 1 at the upper one, each point against its neighbours round the body
    a=np.arctan2(V0[k,1],V0[k,0]); d=np.abs((a[:,None]-a+np.pi)%(2*np.pi)-np.pi)<.16; lo=np.where(d,V0[k,2],9).min(1); hi=np.where(d,V0[k,2],-9).max(1); return ss(.0,1.,(V0[k,2]-lo)/np.maximum(hi-lo,.02))
k=np.flatnonzero((part=='Plate.Back')&(V0[:,0]<-.06)); hi_=V0[k,2]; V[k,2]+=T['band_up']*ss(-.06,-.11,V0[k,0])*rise(k)
for n_,m_,x_ in (('Plate.Back',T['band_down'],0),('Cup',T['cup_down'],.06)):      # lower edges down: no frame shows more than at STOP B2 (cover.py)
    k=np.flatnonzero(np.isin(part,['Plate','Rim']) if n_=='Cup' else part==n_); V[k,2]-=m_*(1-rise(k))*(ss(x_-.02,x_+.04,np.abs(V0[k,0])) if x_ else 1)
# finger ends: round pads instead of points
def tips():
    E=np.vstack([F0[:,[0,1]],F0[:,[1,2]],F0[:,[2,0]]]); skin=part=='Skin'
    for s in 'LR':
        for f in range(1,6):
            js=[N.index(q) for q in (f'B_{s}_Finger{f}{i}' for i in (1,2,3)) if q in N]; last,prev=js[-1],js[-2]; m=np.flatnonzero(skin&(w[:,last]>.4)); ax=un(pos[last]-pos[prev]); X=V[m]; c0=X.mean(0)
            for _ in range(3):                                          # own axis of the last joint
                t_=(X-c0)@ax; lo=X[t_<np.quantile(t_,.45)].mean(0); hi=X[t_>np.quantile(t_,.55)].mean(0); ax=un(.5*ax+.5*un(hi-lo))
            t_=(X-pos[last])@ax; L=t_.max(); c=np.array([np.average(X,axis=0)])[0]; c=c-ax*((c-pos[last])@ax); q=c+np.outer(t_,ax); d=X-q; r=np.linalg.norm(d,axis=1); body=np.quantile(r[t_<.65*L],.6) if (t_<.65*L).any() else r.max(); u=t_/L
            top=u>.97
            if top.sum()==1: t_[top]=.93*L; q=c+np.outer(t_,ax); u=t_/L                         # one point alone at the end makes a claw
            want=body*np.sqrt(np.clip(1-(np.clip(u-.62,0,.38)/.38)**2.6*T['tip_round'],0,1)); k=(u>.62)&(r>1e-5); g=np.where(k,np.maximum(1,np.minimum(want/np.maximum(r,1e-5),T['tip_most'])),1.); X=q+d*g[:,None]; yield s,f,m,u,r,body,g,X
rep=[]
for s,f,m,u,r,body,g,X in list(tips()): V[m]=X; rep.append((s,f,len(m),round(float(body)*1000,1),[(round(float(a),2),round(float(b)*1000,1),round(float(c),2)) for a,b,c in sorted(zip(u,r,g)) if a>.6]))
if '-v' in sys.argv: print(*rep,sep='\n')
# necklace: the top row of rods is carried up into the lip of the collar
k=np.flatnonzero(part=='Necklace'); ro=k.reshape(-1,6); ce=V[ro].mean(1); tc=Tree(V,F0[(part[F0]=='Collar').all(1)]); cv=V[part=='Collar']; lip=0
for a,i in enumerate(ro):
    if ((abs(ce[:,0]-ce[a,0])<.0045)&(ce[:,2]>ce[a,2]+.012)).any(): continue
    up=i[np.argsort(-V[i,2])[:3]]; c=V[up].mean(0); near=cv[(abs(cv[:,0]-c[0])<.025)&(cv[:,1]<-.03)]; z=near[:,2].min() if len(near) else cv[:,2].min(); q=tc.near(np.array([[c[0],c[1],z+.006]]),.2)[2][0]; V[up]+=q+[0,.0015,.001]-c; lip+=1
print('rods carried into the collar',lip,'of',len(ro))
# upper rear edge of the hip lining: up under the belt, with the belt's weights
k=np.flatnonzero(part=='Lining'); fl=F0[(part[F0]=='Lining').all(1)]; _,wl=np.unique(np.round(V0*1e6).astype(np.int64),axis=0,return_inverse=True); wl=wl.ravel(); es={}
for t_ in wl[fl]:
    for a_,b_ in ((0,1),(1,2),(2,0)): es[(t_[a_],t_[b_])]=1
edge=np.zeros(wl.max()+1,bool)
for a_,b_ in es:
    if (b_,a_) not in es: edge[[a_,b_]]=True
wa=np.flatnonzero(part=='Waist'); tw=cKDTree(V[wa]); k=k[edge[wl[k]]&(V0[k,2]>.93)]; k=k[(V0[k,2]>.985)|((V0[k,1]>-.02))]; near=tw.query(V[k])[1]; w=w.copy(); lift=np.maximum(0,T['lining_top']-V[k,2]); ok=lift<.07; k,near,lift=k[ok],near[ok],lift[ok]; V[k,2]+=lift; w[k]=w[wa[near]]
# the raised edge stays inside the belt: where the waist narrows it stood out above the pelt and its back showed (46 rays)
bt=Tree(V,F0[(part=='Waist')[F0].all(1)]); q_=V[k]; o_=q_[:,:2]-[0,-.012]; r_=np.linalg.norm(o_,axis=1); o_=np.c_[o_/r_[:,None],np.zeros(len(k))]; h_=bt.ray(np.c_[np.tile([0,-.012],(len(k),1)),q_[:,2]]+o_*.40,-o_,.40)[0]; rb=np.where(np.isfinite(h_),.40-h_-T['lining_in'],r_); print('lining edge drawn in behind the belt by at most mm',round(float(np.maximum(0,r_-rb).max()*1000),1),'belt found for',int(np.isfinite(h_).sum()),'of',len(k)); V[k]-=o_*np.maximum(0,r_-rb)[:,None]
print('lining edge raised under the belt: points',len(k),'by at most mm',round(float(lift.max()*1000),1))
# right armpit: the step in the weights between arm and side of the chest is spread; the band there takes the same weights as the skin under it
c=np.array([-.188,.012,1.262]); skin=np.flatnonzero((part=='Skin')&(np.linalg.norm(V0-c,axis=1)<.17)); reg=np.flatnonzero(np.isin(part,['Skin','Plate','Plate.Back','Rim','Back','Armour'])&(np.linalg.norm((V0-c)/[1.,1.15,1.],axis=1)<T['pit_r'])); q=(1-ss(.35,1.,np.linalg.norm((V0[reg]-c)/[1.,1.15,1.],axis=1)/T['pit_r']))*T['pit_mix']
kern=np.exp(-.5*(np.linalg.norm(V0[reg][:,None]-V0[skin][None],axis=2)/T['pit_s'])**2); kern/=kern.sum(1,keepdims=True)
for _ in range(T['pit_n']): w[reg]=(1-q[:,None])*w[reg]+q[:,None]*(kern@w[skin])
w/=w.sum(1,keepdims=True)
# skin under the breast piece and the back band goes in: at the armpit it came through the cloth when the arm moves (cover.py, Sprint 4, Cast 25, Attack 21)
gt=Tree(V,F0[np.isin(part,['Plate','Plate.Back','Rim'])[F0].all(1)]); k=np.flatnonzero(np.isin(part,['Skin','Armour','Back'])&(V[:,2]>1.17)&(V[:,2]<1.34)&(np.abs(V[:,0])<.215)); o_=V[k,:2]-[0,-.03]; r_=np.linalg.norm(o_,axis=1); o_=np.c_[o_/r_[:,None],np.zeros(len(k))]; h_=gt.ray(np.c_[np.tile([0,-.03],(len(k),1)),V[k,2]]+o_*.40,-o_,.40)[0]; air=np.where(np.isfinite(h_),.40-h_-r_,9.); cov=np.isfinite(h_)&(air>-.006)&(air<.03); d_=np.clip(T['under_air']-air,0,T['under_in'])*cov*ss(-.02,-.07,V0[k,0]);      # her right only: on her left nothing came through, and drawn in there the band stood off with the sky behind it
V[k]-=o_*d_[:,None]
print('skin under breast piece and band drawn in: covered',int(cov.sum()),'moved',int((d_>0).sum()),'by at most mm',round(float(d_.max()*1000),1),'air before mm p10/50/90',np.percentile(air[cov],[10,50,90]).round(4)*1000)
# normals of all corners at moved points and their neighbours, by the rule of uv.py
def normals(geo,V):
    f=rig['f']; lab=part[f[:,0]]; fnn=np.cross(V[f[:,1]]-V[f[:,0]],V[f[:,2]]-V[f[:,0]]); fu=un(fnn); pid=np.unique(np.c_[np.round(V0*2e4),rig['part'][:,None]],axis=0,return_inverse=True)[1].reshape(-1); at=[[] for _ in range(pid.max()+1)]
    for i in range(len(f)): [at[pid[x]].append(i) for x in f[i]]
    mv=np.linalg.norm(V-V0,axis=1)>1e-7; near=np.zeros(pid.max()+1,bool); near[pid[f[mv[f].any(1)]].ravel()]=True; n=geo['n'].copy(); c=0
    for r_,i in enumerate(geo['fid']):
        if not near[pid[geo['f'][r_]]].any(): continue
        limit=-.96 if str(geo['lab'][r_]) in ('Skin','Head','Hair','Band','Plate','Plate.Back') else .24
        for k,x in enumerate(geo['f'][r_]):
            if near[pid[x]]: q=np.array(at[pid[x]]); o=fnn[q[fu[q]@fu[i]>limit]].sum(0); o=o/max(np.linalg.norm(o),1e-12); n[r_,k]=o if o@fu[i]>.02 else fu[i]; c+=1
    return n,c
M=json.loads((Z/'manifest.json').read_text())
for g_ in (rig,full): g_['v']=V.copy(); g_['pos']=pos.copy(); g_['w']=w.copy()
np.savez_compressed(W/'rig.npz',**rig); np.savez_compressed(W/'rig_full.npz',**full); np.savez_compressed(Z/'rig.npz',**rig)
for n in ('Body','Head'):
    geo=dict(np.load(I/f'geo_{n}.npz')); geo['n'],c=normals(geo,V); geo['v']=V.copy()
    if n=='Body':                                                     # the light on the pelt follows the hip more than the folds of each lock
        k=np.flatnonzero(geo['lab'].astype(str)=='HipFur'); X=V[geo['f'][k]]; o=np.stack([X[...,0],X[...,1]+.030,0*X[...,0]+.02],-1); o/=np.linalg.norm(o,axis=2,keepdims=True); nn=geo['n'][k]; d=(nn*o).sum(2,keepdims=True); m=nn*(1-T['pelt_round'])+o*T['pelt_round']; m/=np.linalg.norm(m,axis=2,keepdims=True); geo['n'][k]=np.where(d>.05,m,nn); np.savez(Z/f'geo_{n}.npz',**geo); print(n,'corners with new normals',c,'of',geo['n'].shape[0]*3)
for k in ('rig.npz','geo_Body.npz','geo_Head.npz'): M[k]=hashlib.sha256((Z/k).read_bytes()).hexdigest()
(Z/'manifest.json').write_text(json.dumps(M,indent=2)); d=np.linalg.norm(V-V0,axis=1); print('moved',int((d>1e-6).sum()),{n:(int((d[part==n]>1e-6).sum()),round(float(d[part==n].max()*1000),1)) for n in np.unique(part) if d[part==n].max()>1e-6})
