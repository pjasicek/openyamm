"""High-pass RMS of frozen surface samples before the only colour downsample."""
from grade import *
f,xyz,valid=sample('head',4096)
t=np.load(work/'head_uv.npz')['which'][f]
valid&=np.isin(t,np.where(tags=='Face')[0])
x,y,z=xyz.transpose(2,0,1)
u=abs(x)
zones={'cheek':(u>21)&(u<45)&(z>1505)&(z<1524)&(y<-54),
       'nose':(u<11)&(z>1502)&(z<1533)&(y<-94),
       'temple':(u>47)&(u<57)&(z>1533)&(z<1554)&(y<-45),
       'lower_lid':(u>16)&(u<41)&(z>1528)&(z<1534)&(y<-60)}
source=raw('head','base_color')
grade=np.asarray(Image.open(work/'s4c/graded4k.png'))
def highpass(img):
    luma=img@LUMA.astype('f')
    return luma-nd.gaussian_filter(luma,4.)
before=highpass(source)
after=highpass(grade)
result={}
for name,zone in zones.items():
    region=valid&zone
    assert region.sum()>5000
    rms=lambda a:float(np.sqrt(np.mean(a[region]**2)))
    old,new=rms(before),rms(after)
    result[name]=dict(raw=old,graded=new,ratio=new/old,energy_ratio=(new/old)**2,samples=int(region.sum()))
print(result)
(folder/'s4/detail.json').write_text(json.dumps(result,indent=2))
assert all(item['energy_ratio']>=.85 for item in result.values())
