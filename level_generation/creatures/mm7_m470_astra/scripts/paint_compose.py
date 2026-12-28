"""Grade of the projected paint: per material only hue and brightness (one gain per channel) and one tone over the views; no generated noise. Own roughness and specular per material, baked relief plus the relief of the paint,
gutters last. Settings in scripts/paint_tune.json. -> work/claude/maps/"""
import json,sys
from psets import *
import raster
from PIL import Image
from scipy import ndimage as nd
sys.path.insert(0,str(C/'claude_shared'))
from gutter_fill import coverage,pad
from tier_textures import srgb_to_linear
T=json.loads((P/'scripts/paint_tune.json').read_text()); M=W/'maps'; M.mkdir(exist_ok=True); G=nd.gaussian_filter; Lu=A([.2126,.7152,.0722]); N=2048
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def g(x,s): return np.exp(-np.square(x/s))
def eye_colour(x,y):      # lemon yellow over the whole ball, deeper only at the corners, thin dark lid line; the emission holds the same fall without the lid line
    up=y-1589.1-.385*(x-31.7); r=np.hypot((x-31.7)/16.5,up/5.85); core=ss(1.12,.35,r); lid=ss(4.1,5.75,up)
    k_=T['eye_gain']; c=np.stack([176+66*core,168+76*core,10+26*core],-1)/255*k_[0]; return c*(1-.82*lid[:,None]),c/k_[0]*k_[1]*(.42+.30*core)[:,None]*(1-lid[:,None])
def wide(c,x,k,sig):      # mean colour round each point in space over the points k, so that chart borders stay invisible
    lo=x.min(0)-.03; h=.006; sh=np.ceil((x.max(0)+.03-lo)/h).astype(int); i=tuple(((x[k]-lo)/h).astype(int).T); blur=lambda w: G(np.bincount(np.ravel_multi_index(i,sh),w,minlength=sh.prod()).reshape(sh),sig/h); d=np.maximum(blur(np.ones(k.sum())),1e-6); u=((x-lo)/h-.5).T
    return np.stack([nd.map_coordinates(blur(c[k][:,j])/d,u,order=1,mode='nearest') for j in range(3)],-1)
mat=np.where(np.isin(mats,['Bone','Ear']),'Skin',mats).astype('U12'); mat[np.char.endswith(tag,'Cuff')]='Cuff'; mat[np.isin(tag,['Hem','LHeelHem','RHeelHem'])]='Hem'; hair_lum=None
D={}
for w in ('Body','Head'):
    r=raster.load(w,N); own=r['part']>=0; fid=r['part'][own]; z=np.load(W/f'paint_{w}.npz'); D[w]=dict(dx=r['dx'][own].astype('f4'),dy=r['dy'][own].astype('f4'),st=np.maximum(norm_(r['dx'][own],axis=1),norm_(r['dy'][own],axis=1))*1000,own=own,fid=fid,x=r['pos'][own].astype(float),n=r['nor'][own].astype(float),e=nd.distance_transform_edt(own)[own],s=z['seen'][own],c=z['col'][own].astype(float),m=mat[fid])
X=np.vstack([D[w]['x'] for w in D]); Cc=np.vstack([D[w]['c'] for w in D]); Mm=np.r_[tuple(D[w]['m'] for w in D)]; nB=len(D['Body']['x']); Nn,Ed,Se=[np.concatenate([D[w][q] for w in D]) for q in 'nes']; Q=(X*[1000,-1000,1000])[:,[0,2,1]]; NQ=(Nn*[1,-1,1])[:,[0,2,1]]; tg=np.r_[tuple(tag[D[w]['fid']] for w in D)]
ao=np.r_[tuple((A(Image.open(W/f'{w}_ao.png').convert('L').resize((N,N),Image.LANCZOS),'f4')/255)[D[w]['own']] for w in D)]
# Skin and lining at the openings of the cuffs: the occlusion of a closed sleeve painted them black
k=(Mm=='Skin')&np.char.endswith(tg.astype('U12'),'Arm'); ao[k]=np.maximum(ao[k],.80); k=(Mm=='Skin')&np.char.endswith(tg.astype('U12'),'Palm'); ao[k]=np.maximum(ao[k],.45); k=Mm=='Cuff'; ao[k]=np.maximum(ao[k],.35)
# single dark texels on the skin (an occlusion ray that met a hair, a dot of the paint) take the middle value round them
for w,sl in (('Body',slice(0,nB)),('Head',slice(nB,None))):
    own=D[w]['own']; k=Mm[sl]=='Skin'; near=tuple(nd.distance_transform_edt(~own,return_distances=False,return_indices=True)); l0=Cc[sl]@Lu
    for v,lim in ((ao[sl],.10),(l0,.09)):
        a=np.zeros((N,N),'f4'); a[own]=v; m=nd.median_filter(a[near],7)[own]; bad=k&(m-v>lim)
        if v is l0: q=Cc[sl]; q[bad]*=(m[bad]/np.maximum(v[bad],.02))[:,None]; Cc[sl]=q
        else: q=ao[sl]; q[bad]=m[bad]; ao[sl]=q
        print(w,'dark specks',int(bad.sum()))
# Paint that ran over the rim of the nose hole or a fold on the last texels of a chart. Judged against the neighbours in space: an image filter is blind there, the gutter repeats the bad texel
sk=np.flatnonzero(Mm=='Skin'); tr=sk[::5]; bo=sk[Ed[sk]<9]; i=cKDTree(Q[tr]).query(Q[bo],k=70,workers=6)[1]; l_=Cc@Lu; nl=l_[tr][i]; md=np.median(nl,1); e=l_[bo]-md; bad=(e<-.055)|(e>.10); ok=abs(nl-md[:,None])<.04; m_=(Cc[tr][i]*ok[...,None]).sum(1)/np.maximum(ok.sum(1),1)[:,None]; Cc[bo[bad]]=m_[bad]; print('chart border texels repaired',int(bad.sum()),'of',len(bo))
al=ao[tr][i]; ma=np.median(al,1); q=(ma-ao[bo])>.08; ao[bo[q]]=ma[q]
# beside the nose hole the bake has a pinched dark spot 5 mm wide, too large for the median: light and paint of the ring round it
c_=A([24.3,1550.8]); rr=norm_(Q[sk][:,:2]-c_,axis=1); hd_=cKDTree(Q[Mm=='Hollow'][::3]).query(Q[sk],distance_upper_bound=12)[0]; fr=Q[sk][:,2]>118; ring=sk[(rr>6.5)&(rr<11)&fr&(hd_>3)]; q=(rr<7.5)&fr; w_=(ss(7.5,4.5,rr[q])*ss(.4,1.6,np.minimum(hd_[q],9)))[:,None]; b_=sk[q]; ml=np.median(Cc[ring]@Lu); l_=Cc[b_]@Lu; up=np.clip(np.maximum(l_,ml*.93)/np.maximum(l_,.02),1,4)[:,None]; mc=np.median(Cc[ring],0); Cc[b_]=Cc[b_]*(1-w_)+(np.where(up>1.02,mc*.97,Cc[b_]))*w_; ao[b_]=np.maximum(ao[b_],w_[:,0]*np.median(ao[ring])); print('nose spot',len(b_))
ho=np.flatnonzero(Mm=='Hollow'); i=cKDTree(Q[ho[::3]]).query(Q[ho],k=90,workers=6)[1]; l_=Cc@Lu; md=np.median(l_[ho[::3]][i],1); q=l_[ho]>md+.05; Cc[ho[q]]*=(md[q]/l_[ho[q]])[:,None]; print('pale specks in the holes',int(q.sum()))
# A tooth corner in the cheek and the roots of the hair lie within a fraction of a millimetre of the skin and come through as dots: whatever lies in the skin is painted as skin
for m,lo_y,h0,h1 in (('Crest',1600,-1.,.35),('Ivory',1539,-1.,.8)):
    c=np.flatnonzero((Mm==m)&(Q[:,1]>lo_y)); d,i=cKDTree(Q[sk]).query(Q[c],k=8,workers=6); h=((Q[c]-Q[sk[i[:,0]]])*NQ[sk[i[:,0]]]).sum(1); k=(d[:,0]<1.2)&(h>h0)&(h<h1); k|=(m=='Crest')&(d[:,0]<16)&(h<-.6*d[:,0]);      # the buried part of the roots too
    Cc[c[k]]=Cc[sk[i[k]]].mean(1); ao[c[k]]=ao[sk[i[k]]].mean(1); Mm[c[k]]='Skin'; print(m,'painted as skin',int(k.sum()))
# Locks that lie half in one another: where the surface goes under its neighbour it takes light and paint of the nearest open hair, or every crossing line and every face a tenth of a millimetre below shows as a black line or patch
h_=Mm=='Crest'; op=h_&(ao>.60); cl=h_&(ao<=.60); d,i=cKDTree(X[op][::3]).query(X[cl],k=6,workers=6); f_=np.where(d[:,0]<.012,1-ss(.35,.60,ao[cl]),0); ao[cl]=ao[cl]*(1-f_)+ao[op][::3][i].mean(1)*f_; Cc[cl]=Cc[cl]*(1-f_)[:,None]+Cc[op][::3][i].mean(1)*f_[:,None]
# Hair that no picture saw (inner front edge below the ear) was filled with the mean of its surroundings, in flat patches: it takes the strands of the outer side at the same height instead
far_=np.zeros(len(X)); far_[np.flatnonzero(cl)]=ss(.0015,.004,d[:,0])*f_ if len(d)==cl.sum() else 0; St=np.concatenate([D[w]['st'] for w in D])
c_=np.maximum(ss(.75,.40,Se),far_)*(Mm=='Crest')*(Q[:,1]<1625); c=np.flatnonzero(c_>.02)
for sd in (-1,1):
    b=c[(Q[c,0]*sd)>=0]; do=np.flatnonzero((Mm=='Crest')&(Se>.8)&(Q[:,0]*sd>0)&(NQ[:,0]*sd>.55)&(ao>.6)); do=do[::2]; yb=np.arange(Q[do,1].min(),Q[do,1].max()+12,12); bi=np.digitize(Q[do,1],yb); lo,hi=[np.interp(np.clip(Q[b,1],yb[0],yb[-1]),*zip(*[(yb[j]-6,np.percentile(Q[do[bi==j],2],q)) for j in np.unique(bi) if (bi==j).sum()>50])) for q in (12,88)]
    side_=abs(NQ[b,0])>=abs(NQ[b,2]); s_=np.where(side_,Q[b,2],-abs(Q[b,0])); y_=Q[b,1]+np.where(abs(NQ[b,1])>.7,np.where(side_,-abs(Q[b,0]),Q[b,2]),0)        # along the surface whichever way it faces; one fixed direction smears where the surface lies across it
    wd=np.maximum(hi-lo,4); u_=np.mod((s_-lo)/wd,2); u_=np.where(u_>1,2-u_,u_); d,i=cKDTree(Q[do][:,1:]).query(np.c_[np.clip(y_,yb[0],yb[-1]),lo+wd*u_],k=2,workers=6); w_=c_[b][:,None]; q_=Cc[do[i]].mean(1); q_=q_*.8+wide(q_,X[b],np.ones(len(b),bool),.0045)*.2; Cc[b]=Cc[b]*(1-w_)+q_*w_; print('strands for unseen hair',sd,len(b))
# Skull behind the ears (second review, P2-4): the pictures of face and skull met there with hard, pale edges. The whole place takes clean skin of the neck below it: veins and grain of the donor, the light of the head
e_=np.flatnonzero(tg=='Ear'); root=Q[e_][abs(Q[e_,0])<84]; print('ear root y z',np.percentile(root[:,1],[2,98]).round(),np.percentile(root[:,2],[2,98]).round()); by=np.arange(1480,1680,10); rz=np.interp(by,*zip(*[(y,np.percentile(root[abs(root[:,1]-y)<9,2],50)) for y in by if (abs(root[:,1]-y)<9).sum()>40]))
za=np.interp(Q[:,1],by,rz); pb=T['behind_ear']; med_=np.median(Cc[(Mm=='Skin')&(Q[:,1]>1470)]@Lu)
skull_=np.flatnonzero((Mm=='Skin')&(tg!='Ear')&(Q[:,1]>1470)&(Q[:,1]<1700)); kt=cKDTree(Q[skull_][::4])
for sd in (-1,1):
    k=np.flatnonzero((Mm=='Skin')&(Q[:,0]*sd>30)&(abs(Q[:,0])<100)&(NQ[:,0]*sd>.2)&(Q[:,1]>pb['low']-20)&(Q[:,1]<1700)&((Q[:,2]<za+8)|(norm_(Q-[sd*79,1621,13],axis=1)<22))&(Q[:,2]>-100))        # and the spot at the root of the upper ear, in front of that line
    d,i=kt.query(Q[k],workers=6); flat_=(NQ[k]*NQ[skull_][::4][i]).sum(1); ear=tg[k]=='Ear'; wt=ss(pb['low']-15,pb['low']+15,Q[k,1])*ss(8,-8,Q[k,2]-za[k])*ss(.22,.45,NQ[k,0]*sd)*np.where(ear,np.maximum(ss(34,26,d)*ss(.40,.60,flat_),ss(10,6,d)),1); wt=np.maximum(wt,ss(22,13,norm_(Q[k]-[sd*79,1621,13],axis=1))*ss(.3,.6,NQ[k,0]*sd))        # faces of the skull that are labelled as ear belong to it, the ear itself does not
    x0,y0,flip=pb['from'][str(sd)]; do=np.flatnonzero((Mm=='Skin')&(Se>.4)&(NQ[:,2]<-.5)&(abs(Q[:,0])<210)&(Q[:,1]>1150)&(Q[:,1]<1440)); g_=np.c_[x0+flip*(Q[k,2]+100),y0+Q[k,1]-1510]; d,i=cKDTree(Q[do][:,:2]).query(g_,k=3,workers=6)        # clean skin of the back, found by a search: it covers the whole place (work/claude/donor.py)
    lo_=wide(Cc[do],X[do],np.ones(len(do),bool),.006); fresh=np.clip((Cc[do]/np.maximum(lo_,.02))[i].mean(1),.6,1.35)*np.median(Cc[do],0)*(med_/np.median(Cc[do]@Lu)); Cc[k]=Cc[k]*(1-wt[:,None])+fresh*wt[:,None]; ao[k]=ao[k]*(1-.7*wt)+np.maximum(ao[k],.80)*.7*wt; print('skull behind the ear',sd,len(k),'donor',len(do),'distance to the donor p50 p99',np.percentile(d[:,0],[50,99]).round(1))
# Third review: one face of each sole kept a pale picture of its own and stood out as a triangle. The sole has one tone, the grain stays; the toes keep their light
ft=np.char.endswith(tg.astype('U12'),'Foot')|np.char.endswith(tg.astype('U12'),'Heel'); sole=np.flatnonzero((Mm=='Skin')&ft&(Q[:,1]<60)&(NQ[:,1]<-.2)); fw=ss(-.2,-.45,NQ[sole,1])[:,None]; tone=np.median(Cc[sole],0); lo_=wide(Cc[sole],X[sole],np.ones(len(sole),bool),.004); print('soles',len(sole),'tone',(tone*255).round(),'was p5 p95',(np.percentile(Cc[sole]@Lu,[5,95])*255).round()); Cc[sole]=Cc[sole]*(1-fw)+tone*np.clip(Cc[sole]/np.maximum(lo_,.02),.85,1.15)*fw
# Mane: where few texels cover much surface the strands are blocks; there the middle tone of the place
k=np.flatnonzero(Mm=='Crest'); f_=ss(1.6,3.,St[k]/np.median(St[k]))[:,None]; Cc[k]=Cc[k]*(1-.95*f_)+np.minimum(wide(Cc[k],X[k],np.ones(len(k),bool),.010),.92*np.median(Cc[k],0))*.95*f_;        # and not brighter than the mane: the cut ends of the locks showed pale blocks on the corpse
print('stretched hair',round(float((f_>.3).mean()),4))
# Third review: behind the ear the mane has a wedge of coarse texels. It takes the waves that lie behind it, same height and same flow; each texel the mean over the surface it covers, so that nothing breaks into blocks
Dx,Dy=[np.vstack([D[w][q] for w in D])*1000 for q in ('dx','dy')]; Dx,Dy=[(v*[1,-1,1])[:,[0,2,1]] for v in (Dx,Dy)]; hw=T['hair_wedge']
for sd in (-1,1):
    k=np.flatnonzero((Mm=='Crest')&(Q[:,0]*sd>20)&(NQ[:,0]*sd>.25)&(Q[:,1]>hw['y'][0])&(Q[:,1]<hw['y'][1])&(Q[:,2]>hw['z'])); co=(St[k]>hw['coarse']*np.median(St[Mm=='Crest'])).astype(float); d,i=cKDTree(Q[k[co>0]]).query(Q[k],workers=6); w_=(ss(hw['fade'],0,d)*ss(hw['y'][0],hw['y'][0]+35,Q[k,1])*ss(hw['y'][1],hw['y'][1]-20,Q[k,1]))[:,None]
    do=np.flatnonzero((Mm=='Crest')&(Se>.8)&(Q[:,0]*sd>0)&(NQ[:,0]*sd>.4)&(St<1.3*np.median(St[Mm=='Crest']))); t_=cKDTree(Q[do][:,1:]); m=np.zeros((len(k),3)); a_=(np.arange(5)-2)/5
    for u in a_:
        for v in a_: q_=Q[k]+Dx[k]*u+Dy[k]*v; d,i=t_.query(np.c_[q_[:,1],q_[:,2]-hw['shift']],workers=6); m+=Cc[do[i]]/25
    big=ss(2.,4.5,St[k]/np.median(St[Mm=='Crest']))[:,None]; m=m*(1-.8*big)+np.minimum(wide(Cc,X,(Mm=='Crest')&(Q[:,0]*sd>0),.012)[k],.9*np.median(Cc[Mm=='Crest'],0))*.8*big        # the coarsest texels (cut end of the lock, seen on the corpse) take the middle tone: one strand per texel looks like tiles
    print('hair wedge',sd,'texels',int(co.sum()),'of',len(k),'y',Q[k[co>0]][:,1].min().round(),Q[k[co>0]][:,1].max().round(),'z',Q[k[co>0]][:,2].min().round(),Q[k[co>0]][:,2].max().round(),'distance to the donor p50 p95',np.percentile(d,[50,95]).round(1)); Cc[k]=Cc[k]*(1-w_)+m*w_; ao[k]=ao[k]*(1-w_[:,0])+np.maximum(ao[k],.8)*w_[:,0]
# Where the skin lies in a hollow of about 15 mm (sockets, temples, cheeks, neck) or looks to the side: dark, yellow-green. Brow, cheek bones and chin keep the light
sk=np.flatnonzero(Mm=='Skin'); sh=np.zeros(len(X)); tr=sk[np.random.default_rng(3).permutation(len(sk))[:len(sk)//60]]; qu=tr; T3=cKDTree(Q[tr]); i=T3.query(Q[qu],k=160,distance_upper_bound=T['skin_shade']['reach'],workers=6)[1]; ok=i<len(tr); i=np.minimum(i,len(tr)-1); hol=(((Q[tr][i]-Q[qu][:,None])*NQ[qu][:,None]).sum(2)*ok).sum(1)/np.maximum(ok.sum(1),1)
side=1-ss(-.15,.75,NQ[qu]@A([0,.45,.89])); y_=Q[qu,1]; t_=T['skin_shade']; f0=np.clip(t_['hollow']*ss(*t_['from'],hol)+t_['side']*side*ss(1480,1420,y_)+t_['neck']*ss(1375,1410,y_)*ss(1475,1440,y_),0,1); d,i=T3.query(Q[sk],k=10,workers=6); p=1/(d+1.5)**2; sh[sk]=(f0[i]*p).sum(1)/p.sum(1); print('skin shade mean',sh[sk].mean().round(3),'hollow p10 p50 p90',np.percentile(hol,[10,50,90]).round(2))
out=Cc.copy(); orm=np.zeros((len(X),3)); rel=np.zeros(len(X)); 
hf=np.zeros(len(X),'f4')
for w,sl in (('Body',slice(0,nB)),('Head',slice(nB,None))):      # fine marks of the paint, material by material
    own=D[w]['own']; l=np.zeros((N,N),'f4'); l[own]=Cc[sl]@Lu; h=np.zeros((N,N),'f4')
    for m in np.unique(Mm[sl]): k=np.zeros((N,N),bool); k[own]=Mm[sl]==m; mean=G(l*k,5)/np.maximum(G(k.astype('f4'),5),1e-3); h[k]=(l/np.maximum(mean,.03)-1)[k]
    hf[sl]=h[own].clip(-.4,.4)
# The gold bands came out as clean ribbons. They are the worn, pale edge of the leather: rubbed through in places, uneven at the sides, less yellow.
import suit
TAB=np.random.default_rng(47).normal(size=(41,43,47))
def noise(q):
    i=np.floor(q).astype(int); t=q-i; t=t*t*(3-2*t); o=0.
    for a in (0,1):
        for b in (0,1):
            for e in (0,1): o=o+TAB[(i[:,0]+a)%41,(i[:,1]+b)%43,(i[:,2]+e)%47]*np.where(a,t[:,0],1-t[:,0])*np.where(b,t[:,1],1-t[:,1])*np.where(e,t[:,2],1-t[:,2])
    return o
k=np.flatnonzero(np.isin(Mm,['Leather'])); q=(X[k]*[1000,-1000,1000])[:,[0,2,1]]; b_=T['band']; c=Cc[k]
d=np.minimum(abs(suit.seams(q,np.tile([0.,0,1],(len(q),1)))[0]),abs(suit.seams(q,np.tile([0.,0,-1],(len(q),1)))[0])); med=np.median(c,0); r0=med[1]/med[0]; gold=ss(r0+.05,r0+.13,c[:,1]/np.maximum(c[:,0],.02))*ss(med@Lu*1.15,med@Lu*1.7,c@Lu)*ss(20,14,d)      # yellow and light, near a seam
wear=np.clip(b_['keep']+b_['wear']*(.75*noise(q/9.)+.5*noise(q/3.5+13)+.25*noise(q/1.6+31)),0,1); under=med*(1+.10*noise(q/6.+5))[:,None]; to=c*(1-b_['grey'])+(c@Lu)[:,None]*b_['grey']*A([1.12,1.0,.82]); Cc[k]=c*(1-gold)[:,None]+(to*wear[:,None]+under*(1-wear)[:,None])*gold[:,None]; print('gold bands',round(float(gold.mean()),3))
for m in np.unique(Mm):
    k=Mm==m; t={**T['default'],**T.get(m,{})}; c=Cc[k]
    if t.get('even'): b=wide(c,X[k],np.ones(k.sum(),bool),t['cell']); c=c*np.clip((np.median(c,0)/np.maximum(b,.02))**t['even'],.6,1.6)
    if t.get('target'): c=c*(A(t['target'])/255/np.maximum(np.median(c,0),.01))
    l=c@Lu; c=l[:,None]+t['sat']*(c-l[:,None]); mid=np.median(l); new=mid*(np.maximum(l,1e-4)/mid)**t['contrast']; new=np.where(new>.86,.86+(new-.86)*.35,new); c=c*(new/np.maximum(l,1e-4))[:,None]
    if m=='Skin':        # one cool, nearly neutral white on head and body; veins and red places stay, green goes
        l=c@Lu; hue=A(t['target'],float); hue/=hue@Lu; ev=wide(l[:,None].repeat(3,1),X[k],np.ones(k.sum(),bool),t['cell2'])[:,0]; fr_=ss(60,100,Q[k,2])*ss(1440,1480,Q[k,1]); hs=ss(1440,1490,Q[k,1])*(1-fr_); l=l*np.clip((np.median(l)/np.maximum(ev,.02))**(t['even2']+(t['even2_head']-t['even2'])*hs),.55,2.); c=c*(l/np.maximum(c@Lu,1e-4))[:,None]
        dv=c/np.maximum(l,.02)[:,None]-hue; dv=(dv-.85*wide(dv,X[k],np.ones(k.sum(),bool),t['cell2']))*l[:,None]; c=l[:,None]*hue+dv*t['keep']; gr=np.maximum(0,(c[:,1]-l*hue[1])); c[:,1]-=gr; print('skin green taken out, mean',round(float(gr.mean()*255),2))
    if m=='Skin': hd=ss(1385,1470,Q[k,1])[:,None]; dk=sh[k][:,None]; c=c*(t_['body']*(1-hd)+t_['head']*hd)*(1-dk*(1-(A(t_['tint_body'])*(1-hd)+A(t_['tint'])*hd)))
    if m=='Leather':      # thighs: darker spots, lighter bands and brown; then only the dark end lifted, for the dungeon
        l=c@Lu; md=np.median(l); th=ss(470,540,Q[k,1])*ss(930,880,Q[k,1]); new=md*(np.maximum(l,1e-4)/md)**(1+t['thigh']*th); new=new+t['toe']*np.exp(-new/t['toe']/2.5); c=c*(new/np.maximum(l,1e-4))[:,None]
    c=c*(1-t['ao']*(1-ao[k]))[:,None]; out[k]=c; orm[k]=np.c_[np.full(k.sum(),t['spec']),np.clip(t['rough']-t['shine']*hf[k],.15,1),np.zeros(k.sum())]; rel[k]=t['relief']
    q=c@Lu; print(f"{m:9s} median {(np.median(c,0)*255).round().astype(int).tolist()} from {(np.median(Cc[k],0)*255).round().astype(int).tolist()} luma sd {q.std():.3f} p5 {np.percentile(q,5):.2f} p95 {np.percentile(q,95):.2f}")
# Only a thin, soft contact shadow where the skin goes into the cuff; the skin goes on, matt, as far as one can look in.
w_=(Mm=='Skin')&(np.char.endswith(tg.astype('U12'),'Palm')|np.char.endswith(tg.astype('U12'),'Arm')); d=cKDTree(X[Mm=='Cuff'][::7]).query(X[w_],distance_upper_bound=.05)[0]; out[w_]*=(T['cuff_shadow']+(1-T['cuff_shadow'])*ss(.001,.007,d))[:,None]
eye=Mm=='Eye'; emi=np.zeros_like(out); xe=X[eye]*[1000,-1000,1000]; out[eye],emi[eye]=eye_colour(abs(xe[:,0]),xe[:,2]); rel[eye]=0
for i,(w,S_) in enumerate((('Body',2048),('Head',1024))):
    sl=slice(0,nB) if i==0 else slice(nB,None); own=D[w]['own']; q=np.load(W/f'geo_{w}.npz'); cov=coverage(q['uv'].reshape(-1,3,2)*[1,-1]+[0,1],S_,S_); near=tuple(nd.distance_transform_edt(~own,return_distances=False,return_indices=True))
    def field(v): a=np.zeros((N,N,v.shape[1]),'f4'); a[own]=v; return a[near]
    nb=A(Image.open(W/f'{w}_normal.png').convert('RGB').resize((N,N),Image.LANCZOS),'f4')/127.5-1; good=(nb[...,2]>.30)&own; good=nd.binary_erosion(good,iterations=2)|(good&(nb[...,2]>.75))      # rays that hit the far side of a finger or a loop: the place takes the plain normal
    s_=G(good.astype('f4'),2); nb=np.stack([G(nb[...,j]*good,2) for j in range(3)],-1)/np.maximum(s_,1e-3)[...,None]*(~good)[...,None]+nb*good[...,None]; nb[s_<.02]=[0,0,1]; nb[...,:2]*=.9
    h=np.zeros((N,N),'f4'); h[own]=hf[sl]; h=G(h,.8); st=np.zeros((N,N),'f4'); st[own]=rel[sl]; nb[...,:2]+=np.stack([-nd.sobel(h,1),nd.sobel(h,0)],-1)/8*st[...,None]; nb/=np.maximum(norm_(nb,axis=2,keepdims=True),1e-6)
    nn=nb[near]; print(w,'normals put straight',round(float((own&~good).sum()/own.sum()),3))
    def save(a,name,size):
        a=np.stack([A(Image.fromarray(a[...,c].astype('f4')).resize((S_,S_),Image.BOX if S_<N else Image.NEAREST)) for c in range(a.shape[2])],-1); im=pad((np.clip(a,0,1)*255+.5).astype('u1'),cov); ch=[Image.fromarray(im[...,c]).resize((size,size),Image.LANCZOS if a.shape[2]==3 else Image.BOX) for c in range(im.shape[2])]
        Image.merge('RGBA' if a.shape[2]==4 else 'RGB',ch).save(M/f'{w}_{name}.png')
    save(field(out[sl]),'basecolor',S_); save(nn*.5+.5,'normal',S_); save(field(orm[sl]),'orm',1024)
    if w=='Head': save(field(emi[sl]),'emission',S_)
    else: hm=np.zeros((int(own.sum()),4)); hm[:,0]=Mm[sl]=='Crest'; save(field(hm),'mask',1024)
k=Mm=='Crest'; lum=srgb_to_linear(np.clip(out[k],0,1))@Lu; lo,hi=np.percentile(lum,[.5,99.5]); x=np.linspace(lo,hi,16); md=float(np.median(lum)); ramps={}
for t,(dark,mid,light) in T['hair'].items():      # dark roots, middle tone, lit strands of the three palettes at the brightness steps of the paint
    s=np.sqrt(x); at=np.sqrt([lo,md,hi]); ramps['m470_'+t]=[dict(range=[round(float(lo),5),round(float(hi),5)],colors=srgb_to_linear(np.stack([np.interp(s,at,[dark[j],mid[j],light[j]]) for j in range(3)],1)/255).round(6).tolist())]
tiers=list(ramps); (M/'ramps.json').write_text(json.dumps(dict(variants=tiers,materials=[dict(base='Body',prefix='GhoulBody',mask='Body_mask.png',ramps=ramps)]),indent=1)); print('hair range',round(lo,3),round(md,3),round(hi,3))
