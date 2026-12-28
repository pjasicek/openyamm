"""floor: lowest point in mm of every body part, for every frame of Death from the landing on and for Dead. floor.py [anim.glb mesh0.npz]
Body: skull, upper back, pelvis and robe end (he has no legs: the robe takes the place of the heels) 0 to 6 mm. Nothing lower than -5."""
import sys;P_='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m430_astra';sys.path[:0]=[P_+'/claude',P_+'/scripts']
import numpy as np;from posed import *
BODY=('skull','upper back','pelvis','robe middle','robe end');REST=('hair','sleeve L','sleeve R','cuff L','cuff R','hand L','hand R','tail L','tail R','fray','rope','dagger')
def parts(p):
    q=np.load(p.npz) if hasattr(p,'npz') else None;z,y=p.v[:,2],p.v[:,1];lab=np.empty(len(p.v),'U12');lab[p.f]=p.m[:,None];w=np.isin(lab,['Wrap']);s=np.isin(lab,['Skirt','Under','Lining']);o={}
    o['skull']=np.isin(lab,['Skull','Ear']);o['upper back']=w&(z>1.22)&(z<1.47)&(y>0);o['pelvis']=(w|s|(lab=='Belt'))&(z>.82)&(z<1.04);o['robe middle']=s&(z>.30)&(z<=.70);o['robe end']=s&(z<.12)
    o['hair']=np.isin(lab,['Hair','Underhair'])
    for a in 'LR':o['sleeve '+a]=lab==a+'Sleeve';o['cuff '+a]=np.isin(lab,[a+'Cuff',a+'Inside']);o['hand '+a]=np.isin(lab,[a+k for k in ('Palm','Digit','Nail','Wrist')]);o['tail '+a]=lab==a+'Tails'
    o['fray']=np.isin(lab,['LFray','RFray','VFray']);o['rope']=np.isin(lab,['Ends','Knot','Tuft']);return o
def table(p,clip,frames=None):
    t,g=p.clip(clip);o=parts(p);T=[]
    for i in range(len(t)):
        v=g(i);T.append([v[k][:,2].min()*1000 for k in o.values()]+[p.knife(i)[:,2].min()*1000])
    return list(o)+['dagger'],np.array(T)
TOUCH={'upper back':23,'pelvis':23,'robe middle':23,'robe end':29,'skull':35}   # latest frame of its touchdown: the robe comes after the body, the head comes down last
if __name__=='__main__':
    p=Pose(0,glb=sys.argv[1],npz=sys.argv[2]) if len(sys.argv)>2 else Pose(0);n,T=table(p,'Death');_,D=table(p,'Dead');fail=[];L=22
    print('Death: lowest point in mm of every part, * = lies on the floor (0 to 6 mm, body parts); the back lands at frame 22');print('frame '+' '.join('%11s'%k for k in n))
    row=lambda a:' '.join('%10.1f%s'%(x,'*' if k in BODY and -.05<=x<=6.05 else ' ') for k,x in zip(n,a))
    for f in range(L-4,len(T)):print('%5d '%f+row(T[f])+('  (falling)' if f<L else ''))
    print(' Dead '+row(D[0]));print('Dead moves by mm',round(float(abs(D-D[0]).max()),2))
    for j,k in enumerate(n):
        a=np.r_[T[L:,j],D[:,j]]
        if k in BODY:
            off=np.flatnonzero((T[:,j]>6.05)|(T[:,j]<-.05));t0=int(off.max()+1) if len(off) else 0;b=np.r_[T[t0:,j],D[:,j]];ok=t0<=TOUCH[k] and len(b)>len(D) and b.max()<=6.05 and b.min()>=-.05
            print('%-12s lies from frame %2d (allowed %d) to the end and in Dead, %.1f to %.1f mm  %s'%(k,t0,TOUCH[k],b.min() if len(b) else 0,b.max() if len(b) else 0,'ok' if ok else 'FAIL'))
        else:ok=a.min()>=-5;print('%-12s lowest %.1f mm from frame 22 on, %.1f in Dead  %s'%(k,a.min(),D[0,j],'ok' if ok else 'FAIL'))
        fail+=[] if ok else [k]
    x=p.clip('Dead')[1](0)      # the lowest point does not see a tail that stands on its edge
    for a in 'LR':
        k=np.unique(p.f[p.m==a+'Tails']);h=p.v[k,2];e=k[h<np.quantile(h,.25)];m=float(np.median(x[e,2])*1000);ok=m<=25;print('end of tail %s  middle height %.0f mm in Dead (allowed 25)  %s'%(a,m,'ok' if ok else 'FAIL'));fail+=[] if ok else ['end of tail '+a]
    print('RESULT','no FAIL' if not fail else 'FAIL '+', '.join(fail))
