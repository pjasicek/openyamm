"""Paint, step 2: painted pictures (references_repaint/<set>_<view>.png) -> texels of the frozen UVs, only front faces that the picture really sees. Each picture is first moved onto its render (shift and scale),
then the pictures of a set are brought to one tone where they overlap. project.py [set ...] -> work/repaint/proj_<set>.npz"""
import sys
import psets
from geo import *
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
O=P/'work/repaint'; R=P/'references_repaint'; S=1254; MAPS=('Body','Head','Gear')
def figure(im):
    a=np.asarray(im,'f4')/255; b=np.median(np.r_[a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)],0); g=np.abs(np.stack([ndimage.gaussian_filter(a[...,c],1.) for c in range(3)],-1)-b).max(2)<.05; lab,_=ndimage.label(g); e=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); g=ndimage.binary_opening(np.isin(lab,e[e>0]),iterations=2); return ~ndimage.binary_dilation(g,iterations=1)
def warp(h,x): c=h/2; return np.array([[1/x[2],0],[0,1/x[3]]]),np.array([c-(c+x[0])/x[2],c-(c+x[1])/x[3]])
iou=lambda a,b:(a&b).sum()/max((a|b).sum(),1)
def drawn(s,name,A,size):
    """distance of what the picture shows at each pixel (metres along the view), inf where it shows the ground"""
    from rast import _l,ptr
    H=psets.high(psets.folder(s)); c=H['v'][H['f']].mean(1); it,_=psets.itemof(s,H['lab'],c); V_,F_=[],[]; o=0
    for i in range(len(psets.SETS[s]['items'])):
        k=it==i
        if (s,name) in psets.RANGE: a,b=psets.RANGE[s,name]; k&=(c[:,1]>a)&(c[:,1]<b)
        if not k.any(): continue
        u_,f=np.unique(H['f'][k],return_inverse=True); g=H['v'][u_]-A['c'][i]; V_.append(np.c_[(.5+(g@A['r']+A['o'][i,0])/size)*S,(.5-(g@A['u']+A['o'][i,1])/size)*S,-(g@A['d'])]); F_.append(f.reshape(-1,3)+o); o+=len(u_)
    v=np.ascontiguousarray(np.concatenate(V_),'f4'); f=np.ascontiguousarray(np.concatenate(F_),'i4'); zb=np.empty(S*S,'f4'); ix=np.empty(S*S,'i4'); bc=np.zeros((S*S,3),'f4'); _l.rast(ptr(v),ptr(f),len(f),S,S,ptr(zb),ptr(ix),ptr(bc)); return np.where(ix>=0,zb,np.inf).reshape(S,S)
TOL=dict(cape=.0045,cuff=.0045,down=.006,pelt=.007,hair=.012,cords=.004,bands=.004,torc=.006)
def texels():
    P_,N_,L_,M_=[],[],[],[]
    for m,w in enumerate(MAPS): b=np.load(P/f'work/bake_{w}.npz'); P_.append(b['pos']); N_.append(b['normal0']); L_.append(b['names'].astype(str)[b['part']]); M_.append(np.full(len(b['pos']),m))
    return map(np.concatenate,(P_,N_,L_,M_))
if __name__=='__main__':
    X,N,L,M=texels(); X=X.astype(float); X0=X
    from anatomy import unlid
    for s in sys.argv[1:] or list(psets.SETS):
        LV,LF,LL=psets.low(psets.folder(s)); cen=LV[LF].mean(1); X=X0.copy()
        if s=='face': k=(X[:,2]>1.52)&(X[:,1]<-.1)&(L=='Head'); X[k]=unlid(X[k])      # the lids came down after the face was painted
        li,_=psets.itemof(s,LL,cen); Lo,size=psets.layout(s,LV,LF,li); xi,zw=psets.itemof(s,L,X); idx=np.flatnonzero(xi>=0); x,n,i_=X[idx],N[idx],xi[idx]; zw=zw[idx]; trees=[Tree(LV,LF[li==i] if (li==i).any() else LF[:1]) for i in range(len(psets.SETS[s]['items']))]
        C=np.zeros((len(x),len(Lo),3),'f4'); W=np.zeros((len(x),len(Lo)),'f4')
        for j,(name,A) in enumerate(Lo.items()):
            size=A['size']
            f=R/f'{s}_{name}.png'
            if not f.exists(): print('MISSING',f.name); continue
            im=Image.open(f).convert('RGB').resize((S,S),Image.LANCZOS); ref=Image.open(O/f'{s}_{name}.png'); sil=figure(ref); fig=figure(im); small=lambda m: ndimage.gaussian_filter(m.astype('f4'),3)[::4,::4]; A_,B_=small(fig),small(sil)
            def cost(q): m,t=warp(B_.shape[0],[q[0]/4,q[1]/4,q[2],q[3]]); mi=np.linalg.inv(m); return ((ndimage.affine_transform(A_,mi,-mi@t,order=1)-B_)**2).mean()
            best=minimize(cost,[0,0,1,1],method='Nelder-Mead',options=dict(initial_simplex=[[0,0,1,1],[12,0,1,1],[0,12,1,1],[0,0,1.02,1],[0,0,1,1.02]],maxiter=220)).x
            m,t=warp(S,best); mi=np.linalg.inv(m); arr=np.asarray(im,'f4')/255; al=np.stack([ndimage.affine_transform(arr[...,c],mi,-mi@t,order=1,mode='nearest') for c in range(3)],-1); mf=ndimage.affine_transform(fig.astype('f4'),mi,-mi@t,order=1)>.5
            print(f'{s}_{name}: outline {iou(fig,sil):.3f} -> {iou(mf,sil):.3f}, shift {best[0]:.1f},{best[1]:.1f} px, scale {best[2]:.4f},{best[3]:.4f}',flush=True); k=ndimage.distance_transform_edt(~ndimage.binary_erosion(sil&mf,iterations=3),return_distances=False,return_indices=True); al=al[tuple(k)]      # never sample the ground
            d,r,u=A['d'],A['r'],A['u']; g=x-A['c'][i_]; px=(.5+(g@r+A['o'][i_,0])/size)*S; py=(.5-(g@u+A['o'][i_,1])/size)*S; edge=ndimage.distance_transform_edt(sil&mf); co=[py-.5,px-.5]; smp=lambda q: ndimage.map_coordinates(q,co,order=1,mode='nearest'); face=n@d; vis=np.zeros(len(x)); jit=.0022
            for i,tr in enumerate(trees):
                q=np.flatnonzero((i_==i)&(face>.08))
                if not len(q): continue
                for a,b in ((0,0),(1,0),(-1,0),(0,1),(0,-1)):      # soft: a texel next to something that hides it counts less
                    h=tr.ray(x[q]+n[q]*.0011+d*.0011+(r*a+u*b)*jit,d,3.)[0]; vis[q]+=(~np.isfinite(h))*(.36 if (a,b)==(0,0) else .16)
            for c in range(3): C[:,j,c]=smp(al[...,c])
            # the picture must show this very surface there, not a neighbour, a gap or the ground: the smallest difference of depth within one pixel
            zd=drawn(s,name,A,size); t0=TOL.get(s,.008); own=-(g*d).sum(1); iy,ixx=np.clip(py.astype(int),1,S-2),np.clip(px.astype(int),1,S-2); near=np.min([np.abs(zd[iy+a,ixx+b]-own) for a in (-1,0,1) for b in (-1,0,1)],0); ground=ndimage.distance_transform_edt(np.isfinite(zd))
            vis*=ss(t0*1.6,t0,near)*ss(1.,3.5,smp(ground))
            W[:,j]=psets.part_of(s,name,x)*ss(.45,.95,vis)*ss(.08,.70,face)*ss(.8,5,smp(edge))
        vn=list(Lo)
        if s=='face':      # round eyes, nose and mouth only the front picture counts: the side pictures draw them a little elsewhere
            ax=np.abs(x[:,0]); k=ss(.062,.046,ax)*(x[:,1]<-.05)*ss(.02,.12,W[:,0]); W[:,1:]*=(1-k)[:,None]; W[:,vn.index('tl')]*=.8; W[:,vn.index('tr')]*=.8
        if s=='hair': W[:,vn.index('top')]*=.7
        gain=np.ones((len(vn),3)); done=[0]; todo=list(range(1,len(vn)))
        while todo:
            ov=[max((np.minimum(W[:,j],W[:,q])>.25).sum() for q in done) for j in todo]; j=todo.pop(int(np.argmax(ov))); num,den=[],[]
            for q in done:
                k=np.minimum(W[:,j],W[:,q])>.25
                if k.sum()>300: num.append(np.median(C[k,q]*gain[q],0)*k.sum()); den.append(np.median(C[k,j],0)*k.sum())
            if num: gain[j]=np.clip(np.sum(num,0)/np.maximum(np.sum(den,0),1e-4),.55,1.8)
            done.append(j)
        print(s,'gains',gain.round(2).tolist()); C*=gain[None]; w=W**4; best=W.max(1); out=(C*w[...,None]).sum(1)/np.maximum(w.sum(1),1e-12)[:,None]
        np.savez(O/f'proj_{s}.npz',idx=idx,C=out.astype('f4'),best=best.astype('f4'),zone=zw.astype('f4')); print(f'{s}: texels {len(idx)} seen well {(best>.5).mean():.2f}, at all {(best>.05).mean():.2f}',flush=True)
