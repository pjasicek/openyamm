"""Pictures for the painter: the detailed mesh in the sets of psets.py, four single views each, 1254 square -> work/claude/repaint/<set>_<view>.png. paint_views.py [set ...]"""
import sys
want=sys.argv[1:]; sys.argv=sys.argv[:1]
from psets import *
from PIL import Image
import importlib.util
spec=importlib.util.spec_from_file_location('raster_',W/'fast.py'); fast=importlib.util.module_from_spec(spec); spec.loader.exec_module(fast)
O=W/'repaint'; O.mkdir(exist_ok=True)
d=np.load(W/'detail_surface.npz'); dv=d['v'].astype(float)[:,[0,2,1]]*[1,-1,1]; df=d['f']; dm=d['mat']; kind=d['kind']; dc=dv[df].mean(1)
gear=~np.isin(kind,['Leather','Skin']); dt=kind.astype('U12').copy(); lea=dm=='Leather'
k=np.flatnonzero(~gear&(dc[:,2]>1.38)); q=np.flatnonzero(body_); dt[k]=tag[q][cKDTree(ctr[q]).query(dc[k],workers=4)[1]]        # skull and ears by the nearest face of the game mesh
DENSE=(dc,lea,dt,gear,side_x(dv,df))
N_=fast.vnormals(dv,df)
TONE=dict(Bone=(.62,.60,.55),Ivory=(.70,.62,.44),Hollow=(.05,.03,.03),Eye=(.80,.62,.05),Leather=(.21,.115,.070),Strap=(.17,.085,.052),Cord=(.07,.045,.035),Metal=(.26,.265,.28),Nail=(.055,.05,.05),Crest=(.45,.34,.20))
col=A([TONE.get(str(k),(.5,.5,.5)) for k in dm]); BGc=np.array([.045,.075,.16],'f4')
TAB=np.random.default_rng(470).normal(size=(41,43,47))
def noise(p_):
    i=np.floor(p_).astype(int); t=p_-i; t=t*t*(3-2*t); o=0.
    for a in (0,1):
        for b in (0,1):
            for e in (0,1): o=o+TAB[(i[:,0]+a)%41,(i[:,1]+b)%43,(i[:,2]+e)%47]*np.where(a,t[:,0],1-t[:,0])*np.where(b,t[:,1],1-t[:,1])*np.where(e,t[:,2],1-t[:,2])
    return o
def pattern(c_,fn,cuff):
    """The suit's pattern after the sprite, as a function of the place on the body, so that every view shows the same: dense dark mottling of 2 to 4 cm that runs together, pale gold bands along the seams of suit.py."""
    q=(c_*[1000,-1000,1000])[:,[0,2,1]]; fn=(fn*[1,-1,1])[:,[0,2,1]]
    w=np.stack([noise(q/13+9*j) for j in range(3)],1)*4.5+np.stack([noise(q/5+5*j+20) for j in range(3)],1)*1.8
    d_,i_=SEEDS[0].query(q+1.25*w,k=3,workers=6); val=(d_/SEEDS[1][i_]).min(1); h=1.02-val+.30*noise(q/8.5+11)+.20*noise(q/3.4+17)+.20*noise(q/60+5); spot=suit.ss(-.10,.42,h)*np.clip(.80+.25*noise(q/38+31),.42,1)*np.where(cuff,.7,1)
    d,t,end=suit.seams(q,fn); wd=5.8+1.3*noise(np.c_[t/16,t*0+3,t*0])+.9*noise(q/4+7); band=suit.ss(wd+2.2,wd-1.6,abs(d))*suit.ss(.25,.75,end)*np.clip(.86+.2*noise(q/7+11),.4,1)*~cuff*(q[:,1]<1010)
    c=A([.255,.150,.095])*(1-spot[:,None])+A([.070,.035,.024])*spot[:,None]; return c*(1-band[:,None])+A([.60,.43,.21])*band[:,None]
def seeds():
    """places of the spots on the leather, unevenly spaced 2 to 3.5 cm"""
    q=(dc[lea]*[1000,-1000,1000])[:,[0,2,1]]; rng=np.random.default_rng(470); out=[]; grid={}
    for i in rng.permutation(len(q))[:60000]:
        gap=rng.uniform(19,33); c=tuple((q[i]//33).astype(int)); near=[j for a in (-1,0,1) for b in (-1,0,1) for e in (-1,0,1) for j in grid.get((c[0]+a,c[1]+b,c[2]+e),[])]
        if all(norm_(q[i]-out[j])>gap for j in near): grid.setdefault(c,[]).append(len(out)); out.append(q[i])
    return cKDTree(A(out)),rng.uniform(8.5,15,len(out))
SEEDS=seeds()
def finer(T_,limit=.0014,most=3):
    """splits long triangles (n,3,...) into four; the last axis holds place and normal"""
    for _ in range(most):
        e=np.max([norm_(T_[:,a,:3]-T_[:,b,:3],axis=1) for a,b in ((0,1),(1,2),(2,0))],0); k=e>limit
        if not k.any(): break
        a,b,c=T_[k].transpose(1,0,2); ab,bc,ca=(a+b)/2,(b+c)/2,(c+a)/2; T_=np.concatenate([T_[~k],*[np.stack(x,1) for x in ((a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca))]])
    return T_
if __name__=='__main__':
    for s in want or list(SETS):
        L,size=layout(s); D=SETS[s]
        for v,name in enumerate(VIEWS):
            im=None; at=np.zeros(3)
            V=[];F=[];C=[];N=[];n=0
            for j,(it,(B,c,o)) in enumerate(zip(D['items'],L[v])):
                if s=='rings':
                    if j not in REP: continue
                    side='RL'[j>=10]; k=np.isin(dt,[side+n_ for n_ in ('Rings','Tabs','CuffRings','CuffTabs')]); k&=cKDTree(pos[np.unique(tri[it[0]])]).query(dc,distance_upper_bound=.012)[0]<.012; m_=dc[k&(dm=='Metal')].mean(0); k&=norm_(dc-m_,axis=1)<(.036 if j%10>6 else .045)
                else: k=region(D.get('region',s),it[2],*DENSE)
                if s=='scalp': k&=dm!='Hollow'
                for part_ in ('plain','Leather'):
                    kk=k&(lea if part_=='Leather' else ~lea)
                    if not kk.any(): continue
                    T_=np.concatenate([dv[df[kk]],N_[df[kk]]],2); cc=col[kk]
                    if part_=='Leather':
                        cf=np.char.endswith(kind[kk],'Cuff'); G_=[]; cc=[]
                        for flag in (False,True):
                            if (cf==flag).any(): t_=finer(T_[cf==flag]); nn=np.cross(t_[:,1,:3]-t_[:,0,:3],t_[:,2,:3]-t_[:,0,:3]); nn/=np.maximum(norm_(nn,axis=1),1e-12)[:,None]; G_.append(t_); cc.append(pattern(t_[...,:3].mean(1),nn,np.full(len(t_),flag)))
                        T_=np.concatenate(G_); cc=np.vstack(cc)
                    q=T_[...,:3].reshape(-1,3)@B.T; q[:,:2]+=o-c; V.append(q); N.append(T_[...,3:].reshape(-1,3)@B.T); F.append(np.arange(len(q)).reshape(-1,3)+n); C.append(cc); n+=len(q)
            V,N=[np.vstack(q)[:,[0,2,1]]*[1,-1,1] for q in (V,N)]        # picture frame (right, up, towards) -> the raster's own front view
            img=fast.draw(V,np.vstack(F),np.vstack(C),0,0,(0,0,0),size,S,ss=2,N=N,bg=BGc)
            if s=='scalp':        # where the ears are cut off the skin goes on, so that the painter sees no hole and draws no edge
                from scipy import ndimage as nd
                own=abs(img-img[2,2]).max(2)>.02; own=nd.binary_opening(own,iterations=2); full=nd.binary_fill_holes(nd.binary_closing(np.pad(own,60),iterations=45)[60:-60,60:-60]|own); good=nd.binary_erosion(own,iterations=7); x_=img[tuple(nd.distance_transform_edt(~good,return_distances=False,return_indices=True))]
                for sg in (60,30,15,8,8): m_=np.stack([nd.gaussian_filter(x_[...,q],sg) for q in range(3)],-1); w_=nd.gaussian_filter(full.astype(float),sg); m_=np.stack([nd.gaussian_filter(x_[...,q]*full,sg) for q in range(3)],-1)/np.maximum(w_,1e-3)[...,None]; x_=np.where(good[...,None],img,m_)
                img=np.where(full[...,None],np.where(own[...,None]&good[...,None],img,x_),img[2,2])
            Image.fromarray((img*255).astype('u1')).save(O/f'{s}_{name}.png')
        print(s,'size',round(size,3),'px per mm',round(S/size/1000,2),flush=True)
