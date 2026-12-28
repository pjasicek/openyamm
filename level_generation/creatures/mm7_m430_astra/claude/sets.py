"""UV sets and paint sets of the wight. Shape frozen 27 December (work/claude/frozen). The dagger keeps its accepted paint, its set is not painted.
sets.py            checks on work/claude/mesh0.npz that every label is in one UV set and that every face that is not a lining stands in a picture that sees it
One part and one view per picture (BATCH7 lesson: several views on one sheet lose the weave). A view is an azimuth (0 = from the front, 90 = from his left side) or (azimuth, elevation)."""
import sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
HEAD=('Skull','Ear','Socket','Nose','Mouth','Throat','Hair','Underhair')
# UV set: size, share of the texel density (1 = the set's own), what is painted small
UV=dict(Head=dict(size=1024,labels=HEAD,factor=dict(FACE=1.8,NECK=.7,UNDER=.4),groups=dict(FACE=('Skull','Ear','Socket','Nose','Mouth'),NECK=('Throat',),UNDER=('Underhair',))),
        Body=dict(size=2048,labels=None,factor=dict(LINE=.38,TRIM=1.25),groups=dict(LINE=('Lining','Under','LInside','RInside'),TRIM=('LDigit','RDigit','LPalm','RPalm','LNail','RNail','Knot','Ends','Tuft'))),
        Dagger=dict(size=512,labels=(),factor={},groups={}))
CUTOUT=('hem','tail','curtainL','curtainR','fray','locks','strand','tuft')      # maps with alpha: the cut stays the one of the grey model, the painter never decides it
S=lambda items,views,which='Body':dict(items=items,views={k:x if isinstance(x,tuple) else (x,0) for k,x in views.items()},which=which)
SETS=dict(
    face =S(('Skull','Ear','Socket','Nose','Mouth'),dict(front=0,left=90,right=-90,top=(0,75)),'Head'),
    neck =S(('Throat',),dict(front=0,left=80,right=-80,under=(0,-45)),'Head'),
    hair =S(('Hair','Underhair'),dict(back=180,left=90,right=-90),'Head'),
    wrap =S(('Wrap','VFray'),dict(front=0,left=90,back=180,right=-90)),
    sleeveL=S(('LSleeve','LFray','LCuff','LTails'),dict(front=0,out=90,back=180,inn=-90)),
    sleeveR=S(('RSleeve','RFray','RCuff','RTails'),dict(front=0,out=-90,back=180,inn=90)),
    skirt=S(('Skirt',),dict(front=0,left=90,back=180,right=-90)),
    hem  =S(('Skirt',),dict(front=0,left=90,back=180,right=-90)),              # the lowest 40 cm, twice as large
    rope =S(('Belt','Knot','Ends','Tuft'),dict(front=0,left=90,back=180,right=-90)),
    handL=S(('LDigit','LPalm','LNail','LWrist'),dict(back=(0,60),palm=(180,-60),out=90,inn=-90)),
    handR=S(('RDigit','RPalm','RNail','RWrist'),dict(out=-90,inn=90,front=0,back=180)),
    dagger=S(('Dagger',),dict(flat=0,other=180),'Dagger'))
CROP=dict(hem=(-9,.45),skirt=(.30,9))
def axes(az,el):a,e=np.radians([az,el]);return np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])
if __name__=='__main__':
    q=np.load(P/'work/claude/mesh0.npz');v,f,m=q['v'],q['f'],q['m'].astype(str);n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]);ar=np.linalg.norm(n,axis=1)/2;n/=2*ar[:,None]+1e-15
    small=np.isin(m,UV['Body']['groups']['LINE']);best=np.full(len(f),-1.);pics=0
    for k,d in SETS.items():
        pics+=len(d['views']);z=CROP.get(k,(-9,9));c=v[f].mean(1)[:,2];own=np.isin(m,d['items'])&(c>=z[0])&(c<=z[1])
        for x in d['views'].values():
            best[own]=np.maximum(best[own],n[own]@axes(*x))
    miss=sorted(set(m)-{x for d in SETS.values() for x in d['items']}-set(UV['Body']['groups']['LINE']));print('pictures',pics,'labels in no picture',miss)
    for w,d in UV.items():
        own=np.isin(m,HEAD)==(w=='Head')
        if w!='Dagger':print(w,'triangles',int(own.sum()),'area m2 %.2f'%ar[own].sum(),'of it linings %.2f'%ar[own&small].sum())
    for l in sorted(set(m)):
        k=(m==l)&~small
        if k.any():
            s=ar[k&(best<.35)].sum()/ar[k].sum()
            if s>.03:print('seen only at a grazing angle:',l,'%.0f %% of its area'%(100*s))
