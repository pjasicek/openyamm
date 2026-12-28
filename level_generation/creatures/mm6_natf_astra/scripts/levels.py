"""Far levels and shadow copies on LOD0's own textures: levels.py [folder]: folder/{mm6_natf,mm6_natf_blade_astra,mm6_natf_shield_astra}.glb with LOD0 only -> the same files with 3 levels and 4 shadows.
Every piece has a triangle share of its own (hidden faces included, so that closed pieces stay closed) and is collapsed onto corners that exist (meshoptimizer): joint weights and texture places stay those of LOD0.
Feathers and locks are laid new on their own points: a bent blade of three triangles, then one, then every second one wider. A lining (the same triangle turned round) goes where rays still see a back.
The collapse and its helpers follow mm8_m632_astra/scripts/paint/levels.py."""
import os
os.environ['OMP_NUM_THREADS']='1'      # the parent uses the tree too: with a team of threads the forked workers hang
os.environ.setdefault('MKL_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','2')
import sys,ctypes,json,collections
from stage import *
from geo import Tree
from glblib import Glb
from multiprocessing import get_context
R_=P/(sys.argv[1] if len(sys.argv)>1 else 'work/cand/ready'); SO=P.parent/'mm8_m632_astra/work/claude/meshopt.so'; lib=ctypes.CDLL(str(SO)); fn=lib.meshopt_simplifyWithAttributes; fn.restype=ctypes.c_size_t; vp=lambda x:x.ctypes.data_as(ctypes.c_void_p); SPARSE,PRUNE,REG,PERM=2,8,16,32
def simplify(f,v,at,wt,goal,opt):
    f=np.ascontiguousarray(f,'u4').ravel(); v=np.ascontiguousarray(v,'f4'); at=np.ascontiguousarray(at,'f4'); wt=np.ascontiguousarray(wt,'f4'); lock=np.zeros(len(v),'u1'); o=np.zeros(len(f),'u4'); e=ctypes.c_float()
    n=fn(vp(o),vp(f),ctypes.c_size_t(len(f)),vp(v),ctypes.c_size_t(len(v)),ctypes.c_size_t(12),vp(at),ctypes.c_size_t(at.shape[1]*4),vp(wt),ctypes.c_size_t(len(wt)),vp(lock),ctypes.c_size_t(goal*3),ctypes.c_float(1e9),ctypes.c_uint(opt|SPARSE),ctypes.byref(e)); return o[:n].reshape(-1,3).astype(int)
def clean(F,V): a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); return F[np.linalg.norm(a,axis=1)>1e-9]
T=json.loads((P/'scripts/levels.json').read_text()); STEP=[{'Cap':1,'Cuff.R':1,'HipFur':1},{'Cap':2,'Cuff.R':2,'HipFur':2},{'Cap':3,'Cuff.R':3,'HipFur':4}]; WIDE={1:1.35,2:2.0,3:2.8,4:3.4}      # far away fewer and wider feathers
PLUME={'Cap':15,'Cuff.R':15,'HipFur':18}
rig=np.load(P/'work/rig.npz',allow_pickle=True); RP=rig['parts'].astype(str)[rig['part']]
def load(name,key,skin):
    z=Glb(R_/(name+'.glb')); assert len(z.d['meshes'])==1,'LOD0 only, please'; ix=np.load(P/f'work/lod/{key}_index.npz'); q=[]
    for p,w in zip(z.d['meshes'][0]['primitives'],(('Body','Head') if skin else ('Gear',))):
        a=p['attributes']; x=dict(p=p,V=z.acc(a['POSITION']).astype(float),N=z.acc(a['NORMAL']).astype(float),T=z.acc(a['TEXCOORD_0']).astype(float),F=z.acc(p['indices']).reshape(-1,3).astype(int),lab=ix[w+'_lab'].astype(str),vi=ix[w+'_vi'])
        if skin: x.update(J=z.acc(a['JOINTS_0']).astype(int),W=z.acc(a['WEIGHTS_0']).astype(float))
        q.append(x)
    return z,q
FR=[('Standing',(0,)),('Walk2',(.1,)),('Jog',(.55,)),('Sprint',(.4,)),('Attack',(.3,.543)),('Cast',(.4,)),('Death',(.44,)),('Dead',(1,))]
def poses(q,s):
    o=[]
    for c,us in FR:
        s.load(c)
        for u in us: o.append(np.einsum('vk,vkab,vb->va',q['W'],s.M[int(round(u*(len(s.t)-1)))][q['J']][:,:,:3],np.c_[q['V'],np.ones(len(q['V']))]))
    return o
def plumes(x,n,l):
    """triangles of one kind of feather on their own points; returns F and new corners as (corner of LOD0, how far out from the middle line)"""
    k=np.flatnonzero(RP==n); size=PLUME[n]; F=x['F'][x['lab']==n]; vi=x['vi']; fn_=np.cross(x['V'][F[:,1]]-x['V'][F[:,0]],x['V'][F[:,2]]-x['V'][F[:,0]]); at=collections.defaultdict(list)
    for f,n_ in zip(F,fn_):
        for c in f: at[int(vi[c])].append((int(c),n_))
    src,mid,wide,tri,own=[],[],[],[],[]; backs=[]; fix={}
    for q in range(len(k)//size):
        if q%STEP[l][n]: continue
        i=k[q*size:(q+1)*size]; X=rig['v'][i]; rows=[(0,1),(3,4),(6,7),(9,10)]; ax=X[-6:].mean(0)-X[:2].mean(0); ax/=np.linalg.norm(ax); up=np.cross(X[rows[1][1]]-X[rows[1][0]],ax)
        # the upper side of the feather is the one with the corners L, R of its rows; take the corner whose faces look that way
        have=lambda j: at.get(int(i[j]))
        ref=np.sum([m for j in (3,4,6,7) for _,m in at.get(int(i[j]),[])],0) if any(have(j) for j in (3,4,6,7)) else None
        if ref is None: continue
        g=lambda j: max(have(j),key=lambda o:o[1]@ref/(np.linalg.norm(o[1])+1e-12))[0] if have(j) else None
        tip=max((j for j in range(9,size) if have(j)),key=lambda j:(X[j]-X[0])@ax,default=None); w=[np.linalg.norm(X[a]-X[b]) for a,b in rows]; r=int(np.argmax(w[1:3]))+1; a0,b0=g(0) if have(0) else g(3),g(1) if have(1) else g(4); a1,b1=g(rows[r][0]),g(rows[r][1])
        if tip is None or None in (a0,b0): continue
        t=g(tip); base=len(src)
        def put(c,m,s_): src.append(c); mid.append(m); wide.append(s_); return len(src)-1
        V=x['V']; flip=lambda t_: t_ if np.cross(P_(t_[1])-P_(t_[0]),P_(t_[2])-P_(t_[0]))@ref>0 else t_[::-1]
        P_=lambda c:fix[c] if c in fix else (lambda m:V[src[c]] if m is None else m+(V[src[c]]-m)*wide[c])(mid[c])
        m0=(V[a0]+V[b0])/2
        n0_=len(tri)
        if l==0 and None not in (a1,b1):
            m1=(V[a1]+V[b1])/2
            if n!='Cuff.R': c=[put(a0,m0,1.),put(b0,m0,1.),put(b1,m1,1.4),put(a1,m1,1.4),put(t,None,1.)]; tri+=[flip(z_) for z_ in ((c[0],c[1],c[2]),(c[0],c[2],c[3]),(c[3],c[2],c[4]))]
            else: c=[put(a0,m0,0.),put(b1,m1,1.2),put(a1,m1,1.2),put(t,None,1.)]; tri+=[flip(z_) for z_ in ((c[0],c[1],c[2]),(c[2],c[1],c[3]))]      # a kite: its root lies under the row above
        else:      # one triangle: the widest row carried back to the root (some roots have no width of their own)
            A1,B1=(V[a1],V[b1]) if None not in (a1,b1) else (V[a0],V[b0]); h_=(B1-A1)/2*WIDE[STEP[l][n]]; c=[put(a1 if a1 is not None else a0,None,1.),put(b1 if b1 is not None else b0,None,1.),put(t,None,1.)]; fix[c[0]]=m0-h_; fix[c[1]]=m0+h_; tri.append(flip(tuple(c)))
        if n=='HipFur': fix[c[-1]]=V[t]+(V[t]-m0)*T['longer'][l]      # fewer locks cover as much
        own+=[q]*(len(tri)-n0_); backs.append((q,[t_[::-1] for t_ in tri[n0_:]]))      # its underside has the same outline, or its own back shows from above; used only where rays see it
    src=np.array(src); v=np.array([V_ if m is None else m+(V_-m)*s_ for V_,m,s_ in zip(x['V'][src],mid,wide)])
    for c_,p_ in fix.items(): v[c_]=p_
    return src,v,np.array(tri),np.array(own),backs
GARMENT=['Waist','Plate','Rim','Plate.Back','Collar','HipCord.R','Legging.L','Legging.R','Band','Panel.L','Necklace']
class Air:
    """Room between skin and garments on the far levels: a flat triangle of skin cuts through a belt that lies 3 mm above it. Skin under a garment goes in, the garment goes out along the normal of the skin."""
    def __init__(s,q):
        V=np.vstack([x['V'] for x in q]); N=np.vstack([x['N'] for x in q]); o=len(q[0]['V']); F=np.vstack([q[0]['F'],q[1]['F']+o]); lab=np.r_[q[0]['lab'],q[1]['lab']]; sk=F[np.isin(lab,['Skin','Armour','Back','Head'])]; s.skin=Tree(V,sk); s.cloth=Tree(V,F[np.isin(lab,GARMENT+['Lining'])])
    def move(s,n,v,nrm,out,into):
        if n in GARMENT: return v+s.skin.near(v)[4]*out
        if n=='Skin': d,_,p,_,_=s.cloth.near(v,.05); under=((p-v)*nrm).sum(1)>-.002; return v-nrm*(into*(1-ss(.012,.030,d))*under)[:,None]
        return v
class Atlas:
    """Texture places for triangles that run over the edge of an island: the plane of the LOD0 face under the middle of the triangle, drawn together until all of it lies inside that island. Nothing foreign can show, the colour is the one of the place."""
    def __init__(s,x,res=1024):
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        F,n=x['F'],len(x['V']); e=np.vstack([F[:,:2],F[:,1:]]); s.isl=cc(sp.coo_matrix((np.ones(len(e)),e.T),shape=(n,n)),directed=False)[1]; s.x=x; s.res=res; s.map=np.full((res,res),-1,int); s.trees={}
        im=Image.new('I',(res,res),0); from PIL import ImageDraw; d=ImageDraw.Draw(im)
        for f in F: d.polygon([tuple(p) for p in x['T'][f]*res],fill=int(s.isl[f[0]])+1,outline=int(s.isl[f[0]])+1)
        s.map=np.asarray(im).astype(int)-1; b=np.array([[a,b_,1-a-b_] for a in np.linspace(0,1,7) for b_ in np.linspace(0,1,7) if a+b_<1.001]); s.b=b
    def inside(s,uv,isl):
        p=np.einsum('sk,tkc->tsc',s.b,uv); i=np.clip((p*s.res).astype(int),0,s.res-1); return (s.map[i[...,1],i[...,0]]==isl[:,None]).mean(1)
    def fit(s,n,V,N,U,J,W,F,src,every=False):
        """arrays of one piece; src = LOD0 corner of every point. Gives the arrays with own points for the triangles that had to be laid new"""
        x=s.x; isl=s.isl[src][F]; same=(isl==isl[:,:1]).all(1); ok=same&(s.inside(U[F],isl[:,0])>.93); b=np.flatnonzero(~ok|every)
        if not len(b): return V,N,U,J,W,F,0
        if n not in s.trees: lab=np.where(np.isin(x['lab'],['Armour','Back']),'Skin',np.where(np.isin(x['lab'],EYES),'Orb',x['lab'])); f0=x['F'][lab==n]; s.trees[n]=(Tree(x['V'],f0),f0)
        t,f0=s.trees[n]; P_=V[F[b]]; m=P_.mean(1); i=t.near(m)[1]; f=f0[i]; A,B,C_=(x['V'][f[:,k]] for k in range(3)); e1,e2=B-A,C_-A; G_=np.stack([np.stack([(e1*e1).sum(1),(e1*e2).sum(1)],1),np.stack([(e1*e2).sum(1),(e2*e2).sum(1)],1)],1); G_+=np.eye(2)*1e-12; ta,tb,tc=(x['T'][f[:,k]] for k in range(3)); r=P_-A[:,None]; h=np.stack([(r*e1[:,None]).sum(2),(r*e2[:,None]).sum(2)],2); w=np.einsum('tab,tkb->tka',np.linalg.inv(G_),h); uv=ta[:,None]+w[...,:1]*(tb-ta)[:,None]+w[...,1:]*(tc-ta)[:,None]
        mid=(ta+tb+tc)/3; c=uv.mean(1); I_=s.isl[f[:,0]]; c=np.where((s.inside(np.repeat(c[:,None],3,1),I_)>.5)[:,None],c,mid); d=uv-uv.mean(1,keepdims=True); d*=np.minimum(1,.06/(np.linalg.norm(d,axis=2).max(1)+1e-9))[:,None,None]; out=np.repeat(mid[:,None],3,1)+(np.stack([ta,tb,tc],1)-mid[:,None])*.3; todo=np.ones(len(b),bool)
        for k in (1,.8,.6,.45,.3,.2,.1,.05):
            z=c[:,None]+d*k; g=todo&(s.inside(z,I_)>.98); out[g]=z[g]; todo&=~g
        k=len(V); c=F[b].ravel(); F=F.copy(); F[b]=np.arange(len(c)).reshape(-1,3)+k; return np.vstack([V,V[c]]),np.vstack([N,N[c]]),np.vstack([U,out.reshape(-1,2)]),np.vstack([J,J[c]]),np.vstack([W,W[c]]),F,len(b)
EYES=['Eye.L','Eye.R','Iris.L','Iris.R','Pupil.L','Pupil.R']
RING={'Waist':((14,None),(12,2),(10,1)),'Legging.L':((8,None),(7,1),(6,1)),'Legging.R':((8,None),(7,1),(6,1)),'HipCord.R':((9,None),(7,None),(4,None))}      # sides of a ring; None = every cord a strip of its own, else that many rows over all cords
def rings(x,n,l,out):
    """cords as closed strips round belt, ankle and thigh: a thin rope folds to a line in a collapse. Upper edge a little in and its normal up, lower edge out and its normal down, so that it still reads as a round cord"""
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    V=x['V']; f=x['F'][x['lab']==n]; ids=np.unique(f); u,to=np.unique(np.round(V[ids],5),axis=0,return_inverse=True); to=to.reshape(-1); at=np.full(len(V),-1); at[ids]=to; g=at[f]; c=cc(sp.coo_matrix((np.ones(2*len(g)),np.vstack([g[:,:2],g[:,1:]]).T),shape=(len(u),len(u))),directed=False)[1]; N_,rows=RING[n][l]; th=np.arange(N_)*2*np.pi/N_; edge=[]
    order=sorted(range(c.max()+1),key=lambda k:-u[c==k][:,1].mean()); c_top=order[0]
    for k in order:
        X=u[c==k]; lo,hi=X[:,[0,2]].min(0),X[:,[0,2]].max(0); m=(lo+hi)/2; a=np.arctan2(X[:,0]-m[0],X[:,2]-m[1]); r=np.hypot(X[:,0]-m[0],X[:,2]-m[1]); up,dn=[],[]
        for t in th:
            d=abs((a-t+np.pi)%(2*np.pi)-np.pi); w=np.exp(-(d/.30)**2); near=np.argsort(d)[:8]; y=(X[:,1]*w).sum()/w.sum(); h=max(.0035,np.ptp(X[near,1]-0)*.38); R=r[near].max(); o=np.array([np.sin(t),0,np.cos(t)]); q=np.array([m[0],y,m[1]]); up.append((q+o*(R+out-.002 if n=='HipCord.R' or k!=c_top else r[near].min()+.004)+[0,h,0],o+[0,.8,0])); dn.append((q+o*(R+out)-[0,h,0],o-[0,.8,0]))
        edge.append((up,dn))
    if rows: 
        mid=[(((a_[0]+b_[0])/2),((a_[1]+b_[1])/2)) for a_,b_ in zip(edge[len(edge)//2-1][1],edge[len(edge)//2][0])]; edge=[(edge[0][0],edge[-1][1])] if rows==1 else [(edge[0][0],mid),(mid,edge[-1][1])]
    elif n!='HipCord.R':      # belt and ankle: neighbours share their edge, a little in, so that nothing is open between the cords
        for (_,a_),(b_,_) in zip(edge[:-1],edge[1:]):
            for i in range(N_): p=(a_[i][0]+b_[i][0])/2-b_[i][1]*[1,0,1]/np.linalg.norm(b_[i][1]*[1,0,1])*.003; a_[i]=(p,a_[i][1]); b_[i]=(p,b_[i][1])
    P_,M_,T_=[],[],[]
    for up,dn in edge:
        b=len(P_); P_+=[q[0] for q in up+dn]; M_+=[q[1]/np.linalg.norm(q[1]) for q in up+dn]
        for i in range(N_): j=(i+1)%N_; T_+=[(b+i,b+N_+i,b+N_+j),(b+i,b+N_+j,b+j)]
    P_,M_,T_=np.array(P_),np.array(M_),np.array(T_); fn_=np.cross(P_[T_[:,1]]-P_[T_[:,0]],P_[T_[:,2]]-P_[T_[:,0]]); 
    if (fn_*M_[T_].mean(1)).sum()<0: T_=T_[:,::-1]
    return ids[np.argmin(np.linalg.norm(V[ids][None]-P_[:,None],axis=2),1)],P_,M_,T_
def clear(V,F,tag,gap,caps,arm):
    """Band, cup and belt of a level stand outside the flat skin of the same level: samples on every garment triangle, met by the skin further out along the radius, push its corners out. Without it the back came through the band on LOD3."""
    b=np.array([[i,j,5-i-j] for i in range(6) for j in range(6-i)])/5; pid=np.unique(np.round(V*2e4),axis=0,return_inverse=True)[1].reshape(-1); V=V.copy(); zc=V[np.unique(F[tag=='Waist'])][:,2].mean(); most=0.
    for g_,under,cap in zip(('Plate.Back','Plate','Rim','Waist'),(['Skin'],['Skin'],['Skin'],['Skin','Lining']),caps):
        U=V.copy()
        f=F[tag==g_]
        if not len(f): continue
        t=Tree(V,F[np.isin(tag,under)&~arm[F].any(1)])
        for _ in range(3):
            p=np.einsum('sk,tkc->tsc',b,V[f]).reshape(-1,3); o=(p-[0,0,zc])*[1,0,1]; r=np.linalg.norm(o,axis=1,keepdims=True); o/=r; h=t.ray(p+o*.04,-o,.04+gap)[0]; d=np.where(np.isfinite(h),.04+gap-h,0).reshape(len(f),-1).max(1)
            if d.max()<1e-4: break
            q=np.zeros(pid.max()+1); np.maximum.at(q,pid[f].ravel(),np.repeat(d,3)); k=np.unique(f); o=(V[k]-[0,0,zc])*[1,0,1]; o/=np.linalg.norm(o,axis=1,keepdims=True); V[k]+=o*np.minimum(q[pid[k]],np.maximum(0,cap-np.linalg.norm(V[k]-U[k],axis=1)))[:,None]; most=max(most,float(np.linalg.norm(V-U,axis=1).max()))
    print('  garments pushed out of the skin by at most mm',round(most*1000,1)); return V
VW=[(r,e) for e in (-25,15) for r in range(0,360,60)]+[(0,-60),(0,60)]
def rays(a):
    """rays of opus_wave/see_through.py on a level: triangles that are met from behind with nothing within 25 mm after"""
    c,V,J,W,F=a; s=S0; s.load(c); t=np.asarray(s.t); end=t[-1]; ks=[.25,.75] if any(k in c for k in ('Stand','Walk','Run','Jog','Sprint')) else (0,.2,.35,.5,.65,.8,1); out=[]
    for q in ks:
        k=min(int(np.searchsorted(t,end*q-1e-4)),len(t)-1); v=np.einsum('vk,vkab,vb->va',W,s.M[k][J][:,:,:3],np.c_[V,np.ones(len(V))])@C.T; tr=Tree(v,F); fn_=np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]])
        for az,e in VW:
            A,E_=np.radians([az,e]); r=np.array([np.cos(A),np.sin(A),0]); d=np.array([np.sin(A)*np.cos(E_),-np.cos(A)*np.cos(E_),np.sin(E_)]); u=np.cross(d,r); U,Y=v@r,v@u; g,h=np.meshgrid(np.arange(U.min(),U.max(),.016),np.arange(Y.min(),Y.max(),.016),indexing='ij'); m=(v@d).max()+.1; o=g.ravel()[:,None]*r+h.ravel()[:,None]*u+m*d; t0,i=tr.ray(o,-d,9.)[:2]; w=np.flatnonzero(np.isfinite(t0)); w=w[fn_[i[w]]@d<0]
            if not len(w): continue
            TF=Tree(v,F[fn_@d>0]); x=TF.ray(o[w]-d*(t0[w]-.001)[:,None],np.tile(-d,(len(w),1)),9.)[0]; w=w[~(x<.026)]
            if len(w): near_=TF.near(o[w]-d*t0[w][:,None],.0011)[0]; w=w[~(near_<.001)]
            out+=i[w].tolist()
    return out
def main():
    global S0
    z,q=load('mm6_natf','body',True); S0=Stage(R_/'mm6_natf.glb',{}); pv=[poses(x,S0) for x in q]; ext=np.ptp(q[0]['V'],axis=0).max(); prim=q[0]['p']; root=z.d['meshes'][0]; levels=[]; TAG={}; air=Air(q); atl=[Atlas(x) for x in q]
    for l in range(3):
        own=T['body'][l]; out=[]; tag=[]; own_=[]; BK=[]; NEW={}
        for x,pp,at_ in zip(q,pv,atl):
            at=np.hstack([x['N'],x['T']]+[p/ext for p in pp]); wt=np.r_[[.05]*3,[.25]*2,[.35]*(3*len(pp))]; lab=np.where(np.isin(x['lab'],['Eye.L','Eye.R','Iris.L','Iris.R','Pupil.L','Pupil.R']),'Orb',np.where(np.isin(x['lab'],['Armour','Back']),'Skin',x['lab'])); V,N,U,J,W,F=[[] for _ in range(6)]; o0=0
            for n in dict.fromkeys(lab):
                ow=None
                if n in PLUME:
                    src,v,f,ow,bk=plumes(x,n,l); BK+=[(len(out),n,q_,[tuple(int(k_)+o0 for k_ in u_) for u_ in t_]) for q_,t_ in bk]
                elif n in RING: src,v,nr,f=rings(x,n,l,T['out'][l])
                else:
                    goal=own.get(n,0)
                    if not goal: continue
                    f=x['F'][lab==n]; g=simplify(f,x['V'],at,wt,goal,0)
                    if len(g)>goal*1.08: g=simplify(f,x['V'],at,wt,goal,PERM)
                    g=clean(g,x['V']); src,f=np.unique(g,return_inverse=True); f=f.reshape(-1,3); v=x['V'][src]
                    v=air.move(n,v,x['N'][src],T['out'][l],T['in'][l])
                    if n in T['taller']: y_=(x['V'][x['F'][lab==n],1].min()+x['V'][x['F'][lab==n],1].max())/2; v[:,1]=y_+(v[:,1]-y_)*T['taller'][n][l]
                a_=(v,nr if n in RING else x['N'][src],x['T'][src],x['J'][src],x['W'][src],f)
                if n not in PLUME: *a_,new_=at_.fit(n,*a_,src,n in RING); NEW[n]=new_
                for lst,z_ in zip((V,N,U,J,W),a_): lst.append(z_)
                F.append(a_[5]+o0); src=a_[0]; o0+=len(src); tag+=[n]*len(f); own_+=[(n,int(i)) for i in ow] if ow is not None else [None]*len(f)
            out.append([np.concatenate(a) for a in (V,N,U,J,W,F)])
        out[0][0]=clear(out[0][0],out[0][5],np.array(tag)[:len(out[0][5])],T['gap'][l],T['push'][l],np.array([any(k_ in n_ for k_ in ('Arm','Forearm','Hand','Finger')) for n_ in S0.names])[out[0][3][np.arange(len(out[0][0])),out[0][4].argmax(1)].astype(int)])
        k=len(out[0][0]); V,J,W=(np.concatenate([a[i] for a in out]) for i in (0,3,4)); F=np.vstack([out[0][5],out[1][5]+k]); tag=np.array(tag); print('  laid new in the atlas',NEW); print(f'LOD{l+1} bare',len(F),{n:int((tag==n).sum()) for n in dict.fromkeys(tag)})
        with get_context('fork').Pool(12) as p: h=sum(p.map(rays,[(c,V,J,W,F) for c in S0.clips],1),[])
        cnt=np.bincount(np.array(h,int),minlength=len(F)); room=max(0,T['total'][l]-len(F)); pc=collections.Counter()
        for i in np.flatnonzero(cnt):
            if own_[i]: pc[own_[i]]+=int(cnt[i])
        cand=[(c_,'back',b_) for b_ in BK for c_ in [pc[b_[1],b_[2]]] if c_]+[(int(cnt[i]),'turn',int(i)) for i in np.flatnonzero(cnt) if not own_[i]]; cand.sort(key=lambda o_:-o_[0]/(len(o_[2][3]) if o_[1]=='back' else 1)); pick_=[]; left_=0
        for o_ in cand:
            k_=len(o_[2][3]) if o_[1]=='back' else 1
            if k_<=room: pick_.append(o_); room-=k_
            else: left_+=o_[0]
        print('  rays',len(h),{n:int(cnt[tag==n].sum()) for n in dict.fromkeys(tag) if cnt[tag==n].sum()},'lined',len(pick_),'of',len(cand),'left about',left_,'total',T['total'][l]-room)
        n0=len(out[0][5])
        for w,(a,b) in enumerate(((0,n0),(n0,len(F)))):
            V_,N_,U_,J_,W_,F_=out[w]; f=[list(F_[i-a][::-1]) for _,k_,i in pick_ if k_=='turn' and a<=i<b]+[list(u_) for _,k_,b_ in pick_ if k_=='back' and b_[0]==w for u_ in b_[3]]
            g_=[str(tag[i]) for _,k_,i in pick_ if k_=='turn' and a<=i<b]+[b_[1] for _,k_,b_ in pick_ if k_=='back' and b_[0]==w for u_ in b_[3]]; flat=[np.linalg.norm(np.cross(V_[t_[1]]-V_[t_[0]],V_[t_[2]]-V_[t_[0]]))<1e-9 for t_ in f]; f=[t_ for t_,z_ in zip(f,flat) if not z_]; g_=[t_ for t_,z_ in zip(g_,flat) if not z_]; TAG[f'LOD{l+1}_{w}']=np.array(list(tag[a:b].astype(str))+g_)
            if f: f=np.array(f); c=f.ravel(); nn=un(np.cross(V_[f[:,1]]-V_[f[:,0]],V_[f[:,2]]-V_[f[:,0]])); out[w]=[np.vstack([V_,V_[c]+np.repeat(nn,3,0)*.0004]),np.vstack([N_,np.repeat(nn,3,0)]),np.vstack([U_,U_[c]]),np.vstack([J_,J_[c]]),np.vstack([W_,W_[c]]),np.vstack([F_,np.arange(len(c)).reshape(-1,3)+len(V_)])]
        k=len(out[0][0]); V,J,W=(np.concatenate([a[i] for a in out]) for i in (0,3,4)); F=np.vstack([out[0][5],out[1][5]+k])
        with get_context('fork').Pool(12) as p: h=sum(p.map(rays,[(c,V,J,W,F) for c in S0.clips],1),[])
        print('  rays now',len(h),'triangles',len(F))
        levels.append(out)
    np.savez(P/'work/lod/levels_index.npz',**TAG)
    # shadows: the far bodies without texture seams, drawn in behind the surface
    sh=[]
    for g,src,deep in zip(T['shadow'],(1,1,2,2),(.004,.005,.007,.009)):
        a=levels[src]; V=np.vstack([a[0][0],a[1][0]]); J,W=(np.vstack([a[0][i],a[1][i]]) for i in (3,4)); F=np.vstack([a[0][5],a[1][5]+len(a[0][0])]); key=np.round(V,5); _,first,to=np.unique(key,axis=0,return_index=True,return_inverse=True); f=to.reshape(-1)[F]; f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,2]!=f[:,0])]; X=V[first]; f=clean(f,X); srt=np.unique(np.sort(f,1),axis=0,return_index=True)[1] if src==1 else np.arange(len(f)); f=f[srt] if g<len(f) else f
        s=[]
        for c,u in (('Walk2',.3),('Attack',.543),('Death',.5)): S0.load(c); s.append(np.einsum('vk,vkab,vb->va',W[first],S0.M[int(u*(len(S0.t)-1))][J[first]][:,:,:3],np.c_[X,np.ones(len(X))])/ext)
        o=simplify(f,X,np.hstack(s),[.35]*9,g,PRUNE); o=clean(o,X); n=np.zeros_like(X); c=np.cross(X[o[:,1]]-X[o[:,0]],X[o[:,2]]-X[o[:,0]]); [np.add.at(n,o[:,i],c) for i in range(3)]; n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; sh.append((X-n*deep,n,np.zeros((len(X),2)),J[first],W[first],o)); print('shadow',len(o))
    def add(like,V,N,U,J,W,F):
        u,i=np.unique(F,return_inverse=True); return {**like,'attributes':dict(POSITION=z.add(V[u],'VEC3',mm=True),NORMAL=z.add(np.where(np.linalg.norm(N[u],axis=1)[:,None]>.5,N[u],[0.,1,0]),'VEC3'),TEXCOORD_0=z.add(U[u],'VEC2'),JOINTS_0=z.add(np.where(W[u]>0,J[u],0),'VEC4',5121),WEIGHTS_0=z.add(W[u]/W[u].sum(1,keepdims=True),'VEC4')),'indices':z.add(i.reshape(-1,1),'SCALAR',5123)}
    name=root['name'].removesuffix('_LOD0')
    for l,a in enumerate(levels): z.d['meshes'].append(dict(name=f'{name}_LOD{l+1}',primitives=[add(x['p'],*b) for x,b in zip(q,a)]))
    for l,b in enumerate(sh): z.d['meshes'].append(dict(name=name+(f'_LOD{l}' if l else '')+'_Shadow',primitives=[add({k:v for k,v in prim.items() if k!='extensions'},*b)]))
    root['extras']={**root.get('extras',{}),'openyamm_lods':[1,2,3],'openyamm_shadow_lods':[4,5,6,7]}; z.write(R_/'mm6_natf.glb')
    for key in ('blade','shield'):
        z,q=load(f'mm6_natf_{key}_astra',key,False); x=q[0]; root=z.d['meshes'][0]; ext=np.ptp(x['V'],axis=0).max(); at=np.hstack([x['N'],x['T']]); lab=np.array([a.split('.',1)[1] for a in x['lab']]); lab[np.isin(lab,['Green','Tan','Hide'])]='Leaf'; name=root['name'].removesuffix('_LOD0')
        for l in range(3):
            fs=[]
            for n in dict.fromkeys(lab):
                goal=T[key][l].get(n,0)
                if goal: f=x['F'][lab==n]; g=simplify(f,x['V'],at,[.05]*3+[.2]*2,goal,0); g=simplify(f,x['V'],at,[.05]*3+[.2]*2,goal,PERM) if len(g)>goal*1.08 else g; fs.append(clean(g,x['V']))
            o=np.vstack(fs); u,i=np.unique(o,return_inverse=True); print(key,f'LOD{l+1}',len(o),[len(f) for f in fs]); z.d['meshes'].append(dict(name=f'{name}_LOD{l+1}',primitives=[{**x['p'],'attributes':dict(POSITION=z.add(x['V'][u],'VEC3',mm=True),NORMAL=z.add(x['N'][u],'VEC3'),TEXCOORD_0=z.add(x['T'][u],'VEC2')),'indices':z.add(i.reshape(-1,1),'SCALAR',5123)}]))
        for k,l in enumerate((1,1,2,3)): z.d['meshes'].append(dict(name=name+(f'_LOD{k}' if k else '')+'_Shadow',primitives=[{a_:b_ for a_,b_ in p.items() if a_!='extensions'} for p in z.d['meshes'][l]['primitives']]))      # shadows on the triangles of the levels
        root['extras']={**root.get('extras',{}),'openyamm_lods':[1,2,3],'openyamm_shadow_lods':[4,5,6,7]}; z.write(R_/f'mm6_natf_{key}_astra.glb')
if __name__=='__main__': main()
