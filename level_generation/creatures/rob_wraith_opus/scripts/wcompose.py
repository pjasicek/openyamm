"""Fill and grade of the three wraiths -> work/claude/maps/w_*.png. Sources: the finished maps of the wight (cloth of A, folds of B, hands, hair) and the painted sets (wproj_*.npz). Numbers: tune.json.
wcompose.py [head] [body] [extra]"""
import sys,json
import paint
from paint import *
import wpaint
from gutter_fill import pad,coverage
T=json.loads((P/'scripts/tune.json').read_text());rgb=lambda n:np.array(T['col'][n])/255;lum=lambda c:c@L
def save(a,uv,own_,f,size):
    """empty texels take the nearest painted one, box scaled, gutters filled last"""
    i=ndimage.distance_transform_edt(~own_,return_distances=False,return_indices=True);a=a if a.ndim==3 else a[...,None];a=a[tuple(i)];n=a.shape[0]
    if size<n:a=a.reshape(size,n//size,size,n//size,-1).mean((1,3))
    im=pad((np.clip(a,0,1)*255+.5).astype('u1'),coverage(uv*[1,-1]+[0,1],size,size));Image.fromarray(im.repeat(3,2) if im.shape[2]==1 else im).save(M/f,optimize=True);print('saved',f,size,flush=True)
def ramp(rel,mid,hue=.0,lo=.25,hi=1.55):
    """brightness of a texel against its middle -> colour round a middle tone; dark places a little fuller, light ones a little paler"""
    r=np.clip(rel,0,2.2)[...,None];y=np.where(r>1,1+(r-1)*.9,r);c=mid*y;g=lum(c)[...,None];t=np.clip((r-1)*hue,-.3,.3);return np.clip(c*(1-t)+g*t,0,1)
def grain(l,src):
    mean=G(l*src,9)/np.maximum(G(src.astype('f4'),9),1e-3);g=np.where(src&(G(src.astype('f4'),9)>.6),l/np.maximum(mean,.01),np.nan);fin=np.isfinite(g)
    if fin.sum()<4000:return np.ones((8,8))
    H=64;y,x=np.unravel_index(np.argmax(ndimage.uniform_filter(fin.astype('f4'),2*H)),fin.shape);t=np.nan_to_num(g[max(y-H,0):y+H,max(x-H,0):x+H],nan=1.);t=np.r_[t,t[::-1]];return np.clip(np.c_[t,t[:,::-1]],.6,1.5)
def fill(col,pos,key,good,soft):
    """places no picture saw: colour of the nearest seen ones of the same part, with the grain of a clean patch"""
    for n in np.unique(key[key>=0]):
        m=key==n;src=m&good;bad=m&~good
        if not bad.any():continue
        if src.sum()<60:print('  no source',n,int(m.sum()));continue
        st=max(1,int(src.sum()//150000));P0,C0=pos[src][::st],col[src][::st];d,i=cKDTree(P0).query(pos[bad],k=min(24,len(P0)),workers=6);k=1/(d+.004)**2;C1=(C0[i]*k[...,None]).sum(1)/k.sum(1)[:,None];t_=grain(lum(col),src);r,c=np.nonzero(bad);C1=C1*t_[r%t_.shape[0],c%t_.shape[1]][:,None];t=soft[bad][:,None];col[bad]=C1*(1-t)+col[bad]*t;print(f'  part {n}: {int(m.sum())} texels, filled {bad.sum()/m.sum():.2f}')
    return col
def painted(at,names):
    """weighted sum of painted sets on one atlas"""
    num=np.zeros((N*N,3));den=np.zeros(N*N);b=np.zeros(N*N,'f4')
    for s in names:
        f=O/f'wproj_{s}.npz'
        if not f.exists():print('  not painted yet:',s);continue
        a=np.load(f);k=a['at']==at;i,C,be=a['idx'][k],a['C'][k].astype(float),a['best'][k].copy();z=raster(wpaint.AT[at])['pos'].reshape(-1,3)[i,2]
        if s=='skirtC':be*=ss(.29,.38,z)
        if s=='hemC':be*=ss(.41,.33,z)
        if s=='wrapC':be*=ss(1.045,1.06,z)*.999+.001*(z>0)
        w=be**3+1e-9*(be>0);num[i]+=C*w[:,None];den[i]+=w;b[i]=np.maximum(b[i],be)
    return (num/np.maximum(den,1e-12)[:,None]).reshape(N,N,3),b.reshape(N,N)
def tone(col,m,best,name,keep=0.):
    """one part to its middle colour, only by a gain per channel"""
    k=m&(best>.3);k=k if k.sum()>300 else m;md=np.median(col[k],0);g=np.clip(rgb(name)/np.maximum(md,.01),.4,2.5)**(1-keep);gl=lum(g*md)/lum(md);col[m]=col[m]*gl+(g-gl)*md*np.clip(lum(col[m])/lum(md),.3,1.6)[:,None];print(f'  {name}: {(md*255).round().astype(int).tolist()} -> {T["col"][name]}')
def skin_of(l,z):
    """neck above, breast below, one soft change"""
    t=ss(1.315,1.425,z)[:,None];return rgb('rust' if l!='c' else 'palechest')*(1-t)+rgb('brown' if l!='c' else 'pale')*t
def ao_of(lab,pos,nor,t,parts,rad):
    """shade of a collar on what lies under it"""
    q=wpaint.combined();tr=Tree(q['v'],q['f'][np.isin(q['m'],parts)]);z=np.random.default_rng(2).random((40,2));ph=2*np.pi*z[:,0];rr=np.sqrt(z[:,1]);p,n=pos[t].astype(float),nor[t].astype(float);a=unit(np.cross(n,np.where(abs(n[:,2:])<.8,[[0,0,1.]],[[1.,0,0]])));b=np.cross(n,a);oc=np.zeros(len(p))
    for r_,p_ in zip(rr,ph):d,j,_=tr.ray(p+n*.0012,a*r_*np.cos(p_)+b*r_*np.sin(p_)+n*np.sqrt(1-r_*r_),rad);oc+=np.where(j>=0,1-np.nan_to_num(d)/rad,0)
    o=np.ones(t.shape);o[t]=1-oc/40;return o
# ---- the satin of B: a net of dark spots and light knots with fine rings, laid over the body in rest pose
def conf(s,r,n):
    """length along a tube -> phase, so that the cells stay round while the tube widens"""
    b=np.linspace(s.min(),s.max()+1e-6,60);i=np.clip(np.digitize(s,b)-1,0,58);m=np.array([np.median(r[i==k]) if (i==k).sum()>20 else np.nan for k in range(59)]);ok=np.isfinite(m);m=np.interp(np.arange(59),np.flatnonzero(ok),m[ok]);m=np.maximum(G(m,2),.03);c=np.r_[0,np.cumsum(np.diff(b)/m)];return n*np.interp(s,b,c)
def net(u,v):
    """period 2 pi: a light knot, a disc with fine rings, and round them dark ovals, lying and standing by turns"""
    n=.16;u,v=u+n*np.sin(1.31*v+.6*u),v+n*np.sin(1.17*u-.5*v);w=lambda x:(x+np.pi)%(2*np.pi)-np.pi;x0,y0,x1,y1=w(u),w(v),w(u-np.pi),w(v-np.pi);d=np.minimum(np.hypot(x1/1.05,y0/1.85),np.hypot(x0/1.85,y1/1.05));dark=ss(1.12,.35,d)*(.82+.18*np.sin(3.1*u+2.3*v));r0,r1=np.hypot(x0,y0),np.hypot(x1,y1);knot=ss(1.25,.1,r0);ring=np.cos(7*np.minimum(r0,r1));return dark,knot,ring,np.sin(.37*u+.23*v)*np.cos(.31*v-.19*u)
def sheen(lab,pos):
    """the broad white shine of the sprite's satin: two streaks and a patch down the front of the skirt, patches down the back, the tops of shoulders and sleeves"""
    x,y,z=pos.T.astype(float);g=lambda a,m,w:np.exp(-((a-m)/w)**2);b=lambda lo,hi,e:ss(lo-e,lo+e,z)*ss(hi+e,hi-e,z);fr=ss(.02,-.06,y);bk=1-fr;q=np.hypot(x,y)+.05
    front=fr*np.maximum(np.maximum(g(x/q,.32,.10)*b(.30,.92,.08),g(x/q,-.14,.09)*b(.45,.86,.08)*.8),g(x/q,.05,.42)*b(.12,.30,.07))
    back=bk*g(x/q,0,.34)*np.maximum(np.maximum(g(z,.22,.10),g(z,.66,.035)*.8),np.maximum(g(z,.98,.07)*.8,g(z,1.30,.07)*.7))
    top=np.isin(lab,['LSleeve','RSleeve','Wrap'])*ss(1.33,1.42,z)*ss(.12,.17,abs(x))*.55
    side=np.maximum(g(y/q,.10,.13)*(x>0),g(y/q,-.05,.13)*(x<0))*b(.20,.80,.12)*.85;return np.maximum(np.maximum(np.maximum(front,back),side)*np.isin(lab,['Skirt','Wrap']),top)
def pattern(lab,pos):
    n=len(pos);D=np.zeros((n,4));x,y,z=pos.T.astype(float);c=lambda r:np.stack(r,1)
    k=np.isin(lab,['Skirt','Under','Lining','Wrap','VFray']);r=np.hypot(x,y*1.12+.01);th=np.arctan2(x,-(y*1.12+.01));s=z+.9*np.clip(.20-r,0,.2)*ss(1.36,1.46,z);D[k]=c(net(T['cells']*th[k],conf(s[k],r[k],T['cells'])))
    for g,a in (('L',1),('R',-1)):
        k=np.isin(lab,[g+'Sleeve',g+'Cuff',g+'Fray',g+'Inside']);p=pos[k].astype(float)*[a,1,1];pl=np.array([[.16,.0,1.45],[.20,.02,1.12],[.17,-.25,1.06]]);best=np.full(len(p),9.);S_=np.zeros(len(p));R_=np.zeros((len(p),3));l0=0
        for A,B in zip(pl[:-1],pl[1:]):
            d=B-A;ln=np.linalg.norm(d);d/=ln;t=(p-A)@d;t=np.clip(t,-.1 if l0==0 else 0,9 if l0>0 else ln);w=p-A-t[:,None]*d;e=np.linalg.norm(w,axis=1);m=e<best;best[m]=e[m];S_[m]=l0+t[m];ax=np.cross(d,[1.,0,0]);ax/=np.linalg.norm(ax);bx=np.cross(d,ax);R_[m]=c([w@ax,w@bx,e])[m];l0+=ln
        D[k]=c(net(9*np.arctan2(R_[:,0],R_[:,1]),conf(S_,R_[:,2],9)));k=lab==g+'Tails';w=2*np.pi/.075;D[k]=c(net(w*np.hypot(x[k]-a*.19,y[k]+.15)*np.sign(y[k]+.15+x[k]*a-.19),w*z[k]))
    return D
def body():
    q=geo('Body');r=raster('Body');fa=r['face'];o=fa>=0;f0=np.maximum(fa,0);lab=np.where(o,q['m'][f0],'');pos,nor=r['pos'],r['nor'];mat=np.where(o,q['mat'][f0],-1);W0=np.asarray(Image.open(M/'body_basecolor.png').convert('RGB'))/255.;y0=lum(W0)
    cloth=np.isin(mat,[MN.index('wool'),MN.index('lining')]);inn=np.isin(lab,['LInside','RInside','Lining','Under']);out=cloth&~inn;skin=mat==MN.index('skin');nail=mat==MN.index('nail');cut={}
    b=np.load(O/'cutuv_Body.npy') if (O/'cutuv_Body.npy').exists() else None
    if b is None or len(b)!=N:
        import far;_,oo,_,_,cu=far.rast(q,N);b=np.zeros((N,N,2),'f4');b[oo]=cu;np.save(O/'cutuv_Body.npy',b)
    for l in 'ac':al=np.ones((N,N));al[o]=cut_at(q['map'][fa[o]],b[o],l)[0];cut[l]=al
    # the wight's cloth: its painted holes and its rope shade go
    med=np.median(y0[out]);rel=y0/med;hole=np.zeros((N,N),bool);hm=o&(q['map'][f0]=='hem');a_=np.asarray(Image.open(P/'scripts/out/cut_hem.png'))[...,3]>128;hl=ndimage.binary_dilation(ndimage.binary_fill_holes(a_)&~a_,iterations=24);h,w=a_.shape;hole[hm]=hl[np.clip((b[hm][:,1]*h).astype(int),0,h-1),(b[hm][:,0]*w).astype(int)%w]
    z=pos[...,2]
    for l,(z0,z1) in dict(Wrap=(1.03,1.17),Skirt=(.93,1.08)).items():
        k=(lab==l)&(z>z0-.01)&(z<z1);bi=((z[k]-z0)/.004).astype(int);bi-=bi.min();p=np.array([np.median(rel[k][bi==j]) if (bi==j).sum()>30 else np.nan for j in range(bi.max()+1)]);ok=np.isfinite(p);p=np.interp(np.arange(len(p)),np.flatnonzero(ok),p[ok]);g=1.02/np.maximum(G(p,.8),.12);e=ss(z1,z1-.03,z[k]);rel[k]*=1+(np.clip(g[bi],.8,5)-1)*e
    m3=rel[...,None].repeat(3,2);key=np.where((lab=='Skirt')|(lab=='Under'),(lab=='Under').astype(int),-1);m3=fill(m3,pos,key,~hole,np.zeros((N,N)));rel=np.clip(m3[...,0],0,2.4)
    S_=G(np.where(out,rel,0),3.)/np.maximum(G(out.astype(float),3.),1e-3)
    LS=G(np.where(out,rel,0),9.)/np.maximum(G(out.astype(float),9.),1e-3)
    sk=y0/np.median(y0[skin]);res={}
    for l,parts in (('a',('CollarA',)),('b',('CollarB','StandB')),('c',('CollarC',))):
        t=np.isin(lab,['Wrap','LSleeve','RSleeve','VFray'])&(z>1.27);res[l]=1-.75*(1-ao_of(lab,pos,nor,t,parts,.045))
    hands=lambda n,s:ramp(sk**s,rgb(n),.1)
    # A
    c=W0.copy();c[cloth]=ramp((rel*res['a'])[cloth],rgb('green'),.25);c[skin]=hands('brown',.95)[skin];c[nail]=np.clip(W0[nail]*.8,0,1);save(np.dstack([c,cut['a']]),q['uv'],o,'w_body_a.png',2048)
    # B
    D=pattern(lab[cloth],pos[cloth]);sh=np.where(inn,rel,S_)[cloth]*res['b'][cloth];tex=(rel/np.maximum(S_,.05))[cloth];dk,kn,ri,k2=D.T;v=(1.18-.76*dk+.70*kn+.07*ri*(1-.7*dk));v*=.92+.14*k2;v*=np.where(inn[cloth],1,np.clip(tex,.7,1.3)**.25);s=sh**T['satin_folds'];lightp=ss(1.08,1.5,LS[cloth]*res['b'][cloth])*np.where(inn[cloth],0,1);mid=rgb('violet');C_=mid*(v*s)[:,None];C_=C_*(1-(.10*dk)[:,None])+(.10*dk*lum(C_))[:,None];sh_=sheen(lab[cloth],pos[cloth])*(.72+.28*k2)*np.clip(LS[cloth],.55,1.35);C_+=(lightp*(.10+.90*kn)*(1-.8*dk)*T['satin_light'])[:,None]*np.array([.75,.75,1.])+(sh_*(.45+.75*kn+.35*np.clip(ri,0,1))*(1-.80*dk)*T['sheen'])[:,None]*np.array([.92,.92,1.])+(.16*kn*np.clip(s,0,1.4))[:,None]*np.array([.9,.9,1.]);c=W0.copy();c[cloth]=np.clip(C_,0,1);c[skin]=hands('brown',.95)[skin];c[nail]=W0[nail]*.8;save(np.dstack([c,cut['a']]),q['uv'],o,'w_body_b.png',2048)
    orm=np.asarray(Image.open(M/'body_orm.png').convert('RGB').resize((N,N),Image.BILINEAR))/255.;ob=orm.copy();ou=(cloth&~inn);ob[ou,0]=T['satin_spec'];ob[ou,1]=T['satin_rough'];g=np.zeros((N,N));g[cloth]=dk*.12-kn*.05;ob[ou,1]+=g[ou];save(ob,q['uv'],o,'w_body_b_orm.png',1024)
    # C
    col,best=painted(1,['wrapC','sleeveLC','sleeveRC','skirtC','hemC']);br=np.zeros((N,N));br[o]=wpaint.sets.brown_c(lab[o],pos[o]);grp=np.zeros((N,N),int)
    for i,n in enumerate((('Wrap','VFray'),('LSleeve',),('RSleeve',),('LCuff','LFray'),('RCuff','RFray'),('LTails',),('RTails',),('Skirt',))):grp[np.isin(lab,n)]=i
    key=np.where(out,grp*2+(br>0),-1);col=fill(col,pos,key,(best>.25)&(abs(br)>.002),ss(.08,.25,best)*(abs(br)>.002))
    for n in np.unique(key[key>=0]):tone(col,key==n,best,'brownwool' if n%2 else 'greywool')
    sl=np.isin(lab,['LSleeve','RSleeve'])&(br<=0);yl=lum(col);lw=G(yl*sl,5)/np.maximum(G(sl.astype(float),5),1e-3);col[sl]*=((np.maximum(yl,.01)/np.maximum(lw,.02))**(-.45)*T['sleeve_c'])[sl][:,None]
    yc=lum(col);
    for n in (0,1):k=out&((br>0)==(n==1));mm=np.median(yc[k]);e=T['wool_contrast'];col[k]*=((np.maximum(yc[k],.004)/mm)**(e-1))[:,None]
    seam=np.exp(-(br/.0022)**2)*(out&~np.isin(lab,['LCuff','RCuff','LTails','RTails','LFray','RFray']));bk=np.load(O/'bake_Body.npz')['ao'];aw=np.load(O/'ao_waist.npy');bk=np.maximum(bk,aw);col*=((1-.45*seam)*res['c']*(1-.3*(1-bk)))[...,None]
    c=W0.copy();c[out]=col[out];hemin=np.isin(lab,['Lining','Under']);k=inn&(~hemin|(br>0));c[k]=ramp((y0/med)[k]*1.0,rgb('brownwool')*1.05,.2);k=inn&hemin&~(br>0);c[k]=ramp((y0/med)[k],rgb('greywool'),.2);c[skin]=hands('pale',.8)[skin];c[nail]=W0[nail]*1.;save(np.dstack([c,cut['c']]),q['uv'],o,'w_body_c.png',2048)
def head():
    q=geo('Head');r=raster('Head');fa=r['face'];o=fa>=0;f0=np.maximum(fa,0);lab=np.where(o,q['m'][f0],'');pos=r['pos'];mat=np.where(o,q['mat'][f0],-1);im=np.asarray(Image.open(M/'head_basecolor.png'))/255.;im=np.asarray(Image.fromarray((im*255).astype('u1')).resize((N,N),Image.BICUBIC))/255. if len(im)!=N else im;W0=im[...,:3];y0=lum(W0);al=im[...,3] if im.shape[2]>3 else np.ones((N,N));al=r['alpha']
    hair=mat==MN.index('hair');skin=mat==MN.index('skin');void=mat==MN.index('void');hr=y0/np.median(y0[hair]);ab=np.maximum(np.load(O/'bake_Head.npz')['ao'],np.load(O/'ao_bald.npy'))
    for l,names,tn,hn in (('ab',['faceAB','neckB','chestAB'],'brown','hairA'),('c',['faceC','chestC'],'pale','hairC')):
        col,best=painted(0,names);grp=np.where(lab=='Throat',1,np.where(lab=='Ear',2,np.where(lab=='Skull',0,np.where(void,3,-1))));key=np.where(skin|void,grp,-1);col=fill(col,pos,key,best>.25,ss(.08,.25,best))
        for n in (0,1,2):tone(col,key==n,best,tn,.1 if n==1 else 0)
        if l=='ab':t=ss(1.70,1.80,pos[...,2])*(lab=='Skull')*.5;g=lum(col)[...,None];col=col*(1-t[...,None])+(g*.6+g*.4*np.array([1.05,1,.9]))*t[...,None]*1.08
        k=lab=='Throat';yk=lum(col)[k];sm=G(lum(col)*k,40)/np.maximum(G(k.astype(float),40),1e-3);col[k]=skin_of(l,pos[...,2][k])*np.clip(yk/np.maximum(sm[k]*.6+np.median(yk)*.4,.02),.3,1.8)[:,None]
        y=lum(col);k=skin;mm=np.median(y[k]);col[k]*=((np.maximum(y[k],.004)/mm)**(T['skin_contrast']-1))[:,None]*(1-.35*(1-ab[k]))[:,None]
        c=np.where((skin|void)[...,None],col,0);c[void]=np.minimum(c[void],.05*np.array([1,.85,.8]));c[hair]=ramp(np.clip(hr[hair],0,1.9)**T['hair_contrast'],rgb(hn),0);save(np.dstack([c,al]),q['uv'],o,f'w_head_{l}.png',T['head_size'])
def extra():
    q=geo('Extra');r=raster('Extra');fa=r['face'];o=fa>=0;f0=np.maximum(fa,0);lab=np.where(o,q['m'][f0],'');pos=r['pos'];ao=np.load(O/'ao_Extra.npy');col,best=painted(2,['chestAB','chestC','collarA','collarB','collarC','crown']);names=['Chest','ChestC','CollarA','CollarB','StandB','CollarC','Crown','Stud'];key=np.full((N,N),-1)
    for i,n in enumerate(names):key[lab==n]=i
    d=np.full((N,N),9.);d[o]=wpaint.edge_d(lab[o],pos[o]);rim=d<.0065;key=np.where((key>=3)&(key<=5)&rim,key+10,key);col=fill(col,pos,key,best>.25,ss(.08,.25,best));C={}
    for i,t in ((0,'rust'),(1,'palechest'),(2,'collarA'),(3,'collarB'),(4,'collarB'),(5,'collarC'),(6,'iron'),(7,'stud'),(13,'cordB'),(14,'cordB'),(15,'cordC')):
        if (key==i).any():tone(col,key==i,best,t)
    rel=np.zeros((N,N));y=lum(col)
    for i in np.unique(key[key>=0]):k=key==i;rel[k]=y[k]/max(np.median(y[k]),.01)
    # neck and breast meet under the collar: the upper end of the patch goes over into the colour of the neck
    for n,t in (('Chest','a'),('ChestC','c')):k=lab==n;hu=col[k]/np.maximum(lum(col[k]),.01)[:,None];hu/=np.median(hu,0);z=pos[...,2][k];e=ss(1.36,1.30,z)[:,None];sm=G(rel*k,40)/np.maximum(G(k.astype(float),40),1e-3);col[k]=skin_of(t,z)*np.clip(rel[k]/np.maximum(sm[k]*.6+.4,.1),.3,1.8)[:,None]*(hu**(.7*e))
    col*=(1-.5*(1-ao))[...,None];col[lab=='Eyes']=.04;save(col,q['uv'],o,'w_extra.png',1024)
    orm=np.zeros((N,N,3));sp=dict(Chest=(.10,.75),ChestC=(.10,.75),CollarA=(.03,.95),CollarB=(.16,.6),StandB=(.16,.6),CollarC=(.06,.85),Crown=(.75,.42),Stud=(.6,.35),Eyes=(0,1))
    for n,(a,b) in sp.items():k=lab==n;orm[k,0]=a*np.clip(rel[k],.4,1.3) if n!='Eyes' else 0;orm[k,1]=np.clip(b-.15*(rel[k]-1),.2,1)
    save(orm,q['uv'],o,'w_extra_orm.png',512)
    # normal: the relief of the picture only (the parts are smooth plates)
    h=np.clip(rel/np.maximum(G(rel,6),.05)-1,-.4,.4)*o;h=G(h,.7);st=np.zeros((N,N))
    for n,a in dict(Chest=1.4,ChestC=1.4,CollarA=1.1,CollarB=.5,StandB=.5,CollarC=.9,Crown=1.6,Stud=.6).items():st[lab==n]=a
    nb=np.dstack([-ndimage.sobel(h,1)/8*st*1.0,ndimage.sobel(h,0)/8*st,np.ones((N,N))]);save(unit(nb)*.5+.5,q['uv'],o,'w_extra_normal.png',1024);save((lab=='Eyes').astype(float),q['uv'],o,'w_extra_glow.png',512)
if __name__=='__main__':
    for n in sys.argv[1:] or ['body','head','extra']:print('==',n);globals()[n]()
