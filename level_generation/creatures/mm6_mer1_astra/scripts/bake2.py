"""bake2.py <set ...>: detailed surface -> work/uv2/<set>_bake.npz at the texture's own size, from 2 x 2 rays per texel (normal tangent and world, material, AO, cavity, position). Rays run inwards along the smooth normal, part by part;
occlusion comes from the whole figure without arms on trunk, hands, purse and club (they move)."""
from tx import *
from scipy import sparse
hi=np.load(P/'work/sculpt.npz'); parts=json.loads((P/'work/mesh.json').read_text())[1]; RIDE=dict(Crop=['Locks'],Face=['Brows','Locks']); K=.001; PALM=np.load(P/'work/uv2/palms.npz')
EXT=dict(Face=.0045,Crop=.013,Cap=.006,LEye=.002,REye=.002,R_Palm=.003,L_Palm=.003,Doublet=.016,Robe=.016,Collar=.007,Binding=.006,Belt=.006,Loop=.004,Tail=.004,Buckle=.003,Purse=.006,Flap=.005,Latch=.0025,Stud=.002,Tab1=.003,R_Boot=.008,L_Boot=.008,Club=.006); EXT['Tab-1']=.003
def high(k):
    V,F,M,o=[],[],[],0
    for n in [k]+RIDE.get(k,[]):
        v,f=PALM[n+'_h'] if n.endswith('Palm') else hi[n+'_v']*K,hi[n+'_f']; V.append(v); F.append(f+o); M.append(hi[n+'_m'].astype('U12') if n+'_m' in hi.files else np.full(len(f),dict(Locks='Hair',Brows='Brow')[n],'U12')); o+=len(v)
    V,F,M=np.vstack(V),np.vstack(F),np.concatenate(M); ren=dict(Stud=('Gold','Brass'),Latch=('Boot','Tongue'),LEye=('Lips','White'),REye=('Lips','White'),R_Boot=('Leg','Boot'),L_Boot=('Leg','Boot')).get(k)
    if ren: M=np.where(M==ren[0],ren[1],M)
    N=np.vstack([rast.vnorm(V,F)]); e=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]); A=sparse.csr_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(V),)*2); A.data[:]=1; A=sparse.diags(1/np.maximum(A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel(),1))@A
    q=V
    for _ in range(6): q=A@q
    ln=np.bincount(e[:,0],np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1),len(V))/np.maximum(np.bincount(e[:,0],minlength=len(V)),1); cav=((V-q)*N).sum(1)/np.maximum(ln,3e-4); return V,F,M,N,cav.clip(-1,1)
low={k:(PALM[k+'_v'] if k.endswith('Palm') else np.array(v)*K,np.array(f)) for k,v,f,*_ in parts}
def occluders(k):
    if k=='Club': n=['Club']
    elif k.endswith('Palm'): n=[k]
    elif k in('Purse','Flap','Latch','Stud','Tab1','Tab-1'): n=['Purse','Flap','Latch','Stud','Tab1','Tab-1','Belt']
    else: n=[x for x in low if x not in('Club','R_Palm','L_Palm','Purse','Flap','Latch','Stud')]
    V,F,o=[],[],0
    for x in n:
        v,f=low[x]; f=f[abs(v[f][:,:,0]).max(1)<.262] if x=='Doublet' and k!='Doublet' else f; V.append(v); F.append(f+o); o+=len(v)
    return Tree(np.vstack(V),np.vstack(F))
def rays(tree,p,n,m=32,far=.10):
    a=np.zeros(len(p)); x=unit(np.cross(n,np.eye(3)[np.abs(n).argmin(1)])); y=np.cross(n,x); rot=np.random.default_rng(4).uniform(0,6.28,len(p))
    for i in range(m): r=math.sqrt((i+.5)/m); g=i*2.39996323+rot; d=x*(r*np.cos(g))[:,None]+y*(r*np.sin(g))[:,None]+n*math.sqrt(1-r*r); t=tree.rays(p+n*.0012,d,far)[0]; a+=np.minimum(t/far,1)**.7
    return a/m
if __name__=='__main__':
  for key in sys.argv[1:]:
    q=geo(key); N=q['size']; N2=2*N; k,t,w=grid(q,N2); lab=q['lab'][t]; Nw=np.zeros((len(k),3)); mat=np.zeros(len(k),'i2'); cav=np.zeros(len(k)); hp=np.zeros((len(k),3)); names=[]; miss=0
    pos=at(q,q['v'],t,w); n0=unit(at(q,q['n'],t,w))
    for l in np.unique(lab):
        V,F,M,NN,cv=high(l); T=Tree(V,F); s=np.flatnonzero(lab==l); e=EXT[l]; tt,i,uv=T.rays(pos[s]+n0[s]*e,-n0[s],2.6*e); ok=i>=0
        j=np.maximum(i,0); b=np.c_[1-uv.sum(1),uv]; hn=unit(np.einsum('ij,ijk->ik',b,NN[F[j]])); fn=T.N[j]; ok&=((hn*n0[s]).sum(1)>.05)&((fn*n0[s]).sum(1)>-.2); x=pos[s]+n0[s]*(e-np.where(ok,tt,0))[:,None]
        if (~ok).any():
            r=s[~ok]; pt,i2,_=T.near(pos[r]); g=T.N[i2]; good=((g*n0[r]).sum(1)>.2); hn[~ok]=np.where(good[:,None],g,n0[r]); j[~ok]=i2; x[~ok]=pt; b[~ok]=1/3; miss+=int((~good).sum())
        Nw[s]=hn; hp[s]=x; cav[s]=(b*cv[F[j]]).sum(1); u,inv=np.unique(M[j],return_inverse=True)
        for a,z in enumerate(u):
            if z not in names: names.append(str(z))
            mat[s[inv==a]]=names.index(z)
        print(key,l,'rays that missed',round(float((~ok).mean()),4),u.tolist(),flush=True)
    hidm=q['hid'][t]; tn=encode(q,t,n0,Nw); tn[hidm]=[0,0,1]
    # 2 x 2 samples -> one texel
    r,c=np.divmod(k,N2); d=(r//2)*N+c//2; cnt=np.bincount(d,minlength=N*N); own=cnt>0; mean=lambda a: np.stack([np.bincount(d,a[:,i],N*N) for i in range(a.shape[1])],1)/np.maximum(cnt,1)[:,None]
    out=dict(own=own.reshape(N,N),normal=unit(mean(tn)).reshape(N,N,3).astype('f4'),world=unit(mean(Nw)).reshape(N,N,3).astype('f4'),smooth=unit(mean(n0)).reshape(N,N,3).astype('f4'),pos=mean(hp).reshape(N,N,3).astype('f4'),lowpos=mean(pos).reshape(N,N,3).astype('f4'),cav=mean(cav[:,None]).reshape(N,N).astype('f4'))
    first=np.full(N*N,-1); first[d[::-1]]=np.arange(len(d))[::-1]; ft=np.maximum(first,0); out['tri']=np.where(own,t[ft],-1).reshape(N,N); out['mat']=np.where(own,mat[ft],-1).reshape(N,N).astype('i2'); out['names']=np.array(names)
    ao=np.ones(N*N); fine=np.ones(N*N); lb=np.where(own,q['lab'][t[ft]],''); P0=out['lowpos'].reshape(-1,3).astype(float); N0=out['smooth'].reshape(-1,3).astype(float); H=out['pos'].reshape(-1,3).astype(float); HN=out['world'].reshape(-1,3).astype(float)
    for l in np.unique(lb[own]):
        s=np.flatnonzero(lb==l); ao[s]=rays(occluders(l),P0[s],N0[s])
        if l not in('LEye','REye'): V,F,*_=high(l); fine[s]=.35+.65*rays(Tree(V,F),H[s],unit(HN[s]*.5+N0[s]),20,.022)
        print(key,l,'AO',ao[s].mean().round(3),flush=True)
    g=lambda a: nd.gaussian_filter(a,2.5); A=ao.reshape(N,N); w_=own.reshape(N,N).astype(float); A=np.where(own.reshape(N,N),g(A*w_)/np.maximum(g(w_),1e-3),1); out['fine']=fine.reshape(N,N).astype('f4'); out['ao']=(A*fine.reshape(N,N)).astype('f4'); np.savez(P/f'work/uv2/{key}_bake.npz',**out); png(out['normal']*.5+.5,P/f'work/uv2/{key}_normal.png'); png(np.repeat(out['ao'][...,None],3,2),P/f'work/uv2/{key}_ao.png'); print(key,'baked, texels',own.mean().round(3),'without a surface',miss,names)
