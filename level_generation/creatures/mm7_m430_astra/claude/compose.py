"""Fill and grade: painted texels -> work/claude/maps (body_*, head_*). Always from proj_<set>.npz, never from an earlier result; numbers in tune.json. Hue and brightness per material only: detail comes from the pictures."""
import json
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree
import sets
from paint import *
from gutter_fill import pad,coverage
from region_variants import luminance,srgb_to_linear
def grain(l,src):
    """a clean patch of the same stuff as a tile: brightness round 1"""
    mean=G(l*src,9)/np.maximum(G(src.astype('f4'),9),1e-3);g=np.where(src&(G(src.astype('f4'),9)>.6),l/np.maximum(mean,.01),np.nan);fin=np.isfinite(g)
    if fin.sum()<4000:return np.ones((8,8))
    H=64;y,x=np.unravel_index(np.argmax(ndimage.uniform_filter(fin.astype('f4'),2*H)),fin.shape);T=np.nan_to_num(g[max(y-H,0):y+H,max(x-H,0):x+H],nan=1.);T=np.r_[T,T[::-1]];return np.clip(np.c_[T,T[:,::-1]],.55,1.6)
def tile(T,k):r,c=np.nonzero(k);return T[r%T.shape[0],c%T.shape[1]]
RIM,DEEP=.39,.125   # brightness on the screen against the robe outside: at the edge of the cuff, and where the forearm goes in
def sleeve_lining(q,col,mk,pos,lab,ins,weave,T):
    """dark texels all get the lowest colour of the ramp (39 % brown and red, 49 % white, against the middle of the robe), so the region mask carries the brightness and every look keeps its own hue. The game itself adds next to no shade in there (measured by day)"""
    from region_variants import srgb_to_linear
    s=np.zeros(ins.sum());P_=pos[ins]
    for a,g in (('L',1),('R',-1)):
        k=(lab[ins]==a+'Inside');I=q['v'][np.unique(q['f'][q['m']==a+'Inside'])];C=q['v'][np.unique(q['f'][q['m']==a+'Cuff'])];lip=I[cKDTree(C).query(I)[0]<4e-4];lip=lip[lip[:,1]<-.150] if (lip[:,1]<-.150).sum()>8 else lip
        d=cKDTree(P_[k]);_=d;rim=np.sort(np.linalg.norm(P_[k][:,None]-lip[None],axis=2),1)[:,0];arm=np.maximum(np.hypot(P_[k][:,0]-g*.171,P_[k][:,2]-1.093)-.028,0);s[k]=rim/np.maximum(rim+arm,1e-6);print('lining',a,'edge points',len(lip),'texels',int(k.sum()),'depth 0..1 quartiles',np.percentile(s[k],[10,25,50,75,90]).round(2))
    F=RIM+(DEEP-RIM)*ss(0,.92,s);G_=F**2.2;f=(F-DEEP)/(RIM-DEEP);wv=np.clip(weave/np.median(weave),.75,1.3);med=np.array(T['mats']['wool']['target'])/255;ml=srgb_to_linear(med[None])[0];y=G_*(.2+.8*f)*wv**2.2;c=np.clip(ml[None]*y[:,None],0,1);col[ins]=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055);mk[ins]=np.clip(.80*G_/RIM**2.2*wv**1.6,0,.95)
def main():
    T=json.loads((P/'claude/tune.json').read_text());TI={}
    Ra={w:raster(w) for w in ('Head','Body')};Q={w:geo(w) for w in Ra};wool=None;lumA=None
    for w,Sz in (('Body',2048),('Head',1024)):
        q,ra=Q[w],Ra[w];fa=ra['face'];own_=fa>=0;f0=np.maximum(fa,0);mat=np.where(own_,q['mat'][f0],-1);lab=q['m'][f0];pos,nor=ra['pos'],ra['nor'];b=np.load(O/f'bake_{w}.npz');ao=b['ao'];nw=b['nw'];num=np.zeros((N*N,3),'f8');den=np.zeros(N*N);bst=np.zeros(N*N,'f4');pr={}
        for s,D in sets.SETS.items():
            if D['which']==w and s!='dagger':pr[s]=dict(np.load(O/f'proj_{s}.npz'))
        if w=='Body':        # the cloth sets were painted one by one: one middle tone, the hem runs down into its own darker one
            tg=np.array(T['mats']['wool']['target'])/255;med=lambda s,k=None:np.median(pr[s]['C'][(pr[s]['best']>.4)&(k if k is not None else True)],0);z_=lambda s:pos.reshape(-1,3)[pr[s]['idx'],2]
            for s in ('wrap','sleeveL','sleeveR','skirt'):g=tg/med(s,z_(s)>(.5 if s=='skirt' else 0));print('tone of',s,(med(s)*255).round(),'gain',g.round(2));pr[s]['C']*=g
            zs,zh=z_('skirt'),z_('hem');g=med('skirt',(zs<.44)&(zs>.32))/med('hem',(zh<.44)&(zh>.32));e=1-(1-T['hem_keep'])*ss(.32,.10,zh);pr['hem']['C']*=g[None]**e[:,None];print('hem gain at its top',g.round(2))
            pr['skirt']['best']*=ss(.30,.40,zs);pr['hem']['best']*=ss(.45,.36,zh)
        for s,a in pr.items():k=a['best']**3+1e-9*(a['best']>0);num[a['idx']]+=a['C']*k[:,None];den[a['idx']]+=k;bst[a['idx']]=np.maximum(bst[a['idx']],a['best'])
        col=(num/np.maximum(den,1e-12)[:,None]).reshape(N,N,3).astype('f4');best=bst.reshape(N,N);ln=MN.index('lining');grp={'LSleeve':1,'LCuff':1,'LTails':2,'LFray':2,'RSleeve':3,'RCuff':3,'RTails':4,'RFray':4,'Skirt':5,'Skull':6,'Throat':7,'Ear':6}
        gid=np.array([grp.get(x,0) for x in np.unique(q['m'])])[np.searchsorted(np.unique(q['m']),q['m'])][f0];gid=np.where((q['map'][f0]=='tail')&(gid==0),9,gid);key=np.where(own_&(mat!=ln),mat*100+gid,-1)
        for n in np.unique(key[key>=0]):
            m=key==n;src=m&(best>.3);bad=m&(best<=.3)
            if src.sum()<400:src=(mat==n//100)&(best>.3)
            if not bad.any():continue
            if src.sum()<50:print('NO SOURCE',MN[n//100],int(m.sum()));col[m]=np.array(FLAT[MN[n//100]]);continue
            st=max(1,int(src.sum()//200000));P0,C0=pos[src][::st],col[src][::st];d,i=cKDTree(P0).query(pos[bad],k=min(24,len(P0)),workers=6);k=1/(d+.005)**2;C1=(C0[i]*k[...,None]).sum(1)/k.sum(1)[:,None];C1*=tile(grain(col@L,src),bad)[:,None];t=ss(.10,.30,best[bad])[:,None];col[bad]=C1*(1-t)+col[bad]*t;print(f"{MN[n//100]:7s} {n%100} texels {int(m.sum()):7d} filled {bad.sum()/m.sum():.2f}")
        if w=='Body':k=(mat==MN.index('wool'))&(best>.5);wool=grain(col@L,k)
        li=mat==ln
        if li.any():      # insides: the same wool, darker and greyer, blotched
            r=G(np.random.default_rng(3).normal(size=(48,48,48)),1.2,mode='wrap');r/=r.std();c=(pos[li]/.018).T%48;bl=ndimage.map_coordinates(r,c,order=1,mode='grid-wrap');col[li]=np.array(T['mats']['lining']['target'])/255*(tile(wool,li)*(1+.10*bl))[:,None]
        wl=mat==MN.index('wool')
        if wl.any():      # hue of the wool: large patches 70 % to one hue, small stains stay
            y=np.maximum(col@L,.02);hu=col/y[...,None];sm=np.stack([G(hu[...,c]*wl,30) for c in range(3)],-1)/np.maximum(G(wl.astype('f4'),30),1e-3)[...,None];tg=np.array(T['mats']['wool']['target'])/255;tg=tg/(tg@L);col[wl]*=((tg/np.maximum(sm[wl],.2))**.7)
        dk=np.zeros((N,N),'f4');mk=np.ones((N,N),'f4')   # final review: depth in the sleeves, dark finger ends, linings of the white robe
        if w=='Body':
            ins=np.isin(lab,['LInside','RInside'])&own_   # sleeve lining: cloth of its own look, dark towards the forearm; set after the grade, below
            un=np.isin(lab,['Under','Lining'])&own_;dk=np.where(un,.10+.45*ss(.05,.20,pos[...,2]),dk);mk=np.where(un,.50-.25*ss(.05,.20,pos[...,2]),mk)
            arm=np.isin(lab,['LWrist','RWrist','LPalm','RPalm'])&own_;dk=np.where(arm,.58*ss(-.262,-.196,pos[...,1])**.8,dk)
            tips=q['v'][np.unique(q['f'][q['m']=='LNail'][:19])],q['v'][np.unique(q['f'][q['m']=='RNail'][:15])]
            for g_,t_,(n0,n1) in zip(('LDigit','RDigit'),tips,((.006,.020),(.004,.012))):k=(lab==g_)&own_;dk[k]=.90*ss(n1,n0,cKDTree(t_).query(pos[k])[0])
        else:
            nape=(lab=='Skull')&own_&(pos[...,1]>-.005);y=np.maximum(col@L,.01);md=np.median(y[(lab=='Skull')&own_]);t_=ss(-.005,.02,pos[...,1])*nape;col=col*(1+t_*(np.clip((y/md),.05,3)**-.75*.92-1))[...,None].astype('f4')
        l=col@L;orm=np.zeros((N,N,3),'f4');rel=np.zeros((N,N),'f4');i=ndimage.distance_transform_edt(~own_,return_distances=False,return_indices=True);lf=l[tuple(i)];h=np.clip(lf/np.maximum(G(lf,5),.03)-1,-.4,.4)
        for j,n in enumerate(MN):
            m=mat==j
            if not m.any():continue
            t=T['mats'][n];c=col[m]
            if n not in('wool','lining') and t['target']:
                for g in np.unique(gid[m]):kk=gid[m]==g;sel=kk&(best[m]>.3);md=np.median(c[sel if sel.sum()>300 else kk],0);c[kk]*=np.array(t['target'])/255/np.maximum(md,.02);print(n,g,'median',(md*255).round(),'-> target',t['target'])
            y=c@L;c=y[:,None]+t['sat']*(c-y[:,None]);md=np.median(y);yn=md*(np.maximum(y,1e-4)/md)**t['contrast'];c=c*(yn/np.maximum(y,1e-4))[:,None]*(1-t['ao']*(1-ao[m]))[:,None];c=c*(1-dk[m])[:,None];col[m]=c;orm[m]=np.c_[np.full(len(c),t['spec']),np.clip(t['rough']-.3*h[m],.2,1),np.zeros(len(c))];rel[m]=t['relief']
        if w=='Body':sleeve_lining(q,col,mk,pos,lab,ins,tile(wool,ins),T)
        t3=q['v'][q['f']];u3=q['uv'];e1,e2=t3[:,1]-t3[:,0],t3[:,2]-t3[:,0];d1,d2=u3[:,1]-u3[:,0],u3[:,2]-u3[:,0];dt=d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0];dt=np.where(abs(dt)<1e-14,1e-14,dt);Tu=unit((e1*d2[:,1:]-e2*d1[:,1:])/dt[:,None]);Bv=unit((e2*d1[:,:1]-e1*d2[:,:1])/dt[:,None]);o=own_;Nn=nor[o].astype(float);tu=Tu[fa[o]];tu=unit(tu-Nn*(tu*Nn).sum(1)[:,None]);bv=Bv[fa[o]];bv=unit(bv-Nn*(bv*Nn).sum(1)[:,None]);x=nw[o].astype(float);nb=np.zeros((N,N,3),'f4');nb[...,2]=1;nb[o]=np.c_[(x*tu).sum(1),(x*bv).sum(1),(x*Nn).sum(1)]
        bump=np.ones((N,N),'f4')
        for j,n in enumerate(MN):bump[mat==j]=T['mats'][n].get('bump',1.)
        nb[...,:2]*=bump[...,None]
        hh=G(h,.6);nb[...,:2]+=np.stack([-ndimage.sobel(hh,1),ndimage.sobel(hh,0)],-1)/8*rel[...,None];nb[...,2]=np.maximum(nb[...,2],.15);nb=unit(nb);mask=((mat==MN.index('wool'))|li).astype('f4')*mk;uv=q['uv']*[1,-1]+[0,1];cov=coverage(uv,Sz,Sz)
        i=tuple(i);col,orm,mask,al=col[i],orm[i],mask[i],ra['alpha'][i];nb=nb[i]
        def save(a,f,size=Sz):
            a=a if a.ndim==3 else a[...,None];im=np.stack([np.asarray(Image.fromarray(a[...,c].astype('f4')).resize((Sz,Sz),Image.BOX if Sz<N else Image.NEAREST)) for c in range(a.shape[2])],-1);im=pad((np.clip(im,0,1)*255+.5).astype('u1'),cov);ch=[Image.fromarray(im[...,c]).resize((size,size),Image.LANCZOS if a.shape[2]==3 else Image.BOX) for c in range(im.shape[2])];(ch[0] if len(ch)==1 else Image.merge('RGBA' if len(ch)==4 else 'RGB',ch)).save(M/f,optimize=True)
        st=w.lower();save(np.dstack([col,al]),st+'_basecolor.png');save(nb*.5+.5,st+'_normal.png',1024);save(orm,st+'_orm.png',1024 if w=='Body' else 512)
        if w=='Body':save(np.dstack([mask,mask*0,mask*0]),'body_mask.png',1024);k=(mat==MN.index('wool'))&(best>.3);c=np.clip(col[k],0,1);y=luminance(c);TI=dict(lo=float(np.percentile(y,.3)),hi=float(np.percentile(y,99.7)),med=float(np.median(y)),rgb=np.median(srgb_to_linear(c),0))
        for j,n in enumerate(MN):
            m=(mat==j)
            if m.any():c=col[m];y=c@L;print(f'{w} {n:7s} luma {y.mean():.3f} sd {y.std():.3f} p5 {np.percentile(y,5):.2f} p95 {np.percentile(y,95):.2f} median {(np.median(c,0)*255).round().astype(int).tolist()}')
    x=np.linspace(TI['lo'],TI['hi'],16);lw=np.array([.2126,.7152,.0722]);ra_={}
    for t in 'abc':
        mid=TI['rgb'] if t=='a' else srgb_to_linear(np.array(T['tiers'][t]['rgb'])/255.);tint=mid/(mid@lw);g=1. if t=='a' else (mid@lw)/TI['med'];y=TI['med']*g*(x/TI['med'])**(T['tiers'].get(t,{}).get('gamma',1.));y=np.where(y>.7,.7+(y-.7)*.35,y);ra_[t]=dict(range=[round(TI['lo'],6),round(TI['hi'],6)],colors=np.clip(y[:,None]*tint,0,1).round(6).tolist())
    (M/'ramps.json').write_text(json.dumps(ra_));print('ramps',{t:(np.array(r['colors'])[7]).round(3).tolist() for t,r in ra_.items()})
