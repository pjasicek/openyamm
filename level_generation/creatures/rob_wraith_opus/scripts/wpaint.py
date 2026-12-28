"""Paint-over chain of the wraiths on three atlases (Head and Body of the wight, Extra = new parts), rays instead of Blender.
wpaint.py ao               occlusion of the new parts
wpaint.py views [set..]    renders that are painted over -> work/claude/paint/<set>_<view>.png
wpaint.py project [set..]  painted pictures (references_repaint/) -> texels, work/claude/paint/wproj_<set>.npz"""
import sys
import paint
from paint import *
AT=('Head','Body','Extra')
def combined():
    o={k:[] for k in ('f','uv','n','m','map','cut','at','loc')};V=[];off=0
    for a,w in enumerate(AT):
        q=geo(w);V.append(q['v']);o['f'].append(q['f']+off);off+=len(q['v']);n=len(q['f']);o['at'].append(np.full(n,a));o['loc'].append(np.arange(n))
        for k in ('uv','n','m','map','cut'):o[k].append(q[k])
    o={k:np.concatenate(x) for k,x in o.items()};o['v']=np.vstack(V).astype(float);o['mat']=np.array([MOF[x] for x in o['m']]);return o
def bake_of(w):
    r=raster(w)
    if w!='Extra':
        b=np.load(O/f'bake_{w}.npz');ao=b['ao']
        if w=='Head' and paint.LOOK=='b' and (O/'ao_bald.npy').exists():ao=np.maximum(ao,np.load(O/'ao_bald.npy'))
        if w=='Body' and (O/'ao_waist.npy').exists():ao=np.maximum(ao,np.load(O/'ao_waist.npy'))
        return b['nw'],ao
    return r['nor'],(np.load(O/'ao_Extra.npy') if (O/'ao_Extra.npy').exists() else np.ones((N,N),'f4'))
def ao_extra():
    q=combined();r=raster('Extra');g=geo('Extra');fa=r['face'][::2,::2];ao=np.ones(fa.shape,'f4');z=np.random.default_rng(1).random((48,2));ph=2*np.pi*z[:,0];rr=np.sqrt(z[:,1]);HS=np.c_[rr*np.cos(ph),rr*np.sin(ph),np.sqrt(1-z[:,1])]
    for own_,by,far_ in ((('CollarA',),('CollarA','Wrap','LSleeve','RSleeve'),.03),(('CollarB','StandB'),('CollarB','StandB'),.06),(('CollarC',),('CollarC',),.04),(('Crown','Stud'),('Crown','Stud'),.025),(('Chest',),('Chest','Throat'),.04),(('ChestC',),('ChestC','Throat'),.04)):
        t=(fa>=0)&np.isin(g['m'],own_)[np.maximum(fa,0)];T=Tree(q['v'],q['f'][np.isin(q['m'],by)]);p,n=r['pos'][::2,::2][t].astype(float),r['nor'][::2,::2][t].astype(float);a=unit(np.cross(n,np.where(abs(n[:,2:])<.8,[[0,0,1.]],[[1.,0,0]])));b=np.cross(n,a);oc=np.zeros(len(p))
        for x,y,w in HS:d,j,_=T.ray(p+n*.0012,a*x+b*y+n*w,far_);oc+=np.where(j>=0,1-np.nan_to_num(d)/far_,0)
        ao[t]=1-oc/len(HS)
    i=ndimage.distance_transform_edt(fa<0,return_distances=False,return_indices=True);np.save(O/'ao_Extra.npy',G(ao[tuple(i)],.8).repeat(2,0).repeat(2,1));print('occlusion mean',ao[fa>=0].mean())
def ao_again(w,t_,by,rad,f):
    """occlusion once more where something of the wight is gone; the larger value counts"""
    q=combined();r=raster(w);g=geo(w);fa=r['face'][::2,::2];ao=np.zeros(fa.shape,'f4');z=np.random.default_rng(1).random((48,2));ph=2*np.pi*z[:,0];rr=np.sqrt(z[:,1]);HS=np.c_[rr*np.cos(ph),rr*np.sin(ph),np.sqrt(1-z[:,1])]
    p0=r['pos'][::2,::2];t=(fa>=0)&t_(g['m'][np.maximum(fa,0)],p0);T=Tree(q['v'],q['f'][np.isin(q['m'],by)]);p,n=p0[t].astype(float),r['nor'][::2,::2][t].astype(float);a=unit(np.cross(n,np.where(abs(n[:,2:])<.8,[[0,0,1.]],[[1.,0,0]])));b=np.cross(n,a);oc=np.zeros(len(p))
    for x,y,k in HS:d,j,_=T.ray(p+n*.0015,a*x+b*y+n*k,rad);oc+=np.where(j>=0,1-np.nan_to_num(d)/rad,0)
    ao[t]=1-oc/len(HS);i=ndimage.distance_transform_edt(~t,return_distances=False,return_indices=True);m=np.where(ndimage.binary_dilation(t,iterations=3),ao[tuple(i)],0);np.save(O/f,m.repeat(2,0).repeat(2,1));print(f,ao[t].mean())
def ao_bald():ao_again('Head',lambda l,p:np.isin(l,('Skull','Ear','Throat')),('Skull','Ear','Socket','Nose','Mouth','Throat'),.05,'ao_bald.npy')      # B wears no hair
def ao_waist():ao_again('Body',lambda l,p:np.isin(l,('Wrap','Skirt'))&(p[...,2]>.93)&(p[...,2]<1.17),('Wrap','Skirt'),.05,'ao_waist.npy')            # the rope is gone
def own(s,q):
    D=sets.SETS[s];z=sets.CROP.get(s,(-9,9));c=q['v'][q['f']].mean(1)[:,2];return np.isin(q['m'],D['items'])&(c>=z[0])&(c<=z[1])
def flat(s,lab,mat,p):
    c=np.tile(np.array(sets.SETS[s]['col']),(len(lab),1));c[np.isin(lab,['Socket','Nose','Mouth'])]=(.07,.06,.06)
    if s.startswith('chest'):up=ss(1.36,1.46,p[:,2])[:,None];c=c*(1-up)+np.array(sets.BROWN if s[-1]=='B' else sets.PALE)*up
    if s=='collarA':pass
    if s in('collarB','collarC'):c[edge_d(lab,p)<.006]=(.13,.12,.12)
    if s=='crown':c[lab=='Stud']=(.72,.72,.70)
    if s.endswith('C') and s[:4] in('wrap','slee','skir','hemC'):c[sets.brown_c(lab,p)>0]=(.38,.25,.18)
    return c
_E={}
def edge_d(lab,p):
    """distance to the outer rim of the flat collars and of the standing collar"""
    from scipy.spatial import cKDTree
    if not _E:
        X=np.load(W/'extra.npz')
        for l,c,cols in (('CollarB',7,(4,)),('CollarC',7,(4,)),('StandB',8,(3,4))):_E[l]=RIMS[l]
    d=np.full(len(lab),9.)
    for l,t in _E.items():
        k=lab==l
        if k.any():d[k]=t.query(p[k])[0]
    return d
class _R(dict):
    def __missing__(s,l):
        """rim of the plate: points whose neighbours turn by more than 60 degrees and that lie outermost"""
        from scipy.spatial import cKDTree
        z=np.load(W/'rims.npz')[l];t=np.linspace(0,1,9)[:-1];q=np.concatenate([a+(b-a)*t[:,None] for a,b in zip(z[:-1],z[1:])]);s[l]=cKDTree(q);return s[l]
RIMS=_R()
def views(names):
    q=combined()
    for s in names:
        paint.LOOK=sets.SETS[s]['look'];BK={a:bake_of(w) for a,w in enumerate(AT)};k,o,size=layout(s,q)
        for n,A in o.items():
            F,B,Z=trace(q,k,A,size,S*K);h=F>=0;f,b=F[h],B[h];uv=np.einsum('nk,nkj->nj',b,q['uv'][f]);p=np.einsum('nk,nkj->nj',b,q['v'][q['f'][f]]);nn=np.zeros((len(f),3));a=np.ones(len(f))
            for t,(nw,ao) in BK.items():
                m=q['at'][f]==t
                if m.any():c=[(1-uv[m,1])*N-.5,uv[m,0]*N-.5];nn[m]=unit(np.stack([ndimage.map_coordinates(nw[...,i],c,order=1,mode='nearest') for i in range(3)],-1));a[m]=ndimage.map_coordinates(ao,c,order=1,mode='nearest')
            Li=unit(A['d']-.7*A['r']+A['u']);sh=(.40+.72*np.clip(nn@Li,0,1)+.10*np.clip(nn@A['d'],0,1))*(.35+.65*a);im=np.tile(BG,(S*K,S*K,1));im[h]=np.clip(flat(s,q['m'][f],q['mat'][f],p)*sh[:,None],0,1);im=im.reshape(S,K,S,K,3).mean((1,3));Image.fromarray((im*255+.5).astype('u1')).save(O/f'{s}_{n}.png');np.savez(O/f'z_{s}_{n}.npz',z=Z.astype('f4'))
        print('SET',s,list(o),'px per mm',round(S/1000/size,2),flush=True)
def layout(s,q):
    k=own(s,q);v=q['v'][np.unique(q['f'][k])];o={}
    for n,(a,e) in sets.SETS[s]['views'].items():d,r,u=frame(a,e);x,y=v@r,v@u;o[n]=dict(d=d,r=r,u=u,c=((x.min()+x.max())/2,(y.min()+y.max())/2),s=max(np.ptp(x),np.ptp(y)))
    size=max(a['s'] for a in o.values())*1.09;return k,o,size
def project(names):
    q=combined();RA=[raster(w) for w in AT];base=np.cumsum([0]+[len(geo(w)['f']) for w in AT])
    for s in names:
        paint.LOOK=sets.SETS[s]['look'];k,o,size=layout(s,q);I=[];X=[];Nn=[];At=[];Fg=[]
        for a,Ra in enumerate(RA):
            g=np.where(Ra['face']>=0,Ra['face']+base[a],0);t=(Ra['face']>=0)&k[g];I.append(np.flatnonzero(t.ravel()));X.append(Ra['pos'][t]);Nn.append(Ra['nor'][t]);At.append(np.full(int(t.sum()),a));Fg.append(g[t])
        I,X,Nn,At,Fg=np.concatenate(I),np.vstack(X).astype(float),np.vstack(Nn).astype(float),np.concatenate(At),np.concatenate(Fg);V=list(o);C=np.zeros((len(X),len(V),3),'f4');We=np.zeros((len(X),len(V)),'f4')
        for j,n in enumerate(V):
            A=o[n];f_=R/f'{s}_{n}.png'
            if not f_.exists():print('MISSING',f_.name);continue
            im=Image.open(f_).convert('RGB').resize((S,S),Image.LANCZOS);z=np.load(O/f'z_{s}_{n}.npz')['z'];sil=z[::K,::K]>-5;fig=figure(im);sm=lambda m:G(m.astype('f4'),3)[::4,::4];A_,B_=sm(fig),sm(sil);c0=B_.shape[0]/2
            wp=lambda c,x,q_:(np.array([[1/x[2],0],[0,1/x[3]]]),np.array([c-(c+x[0]/q_)/x[2],c-(c+x[1]/q_)/x[3]]))
            def cost(x):Mx,tt=wp(c0,x,4);Mi=np.linalg.inv(Mx);return ((ndimage.affine_transform(A_,Mi,-Mi@tt,order=1)-B_)**2).mean()
            best=minimize(cost,[0,0,1,1],method='Nelder-Mead',options=dict(initial_simplex=[[0,0,1,1],[12,0,1,1],[0,12,1,1],[0,0,1.02,1],[0,0,1,1.02]],maxiter=220)).x
            if np.abs(best[2:]-1).max()>.05 or np.abs(best[:2]).max()>30:best=np.array([0,0,1.,1.])
            Mx,tt=wp(S/2,best,1);Mi=np.linalg.inv(Mx)
            if iou(ndimage.affine_transform(fig.astype('f4'),Mi,-Mi@tt,order=1)>.5,sil)<iou(fig,sil)+5e-4:best=np.array([0,0,1.,1.]);Mx,tt=wp(S/2,best,1);Mi=np.linalg.inv(Mx)
            arr=np.asarray(im,'f4')/255;al=np.stack([ndimage.affine_transform(arr[...,c],Mi,-Mi@tt,order=1,mode='nearest') for c in range(3)],-1);mf=ndimage.affine_transform(fig.astype('f4'),Mi,-Mi@tt,order=1)>.5;print(f'{s}_{n}: outline {iou(fig,sil):.3f} -> {iou(mf,sil):.3f} shift {best[0]:.1f},{best[1]:.1f} scale {best[2]:.3f},{best[3]:.3f}',flush=True)
            good=ndimage.binary_erosion(sil&mf,iterations=2);i=ndimage.distance_transform_edt(~good,return_distances=False,return_indices=True);al=al[tuple(i)];x,y=X@A['r'],X@A['u'];co=[(.5-(y-A['c'][1])/size)*S-.5,(.5+(x-A['c'][0])/size)*S-.5];sp=lambda m:ndimage.map_coordinates(m,co,order=1,mode='nearest')
            zc=ndimage.maximum_filter(z,3);cz=[c*K+.5 for c in co];zz=ndimage.map_coordinates(zc,cz,order=0,mode='nearest');st=zc-ndimage.minimum_filter(np.where(zc>-5,zc,9),5);inn=ndimage.distance_transform_edt(st<(.018 if s!='crown' else .012))/K;vis=(X@A['d']>zz-.005);fc=Nn@A['d']
            for c in range(3):C[:,j,c]=sp(al[...,c])
            Li=unit(A['d']-.7*A['r']+A['u']);lit=lambda n_:.40+.72*np.clip(n_@Li,0,1)+.10*np.clip(n_@A['d'],0,1);C[:,j]/=np.clip(lit(Nn)/lit(A['d'][None]),.5,1.35)[:,None]**.85
            if s!='collarB' and s!='crown':blue=(C[:,j,2]-C[:,j,0])/(C[:,j]@L+.02);vis=vis*(1-ss(.14,.32,blue))
            We[:,j]=vis*ss(.10,.65,fc)*ss(.4,4,ndimage.map_coordinates(inn,cz,order=1,mode='nearest'))
        if s.startswith('face'):kf=(1-ss(.045,.060,abs(X[:,0])))*ss(1.525,1.54,X[:,2])*ss(1.735,1.715,X[:,2])*(X[:,1]<-.07)*ss(.03,.12,We[:,0]);We[:,1:]*=(1-kf)[:,None]
        if s.startswith('chest'):kf=(1-ss(.03,.055,abs(X[:,0])))*ss(.03,.12,We[:,0]);We[:,1:]*=(1-kf)[:,None]
        gain=np.ones((len(V),3));done=[0]
        for j in range(1,len(V)):
            nu,de=[],[]
            for r in done:
                m=np.minimum(We[:,j],We[:,r])>.25
                if m.sum()>300:nu.append(np.median(C[m,r]*gain[r],0)*m.sum());de.append(np.median(C[m,j],0)*m.sum())
            if nu:gain[j]=np.clip(np.sum(nu,0)/np.maximum(np.sum(de,0),1e-4),.6,1.5)
            done.append(j)
        C*=gain[None];we=We**4;out=(C*we[...,None]).sum(1)/np.maximum(we.sum(1),1e-12)[:,None];be=We.max(1);np.savez(O/f'wproj_{s}.npz',at=At,idx=I,C=out.astype('f4'),best=be.astype('f4'));print(s,'gains',gain.round(2).tolist(),'seen well',round(float((be>.5).mean()),2),'at all',round(float((be>.05).mean()),2),flush=True)
if __name__=='__main__':
    a=sys.argv[1];n=sys.argv[2:] or list(sets.SETS)
    if a=='ao':ao_extra();ao_bald();ao_waist()
    elif a=='views':views(n)
    elif a=='project':project(n)
