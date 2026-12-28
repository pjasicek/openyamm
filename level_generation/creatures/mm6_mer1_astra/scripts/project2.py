"""Paint, step 2: painted views references_repaint/<set>_<view>.png -> texels (front faces that the view really sees), each moved onto its render first, one tone where views overlap. project2.py [set ...] -> work/repaint/proj_<set>.npz"""
from tx import *
from scipy.optimize import minimize
R=P/'references_repaint'
def figure(a):
    b=np.median(np.r_[a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)],0); g=np.abs(np.stack([nd.gaussian_filter(a[...,c],1.) for c in range(3)],-1)-b).max(2)<.05; lab,_=nd.label(g); e=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]); big=np.bincount(lab.ravel()); ok=np.zeros(len(big),bool); ok[e[e>0]]=True; ok|=(big>400)&(np.arange(len(big))>0); return ~nd.binary_dilation(nd.binary_opening(ok[lab],iterations=2),iterations=1)
def warp(h,x): c=h/2; return np.diag([1/x[2],1/x[3]]),np.array([c-(c+x[0])/x[2],c-(c+x[1])/x[3]])
iou=lambda a,b:(a&b).sum()/max((a|b).sum(),1)
for s in (sys.argv[1:] or list(SETS)):
    D=SETS[s]; q=geo(D['k']); z=np.load(P/f"work/uv2/{D['k']}_bake.npz"); Lo,size=layout(s,q); it=items(s,q); tri=z['tri']; own=(tri>=0)&(it[np.maximum(tri,0)]>=0); X=z['lowpos'][own].astype(float); Nn=z['smooth'][own]; xi=it[tri[own]]; mt=z['names'][z['mat'][own]]; C=np.zeros((len(X),4,3),'f4'); W=np.zeros((len(X),4),'f4')
    for j,(view,A) in enumerate(Lo.items()):
        f=R/f'{s}_{view}.png'
        if not f.exists(): print('MISSING',f); continue
        im=np.asarray(Image.open(f).convert('RGB').resize((S,S),Image.LANCZOS),'f4')/255; dz,_,_=zbuf(s,q,A,size); sil=dz>-5; fig=figure(im); sm=lambda m: nd.gaussian_filter(m.astype('f4'),3)[::4,::4]; A_,B_=sm(fig),sm(sil)
        def cost(x): M,t=warp(B_.shape[0],[x[0]/4,x[1]/4,x[2],x[3]]); Mi=np.linalg.inv(M); return ((nd.affine_transform(A_,Mi,-Mi@t,order=1)-B_)**2).mean()
        best=minimize(cost,[0,0,1,1],method='Nelder-Mead',options=dict(initial_simplex=[[0,0,1,1],[12,0,1,1],[0,12,1,1],[0,0,1.02,1],[0,0,1,1.02]],maxiter=260)).x
        if abs(best[2:]-1).max()>.05 or abs(best[:2]).max()>30: print('  not aligned, stays',best.round(3)); best=np.array([0.,0,1,1])
        M,t=warp(S,best); Mi=np.linalg.inv(M); al=np.stack([nd.affine_transform(im[...,c],Mi,-Mi@t,order=1,mode='nearest') for c in range(3)],-1); mf=nd.affine_transform(fig.astype('f4'),Mi,-Mi@t,order=1)>.5; print(f'{s}_{view}: outline {iou(fig,sil):.3f} -> {iou(mf,sil):.3f} shift {best[0]:.1f},{best[1]:.1f} scale {best[2]:.3f},{best[3]:.3f}',flush=True); png(al,O/f'al_{s}_{view}.png')
        i=nd.distance_transform_edt(~nd.binary_erosion(sil&mf,iterations=2),return_distances=False,return_indices=True); al=al[tuple(i)]; e=nd.distance_transform_edt(sil); z2=nd.grey_closing(dz,(3,3)); step=nd.maximum_filter(z2,3)-nd.minimum_filter(z2,3); inn=nd.distance_transform_edt(step<.02*size)
        u=np.zeros((len(X),2))
        for c in range(len(D['it'])): m=xi==c; u[m]=project(X[m],np.full(m.sum(),c),A,size)
        co=[u[:,1]-.5,u[:,0]-.5]; smp=lambda m: nd.map_coordinates(m,co,order=1,mode='nearest'); vis=np.abs(X@A['d']-smp(z2))<D['tol']; C[:,j]=np.stack([smp(al[...,c]) for c in range(3)],1); W[:,j]=vis*ss(.10,.65,Nn@A['d'])*ss(.8,4,np.minimum(smp(e),smp(inn)))
    if s=='face':                      # eyes, nose, mouth and the whole length of the brows from the front picture only
        wide=.020*ss(1.590,1.602,X[:,2])*(1-ss(1.655,1.668,X[:,2])); k=(1-ss(.046+wide,.062+wide,abs(X[:,0])))*ss(1.500,1.515,X[:,2])*(X[:,1]<-.08)*ss(.03,.12,W[:,0]); W[:,1:]*=(1-k)[:,None]
    gain=np.ones((4,3))
    for j,ref in ((1,[0]),(3,[0]),(2,[1,3])):
        num,den=[],[]
        for r in ref:
            m=np.minimum(W[:,j],W[:,r])>.30
            if m.sum()>300: num.append(np.median(C[m,r]*gain[r],0)*m.sum()); den.append(np.median(C[m,j],0)*m.sum())
        if num: gain[j]=np.clip(np.sum(num,0)/np.maximum(np.sum(den,0),1e-4),.72,1.35)
    print(s,'gains',gain.round(2).tolist()); C*=gain[None]; w=W**(12 if s in('trunk','sleeves','skirt','hair') else 5); best=W.max(1); out=(C*w[...,None]).sum(1)/np.maximum(w.sum(1),1e-12)[:,None]; np.savez(O/f'proj_{s}.npz',idx=np.flatnonzero(own.ravel()),C=out.astype('f4'),best=best.astype('f4')); print(f'{s}: seen well {(best>.5).mean():.2f}, at all {(best>.05).mean():.2f}',flush=True)
