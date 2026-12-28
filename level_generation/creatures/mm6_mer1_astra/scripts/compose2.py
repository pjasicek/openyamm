"""Paint, step 3: work/repaint/proj_*.npz + work/uv2/<set>_bake.npz -> work/maps2/<set>_{basecolor,normal,orm,mask}.png and ramps.json. Every material is graded on its own (scripts/tune2.json: hue, brightness, contrast; no noise is added),
unseen texels take the paint of the nearest seen texel of the same part and material. compose2.py [set ...]"""
from tx import *
from scipy.spatial import cKDTree
from gutter_fill import coverage,pad
T=json.loads((P/'scripts/tune2.json').read_text()); G=nd.gaussian_filter; MD=P/'work/maps2'; MD.mkdir(exist_ok=True); REG={}
def tone(c,t,own):
    """middle tone to the target, contrast about it, saturation; whites are held"""
    l=c@L; md=np.median(l[own]); c=l[:,None]+t.get('sat',1)*(c-l[:,None]); mc=np.maximum(np.median(c[own],0),.02)
    if 'target' in t: c=c*(np.array(t['target'])/255/mc); l=c@L; md=np.median(l[own])
    l=np.maximum(c@L,1e-4); k=t.get('contrast',1); hi=t.get('high',k); new=np.where(l>md,md+(l-md)*hi,md*(l/md)**k); new=np.where(new>.86,.86+(new-.86)*.3,new); return np.clip(c*(new/l)[:,None],0,1)
def eye(col,orm,X,V,F,m):
    """round iris: dull white, fibres, soft dark ring, pupil, one small light, shade of the lid"""
    E=T['eye']; f=lambda n: V[np.unique(F[m==n])]; ir,pu=f('Iris'),f('Pupil'); c=(pu.min(0)+pu.max(0))/2; ri=E.get('ri') or np.percentile(np.hypot(*(ir-c)[:,[0,2]].T),97); rp=ri*E['pupil']; d=X-c; r=np.hypot(d[:,0],d[:,2]); a=np.arctan2(d[:,2],d[:,0])
    fib=.88+.12*np.sin(a*23+3*np.sin(a*5))+.10*np.sin(a*41+1.3)+.25*ss(rp,rp*1.6,r)*(1-ss(ri*.7,ri,r)); w,i,g=(np.array(E[k])/255 for k in('white','iris','ring')); up=ss(-.0004,.0032,d[:,2]); q=i*(fib*(1-.35*up))[:,None]; t=(ss(.72*ri,.95*ri,r)*.8)[:,None]; q=q*(1-t)+g*t; W_=w*(1-E['lid']*up-.30*ss(.008,.013,abs(d[:,0])))[:,None]; t=ss(ri*.90,ri*1.10,r)[:,None]; q=q*(1-t)+W_*t; t=(1-ss(rp*.85,rp*1.12,r))[:,None]; q=q*(1-t)+np.array([.03,.026,.024])*t
    h=(np.exp(-((d[:,0]+.36*ri)**2+(d[:,2]-.36*ri)**2)/(.17*ri)**2)*E['light'])[:,None]; print('eye: iris mm',round(ri*1000,1)); return q*(1-h)+.88*h
def swatch():
    """the painted piece of wool: threads only (broad tones taken out), pixels per yarn from its spectrum"""
    im=np.asarray(Image.open(P/'references_repaint/wool_swatch.png').convert('RGB'),'f4')/255; l=im@L; l=l/np.maximum(G(l,60,mode='mirror'),.02)-1; n=min(l.shape); c=l[:n,:n]*np.outer(np.hanning(n),np.hanning(n)); a=abs(np.fft.rfft2(c)); k=np.arange(n//2+1); row,colm=a[:3].sum(0),(a[:,:3].sum(1))[:n//2+1]; lo=n//60; f=[lo+int(np.argmax(G(x[lo:n//6],1.5))) for x in(row[:n//2+1],colm)]; return l,n/np.mean(f)/2
def threads(q,z,own,mn,hid,col,relief,fl):
    """the painted views give folds, wear and mottling; the threads come from the swatch, one size on the whole tunic (weave.py)"""
    K=T['weave']; l,px=swatch(); st=np.load(P/'work/uv2/weave.npz')['st']; N=q['size']; k,t,w=grid(q,N); c=np.einsum('ij,ijk->ik',w,st[t]); ok=np.isfinite(c).all(1)&np.isin(mn.ravel()[k],['Tunic','Lining']); k,c=k[ok],c[ok]; s=px*2/K['pair']      # swatch pixels per millimetre
    tex_mm=K['texel']; bl=G(l,s*tex_mm*.42); h,w_=l.shape; mir=lambda x,n: n-1-abs(np.mod(x,2*(n-1))-(n-1)); r=nd.map_coordinates(bl,[mir(-c[:,1]*s,h),mir(c[:,0]*s,w_)],order=1); r=r/np.maximum(bl.std(),1e-4)
    m=np.zeros(N*N,bool); m[k]=True; m=m.reshape(N,N); wt=G(m.astype('f4'),K['blur']); low=np.stack([G(col[...,j]*m,K['blur'])/np.maximum(wt,1e-3) for j in range(3)],-1); d=np.zeros(N*N,'f4'); d[k]=np.clip(r,-2.5,2.5); d=d.reshape(N,N); col=col.copy(); col[m]=low[m]*np.clip(1+K['tone']*d[m],.35,1.8)[:,None]; relief=relief.copy(); ll=low@L; broad=(ll/np.maximum(inside(ll,own,6),.03)-1).clip(-.3,.3); relief[m]=K['fold']*broad[m]+K['height']*d[m]; print('threads: swatch',round(px,1),'px a yarn, on the cloth',K['pair']/2,'mm, texels',int(m.sum())); return col,relief,fl
def inside(a,own,r):
    """blur that stays inside each chart: over the gutter it took up the neighbour's colour and drew a hard line along the border (stop C2, a scratch under the ear)"""
    lb,_=nd.label(own,np.ones((3,3))); o=G(a,r); p=int(4*r)+2
    for i,(y,x) in enumerate(nd.find_objects(lb),1):
        q=(slice(max(y.start-p,0),y.stop+p),slice(max(x.start-p,0),x.stop+p)); m=lb[q]==i; w=G(m.astype('f4'),r); o[q][m]=(G(a[q]*m,r)/np.maximum(w,1e-3))[m]
    return o
def compose(key):
    q=geo(key); z=np.load(P/f'work/uv2/{key}_bake.npz'); N=q['size']; own=z['own']; tri=z['tri']; mat=z['mat']; names=[str(x) for x in z['names']]; col=np.zeros((N,N,3),'f4'); best=np.zeros((N,N),'f4'); lab=np.where(own,labels(q)[np.maximum(tri,0)],''); part=np.where(own,q['lab'][np.maximum(tri,0)],''); pos=z['pos']; hid=np.where(own,q['hid'][np.maximum(tri,0)],False)
    for s,D in SETS.items():
        f=O/f'proj_{s}.npz'
        if D['k']!=key or not f.exists(): continue
        w=np.load(f); r,c=np.unravel_index(w['idx'],(N,N)); b=w['best']*(.999 if s!='hands2' else .8); k=b>best[r,c]; mixb=best[r,c]; t=np.where(k,1.,0.)[:,None]; col[r,c]=w['C']*t+col[r,c]*(1-t); best[r,c]=np.maximum(b,mixb)
    # ---- unseen texels
    fam=np.char.replace(np.char.replace(part.astype('U12'),'R_',''),'L_',''); mn=np.array(names+['?'])[mat]; mn=np.where(mn=='Leg','Boot',mn); under=own&(mn=='Boot')&(z['smooth'][...,2]<-.45)&(pos[...,2]<.05); mn=np.where(under,'Sole',mn); best[under]=0; hair_on=own&(part=='Face')&np.isin(mn,['Brow','Hair']); brow_on=hair_on&(mn=='Brow'); mn=np.where(hair_on,'Skin',mn); src_m=np.where(mn=='Lining','Tunic',mn); keys=np.char.add(np.char.add(src_m.astype('U12'),'|'),np.where(np.isin(src_m,['Tunic','Skin','Gold','Leather','Belt']),'*',fam))
    r_,g_=col[...,0],col[...,1]; wrong=((mn=='Tunic')&(r_>g_*1.04))|((mn=='Gold')&(g_>r_*.92)); best[nd.binary_dilation(wrong,iterations=2)&np.isin(mn,['Tunic','Gold'])]=0      # paint of the neighbour across a border
    palm=own&np.char.endswith(part.astype('U12'),'Palm'); wrist=palm&(best<.35)&(pos[...,2]>.90); best[nd.binary_dilation(wrist,iterations=6)&palm&(pos[...,2]>.90)]=0      # the picture ends in the sleeve with ragged spikes, their rim is painted pale
    for k in np.unique(keys[own]):
        m=own&(keys==k); good=m&(best>.35)&(mn!='Lining'); bad=m&~((best>.35)&(mn!='Lining'))
        if good.sum()<60: print('NO SOURCE',k,int(m.sum())); continue
        if bad.any():
            st=max(1,int(good.sum()//250000)); A=pos[good][::st]; C0=col[good][::st]; d,i=cKDTree(A).query(pos[bad],k=24,workers=8); w=1/(d+.006)**2; C1=(C0[i]*w[...,None]).sum(1)/w.sum(1)[:,None]; far=ss(.03,.12,d[:,0])[:,None]; C1=C1*(1-far)+np.median(C0,0)*far
            lum=col@L; g1=G(good.astype('f4'),6); r_=np.where(good&(g1>.55),lum/np.maximum(G(lum*good,6)/np.maximum(g1,1e-3),.01),np.nan); fin=np.isfinite(r_)      # grain: a clean patch of the same stuff, mirrored to tile
            if fin.sum()>3000: H=40; dn=nd.uniform_filter(fin.astype('f4'),2*H); y,x=np.unravel_index(np.argmax(dn),dn.shape); Q=np.nan_to_num(r_[max(y-H,0):y+H,max(x-H,0):x+H],nan=1.); Q=np.r_[Q,Q[::-1]]; Q=np.c_[Q,Q[:,::-1]]; rr,cc=np.nonzero(bad); C1=C1*np.clip(Q[rr%Q.shape[0],cc%Q.shape[1]],*((.93,1.07) if 'Palm' in k else (.6,1.6)))[:,None]
            t=ss(.10,.35,best[bad])[:,None]*(mn[bad]!='Lining')[:,None]; col[bad]=C1*(1-t)+col[bad]*t
        print(f'{key} {k:18s} texels {m.sum():7d} filled {bad.sum()/m.sum():.2f} colour {(np.median(col[m],0)*255).round().astype(int).tolist()}')
    i=tuple(nd.distance_transform_edt(~own,return_distances=False,return_indices=True)); fl=col[i]; lum=fl@L; wide=inside(lum,own,5); relief=(lum/np.maximum(wide,.03)-1).clip(-.4,.4)
    if key=='Body': col,relief,fl=threads(q,z,own,mn,hid,col,relief,fl)
    relief=relief.copy(); relief[nd.binary_dilation(wrist,iterations=10)&palm]*=.15      # no step where the filled skin begins
    ao,cav=z['ao'],z['cav']; orm=np.zeros((N,N,3),'f4'); rel=np.zeros((N,N),'f4'); mask=np.zeros((N,N),'f4'); nor=z['normal'].copy()
    for n in np.unique(mn[own]):
        t={**T['mats']['default'],**T['mats'].get(n,{}),**T['mats'].get(f'{n}@{key}',{})}; m=own&(mn==n)
        if n in('White','Iris','Pupil'):
            for p_ in('LEye','REye'):
                e=own&(part==p_)&(mn==n)
            continue
        if t.get('even'):                  # broad patches of another tone between the views are evened out in space, fine marks stay
            lo=pos[m].min(0)-.05; h=.006; sh=np.ceil((pos[m].max(0)+.05-lo)/h).astype(int); ix=np.ravel_multi_index(tuple(((pos[m]-lo)/h).astype(int).T),sh); bl=lambda w: G(np.bincount(ix,w,minlength=sh.prod()).reshape(sh).astype('f4'),t.get('span',.03)/h).ravel()[ix]; de=np.maximum(bl(np.ones(m.sum())),1e-6); b=np.stack([bl(col[m][:,c])/de for c in range(3)],1); md=np.median(col[m],0); col[m]*=np.clip((md/np.maximum(b,.03))**t['even'],.6,1.7)
        if t.get('hue'): l_=np.maximum(col[m]@L,1e-3)[:,None]; h_=col[m]/l_; col[m]=l_*(h_*(1-t['hue'])+np.median(h_,0)*t['hue'])      # patches of another hue (yellow, blue) come nearer to the middle one, brightness stays
        c=tone(col[m]*(1+t.get('detail',0)*relief[m])[:,None],t,np.ones(m.sum(),bool)); shade=(1-t['ao']*(1-ao[m]))*(1+t['cav']*cav[m]); col[m]=np.clip(c*shade[:,None],0,1); orm[m]=np.c_[np.full(m.sum(),t['spec']),np.clip(t['rough']-.3*relief[m]*t.get('rvar',1),.12,1),np.zeros(m.sum())]; rel[m]=t['relief']; nor[m]=unit(nor[m]*[t['bake'],t['bake'],1])
    # ---- places
    X=pos; hidden_shade=np.where(hid,1-(1-T['hidden'])*ss(.8,.5,z['ao']),1.)
    if key=='Head':
        V,F=q['v'],q['f']
        for p_ in('LEye','REye'): e=own&(part==p_); fm=q['mat'].copy(); fm[q['lab']!=p_]=''; col[e]=eye(col,orm,X[e],V,F,fm); orm[e]=[T['eye']['spec'],T['eye']['rough'],0]; nor[e]=[0,0,1]; rel[e]=0
        S_=T['shave']; s=own&(mn=='Skin')&(part=='Face'); x,y,zz=X[s].T; cr=S_['crease']+.12*abs(x); jaw=(S_['chin']*ss(S_['top'],S_['top']-.035,zz-.10*abs(x))+(1-S_['chin'])*ss(cr+.006,cr-.014,zz))*ss(1.405,1.440,zz+.25*np.maximum(-y-.08,0))*ss(-.005,-.05,y); lipz=S_['lip']; up=np.exp(-((zz-lipz-.019)/.0085)**2)*ss(.040,.026,abs(x))*ss(-.105,-.12,y); w=np.clip(jaw*(.5+.5*ss(.085,.045,abs(x)))+.55*up,0,1)*(1-np.exp(-((zz-lipz)/.006)**2)*ss(.028,.020,abs(x))*ss(-.09,-.11,y)); c=col[s]; col[s]=c*(1-w[:,None]*(1-np.array(S_['mul']))); print('shaven shadow over',round(float((w>.5).mean()),2),'of the skin')
        bt=cKDTree(X[brow_on]); d_,_=bt.query(X[s],distance_upper_bound=.02); g_=np.exp(-(np.minimum(d_,.02)/T['brow']['r'])**2)[:,None]; col[s]*=1-g_*(1-np.array(T['brow']['mul']))
        lw=np.zeros(len(x)); ck=(abs(x)>.030)&(abs(x)<.055)&(zz>1.562)&(zz<1.588)&(y<-.06); cc=np.median(col[s][ck],0)      # final review 2: the lids nearer to the colour of the cheeks, softer shade in the socket, no bright line under the eye
        for p_ in('LEye','REye'): e_=V[np.unique(F[q['lab']==p_])]; c_=(e_.min(0)+e_.max(0))/2; d_=np.hypot(x-c_[0],(zz-c_[2])*1.35); lw=np.maximum(lw,ss(.030,.019,d_)*ss(-.05,-.08,y))
        c=col[s]; l_=(c@L)[:,None]; lc=cc@L; c=c*np.minimum(1,(lc*1.02)/np.maximum(l_,1e-3))**lw[:,None]; col[s]=c*(1-T['lids']*lw[:,None])+cc*.94*T['lids']*lw[:,None]; print('lids: texels',int((lw>.5).sum()),'cheek',(cc*255).round())
        r_=S_['rosy']; cheek=sum(np.exp(-((x-a)**2/.022**2+(zz-1.585)**2/.020**2)) for a in(-.055,.055))*ss(-.03,-.08,y)+np.exp(-(x**2/.014**2+(zz-1.592)**2/.012**2))*ss(-.13,-.145,y)+ss(.092,.100,abs(x))*(zz>1.55); col[s]*=1-np.clip(cheek,0,1)[:,None]*(1-np.array(r_))
        b=own&(mn=='Band'); x,y,zz=X[b].T; a=((np.arctan2(x,-y)+np.pi)/(2*np.pi)*72).astype(int)%72; lo,hi=(np.array([f(zz[a==k]) if (a==k).any() else 0 for k in range(72)]) for f in(np.min,np.max)); d_=np.minimum(zz-lo[a],hi[a]-zz); C_=T['cap']; col[b]*=1-ss(.0065,.0015,d_)[:,None]*(1-np.array(C_['edge'])); az_=np.degrees(np.arctan2(x,-y)); col[b]*=1+(C_['strip']-1)*sum(ss(9,5,abs(az_-c)) for c in(-42,0,42))[:,None]
        h_=own&(mn=='Hair'); x,y,zz=X[h_].T; a=((np.arctan2(x,-y)+np.pi)/(2*np.pi)*48).astype(int)%48; lo=np.array([zz[a==k].min() if (a==k).any() else 0 for k in range(48)]); col[h_]*=1-(ss(.045,.004,zz-lo[a])*ss(100,125,abs(np.degrees(np.arctan2(x,-y)))))[:,None]*(1-np.array(T['hair_edge']))
    if key=='Body':                                        # stop C2: the opening of the cuff dark brown, the edge of the belt that faces the belly dark, shade under the belly
        tv=q['f'][np.maximum(tri,0)]; d0=int(q['f'][q['lab']=='Doublet'].min()); n0=1024-588; rg=np.where((tv>=d0+n0)&(tv<d0+1024),((tv-d0-n0)%294)//14,-1); ins=own&(part=='Doublet')&(rg>=19).all(-1); X_=X[ins]; col[ins]=np.array(T['cuff_in'])/255*(.75+.5*np.clip(fl[ins]@L/max(np.median(fl[ins]@L),.02)-.5,0,1))[:,None]; orm[ins]=[.02,.95,0]; mn=np.where(ins,'Inside',mn)
        be=own&(part=='Belt'); col[be]*=(1-ss(.55,.85,z['smooth'][be][:,2])*(1-T['belt_top']))[:,None]; B2=T['belly']; tu_=own&np.isin(mn,['Tunic'])&(X[...,1]<-.02); fr_=ss(-.02,-.14,X[...,1]); und=(part=='Doublet')*ss(-.10,-.55,z['smooth'][...,2])*ss(1.06,.98,X[...,2]); top_=(part=='Robe')*ss(.70,.86,X[...,2]); col[tu_]*=(1-fr_*np.maximum(und*(1-B2['under']),top_*(1-B2['skirt'])))[tu_][:,None]
        b=own&(mn=='Boot'); B_=T['boot']; col[b]*=1-ss(B_['lo'],B_['hi'],X[b][:,2])[:,None]*(1-np.array(B_['shaft']))
        tu=own&(mn=='Tunic'); mask[tu]=1.; REG['w']=np.clip(col[tu],0,1)**2.2@L; print('wool luminance p1 p50 p99',np.percentile(REG['w'],[1,50,99]).round(4)); ln=own&(mn=='Lining'); mask[ln]=1.
    col*=hidden_shade[...,None]; orm[hid&own,0]*=.4; orm[...,1]=np.where(hid,np.maximum(orm[...,1],.9),orm[...,1])
    fr=G(relief,.6); nor[...,:2]+=np.stack([-nd.sobel(fr,1),nd.sobel(fr,0)],-1)/8*rel[...,None]; nor=unit(nor)
    cov=coverage(q['uv'],N,N); sv=lambda a,f,size=N: Image.fromarray(pad((np.clip(a[i],0,1)*255+.5).astype('u1'),cov)).resize((size,size),Image.LANCZOS if size!=N else Image.NEAREST).save(MD/f)
    sv(col,f'{key}_basecolor.png'); sv(nor*.5+.5,f'{key}_normal.png'); sv(orm,f'{key}_orm.png',max(512,N//2) if key!='Club' else 256)
    if key=='Body': sv(np.stack([mask,0*mask,0*mask],-1),'Body_mask.png',1024)
    for n in np.unique(mn[own]):
        m=own&(mn==n)&~hid
        if m.any(): l=col[m]@L; print(f'{key} {n:8s} luma {l.mean():.3f} sd {l.std():.3f} median {(np.median(col[m],0)*255).round().astype(int).tolist()} rough {orm[m][:,1].mean():.2f}')
def ramps():
    """the wool of tiers B and C: the sprite's own palettes at the same place of the brightness scale; shadows and lights beyond them continue the line"""
    from tiers import lookup
    x,c=lookup(); x=x.astype(float); r,g,b=x[:,0].T; w=(g>r*1.25)&(g>b*1.15); x,c=x[w],c[w]; lin=(x/255)**2.2; l=lin[:,0]@L; o=np.argsort(l); l,lin,c=l[o],lin[o],c[o]; cum=(np.cumsum(c)-c/2)/c.sum(); mine=np.sort(REG['w']); lo,hi=np.percentile(mine,[.3,99.7]); st=np.linspace(lo,hi,16); u=np.interp(st,mine,np.linspace(0,1,len(mine))); out=[]
    K=T['tiers']
    for i,k in enumerate(('mer1_a','mer1_b','mer1_c')):
        t=K[k]; rgb=np.stack([np.interp(u,cum,nd.gaussian_filter1d(lin[:,i,j],3)) for j in range(3)],1)
        if i==0: base=st[:,None]*np.array(t['hue'])/(np.array(t['hue'])@L)      # green: the paint's own brightness
        else: hue=np.array(t['hue'],float); base=st[:,None]*0+hue/(hue@L)*(np.maximum(rgb@L,0)*t['gain']*.0+t['mid']*(st/np.interp(.5,np.linspace(0,1,len(mine)),mine))**t['g'])[:,None]
        out.append(dict(range=[round(float(lo),6),round(float(hi),6)],colors=np.clip(base,0,1).round(6).tolist())); print(k,'middle sRGB',(np.array([np.interp(np.median(mine),st,base[:,j]) for j in range(3)])**(1/2.2)*255).round().astype(int).tolist(),'sprite',[(np.interp(.5,cum,lin[:,i,j])**(1/2.2)*255).round().astype(int).tolist() for j in range(3)])
    (MD/'ramps.json').write_text(json.dumps(out))
if __name__=='__main__':
    for k in (sys.argv[1:] or ['Head','Body','Club']): compose(k)
    if REG: ramps()
