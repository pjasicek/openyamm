"""Paint-over chain of the wight on the frozen UVs, without Blender: rays instead (bvh.py).
paint.py bake            normals of the detailed mesh, occlusion -> work/claude/paint/bake_<which>.npz
paint.py views [set..]   1254 px renders that are painted over -> work/claude/paint/<set>_<view>.png
paint.py project [set..] painted pictures (references_repaint/<set>_<view>.png) -> texels
paint.py compose         fill, grade (claude/tune.json), alpha -> work/claude/maps/"""
import sys,json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.optimize import minimize
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1];sys.path[:0]=[str(P/'scripts'),str(P.parent/'claude_shared')]
from bvh import Tree;import sets
W=P/'work/claude';O=W/'paint';O.mkdir(exist_ok=True);R=P/'references_repaint';M=W/'maps';M.mkdir(exist_ok=True);N=2048;S=1254;K=2;G=ndimage.gaussian_filter;L=np.array([.2126,.7152,.0722]);BG=np.array([59,77,110])/255
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));unit=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
MAT=dict(skin='Skull Ear Throat Chest ChestC LDigit LPalm LWrist RDigit RPalm RWrist',nail='LNail RNail',void='Socket Nose Mouth',hair='Hair Underhair',wool='Wrap VFray LSleeve LFray LCuff LTails RSleeve RFray RCuff RTails Skirt',lining='Lining Under LInside RInside',rope='Belt Knot Ends Tuft',collar='CollarA CollarB CollarC StandB',iron='Crown Stud',eye='Eyes');MN=list(MAT);MOF={l:i for i,(k,s) in enumerate(MAT.items()) for l in s.split()}
FLAT=dict(skin=(.60,.61,.55),nail=(.50,.47,.38),void=(.07,.06,.06),hair=(.66,.65,.66),wool=(.43,.38,.32),lining=(.3,.26,.22),rope=(.62,.52,.44),collar=(.5,.5,.5),iron=(.5,.52,.55),eye=(1,1,1))
CUT={};LOOK='a'     # a and b: torn into fingers; c: whole cloth with a round sleeve end
def cutmap(mp):
    if mp not in CUT:a=np.asarray(Image.open(P/f"scripts/out/cut_{'shell' if mp=='strand' else mp}.png")).astype('f4')/255;CUT[mp]=(np.clip(G(a[...,3],1.0)*1.35,0,1) if mp!='strand' else np.ones(a.shape[:2],'f4'),G(a[...,0],.7))
    if mp=='hem' and CUT[mp][0].min()<.5 and 'hole' not in CUT:a=CUT[mp][0];CUT[mp]=(np.where(ndimage.binary_dilation(ndimage.binary_fill_holes(a>.5)&~(a>.5),iterations=8),1,a),CUT[mp][1]);CUT['hole']=1      # the Maestro robes have no holes
    return CUT[mp]
def saw(x,amp,f,seed):return amp*(np.sin(f*x+seed)+.6*np.sin(2.7*f*x+2*seed)+.4*np.sin(6.1*f*x+seed*3))
_r=np.random.default_rng(12);NF=31;FU=np.cumsum(_r.uniform(.6,1.4,NF));FU=(FU-FU[0])/(FU[-1]+1-FU[0]);FH=_r.uniform(.24,.62,NF)*np.where(np.arange(NF)%3==1,.6,1);FW=_r.uniform(.30,.62,NF)/NF
def slits(uv):
    """hem of A and B: slits between fingers of cloth, distance to the edge in u (+ = cloth)"""
    u,v=uv[:,0]%1,uv[:,1];d=np.full(len(u),9.,'f4')
    for c,h,w in zip(FU,FH,FW):x=(u-c-.010*np.sin(9*v+40*c)*(v-1)+.5)%1-.5;t=(v-(1-h))/h;hw=np.where(t>0,w*np.clip(t,0,1)**1.35,-(1-h-v)*.05-1e-4)+saw(v,.0005,70,c*9)*(t>0);d=np.minimum(d,abs(x)-hw)
    return d
TAILS=[(.08,.74,.115),(.27,.90,.125),(.47,.985,.125),(.68,.93,.13),(.89,.78,.13)]
def tail_ab(uv,flip):
    u,v=uv[:,0],uv[:,1];u=1-u if flip else u;d=np.full(len(u),-9.,'f4')
    for i,(c,e,w) in enumerate(TAILS):x=u-c-.02*np.sin(5*v+i);t=np.clip((v-.18)/(e-.18),0,1);hw=np.where(v<e,w*(1-t)**.75,-(v-e)*.4)+saw(v,.0035,45,i);d=np.maximum(d,hw-abs(x))
    return np.maximum(d,.24+saw(u,.008,30,1)-v)
def cut_at(mp,uv,look=None):
    """alpha and strand tone at places of the cut maps; no map: solid"""
    look=look or LOOK;al=np.ones(len(uv),'f4');to=np.full(len(uv),.55,'f4');cl=lambda d,w:np.clip(.5+d/w,0,1)
    for m in np.unique(mp):
        if m in ('','rope'):continue
        k=mp==m;c_=uv[k]
        if m=='vee':from parts import vdist;d=vdist(np.stack([c_[:,0],np.full(len(c_),-1.),c_[:,1]],-1));al[k]=cl(-d,.0020);continue
        a,t=cutmap(str(m));h,w=a.shape;c=[np.clip(c_[:,1]*h-.5,0,h-1),(c_[:,0]*w-.5)%w];A_=ndimage.map_coordinates(a,c,order=1,mode='nearest');to[k]=ndimage.map_coordinates(t,c,order=1,mode='nearest')
        if m=='hem':A_=cl(.985-c_[:,1],.01) if look=='c' else np.minimum(A_,cl(slits(c_),.0009))
        elif m in('curtainL','curtainR'):A_=cl(.985-.60*abs(2*c_[:,0]-1)**2.8+saw(c_[:,0],.004,9,1)-c_[:,1],.012) if look=='c' else cl(tail_ab(c_,m=='curtainR'),.012)
        elif m=='fray' and look=='c':A_=cl(.42-c_[:,1],.05)
        al[k]=A_
    return al,to
def geo(w):
    q=dict(np.load(W/f'geo_{w}.npz'));q['m']=q['m'].astype(str);q['map']=q['map'].astype(str);q['mat']=np.array([MOF[x] for x in q['m']]);return q
def raster(w):
    f=O/f'raster_{w}.npz'
    if f.exists():return dict(np.load(f))
    q=geo(w);uv=q['uv']*[N,-N]+[0,N];fa=np.full((N,N),-1,'i4');ba=np.zeros((N,N,3),'f4')
    for i,t in enumerate(uv):
        x0,y0=np.floor(t.min(0)-.5).astype(int);x1,y1=np.ceil(t.max(0)-.5).astype(int)+1;x0,y0=max(x0,0),max(y0,0);x,y=np.meshgrid(np.arange(x0,min(x1,N)),np.arange(y0,min(y1,N)))
        a,b,c=t;d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9 or not x.size:continue
        px,py=x+.5,y+.5;w1=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))/d;w2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))/d;k=(w1>=-1e-4)&(w2>=-1e-4)&(w1+w2<=1.0001);fa[y[k],x[k]]=i;ba[y[k],x[k]]=np.c_[1-w1[k]-w2[k],w1[k],w2[k]]
    o=fa>=0;at=lambda a:np.einsum('nk,nkj->nj',ba[o],a[fa[o]]);pos=np.zeros((N,N,3),'f4');nor=pos.copy();pos[o]=at(q['v'][q['f']]);nor[o]=unit(at(q['n']));al=np.ones((N,N),'f4');to=al*.55;al[o],to[o]=cut_at(q['map'][fa[o]],at(q['cut']));np.savez(f,face=fa,pos=pos,nor=nor,alpha=al,tone=to);print(w,'atlas used',round(float(o.mean()),3),flush=True);return dict(np.load(f))
HEAD_=('Skull','Ear','Socket','Nose','Mouth','Throat','Tendon','Ribs');UP=('Wrap','LSleeve','RSleeve','LCuff','RCuff')
HG=[(('Skull','Ear','Socket','Nose','Mouth','Throat'),HEAD_,.008),(('Hair',),('Hair',),.007),(('Underhair',),('Underhair','Hair'),.007),(('Wrap',),('Wrap',),.016),(('LSleeve','LCuff'),('LSleeve','LCuff'),.016),(('RSleeve','RCuff'),('RSleeve','RCuff'),.016),(('Skirt',),('Skirt',),.012),(('Belt','Knot','Ends'),('Belt','Knot','Ends'),.005),(('LTails',),('LTails',),.007),(('RTails',),('RTails',),.007),(('LDigit','LPalm','LNail','LWrist'),('Claw',),.006),(('RDigit','RPalm','RNail','RWrist'),('Fist',),.006)]
def bake():
    h=np.load(W/'frozen/high.npz');hm=h['m'].astype(str);low=np.load(W/'frozen/mesh0.npz');LT=Tree(low['v'],low['f']);rng=np.random.default_rng(1);z=rng.random((40,2));ph=2*np.pi*z[:,0];rr=np.sqrt(z[:,1]);HS=np.c_[rr*np.cos(ph),rr*np.sin(ph),np.sqrt(1-z[:,1])]
    Rr={w:raster(w) for w in ('Head','Body')};Q={w:geo(w) for w in Rr};out={w:Rr[w]['nor'].copy() for w in Rr};hit_={w:np.zeros((N,N),bool) for w in Rr}
    for lo,hi,e in HG:
        k=np.flatnonzero(np.isin(hm,hi));u,i=np.unique(h['f'][k],return_inverse=True);v,f,n=h['v'][u].astype(float),i.reshape(-1,3),h['n'][u].astype(float);T=Tree(v,f)
        for w in Rr:
            fa=Rr[w]['face'];q=Q[w];t=(fa>=0)&np.isin(q['m'],lo)[np.maximum(fa,0)]
            if not t.any():continue
            p,nn=Rr[w]['pos'][t].astype(float),Rr[w]['nor'][t].astype(float);o=p+nn*e;far=np.full(len(p),2.4*e);res=nn.copy();go=np.arange(len(p));ok=np.zeros(len(p),bool)
            for _ in range(5):
                d,j,_h=T.ray(o[go],-nn[go],3*e);g=(j>=0)&(np.nan_to_num(d,nan=9)<=far[go]);go,d,j=go[g],d[g],j[g]
                if not len(go):break
                fr=(T.fn[j]*nn[go]).sum(1)>.05;b=go[fr];jf=f[j[fr]];x=o[b]-nn[b]*d[fr][:,None];A,B,C=(v[jf[:,c]] for c in range(3));c_=np.cross(B-A,C-A);nn2=(c_*c_).sum(1)+1e-30;w0=(np.cross(C-B,x-B)*c_).sum(1)/nn2;w1=(np.cross(A-C,x-C)*c_).sum(1)/nn2;res[b]=unit(n[jf[:,0]]*w0[:,None]+n[jf[:,1]]*w1[:,None]+n[jf[:,2]]*(1-w0-w1)[:,None]);ok[b]=True
                s=~fr;o[go[s]]-=nn[go[s]]*(d[s]+2e-5)[:,None];far[go[s]]-=d[s];go=go[s]
            bad=(res*nn).sum(1)<.12;res[bad]=nn[bad];out[w][t]=res;hit_[w][t]=ok;print(w,lo[0],'texels',int(t.sum()),'hit',round(float(ok.mean()),3),flush=True)
        del T
    for w in Rr:np.savez(O/f'normal_{w}.npz',nw=out[w].astype('f4'),hit=hit_[w])
    occlusion()
ARM=lambda s:tuple(s+x for x in ('Sleeve','Cuff','Tails','Fray','Inside'))
OCC=[(tuple(sets.HEAD),tuple(sets.HEAD)+('Wrap',)),(('Wrap','VFray'),('Wrap','VFray','Belt','Knot')),(('Skirt','Under','Lining'),('Skirt','Under','Lining','Belt','Knot','Wrap')),(('Belt','Knot','Ends','Tuft'),('Belt','Knot','Ends','Tuft','Wrap','Skirt')),(ARM('L'),ARM('L')),(ARM('R'),ARM('R'))]+[(h,h) for h in (tuple(x+y for y in ('Digit','Palm','Nail','Wrist')) for x in 'LR')]
def occlusion():
    """every garment by itself: arms, sleeves and hair move, their outline must not be printed on the robe"""
    low=np.load(W/'frozen/mesh0.npz');lm=low['m'].astype(str);rng=np.random.default_rng(1);z=rng.random((40,2));ph=2*np.pi*z[:,0];rr=np.sqrt(z[:,1]);HS=np.c_[rr*np.cos(ph),rr*np.sin(ph),np.sqrt(1-z[:,1])]
    for w in ('Head','Body'):
        ra,q=raster(w),geo(w);fa=ra['face'][::2,::2];ao=np.ones(fa.shape,'f4');o=fa>=0
        for own_,by in OCC:
            t=o&np.isin(q['m'],own_)[np.maximum(fa,0)]
            if not t.any():continue
            LT=Tree(low['v'],low['f'][np.isin(lm,by)]);p,n=ra['pos'][::2,::2][t].astype(float),ra['nor'][::2,::2][t].astype(float);a=unit(np.cross(n,np.where(abs(n[:,2:])<.8,[[0,0,1.]],[[1.,0,0]])));b=np.cross(n,a);occ=np.zeros(len(p));lim=np.where(q['mat'][fa[t]]==MN.index('hair'),.02,.07)
            for x,y,z_ in HS:d,j,_=LT.ray(p+n*.0012,a*x+b*y+n*z_,.07);occ+=np.where((j>=0)&(np.nan_to_num(d,nan=9)<lim),1-np.nan_to_num(d)/lim,0)
            ao[t]=1-occ/len(HS)
        i=ndimage.distance_transform_edt(~o,return_distances=False,return_indices=True);ao=G(ao[tuple(i)],.7).repeat(2,0).repeat(2,1);z0=np.load(O/f'normal_{w}.npz');np.savez(O/f'bake_{w}.npz',nw=z0['nw'],ao=ao,hit=z0['hit']);print('BAKED',w,'mean occlusion',round(float(ao[ra['face']>=0].mean()),2),flush=True)
def frame(az,el):d=sets.axes(az,el);r=unit(np.cross([0,0,1.],d));return d,r,np.cross(d,r)
def own(s,q):
    D=sets.SETS[s];z=sets.CROP.get(s,(-9,9));c=q['v'][q['f']].mean(1)[:,2];return np.isin(q['m'],D['items'])&(c>=z[0])&(c<=z[1])
def layout(s,q):
    """per view: axes, middle; one scale for the whole set"""
    k=own(s,q);v=q['v'][np.unique(q['f'][k])];o={}
    for n,(a,e) in sets.SETS[s]['views'].items():d,r,u=frame(a,e);x,y=v@r,v@u;o[n]=dict(d=d,r=r,u=u,c=((x.min()+x.max())/2,(y.min()+y.max())/2),s=max(np.ptp(x),np.ptp(y)))
    size=max(a['s'] for a in o.values())*1.09;return k,o,size
def trace(q,k,A,size,n):
    """first solid surface of the faces k that look at the camera: face, barycentrics, depth"""
    T3=q['v'][q['f']];fn=np.cross(T3[:,1]-T3[:,0],T3[:,2]-T3[:,0]);k=np.flatnonzero(k&(fn@A['d']>0));u,i=np.unique(q['f'][k],return_inverse=True);v,f=q['v'][u],i.reshape(-1,3);T=Tree(v,f);g=((np.arange(n)+.5)/n-.5)*size;X,Y=np.meshgrid(g+A['c'][0],A['c'][1]-g);o=X.ravel()[:,None]*A['r']+Y.ravel()[:,None]*A['u']+5*A['d'];F=np.full(n*n,-1,'i4');B=np.zeros((n*n,3),'f4');Z=np.full(n*n,-9.,'f4');go=np.arange(n*n);e=-A['d'];dd=np.zeros(n*n)
    for _ in range(8):
        d,j,_h=T.ray(o[go]+dd[go][:,None]*e,e,9.);h=j>=0;go,d,j=go[h],d[h],j[h]
        if not len(go):break
        dd[go]+=d;x=o[go]+dd[go][:,None]*e;a,b,c=(v[f[j,y]] for y in range(3));c_=np.cross(b-a,c-a);n2=(c_*c_).sum(1)+1e-30;w0=(np.cross(c-b,x-b)*c_).sum(1)/n2;w1=(np.cross(a-c,x-c)*c_).sum(1)/n2;w=np.clip(np.c_[w0,w1,1-w0-w1],0,1);fk=k[j];al,_t=cut_at(q['map'][fk],np.einsum('nk,nkj->nj',w,q['cut'][fk]));ok=al>.5;y=go[ok];F[y]=fk[ok];B[y]=w[ok];Z[y]=x[ok]@A['d'];go=go[~ok];dd[go]+=3e-5
    return F.reshape(n,n),B.reshape(n,n,3),Z.reshape(n,n)
def views(names):
    Q={w:geo(w) for w in ('Head','Body')};BK={w:np.load(O/f'bake_{w}.npz') for w in Q};BK={w:(b['nw'],b['ao']) for w,b in BK.items()}
    for s in names:
        w=sets.SETS[s]['which'];q=Q[w];nw,ao=BK[w];k,o,size=layout(s,q)
        for n,A in o.items():
            F,B,Z=trace(q,k,A,size,S*K);h=F>=0;f,b=F[h],B[h];uv=np.einsum('nk,nkj->nj',b,q['uv'][f]);c=[(1-uv[:,1])*N-.5,uv[:,0]*N-.5];nn=unit(np.stack([ndimage.map_coordinates(nw[...,i],c,order=1,mode='nearest') for i in range(3)],-1));a=ndimage.map_coordinates(ao,c,order=1,mode='nearest');_,to=cut_at(q['map'][f],np.einsum('nk,nkj->nj',b,q['cut'][f]))
            Li=unit(A['d']-.7*A['r']+A['u']);fl=np.array([FLAT[x] for x in MN])[q['mat'][f]];hr=q['mat'][f]==MN.index('hair');fl=fl*np.where(hr,.45+1.0*to,1)[:,None];sh=(.40+.72*np.clip(nn@Li,0,1)+.10*np.clip(nn@A['d'],0,1))*(.35+.65*a);im=np.tile(BG,(S*K,S*K,1));im[h]=np.clip(fl*sh[:,None],0,1);im=im.reshape(S,K,S,K,3).mean((1,3));Image.fromarray((im*255+.5).astype('u1')).save(O/f'{s}_{n}.png');np.savez(O/f'z_{s}_{n}.npz',z=Z.astype('f4'))
        print('SET',s,list(o),'px per mm',round(S/1000/size,2),flush=True)
def figure(im):
    a=np.asarray(im,'f4')/255;b=np.median(np.r_[a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)],0);g=np.abs(np.stack([G(a[...,c],1.) for c in range(3)],-1)-b).max(2)<.05;g=ndimage.binary_opening(g,iterations=2);return ~ndimage.binary_dilation(g)
iou=lambda a,b:(a&b).sum()/max((a|b).sum(),1)
def project(names):
    for s in names:
        D=sets.SETS[s];w=D['which'];q=geo(w);Ra=raster(w);k,o,size=layout(s,q);t=(Ra['face']>=0)&k[np.maximum(Ra['face'],0)];X,Nn=Ra['pos'][t].astype(float),Ra['nor'][t].astype(float);V=list(o);C=np.zeros((len(X),len(V),3),'f4');We=np.zeros((len(X),len(V)),'f4');hair=q['mat'][Ra['face'][t]]==MN.index('hair');fig_=[]
        for j,n in enumerate(V):
            A=o[n];im=Image.open(R/f'{s}_{n}.png').convert('RGB').resize((S,S),Image.LANCZOS);z=np.load(O/f'z_{s}_{n}.npz')['z'];sil=z[::K,::K]>-5;fig=figure(im);sm=lambda m:G(m.astype('f4'),3)[::4,::4];A_,B_=sm(fig),sm(sil);c0=B_.shape[0]/2
            wp=lambda c,x,q_:(np.array([[1/x[2],0],[0,1/x[3]]]),np.array([c-(c+x[0]/q_)/x[2],c-(c+x[1]/q_)/x[3]]))
            def cost(x):Mx,tt=wp(c0,x,4);Mi=np.linalg.inv(Mx);return ((ndimage.affine_transform(A_,Mi,-Mi@tt,order=1)-B_)**2).mean()
            best=minimize(cost,[0,0,1,1],method='Nelder-Mead',options=dict(initial_simplex=[[0,0,1,1],[12,0,1,1],[0,12,1,1],[0,0,1.02,1],[0,0,1,1.02]],maxiter=220)).x
            if np.abs(best[2:]-1).max()>.04 or np.abs(best[:2]).max()>25:best=np.array([0,0,1.,1.])
            Mx,tt=wp(S/2,best,1);Mi=np.linalg.inv(Mx)
            if iou(ndimage.affine_transform(fig.astype('f4'),Mi,-Mi@tt,order=1)>.5,sil)<iou(fig,sil)+5e-4:best=np.array([0,0,1.,1.]);Mx,tt=wp(S/2,best,1);Mi=np.linalg.inv(Mx)
            arr=np.asarray(im,'f4')/255;al=np.stack([ndimage.affine_transform(arr[...,c],Mi,-Mi@tt,order=1,mode='nearest') for c in range(3)],-1);mf=ndimage.affine_transform(fig.astype('f4'),Mi,-Mi@tt,order=1)>.5;print(f'{s}_{n}: outline {iou(fig,sil):.3f} -> {iou(mf,sil):.3f} shift {best[0]:.1f},{best[1]:.1f} scale {best[2]:.3f},{best[3]:.3f}',flush=True)
            good=ndimage.binary_erosion(sil&mf,iterations=1 if s in('hair','hem') else 2);i=ndimage.distance_transform_edt(~good,return_distances=False,return_indices=True);al=al[tuple(i)];x,y=X@A['r'],X@A['u'];co=[(.5-(y-A['c'][1])/size)*S-.5,(.5+(x-A['c'][0])/size)*S-.5];sp=lambda m:ndimage.map_coordinates(m,co,order=1,mode='nearest')
            zc=ndimage.maximum_filter(z,3);cz=[c*K+.5 for c in co];zz=ndimage.map_coordinates(zc,cz,order=0,mode='nearest');zf=np.where(zc>-5,zc,np.nan);st=zc-ndimage.minimum_filter(np.where(zc>-5,zc,9),5);inn=ndimage.distance_transform_edt(st<.018)/K;vis=(X@A['d']>zz-.005);fc=Nn@A['d'];a_=.10 if not hair.any() else .05
            for c in range(3):C[:,j,c]=sp(al[...,c])
            Li=unit(A['d']-.7*A['r']+A['u']);lit=lambda n_:.40+.72*np.clip(n_@Li,0,1)+.10*np.clip(n_@A['d'],0,1);C[:,j]/=np.clip(lit(Nn)/lit(A['d'][None]),.5,1.35)[:,None]**.85    # the light of the render, known exactly, comes out of the picture again
            blue=(C[:,j,2]-C[:,j,0])/(C[:,j]@L+.02);vis=vis*(1-ss(.10,.25,blue))    # the blue ground of the picture never belongs to him
            We[:,j]=vis*ss(a_,.65,fc)*ss(.4,4,ndimage.map_coordinates(inn,cz,order=1,mode='nearest'));fig_.append(iou(mf,sil))
        if s=='face':kf=(1-ss(.045,.060,abs(X[:,0])))*ss(1.525,1.54,X[:,2])*ss(1.735,1.715,X[:,2])*(X[:,1]<-.07)*ss(.03,.12,We[:,0]);We[:,1:]*=(1-kf)[:,None]
        gain=np.ones((len(V),3));done=[0]
        for j in range(1,len(V)):
            nu,de=[],[]
            for r in done:
                m=np.minimum(We[:,j],We[:,r])>.25
                if m.sum()>300:nu.append(np.median(C[m,r]*gain[r],0)*m.sum());de.append(np.median(C[m,j],0)*m.sum())
            if nu:gain[j]=np.clip(np.sum(nu,0)/np.maximum(np.sum(de,0),1e-4),.72,1.35)
            done.append(j)
        C*=gain[None];we=We**np.where(hair,24,4)[:,None];out=(C*we[...,None]).sum(1)/np.maximum(we.sum(1),1e-12)[:,None];be=We.max(1);np.savez(O/f'proj_{s}.npz',idx=np.flatnonzero(t.ravel()),C=out.astype('f4'),best=be.astype('f4'));print(s,'gains',gain.round(2).tolist(),'seen well',round(float((be>.5).mean()),2),'at all',round(float((be>.05).mean()),2),flush=True)
if __name__=='__main__':
    a=sys.argv[1];n=sys.argv[2:] or [s for s in sets.SETS if s!='dagger']
    if a=='bake':bake()
    elif a=='ao':occlusion()
    elif a=='views':views(n)
    elif a=='project':project(n)
    elif a=='compose':import compose;compose.main()
