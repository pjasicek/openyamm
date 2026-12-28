"""parts.py: the near model of the three wraiths from the wight's near mesh (work/claude/mesh0.npz, UVs in geo_Head/geo_Body, all read-only copies).
Body: rope, knot, cord ends and the frayed strip of the small neck opening are left out, the waist lies on the skirt, the deep V is cut (map 'vee').
New: chest (bare, in the V), collar A (turned down), collar C (flat, points on the shoulders), collar B (the same plus a standing collar), crown, eyes.
-> work/claude/near.npz (v n j w per vertex of mesh0, keep = faces of mesh0 that stay, vee = faces the V cuts) and work/claude/extra.npz (new parts)"""
import sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator
from bvh import Tree,vnorm
P=Path(__file__).resolve().parents[1];W=P/'work/claude';A=np.array;pi=np.pi
def ss(a,b,x):t=np.clip((np.asarray(x,float)-a)/(b-a),0,1);return t*t*(3-2*t)
unit=lambda x:x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-12)
VZ=A([1.150,1.185,1.225,1.30,1.37,1.40,1.43,1.47]);VX=A([0.,.017,.034,.060,.082,.093,.106,.118]);_vh=PchipInterpolator(VZ,VX)
def vhalf(z):return np.where(z<VZ[0],(np.asarray(z)-VZ[0])*.5,_vh(np.clip(z,VZ[0],VZ[-1])))
def vdist(p):
    """metres inside (+) the V, measured across its edge; the V is only on the front"""
    x,y,z=p[...,0],p[...,1],p[...,2];w=.002*np.sin(61*z+1)+.0014*np.sin(143*z+3*np.sign(x));d=(vhalf(z)+w-abs(x-.002))*.90;return np.where(y<-.055,d,-1.)
def main():
    q=np.load(W/'mesh0.npz');v,f,m,n=q['v'].astype(float).copy(),q['f'],q['m'].astype(str),q['n'].astype(float).copy();NB=int(q['j'].max())+1;D=np.zeros((len(v),NB));[np.add.at(D,(np.arange(len(v)),q['j'][:,k].astype(int)),q['w'][:,k]) for k in range(4)]
    from posed import Pose;names=Pose(0).names;D=np.pad(D,((0,0),(0,len(names)-NB)));NB=len(names);ix=names.index
    keep=~np.isin(m,['Belt','Knot','Ends','Tuft','VFray'])
    # ---- waist: the blouse hung over the rope; without it the last 5 cm run into the skirt
    wr=np.unique(f[m=='Wrap']);sk=np.unique(f[m=='Skirt']);s=v[sk];top=s[(s[:,2]>1.02)];az=lambda p:np.arctan2(p[:,0],-p[:,1]);o=np.argsort(az(top));ta,tr=az(top)[o],np.hypot(top[:,0],top[:,1])[o];ta=np.r_[ta-2*pi,ta,ta+2*pi];tr=np.r_[tr,tr,tr];g=np.linspace(-pi,pi,73);rs=A([tr[abs(ta-x)<.12].max() for x in g])
    p=v[wr];z=p[:,2];r=np.hypot(p[:,0],p[:,1]);low=z<1.13;outer=((n[wr][:,:2]*p[:,:2]).sum(1)>0)&(r>.105);want=np.interp(az(p),g,rs)+.0025;t=ss(1.125,1.050,z)*low;nr=np.where(outer,r+(want-r)*t,np.where(low,np.minimum(r,want-.004),r));v[wr]=np.c_[p[:,:2]*(nr/np.maximum(r,1e-6))[:,None],z];i=np.argsort(-abs(nr-r))[:6];print('waist: moved most, mm',(1000*(nr-r)[i]).round(1).tolist(),p[i].round(3).tolist(),'outer',outer[i])
    ns=Tree(v,f[m=='Skirt']);k=wr[(z<1.09)&outer];rad=unit(v[k]*[1,1,0]);n[k]=unit(n[k]*(1-ss(1.10,1.045,v[k][:,2]))[:,None]+rad*ss(1.10,1.045,v[k][:,2])[:,None])
    # ---- the V
    wrap=m=='Wrap';d=vdist(v);fd=d[f];inside=wrap&(fd.min(1)>.004);c=v[f].mean(1);nf=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);front=nf[:,1]<0;keep&=~inside;touch=wrap&keep&(fd.max(1)>-.006);print('V: faces of the wrap removed',int(inside.sum()),'cut by the map',int(touch.sum()))
    TW=Tree(v,f[wrap&(c[:,1]<0)]);TT=Tree(v,f[m=='Throat']);src=np.flatnonzero(np.isin(m,['Wrap','LSleeve','RSleeve']));TC=Tree(v,f[src]);TH=Tree(v,f[np.isin(m,['Throat','Skull'])])
    def weight(T,ff,p):
        _,i,_,w,_=T.near(p,.5);return np.einsum('nk,nkj->nj',w,D[ff[i]])
    clothw=lambda p:weight(TC,f[src],p);skinw=lambda p:weight(TT,f[m=='Throat'],p)
    parts=[];rims={}
    def add(l,V,F,w,hard=None):
        V=np.asarray(V,float);F=np.asarray(F,int);a=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1);F=F[a>1e-9];parts.append((l,V,F,w/w.sum(1,keepdims=True),hard))
    def grid(R,C,wrapc=False,flip=False):
        a=np.arange(R*C).reshape(R,C);b=np.roll(a,-1,1) if wrapc else a[:,1:];a_=a if wrapc else a[:,:-1];f=np.vstack([np.stack([a_[:-1],b[:-1],b[1:]],-1).reshape(-1,3),np.stack([a_[:-1],b[1:],a_[1:]],-1).reshape(-1,3)]);return f[:,::-1] if flip else f
    # ---- chest: smooth surface under the wrap; breast bone, muscles and ribs softly raised; the throat's lower rim is laid flush on it
    Z=np.r_[1.125,1.155,1.19,1.225,1.26,1.295,1.33,1.36,1.39,1.42,1.45];U=np.linspace(-1,1,9);gx=np.linspace(-.15,.15,31);gz=np.linspace(1.10,1.31,22);GX,GZ=np.meshgrid(gx,gz);dd,jj,_=TW.ray(np.c_[GX.ravel(),np.full(GX.size,-1.),GZ.ravel()],[0,1.,0]);ok=jj>=0;X_,Z_,Y_=GX.ravel()[ok],GZ.ravel()[ok],dd[ok]-1;B=lambda x,z:np.stack([1+0*x,abs(x),x*x,x**4*40,(z-1.2),(z-1.2)**2,abs(x)*(z-1.2)],-1);co=np.linalg.lstsq(B(X_,Z_),Y_,rcond=None)[0]
    # upper part: the throat's own surface
    b_=np.unique(f[m=='Throat']);tb=v[b_];k=(tb[:,2]<1.43)&(tb[:,1]<-.06);co2=np.linalg.lstsq(np.stack([1+0*tb[k,0],tb[k,0]**2,tb[k,2]-1.38,(tb[k,2]-1.38)**2],-1),tb[k,1],rcond=None)[0];yt=lambda x,z:np.stack([1+0*x,x*x,z-1.38,(z-1.38)**2],-1)@co2
    def ychest(x,z):
        lo=B(x,z)@co+.013;t=ss(1.27,1.36,z);y=lo*(1-t)+(yt(x,z)+.002)*t
        rel=.004*np.exp(-(x/.010)**2)*ss(1.36,1.30,z)-.0045*(np.exp(-((abs(x)-.045)/.026)**2-((z-1.315)/.035)**2))+.002*np.sin((z-1.10)*2*pi/.036+6*abs(x))*ss(.012,.03,abs(x))*ss(1.29,1.25,z);return y+rel
    xx=(np.maximum(vhalf(Z),0)+.022)[:,None]*U;zz=np.broadcast_to(Z[:,None],xx.shape);yy=ychest(xx,zz);edge=np.zeros_like(yy)
    dd,jj,_=TW.ray(np.c_[xx.ravel(),np.full(xx.size,-1.),zz.ravel()],[0,1.,0]);yw=np.where(jj>=0,np.nan_to_num(dd)-1,-9).reshape(xx.shape);yy=np.maximum(yy,np.where((yw>-1)&(zz<1.40),yw+.0045,-9))
    ch=np.stack([xx,yy,zz],-1).reshape(-1,3);dt,jt,_=TT.ray(np.c_[ch[:,0],np.full(len(ch),-1.),ch[:,2]],[0,1.,0]);k=(jt>=0)&(dt-1<-.05);ch[k,1]=np.maximum(ch[k,1],np.nan_to_num(dt[k])-1+.004);F=grid(len(Z),len(U));cov=(jt>=0)&(dt-1<-.05);hid=cov[F].all(1)&(ch[F][:,:,2].min(1)>1.36);F=F[~hid]
    e=np.cross(ch[F[:,1]]-ch[F[:,0]],ch[F[:,2]]-ch[F[:,0]]);F=F[:,::-1] if e[:,1].sum()>0 else F
    t=ss(1.30,1.37,ch[:,2])[:,None];wc=clothw(ch)*(1-t)+skinw(ch)*t;add('Chest',ch,F,wc);add('ChestC',ch,F,wc);TCH=Tree(ch,F)
    bt=np.array([i for i in b_ if v[i,2]<1.445 and v[i,1]<-.06]);lowt=bt[(v[bt,2]<1.41)];key=np.unique(np.round(v*1e5),axis=0,return_inverse=True)[1].ravel();g_=key[f[m=='Throat']];e=np.sort(np.vstack([g_[:,[0,1]],g_[:,[1,2]],g_[:,[2,0]]]),1);u,cn=np.unique(e,axis=0,return_counts=True);rim=np.isin(key[bt],u[cn==1]);_,_,qp,_,nq=TCH.near(v[bt],.2);dist=np.array([np.linalg.norm(v[bt[rim]]-x,axis=1).min() for x in v[bt]]);t=ss(.030,.0,dist)[:,None]*ss(1.45,1.42,v[bt,2])[:,None];v[bt]=v[bt]*(1-t)+(qp-[0,.0006,0])*t;n[bt]=unit(n[bt]*(1-t)+nq*t);D[bt]=D[bt]*(1-t)+t*wc[np.argmin(np.linalg.norm(ch[None]-v[bt][:,None],axis=2),1)];print('throat laid on the chest: rim points',int(rim.sum()))
    # ---- collars. Right half as key points, mirrored; a little asymmetry
    TO=Tree(v,f[src]);TN=Tree(np.vstack([v,ch]),np.vstack([f[np.isin(m,['Throat','Skull'])],F+len(v)]))
    def out(T,p,gap):
        for _ in range(4):
            d,_,qq,_,nn=T.near(p,.3);sd=np.where(((p-qq)*nn).sum(1)<0,-d,d);k=(sd<gap)&(d<.05);p=p.copy();p[k]+=(unit(nn)*(gap-sd)[:,None])[k]
        return p
    THR=Tree(v,f[np.isin(m,['Hair','Underhair'])])
    def under(p,gap=.0035,floor=.0015):
        """points of a collar that lie under the long hair go down until they are gap below it"""
        _,_,_,_,nn=TO.near(p,.3);nn=unit(nn);back=.035;t,j,_=THR.ray(p-nn*back,nn,.09);h=np.where(j>=0,np.nan_to_num(t)-back,9.);k=(h<gap)&(p[:,1]>-.03);p=p.copy();sd=TO.signed(p,.3);dn=np.minimum((gap-h),np.maximum(sd-floor,0));p[k]-=nn[k]*dn[k][:,None];print('under the hair: points lowered',int(k.sum()),'up to mm',round(1000*float((gap-h[k]).max()),1) if k.any() else 0);return p
    def line(K,n_,sharp=None):
        """key points of the right half, back centre to front end -> n_ stations; full line left front .. back .. right front"""
        K=A(K);s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(K,axis=0),axis=1))];s/=s[-1];t=np.linspace(0,1,n_);h=PchipInterpolator(s,K)(t);
        if sharp is not None:i=np.argmin(abs(t-s[sharp]));h[i]=K[sharp]
        return h
    def both(h):return np.vstack([h[:0:-1]*[-1,1,1],h])
    # A: turned down, ends in a blunt point on the breast
    N_=13;fold=both(line([(0,.068,1.458),(.05,.064,1.463),(.092,.044,1.474),(.110,.004,1.481),(.112,-.045,1.462),(.104,-.088,1.425),(.093,-.108,1.392)],N_));oe=both(line([(0,.108,1.408),(.06,.106,1.412),(.130,.086,1.424),(.160,.010,1.436),(.160,-.055,1.425),(.150,-.098,1.385),(.112,-.122,1.366)],N_));inn=fold+[0,0,-.022]+(-.004)*unit(fold*[1,1,0]);inn=out(TN,inn,.002);fold=out(TN,fold,.005)
    bk=ss(.0,.05,fold[:,1])*.15;mid=fold*.5+oe*.5+np.c_[0*bk,0*bk,.010*(1-bk)];mid=out(TO,mid,.010*(1-bk));oe=out(TO,oe,.005*(1-.4*bk));und=out(TO,oe*.93+fold*.07-[0,0,.002],.0015);sec=np.stack([inn,fold,fold*.82+mid*.18+[0,0,.003],mid,oe,und],1);S=len(sec);V=sec.reshape(-1,3);F=grid(S,6);cn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);
    k=cn[:,2].sum()
    if k<0:F=F[:,::-1]
    # ends closed
    for r,s_ in ((0,1),(S-1,-1)):
        a=np.arange(6)+r*6;t=A([(a[1],a[2],a[5]),(a[2],a[3],a[5]),(a[3],a[4],a[5]),(a[0],a[1],a[5])]);nn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]).sum(0);t=t if nn[1]<0 else t[:,::-1];F=np.vstack([F,t])
    add('CollarA',V,F,clothw(V))
    # C and B: flat, stiff, a point over each shoulder, a point on the breast
    ik=[(0,.066,1.468),(.045,.061,1.472),(.083,.036,1.480),(.098,-.008,1.482),(.088,-.052,1.470),(.058,-.092,1.448),(.028,-.112,1.430),(0,-.120,1.418)];ok_=[(0,.128,1.470),(.075,.126,1.476),(.150,.104,1.490),(.212,.040,1.506),(.168,-.030,1.468),(.112,-.092,1.422),(.056,-.128,1.384),(0,-.146,1.348)]
    def plate(lab,n1,ik,ok_,gap=1.):
        # stations by key index so that the shoulder point is one of them
        s=np.r_[np.linspace(0,3,n1),np.linspace(3,7,n1+3)[1:]];I=PchipInterpolator(np.arange(8.),A(ik))(s);O_=np.stack([np.interp(s,np.arange(8.),A(ok_)[:,c]) for c in range(3)],1)*.55+PchipInterpolator(np.arange(8.),A(ok_))(s)*.45;p3=n1-1;O_[p3]=ok_[3];h=lambda x:np.vstack([x[:0:-1]*[-1,1,1],x])[1:]   # closed ring, the front point once
        I,O_=h(I),h(O_);I=out(TN,I,.0055);bk=(1-gap)*(ss(.0,.05,I[:,1])*ss(.15,.10,abs(O_[:,0])));O_=out(TO,O_,.008*(1-.6*bk));M_=out(TO,I*.45+O_*.55+np.c_[0*bk,0*bk,.004*(1-bk)],.013*(1-.6*bk));R1=out(TO,I*.09+O_*.91,.012*(1-.6*bk));up=A([0,-.15,1.]);up/=np.linalg.norm(up);th=.0055;sec=np.stack([I-up*.012,I,M_,R1,O_+up*.0012,O_-up*th,M_-up*(th+.001)],1);S=len(sec);V=sec.reshape(-1,3);V=under(V) if gap==0 else V;a=np.arange(S*7).reshape(S,7);b=np.roll(a,-1,0);F=np.vstack([np.stack([a[:,:-1],b[:,:-1],b[:,1:]],-1).reshape(-1,3),np.stack([a[:,:-1],b[:,1:],a[:,1:]],-1).reshape(-1,3)]);cn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);k=(V[F]==V[F]).all((1,2));topf=np.isin(F,a[:,1:4]).all(1);F=F if cn[topf][:,2].sum()>0 else F[:,::-1]
        w=clothw(V);arm=[i for i,x in enumerate(names) if x[:4] in('B_R_','B_L_','Bend','CuffR','CuffL','LowR','LowL') and 'Clavicle' not in x];cl=w[:,arm].sum(1);w[:,arm]*=.35;w[:,ix('B_Spine2')]+=cl*.65;rims[lab]=np.vstack([V[4::7],V[4:5]]);add(lab,V,F,w);return I
    plate('CollarB',6,ik,ok_)
    plate('CollarC',6,[(0,.070,1.448),(.045,.066,1.451),(.082,.040,1.461),(.099,-.008,1.478)]+ik[4:],[(0,.100,1.440),(.075,.101,1.442),(.142,.094,1.466)]+ok_[3:],0.)   # lies under the hair at the back
    # B: the standing part, from the inner edge up and out
    hn=11;top=both(line([(0,.127,1.592),(.050,.118,1.590),(.096,.086,1.577),(.121,.030,1.545),(.119,-.022,1.514),(.096,-.064,1.482),(.053,-.101,1.443)],hn));bas=both(line([(0,.068,1.462),(.045,.063,1.466),(.084,.038,1.474),(.099,-.006,1.476),(.089,-.052,1.464),(.066,-.086,1.448),(.050,-.100,1.440)],hn));bas=out(TN,bas,.004);midl=bas*.5+top*.5-unit((bas*.5+top*.5)*[1,1,0]+[0,.02,0])*.006;rn=unit((top-bas)*[1,1,0]+unit(top*[1,1,0]+[0,.02,0])*.03);t_=.0045
    sec=np.stack([bas,midl,top-[0,0,.007],top-rn*.0006,top+rn*t_,top+rn*t_*1.1-[0,0,.008],midl+rn*t_,bas+rn*t_],1);S=len(sec);V=sec.reshape(-1,3);F=grid(S,8);cn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);inn_=(F%8<=2).all(1);F=F if (cn[inn_]*(V[F[inn_]].mean(1)*[1,1,0])).sum()<0 else F[:,::-1]
    for r in (0,S-1):
        a=np.arange(8)+r*8;t=A([(a[0],a[1],a[7]),(a[1],a[6],a[7]),(a[1],a[2],a[6]),(a[2],a[5],a[6]),(a[2],a[3],a[5]),(a[3],a[4],a[5])]);nn=np.cross(V[t[:,1]]-V[t[:,0]],V[t[:,2]]-V[t[:,0]]).sum(0);t=t if nn[1]<0 else t[:,::-1];F=np.vstack([F,t])
    ws=clothw(np.repeat(bas,8,0));arm=[i for i,x in enumerate(names) if x[:2]=='B_' and x[2:4] in('R_','L_')];cl=ws[:,arm].sum(1);ws[:,arm]*=.2;ws[:,ix('B_Spine2')]+=cl*.8;nk=.38*np.tile(np.array([0,.5,1,1,1,1,.5,0]),S)[:,None];ws=ws*(1-nk);ws[:,ix('B_Neck')]+=nk[:,0];rims['StandB']=np.vstack([V[4::8]]);add('StandB',V,F,ws)
    # ---- crown: iron band with a dip over the brow, studs, nine jagged spikes
    TK=Tree(v,f[np.isin(m,['Skull','Hair','Ear'])]);cy=-.040;na=32;az_=np.arange(na)*2*pi/na;zb=lambda a:1.7135+.0085*np.cos(a)-.010*np.exp(-(np.angle(np.exp(1j*a))/.13)**2);hb=lambda a:.0265+.006*np.exp(-(np.angle(np.exp(1j*a))/.35)**2)-.006*np.exp(-(np.angle(np.exp(1j*a))/.09)**2)
    fa=np.linspace(0,2*pi,180,endpoint=False);R=np.zeros(180)
    for t in np.linspace(-.002,.03,7):
        z=zb(fa)+t;dr=np.c_[np.sin(fa),-np.cos(fa),0*fa];d,j,_=TK.ray(np.c_[dr[:,0]*.4,dr[:,1]*.4+cy,z],-dr);R=np.maximum(R,np.where(j>=0,.4-np.nan_to_num(d),0))
    h=np.fft.rfft(R);h[5:]=0;S_=np.fft.irfft(h,180);R=S_+np.maximum(R-S_,0).max()*.8+.0015;rad=lambda a:np.interp(np.mod(a,2*pi),np.r_[fa,2*pi],np.r_[R,R[0]]);print('crown radius front, side, back mm',(rad(A([0,pi/2,pi]))*1000).round(1))
    ring=lambda a,z,o:np.stack([np.sin(a)*(rad(a)+o),-np.cos(a)*(rad(a)+o)+cy,z],-1);b0,h0=zb(az_),hb(az_);sec=np.stack([ring(az_,b0,0),ring(az_,b0,.005),ring(az_,b0+h0*.18,.0062),ring(az_,b0+h0*.82,.0068),ring(az_,b0+h0,.0058),ring(az_,b0+h0,.0008)],1);V=sec.reshape(-1,3);a=np.arange(na*6).reshape(na,6);b=np.roll(a,-1,0);a2,b2=a,b;nx=np.roll(np.arange(6),-1);F=np.vstack([np.stack([a,b,b[:,nx]],-1).reshape(-1,3),np.stack([a,b[:,nx],a[:,nx]],-1).reshape(-1,3)]);cn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);of=np.isin(F%6,[2,3]).all(1);F=F if (cn[of]*(V[F[of]].mean(1)-[0,cy,0])*[1,1,0]).sum()>0 else F[:,::-1];hw=np.zeros((len(V),NB));hw[:,ix('B_Head')]=1;add('Crown',V,F,hw,30)
    def spike(a,h,wd,bend=0.,off=0.,out_=.0):
        """thorn: four-sided, foot 3 mm in the band, a knee at 55 %; bend = sideways, out_ = outward lean at the tip"""
        z=float(zb(a)+hb(a))-.004;e=np.stack([ring(a+s*wd/2/rad(a),z,o) for s,o in ((-1,.0008),(1,.0008),(1,.0058),(-1,.0058))]);c=e.mean(0);side=A([np.cos(a),np.sin(a),0]);ro=A([np.sin(a),-np.cos(a),0]);k=c+[0,0,h*.55]+side*bend*.35+ro*out_*.4;r2=(e-c)*[.52,.52,1]+k;tip=c+[0,0,h]+side*bend+ro*out_;V=np.vstack([e,r2,tip[None]]);F=[]
        for i in range(4):j=(i+1)%4;F+=[(i,j,4+j),(i,4+j,4+i),(4+i,4+j,8)]
        F=A(F);cn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=F if (cn*(V[F].mean(1)-V.mean(0))).sum()>0 else F[:,::-1];w=np.zeros((9,NB));w[:,ix('B_Head')]=1;add('Crown',V,F,w,30)
    d=pi/180
    for a,h,wd,be,ou in ((0,.112,.031,0,.006),(-8,.060,.017,-.004,.004),(8.5,.052,.016,.005,.004)):spike(a*d,h,wd,be,0,ou)
    for s in (1,-1):
        for a,h,wd,be,ou in ((37,.100,.032,.004,.010),(26,.062,.017,-.004,.006),(48,.072,.019,.007,.010),(73,.074,.025,.003,.009),(83,.040,.014,.005,.006),(108,.062,.022,-.002,.008),(141,.052,.020,.002,.008)):spike(s*a*d,h*(1 if s>0 else .95),wd,be*s,0,ou)
    spike(pi,.050,.020,.002,0,.006)
    for a in (-52,-33,-17,17,33,52,75,-75,105,-105,150,-150):   # studs
        a=a*d;c=ring(a,float(zb(a)+hb(a)*.5),.0064);side=A([np.cos(a),np.sin(a),0]);ro=A([np.sin(a),-np.cos(a),0]);r=.0062 if abs(a)<1 else .0052;k=np.arange(6)*pi/3;V=np.vstack([c+r*(np.cos(k)[:,None]*side+np.sin(k)[:,None]*A([0,0,1.])),(c+ro*.0036)[None]]);F=A([(i,(i+1)%6,6) for i in range(6)]);cn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=F if (cn@ro).sum()>0 else F[:,::-1];w=np.zeros((7,NB));w[:,ix('B_Head')]=1;add('Stud',V,F,w)
    # ---- eyes: shallow lenses in the sockets
    so=v[np.unique(f[m=='Socket'])]
    for s in (1,-1):
        g_=so[so[:,0]*s>0];lo,hi=g_.min(0),g_.max(0);c=A([(lo[0]+hi[0])/2-s*.001,0,(lo[2]+hi[2])/2-.004]);print('socket',s,lo.round(3),hi.round(3));TS=Tree(v,f[np.isin(m,['Socket','Skull'])]);a=np.arange(10)*pi/5;tilt=s*.16;P2=[]
        for r,dy in ((0,-.0045),(.62,-.003),(1.,0)):
            aa=a[:1] if r==0 else a;x=.0172*r*np.cos(aa);z=.0112*r*np.sin(aa);P2.append(np.stack([c[0]+x*np.cos(tilt)-z*np.sin(tilt),dy+0*x,c[2]+x*np.sin(tilt)+z*np.cos(tilt)],-1))
        V=np.vstack(P2);g2=f[m=='Socket'];g2=g2[v[g2][:,:,0].mean(1)*s>0];e=np.sort(np.vstack([key[g2][:,[0,1]],key[g2][:,[1,2]],key[g2][:,[2,0]]]),1);u,cn=np.unique(e,axis=0,return_counts=True);rimp=v[[np.flatnonzero(key==a)[0] for a in np.unique(u[cn==1])]];pl=np.linalg.lstsq(np.c_[np.ones(len(rimp)),rimp[:,0],rimp[:,2]],rimp[:,1],rcond=None)[0];V[:,1]+=np.c_[np.ones(len(V)),V[:,0],V[:,2]]@pl+.0065;F=[(0,1+i,1+(i+1)%10) for i in range(10)]
        for i in range(10):j=(i+1)%10;F+=[(1+i,11+i,11+j),(1+i,11+j,1+j)]
        F=A(F);cn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);F=F if cn[:,1].sum()<0 else F[:,::-1];w=np.zeros((len(V),NB));w[:,ix('B_Head')]=1;add('Eyes',V,F,w)
    # ---- normals, four influences, one list
    VV,FF,MM,WW,NN=[],[],[],[],[];off=0
    for l,V,F,w,hard in parts:
        fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);u=F.ravel();x=V[u];fc=np.repeat(np.arange(len(F)),3);ky=np.unique(np.round(x*1e5),axis=0,return_inverse=True)[1].ravel();fu=unit(fn);cl=np.cos(np.radians(hard or 58));nn=np.zeros((len(u),3))
        for g_ in np.unique(ky):i=np.flatnonzero(ky==g_);S=(fu[fc[i]]@fu[fc[i]].T)>cl;nn[i]=S@fn[fc[i]]
        nn=unit(nn);r,i,inv=np.unique(np.c_[u,nn.round(4)],axis=0,return_index=True,return_inverse=True);VV.append(x[i]);NN.append(nn[i]);WW.append(w[u[i]]);FF.append(inv.reshape(-1,3)+off);off+=len(i);MM+=[l]*len(F)
    VV,FF,NN,WW=np.vstack(VV),np.vstack(FF),np.vstack(NN),np.vstack(WW);MM=A(MM)
    top4=lambda D:(lambda j:(j.astype('u1'),(lambda w:w/w.sum(1,keepdims=True))(np.take_along_axis(D,j,1)).astype('f4')))(np.argsort(-D,1)[:,:4]);j,w=top4(WW);J0,W0=top4(D)
    np.savez(W/'extra.npz',v=VV,f=FF,m=MM,n=NN,j=j,w=w,map=np.full(len(FF),''),uv=np.zeros((len(VV),2)));np.savez(W/'rims.npz',**rims);np.savez(W/'near.npz',v=v,n=n,j=J0,w=W0,keep=keep,vee=touch);u,c=np.unique(MM,return_counts=True);print(dict(zip(u.tolist(),c.tolist())),'body',int(keep.sum()))
    C=dict(zip(u.tolist(),c.tolist()));hair=int(np.isin(m[keep],['Hair','Underhair']).sum());base=int(keep.sum())+C['Chest'];print('triangles A',base+C['CollarA'],'B',base-hair+C['CollarB']+C['StandB']+C['Eyes'],'C',base+C['CollarC']+C['Crown']+C['Stud']+C['Eyes'])
if __name__=='__main__':main()
