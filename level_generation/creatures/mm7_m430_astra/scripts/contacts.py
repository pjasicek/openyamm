"""Vertex depth and triangle crossings on evaluated GLBs, including the attachment. Units mm."""
from pose import *
import sys
def sel(s):
    return np.isin(verts,s.split())
head='Skull Socket Ear Nose Mouth Lips Void'
core='Wrap Throat Ribs Tendon Belt Knot Ends Skirt Lining'
rs='RSleeve RCuff RInside RTails'
ls='LSleeve LCuff LInside LTails'
rh='RPalm RDigit RNail'
lh='LPalm LDigit LNail'
weapon='Blade Blood Guard Pommel Haft'
pairs=[
 ('steel',weapon,core+' '+rs+' '+ls+' '+lh+' RWrist LWrist '+head+' Hair Temple Underhair'),
 ('blade', 'Blade Blood Guard Pommel',rh),
 ('fist',rh,core+' '+ls+' '+lh+' LWrist RCuff RTails '+head+' Hair Temple Underhair'),
 ('claw',lh,core+' '+rs+' RWrist LCuff LTails '+head+' Hair Temple Underhair'),
 ('sleeves','RCuff RTails',ls+' LWrist'),
 ('cuffs','RCuff RInside LCuff LInside RTails LTails',core+' '+head+' Hair Temple Underhair'),
 ('hair','Hair Temple Underhair',rs+' '+ls+' '+rh+' '+lh),
 ('chin',head,'Wrap Ribs '+rs+' '+ls+' '+rh+' '+lh+' '+weapon),
 ('cord','Ends','Skirt')]
def group(s):
    mask=sel(s)
    f=faces[mask[faces].all(1)]
    return np.where(mask)[0],f,fast.edges(f)
def test(x,a,b):
    va,fa,ea=a;vb,fb,eb=b
    if np.any(x[va].min(0)>x[vb].max(0)) or np.any(x[vb].min(0)>x[va].max(0)):return 0,''
    low=np.maximum(x[va].min(0),x[vb].min(0))
    high=np.minimum(x[va].max(0),x[vb].max(0))
    def crop(a):
        return a[~(((x[a]<low).all(1)|(x[a]>high).all(1)).any(1))]
    for e,f in [(ea,fb),(eb,fa)]:
        e=crop(e);f=crop(f)
        if not len(e) or not len(f):continue
        hit=fast.pierce(x,e,x,f)
        if hit.any():
            d=fast.nearest(x[va],x,fb,.16)[0]
            m=d.argmin()
            return max(.001,-d[m]*1000),verts[e[hit][0,0]]+'/'+verts[fb[fast.nearest(x[va],x,fb,.16)[1][m],0]]
    return 0,''
def table(look=False):
    pairs2=pairs if not look else [pairs[-2],('locks','Hair Temple Underhair',rs+' '+ls+' '+rh+' '+lh+' '+weapon)]
    checks=[(s,group(a),group(b)) for s,a,b in pairs2]
    for clip in clips:
        if len(sys.argv)>1 and "look" not in sys.argv and clip not in sys.argv:continue
        if look and clip in ['Death','Dead']:continue
        for turn in ([(-45,-25),(-45,25),(45,-25),(45,25)] if look else [None]):
            t,p,q,w=motion(clip,turn)
            worst={k:(0,0,'') for k,a,b in checks}
            floor=[];x0=p(0)
            for i in range(len(t)):
                x=p(i);floor.append(x[:,2].min())
                for k,a,b in checks:
                    depth,which=test(x,a,b)
                    worst[k]=max(worst[k],(depth,i if depth else 0,which))
            print(clip,turn,len(t),'floor',np.round([min(floor)*1000,max(floor)*1000],2),' '.join(f'{k}={d:.3f}@{i} {who}' for k,(d,i,who) in worst.items()),flush=True)
            if clip=='Dead':print('ground',[(k,round(x[sel(k),2].min()*1000,1)) for k in ['Skull','Hair','Wrap','Skirt','Belt','RTails','LTails','RDigit','LDigit','Blade Blood','Guard','Pommel']])
if __name__=='__main__':table('look' in sys.argv)
