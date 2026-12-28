"""contacts.py [step]: how deep the new parts (collars, crown, chest) and head, hair, robe and arms go into each other in every clip, with head turns -> table, mm. A depth counts up to 40 mm behind the nearest surface."""
import sys
import numpy as np
from posed import Pose,CLIPS
from parts import W,vdist
from bvh import Tree
step=int(sys.argv[1]) if len(sys.argv)>1 else 2;SP=W.parent/'tmp'
q=dict(np.load(W/'mesh0.npz'));N=np.load(W/'near.npz');q.update(v=N['v'],n=N['n'],j=N['j'],w=N['w']);k=N['keep'];q.update(f=q['f'][k],m=q['m'][k],map=q['map'][k]);np.savez(SP/'body.npz',**q);B=Pose(0,npz=SP/'body.npz');X=Pose(0,npz=W/'extra.npz');bm,xm=B.m.astype(str),X.m.astype(str);vee=N['vee'][k]
F=lambda P,m,l:P.f[np.isin(m,l)];V=lambda P,m,l:np.unique(F(P,m,l));HEAD=['Skull','Ear'];CLOTH=['Wrap','LSleeve','RSleeve'];ARM=['LCuff','RCuff','LTails','RTails','LSleeve','RSleeve','LDigit','RDigit','LPalm','RPalm','LWrist','RWrist'];HAIR=['Hair']
rest=X.v;ch=V(X,xm,['Chest']);chu=ch[(vdist(rest[ch])<-.010)&(rest[ch][:,2]<1.40)]
def deep(v,i,vt,f,lim=.04):
    T=Tree(vt,f);d,j,_,w,n=T.near(v[i],lim+.01);p=(vt[f[j]]*w[...,None]).sum(1);nn=T.fn[j];s=((v[i]-p)*nn).sum(1);ok=(d<lim)&(s<0)&(abs(s)>.6*d);return np.where(ok,d,0)
TESTS=[] if 0 else [(f'head in {c}','B',HEAD,'X',[c]) for c in ('CollarA','CollarB','StandB','CollarC')]+[(f'{c} in head',"X",[c],'B',HEAD) for c in ('CollarA','CollarB','StandB','CollarC')]+[(f'{c} under the robe','X',[c],'B',CLOTH) for c in ('CollarA','CollarB','CollarC','StandB')]+[(f'hair in {c}','B',HAIR,'X',[c]) for c in ('CollarA','CollarC')]+[('crown in arms','X',['Crown'],'B',ARM),('arms in crown','B',ARM,'X',['Crown']),('dagger in crown','K',None,'X',['Crown'])]
REST={}
res={t[0]:{} for t in TESTS};res['chest through the robe']={}
WRAP=F(B,bm,['Wrap'])
for c in CLIPS:
    for look in ([None,(-45,-25),(45,-25),(-45,25),(45,25),(0,25)] if c in ('Standing','Walking','Attack','Fidget') else [None]):
        t,gb=B.clip(c,look);_,gx=X.clip(c,look)
        for i in range(0,len(t),step if look is None else step*3):
            vb,vx=gb(i),gx(i);S={'B':(vb,B,bm),'X':(vx,X,xm)}
            for n,a,la,b,lb in TESTS:
                va,ia=(B.knife(i),None) if a=='K' else (S[a][0],V(S[a][1],S[a][2],la));ia=np.arange(len(va)) if ia is None else ia;d=deep(va,ia,S[b][0],F(S[b][1],S[b][2],lb));
                if n not in REST:R_={'B':(B.v,B,bm),'X':(X.v,X,xm)};REST[n]=0 if a=='K' else deep(R_[a][0],ia,R_[b][0],F(R_[b][1],R_[b][2],lb))
                d=np.maximum(d-REST[n],0);r=(1000*d.max(),int((d>.004).sum()),len(ia),i,look);o=res[n].get(c);res[n][c]=max(o,r,key=lambda z:z[0]) if o else r
            T=Tree(vb,WRAP);d,j,_,w,nn=T.near(vx[chu],.05);p=(vb[WRAP[j]]*w[...,None]).sum(1);s=((vx[chu]-p)*T.fn[j]).sum(1);e=np.where((d<.04)&(s>0),s,0);REST.setdefault('chest',e);e=np.maximum(e-REST['chest'],0);r=(1000*e.max(),int((e>.002).sum()),len(chu),i,look);o=res['chest through the robe'].get(c);res['chest through the robe'][c]=max(o,r,key=lambda z:z[0]) if o else r
print(f"{'':26s}"+''.join(f'{c[:8]:>12s}' for c in CLIPS));
for n,r in res.items():print(f'{n:26s}'+''.join(f"{r[c][0]:6.1f}/{r[c][1]:<3d}{r[c][3]:>2d}" if c in r else '' for c in CLIPS))
print('mm deeper than in the bind pose / points over 4 mm, frame; bind pose itself:',{n:(round(1000*float(np.max(r)),1),int((r>.004).sum())) for n,r in REST.items() if np.max(r)>.002})
