"""Far levels and shadow meshes from the frozen near model. far_mesh.py [level ...] (lod1 lod2 lod3 shadow0..3)  -> work/claude/lod/<level>.npz
Every part is collapsed by itself onto old corners (far_qem.c), the error measured over poses of all clips, so the weights are those of the near
model. Then the visible levels are fitted to its surface (a collapse makes limbs thinner). Rings are low plates, the teeth a smooth arch; the rest is paint (far_bake.py)."""
import sys,ctypes,subprocess
PLAN=sys.argv[1:]; sys.argv=sys.argv[:1]
from shape import *
from scipy.sparse import coo_matrix,vstack,eye
from scipy.sparse.linalg import lsqr
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import importlib.util
sp_=importlib.util.spec_from_file_location('raster',W/'fast.py'); fast=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(fast)
RD=W.parents[0]/'reduce'; RD.mkdir(exist_ok=True); LD=W/'lod'; LD.mkdir(exist_ok=True); SO=RD/'far_qem.so'; SRC=Path(__file__).parent/'far_qem.c'
if not SO.exists() or SO.stat().st_mtime<SRC.stat().st_mtime: subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',str(SO),str(SRC),'-lm'],check=True)
QEM=ctypes.CDLL(str(SO)); ptr=lambda a: a.ctypes.data_as(ctypes.c_void_p)
T=A(tri); L=A(labels); M=A(materials); base=A(rest); clips_=np.load(W/'clips.npz')
POSES=[('Standing',[0]),('Walking',[0,8,15,23]),('Running',[0,20,44,66]),('Sprint',[0,18,36,54]),('Attack',[8,14,18,20,23,26,30]),('Hit',[4,7]),('Fidget',[18,30,44]),('Death',[8,16,22,30]),('Dead',[0])]
KEYS=[(clips_[c+'|R'][min(i,len(clips_[c+'|R'])-1)],clips_[c+'|p'][min(i,len(clips_[c+'|p'])-1)]) for c,ii in POSES for i in ii]
def posed(w,q): return np.stack([q]+[np.einsum('vj,vja->va',w,np.einsum('jab,vjb->vja',R,q[:,None]-base[None])+p) for R,p in KEYS])
def weld(F):
    use,inv=np.unique(F,return_inverse=True); u,first,to=np.unique(np.round(verts[use],3),axis=0,return_index=True,return_inverse=True); return use[first],to.reshape(-1)[inv.reshape(F.shape)]
def comps(F,n):
    g=coo_matrix((np.ones(F.size),(F.ravel(),np.roll(F,1,1).ravel())),shape=(n,n)); return connected_components(g,directed=False)[1][F[:,0]]
def collapse(F,goal,importance=None,lock=None):
    """F: rows of old corners -> rows of old corners, fewer"""
    ids,f=weld(F); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])].astype('i4').copy(order='C'); X=np.ascontiguousarray(posed(skin[ids],verts[ids]),'f8'); w=np.r_[8.,np.ones(len(KEYS))]; fw=np.ones(len(f)) if importance is None else np.ascontiguousarray(importance(verts[ids][f].mean(1),f,ids),'f8')
    lk=np.zeros(len(ids),'u1') if lock is None else lock(verts[ids],ids).astype('u1'); out=np.ones(len(f),'u1'); err=ctypes.c_double(); n=QEM.qem(len(ids),len(f),len(X),ptr(X),ptr(f),ptr(fw),ptr(lk),ptr(w),int(goal),ctypes.byref(err),ptr(out)); f=f[out>0]; assert len(f)==n; return ids[f]
SKIN=T.max(1)<NSKIN; BODY=T[SKIN]; ARMCUT=None; BL=L[BODY[:,0]]; BM=M[SKIN]; joint_=lambda n: joints[n]
def body_importance(k):
    head,hand,foot,hidden=k
    def imp(c,f,ids):
        x,y,z=c.T; a=abs(x); w=np.ones(len(c)); lab=L[ids[f[:,0]]]
        w[y>1500]=head; w[(y>1520)&(z>40)]=head*1.8; ear=lab=='Ear'; w[ear]=head*2.5; hands=(a>200)&(y<930)&(y>640)&np.isin(lab,['LPalm','RPalm','LDigits','RDigits']); w[hands]=hand; w[(y<110)]=foot
        cuffed=np.isin(lab,['LArm','RArm'])&(y>955)&(y<1125); w[cuffed]=hidden; w[(y>1470)&(y<1560)&(z<-40)&(a<60)]=.3        # under the bracers; under the mane
        w[(z>60)&(y>1478)&(y<1552)&(a<66)]*=.7; return w
    return imp
def ear_lock(q,ids):
    k=np.zeros(len(q),bool)
    for s in (-1,1): ear=np.flatnonzero((L[ids]=='Ear')&(s*q[:,0]>0)); k[ear[np.argmax(s*q[ear,0]+.6*q[ear,1])]]=True; k[ear[np.argmax(s*q[ear,0])]]=True
    return k
def tip_lock(q,ids):
    """the point of every claw"""
    k=np.zeros(len(q),bool); return k
def pieces(label,goal,**kw):
    F=T[np.isin(L[T[:,0]],label if isinstance(label,(list,tuple)) else [label])]; i,f=weld(F); c=comps(f,len(i)); out=[]
    for j in np.unique(c): out.append(collapse(F[c==j],goal,**kw))
    return np.vstack(out)
def claws(label,goal):
    F=T[L[T[:,0]]==label]; i,f=weld(F); c=comps(f,len(i)); out=[]
    for j in np.unique(c):
        G=F[c==j]; u=np.unique(G); m=verts[u].mean(0); r=verts[u]-m; ax=np.linalg.svd(r,full_matrices=False)[2][0]; t=r@ax; near=lambda s: np.sort(abs(t-s))[:4].sum(); # the point is where the section is smallest
        wide=lambda s: np.linalg.norm((r-np.outer(t,ax))[abs(t-s)<8],axis=1).max(); tip=u[np.argmax(t)] if wide(t.max())<wide(t.min()) else u[np.argmin(t)]; tp=verts[tip]
        out.append(collapse(G,goal,lock=lambda q,ids: np.linalg.norm(q-tp,axis=1)<.5))
    return np.vstack(out)
def hair(goals):
    F=T[L[T[:,0]]=='Mane']; i,f=weld(F); c=comps(f,len(i)); size=sorted(np.unique(c),key=lambda j:-(c==j).sum()); out=[]
    for j,g_ in zip(size,goals):
        if g_: out.append(collapse(F[c==j],g_,importance=lambda q,f_,ids: np.where((q[:,2]>-60)&(q[:,1]<1560),.5,1.)+np.where(q[:,1]<1400,1.5,0)))
    return np.vstack(out)
def fit(F,surface,cap,hold=None,rounds=3):
    """moves corners in the rest pose so that the coarse surface lies on the near one: least squares over points of the near surface"""
    ids,f=weld(F); q=verts[ids].copy(); rng=np.random.default_rng(1); S=verts[surface]; ar=np.linalg.norm(np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0]),axis=1); n=min(60000,max(4000,len(f)*40)); pick=rng.choice(len(S),n,p=ar/ar.sum()); b=rng.dirichlet((1,1,1),n); P=np.einsum('ij,ijk->ik',b,S[pick]); PN=np.cross(S[:,1]-S[:,0],S[:,2]-S[:,0])[pick]; PN/=np.linalg.norm(PN,axis=1)[:,None]+1e-9; q0=q.copy(); h_=np.zeros(len(q),bool) if hold is None else hold(q,ids)
    for _ in range(rounds):
        d,h=fast.nearest(P*.001,q*.001,f,.05); ok=h>=0; t=q[f[h]]; fn=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); fn/=np.linalg.norm(fn,axis=1)[:,None]+1e-9; ok&=(fn*PN).sum(1)>.3; r=((P-t[:,0])*fn).sum(1); ok&=abs(r)<25; k=np.flatnonzero(ok); tt,nn=t[k],fn[k]; pr=P[k]-r[k,None]*nn
        a_,b_,c_=tt.transpose(1,0,2); A2=np.einsum('ij,ij->i',np.cross(b_-a_,c_-a_),nn); u=np.einsum('ij,ij->i',np.cross(c_-b_,pr-b_),nn)/A2; v_=np.einsum('ij,ij->i',np.cross(a_-c_,pr-c_),nn)/A2; bc=np.clip(np.c_[u,v_,1-u-v_],0,1); bc/=bc.sum(1)[:,None]
        rows=np.repeat(np.arange(len(k)),9); cols=(f[h[k]][:,:,None]*3+np.arange(3)).reshape(-1); dat=(bc[:,:,None]*nn[:,None,:]).reshape(-1); B=coo_matrix((dat,(rows,cols)),shape=(len(k),3*len(q))); lam=np.sqrt(len(k)/len(q))*.35; reg=np.full(3*len(q),lam); reg[np.repeat(h_,3)]=1e4
        x=lsqr(vstack([B,coo_matrix((reg,(np.arange(3*len(q)),)*2))]).tocsr(),np.r_[r[k],reg*(q0-q).ravel()*.3],iter_lim=400)[0].reshape(-1,3); q=q+x; m=np.linalg.norm(q-q0,axis=1); q=q0+(q-q0)*np.minimum(1,cap/np.maximum(m,1e-6))[:,None]
    return ids,f,q
def normals_of(q,f):
    a,b,c=q[f].transpose(1,0,2); n=np.cross(b-a,c-a); fn=n/(np.linalg.norm(n,axis=1)[:,None]+1e-12); N=np.zeros_like(q); P_=[a,b,c]
    for k in range(3): u=P_[(k+1)%3]-P_[k]; w=P_[(k+2)%3]-P_[k]; ang=np.arccos(np.clip((u*w).sum(1)/(np.linalg.norm(u,axis=1)*np.linalg.norm(w,axis=1)+1e-12),-1,1)); np.add.at(N,f[:,k],fn*ang[:,None])
    l=np.linalg.norm(N,axis=1); big=np.argsort(np.linalg.norm(n,axis=1)); one=np.zeros_like(q); [one.__setitem__(f[big,k],fn[big]) for k in range(3)]; bad=l<.15; N[bad]=one[bad]      # a corner whose faces cancel takes its largest face
    return N/(np.linalg.norm(N,axis=1)[:,None]+1e-12)
def plates(corners,label,sink=15.):
    """a low plate for every ring: outline, thickness and the dark middle stay, the hole is paint"""
    out=[]
    for lab_ in label:
        F=T[(L[T[:,0]]==lab_)]; i,f=weld(F); c=comps(f,len(i))
        for j in np.unique(c):
            u=np.unique(F[c==j]); q=verts[u]; m=q.mean(0); r=q-m; ax=np.linalg.svd(r,full_matrices=False)[2]; n=ax[2]*np.sign(ax[2][0]*m[0]); up=ax[0]; side=np.cross(n,up); R_=np.linalg.norm(r-np.outer(r@n,n),axis=1).max(); hi=(r@n).max(); an=np.arange(corners)*2*np.pi/corners+np.pi/corners; k=1/np.cos(np.pi/corners)**.5
            ring=lambda s,h: m+R_*s*k*(np.cos(an)[:,None]*up+np.sin(an)[:,None]*side)+n*h; top,low=ring(.90,hi),ring(1.02,(r@n).min()-sink); f_=[(corners+a,corners+(a+1)%corners,(a+1)%corners) for a in range(corners)]+[(corners+a,(a+1)%corners,a) for a in range(corners)]+[(corners,corners+a+1,corners+a) for a in range(1,corners-1)]+[(0,a,a+1) for a in range(1,corners-1)]; f_=A(f_); pts=np.vstack([top,low])
            cn=np.cross(pts[f_[-1][1]]-pts[f_[-1][0]],pts[f_[-1][2]]-pts[f_[-1][0]]); f_=f_ if cn@n>0 else f_[:,::-1]; w=np.tile(skin[u].mean(0),(len(pts),1)); out.append((pts,f_,w))
    return out
def arch(cols,rows):
    t=verts[L=='Teeth']; xs=np.linspace(-1,1,cols); ang=xs*1.13; pts=[]
    for k in range(rows+1):
        for a_ in ang:
            x=63*np.sin(a_)/np.sin(1.13); z=np.interp(abs(x),[0,15,30,45,56,63],[142.6,141.2,136.5,128.,119.,107.]); lo=np.interp(abs(x),[0,30,45,63],[1484,1488,1490,1499]); hi=np.interp(abs(x),[0,30,45,63],[1533,1538,1547,1548]); pts.append([x,lo+(hi-lo)*k/rows,z-1.5])
    f_=[]
    for k in range(rows):
        for a in range(cols-1): p=k*cols+a; f_+=[(p,p+1,p+cols+1),(p,p+cols+1,p+cols)]
    pts=A(pts); f_=A(f_); n=np.cross(pts[f_[0][1]]-pts[f_[0][0]],pts[f_[0][2]]-pts[f_[0][0]]); f_=f_ if n[2]>0 else f_[:,::-1]; w=np.zeros((len(pts),len(names))); w[:,names.index(H)]=1; return [(pts,f_,w)]
SPEC=dict(      # skin, importance (head, hands, feet, under the bracer), mane (mass, locks), bracer, claw, toenail, corners of a leg ring / arm ring, tooth arch, cap of the fit
 lod1=dict(loop=8,body=2290,imp=(3.,3.,1.5,.05),hair=(290,24,24,24),cuff=84,claw=14,toe=8,ring=(7,7),arch=(11,1),cap=4.),
 lod2=dict(loop=6,body=850,imp=(3.,3.,1.2,.04),hair=(132,10,0,0),cuff=42,claw=8,toe=0,ring=(4,4),arch=(7,1),cap=9.),
 lod3=dict(loop=5,body=530,imp=(3.,3.,1.,.03),hair=(72,0,0,0),cuff=24,claw=6,toe=0,ring=(0,0),arch=(5,1),cap=14.),
 shadow0=dict(loop=6,body=880,imp=(2.,2.5,1.,.03),hair=(110,8,0,0),cuff=40,claw=8,cap=0),
 shadow1=dict(loop=5,body=740,imp=(2.,2.5,1.,.03),hair=(84,0,0,0),cuff=32,claw=8,cap=0),
 shadow2=dict(loop=4,body=430,imp=(2.,2.5,1.,.03),hair=(60,0,0,0),cuff=20,claw=6,cap=0),
 shadow3=dict(loop=3,body=246,imp=(2.,2.5,1.,.03),hair=(36,0,0,0),cuff=12,claw=4,cap=0))
import os,json
if os.environ.get('SPEC'): [SPEC[k].update(v_) for k,v_ in json.loads(os.environ['SPEC']).items()]
CUFF_=[]
for d_ in 'LR':
    u_=np.unique(T[L[T[:,0]]==d_+'Cuff']); q_=verts[u_]; m_=q_.mean(0); ax_=np.linalg.svd(q_-m_,full_matrices=False)[2][0]; t_=(q_-m_)@ax_; CUFF_.append((m_,ax_,t_.min(),t_.max()))
def cut_arms(F,deep=22.):
    """the skin inside a bracer is sliced by a plane `deep` mm behind each mouth and what lies between goes; the ends are closed after the collapse"""
    global verts,skin,labels,L
    new=[]
    for d_,(m,ax,lo,hi) in zip('LR',CUFF_):
        r=verts-m; t=r@ax; rad=np.linalg.norm(r-t[:,None]*ax,axis=1); arm=np.isin(L[:NSKIN],[d_+'Arm',d_+'Palm'])&(rad[:NSKIN]<75); arm=np.r_[arm,np.zeros(len(verts)-NSKIN,bool)]; hit=arm[F].all(1)&(t[F].max(1)>lo+deep)&(t[F].min(1)<hi-deep); made={}
        def mid(i,j,cut):
            global verts,skin,labels,L
            key=(min(i,j),max(i,j),cut)
            if key not in made:
                u=(cut-t[i])/(t[j]-t[i]); w=skin[i]*(1-u)+skin[j]*u; k=np.argsort(-w)[:4]; q=np.zeros_like(w); q[k]=w[k]/w[k].sum(); made[key]=len(verts); verts=np.vstack([verts,verts[i]*(1-u)+verts[j]*u]); skin=np.vstack([skin,q]); L=np.append(L,L[i]); t2.append(cut)
            return made[key]
        t2=[]
        for tri_ in F[hit]:
            for cut,up in ((lo+deep,False),(hi-deep,True)):
                poly=[]; 
                for a_ in range(3):
                    i,j=tri_[a_],tri_[(a_+1)%3]; ii,jj=((t[i]>=cut),(t[j]>=cut)) if up else ((t[i]<=cut),(t[j]<=cut))
                    if ii: poly.append(i)
                    if ii!=jj: poly.append(mid(i,j,cut))
                new+=[(poly[0],poly[k],poly[k+1]) for k in range(1,len(poly)-1)]
        F=F[~hit]
    return np.vstack([F,A(new,int).reshape(-1,3)])
ARMCUT=cut_arms(BODY)
TIPS=[]
for d_ in 'LR':
    F_=T[L[T[:,0]]==d_+'Claws']; i_,f_=weld(F_); c_=comps(f_,len(i_)); body_=np.flatnonzero(np.isin(L[:NSKIN],[d_+'Digits',d_+'Palm']))
    for j_ in np.unique(c_): u_=np.unique(F_[c_==j_]); dd=np.linalg.norm(verts[body_][:,None]-verts[u_][None],axis=2).min(1); TIPS.append(verts[body_[np.argmin(dd)]])
TIPS=A(TIPS)
def loop_lock(corners):
    """keeps a few corners of every cut end where they are, so the end stays inside the bracer"""
    i,f=weld(ARMCUT); e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); u,n=np.unique(e,axis=0,return_counts=True); rim=np.unique(u[n==1]); keep=[]
    for m,ax,lo,hi in CUFF_:
        side=np.linalg.svd(np.outer(ax,ax)-np.eye(3))[0][:,0]; up=np.cross(ax,side); r=verts[i[rim]]-m; t=r@ax; near=np.linalg.norm(r-t[:,None]*ax,axis=1)<80
        for half in (t<(lo+hi)/2,t>=(lo+hi)/2):
            k=np.flatnonzero(near&half&(t>lo)&(t<hi)); c=r[k]-r[k].mean(0); an=np.arctan2(c@up,c@side)
            for w in np.arange(corners)*2*np.pi/corners: keep.append(verts[i[rim[k[np.argmin(abs((an-w+np.pi)%(2*np.pi)-np.pi))]]]])
    keep=np.vstack([A(keep),TIPS]); return lambda q,ids_: ear_lock(q,ids_)|(np.linalg.norm(q[:,None]-keep[None],axis=2).min(1)<.5)
def caps(F):
    """closes the cut ends of the arms with a flat lid"""
    i,f=weld(F); e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); have={tuple(x) for x in e}; nxt={b:a for a,b in have if (b,a) not in have}; out=[]; seen=set()
    for s_ in list(nxt):
        if s_ in seen: continue
        loop=[s_]; seen.add(s_); k=nxt[s_]
        while k!=s_ and k in nxt and k not in seen: loop.append(k); seen.add(k); k=nxt[k]
        q=verts[i[loop]]
        if k==s_ and any(((abs((q-m)@ax-(lo+hi)/2)<(hi-lo)/2).all() and np.linalg.norm(q.mean(0)-m)<120) for m,ax,lo,hi in CUFF_): out+=[(i[loop[0]],i[loop[j]],i[loop[j+1]]) for j in range(1,len(loop)-1)]
    return np.vstack([F,A(out,int).reshape(-1,3)]),len(out)
def tuck(vs,fs,ids,name):
    """the arm behind a bracer's mouth goes towards its axis until no skin comes through the coarse bracer"""
    kind=[]; at=0
    for f in fs: kind.append(ids[at]); at+=len(f)
    off=np.r_[0,np.cumsum([len(v) for v in vs])]; sk=kind.index('Skin'); q=vs[sk]; f=fs[sk]-off[sk]
    for k,(m,ax,lo,hi) in zip([i for i,x in enumerate(kind) if x=='Cuff'],CUFF_):
        c=vs[k]; cf=fs[k]-off[k]; n=np.cross(c[cf[:,1]]-c[cf[:,0]],c[cf[:,2]]-c[cf[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-9; mid=c[cf].mean(1)-m; rad=mid-(mid@ax)[:,None]*ax; cf=cf[(n*rad).sum(1)/(np.linalg.norm(rad,axis=1)+1e-9)>.4]; same=q[:,0]*m[0]>0
        def through():
            use=np.flatnonzero(same[f].all(1)); b=np.random.default_rng(0).dirichlet((1,1,1),40); P=np.einsum('sk,fkc->fsc',b,q[f[use]]); w=(P-m)@ax; r_=np.linalg.norm((P-m)-w[...,None]*ax,axis=2); inside=(w>lo+6)&(w<hi-6)&(r_<95)
            d,h=fast.nearest(P.reshape(-1,3)*.001,c*.001,cf,.09); pt=c[cf[h]]; nn=np.cross(pt[:,1]-pt[:,0],pt[:,2]-pt[:,0]); nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
            return use,((((P.reshape(-1,3)-pt[:,0])*nn).sum(1)>-1.5)&(h>=0)).reshape(inside.shape)&inside,inside
        first=None
        for r in range(40):
            use,out,ins=through(); first=int(out.sum()) if first is None else first
            if not out.any(): break
            bad=np.unique(f[use[out.any(1)]]); w=(q[bad]-m)@ax; ok=(w>lo+2)&(w<hi-2); bad=bad[ok]; w=w[ok]; c0=m+w[:,None]*ax; q[bad]=c0+(q[bad]-c0)*.95
        print('TUCK',name,'side','L' if m[0]>0 else 'R','through before',first,'after',int(out.sum()),'of',int(ins.sum()),'rounds',r)
FALL=[(clips_[c+'|R'][i],clips_[c+'|p'][i]) for c in ('Death','Dead') for i in range(len(clips_[c+'|R']))]
def lift(q,w,least=.4):
    """no corner under the floor in any frame of Death or of the corpse: it is raised in that pose and the change goes back into the rest pose"""
    q=q.copy(); most=0
    for _ in range(4):
        for R,p in FALL:
            B=np.einsum('vj,jab->vab',w,R); y=np.einsum('vj,vj->v',w,np.einsum('jb,vjb->vj',R[:,1],q[:,None]-base[None])+p[:,1]); k=np.flatnonzero(y<least)
            if len(k): most=max(most,least-y[k].min()); q[k]+=np.linalg.solve(B[k],np.c_[0*k,least-y[k],0*k][:,:,None])[:,:,0]
    return q,most
def level(name):
    s=SPEC[name]; vs=[];fs=[];ws=[];ids=[]
    def add(kind,q,f,w):
        fs.append(f+sum(map(len,vs))); vs.append(q); ws.append(w); ids.extend([kind]*len(f))
    def part(kind,F,surface,hold=None):
        if s['cap']: i,f,q=fit(F,surface,s['cap'],hold)
        else: i,f=weld(F); q=verts[i].copy()
        add(kind,q,f,skin[i])
    soles=lambda q,ids_: (q[:,1]<12)|((L[ids_]=='Ear')&ear_lock(q,ids_))
    skin_,lids=caps(collapse(ARMCUT,s['body']-4*(s['loop']-2),importance=body_importance(s['imp']),lock=loop_lock(s['loop']))); print('LIDS',name,lids); part('Skin',skin_,BODY,soles)
    m=T[L[T[:,0]]=='Mane']; part('Hair',hair(s['hair']),m)
    for d in 'LR': part('Cuff',pieces(d+'Cuff',s['cuff']),T[L[T[:,0]]==d+'Cuff'])
    add_=[claws(d+'Claws',s['claw']) for d in 'LR']; [ (lambda i,f: add('Claws',verts[i].copy(),f,skin[i]))(*weld(F)) for F in add_]
    if s.get('toe'): [ (lambda i,f: add('Toes',verts[i].copy(),f,skin[i]))(*weld(pieces(d+'Toenails',s['toe']))) for d in 'LR']
    if s.get('ring') and s['ring'][0]: [add('Ring',*p_) for p_ in plates(s['ring'][0],['LRings','RRings'])]
    if s.get('ring') and s['ring'][1]: [add('Ring',*p_) for p_ in plates(s['ring'][1],['LCuffRings','RCuffRings'])]
    if s.get('arch'): [add('Teeth',*p_) for p_ in arch(*s['arch'])]
    tuck(vs,fs,ids,name)
    v_=np.vstack(vs); f=np.vstack(fs); w=np.vstack(ws); used,inv=np.unique(f,return_inverse=True); v_,w,f=v_[used],w[used],inv.reshape(-1,3); v_,up=lift(v_,w); print('LIFT',name,round(float(up),1)); n=normals_of(v_,f); assert np.allclose(w.sum(1),1,atol=1e-4) and (w>0).sum(1).max()<=4,((w>0).sum(1).max(),w.sum(1).min()); q=v_.copy(); q[:,1]=np.maximum(q[:,1],verts[:,1].min())
    np.savez(LD/(name+'.npz'),v=q*.001,f=f,w=w,n=n,ids=ids); from collections import Counter; print('LEVEL',name,len(f),dict(Counter(ids)),'corners',len(q),flush=True)
if __name__=='__main__':
    for n_ in PLAN or list(SPEC): level(n_)
