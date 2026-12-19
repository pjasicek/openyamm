"""Band-limit limb texture and narrow the seam in the accepted boot grain."""
from paint_detail import *
old=w/'s3b/textures'
f,pt,valid=sample('body',2048)
tag=tags[f]
name='dru1_basecolor.png'
src=np.array(Image.open(old/name))
rgb=src.astype('f')
for part in ('Arm','Skin','Leg'):
    m=tag==part
    # Approximately one texel/mm. Subtract the mottling, leaving the broad grade and fine pores.
    def low(sigma):
        weight=nd.gaussian_filter(m.astype('f'),sigma)
        return nd.gaussian_filter(rgb*m[:,:,None],(sigma,sigma,0))[m]/weight[m,None]
    filtered=low(3.2)+.32*(rgb[m]-low(.62))
    rgb[m]=filtered+src[m].mean(0)-filtered.mean(0)

m=tag=='Boot'
x,y,z=pt[m].T
# Interpolate intact leather on either side of the drawn stitching.
dx=abs(x)-117.6
sy=np.clip(1459-.925*z,1158,1440)
lo=sample_art(1,np.full_like(dx,409),sy)
hi=sample_art(1,np.full_like(dx,387),sy)
leather=blend(lo,hi,smooth((dx+8)/16))@Y
value=56+np.clip((leather-68)*.42,-20,22)-15*smooth((41-z)/19)
value-=16*smooth((1.53-abs(dx))/1.06)
rgb[m]=blend(rgb[m],tone(rgb[m],value),smooth((14-abs(dx))/6)*smooth((-y+9)/24))
rgb[m]*=(src[m]@Y).mean()/(rgb[m]@Y).mean()
m=tag=='Cuff'
rgb[m]=tone(rgb[m],rgb[m]@Y-.50*np.maximum(0,rgb[m]@Y-56))
changed=np.isin(tag,['Arm','Skin','Leg','Boot','Cuff'])
dst=gutter_fill.pad(np.asarray(pixels(rgb)),valid)
assert np.array_equal(dst[~changed&valid],src[~changed&valid])
Image.fromarray(dst).save(tex/name)
name='dru1_normal.png'
n=np.array(Image.open(old/name))
f,_,_=sample('body',1024)
m=np.isin(tags[f],['Arm','Skin','Leg'])
n[m,:2]=np.rint(127.5+.15*(n[m,:2].astype(float)-127.5))
n[m,2]=255
Image.fromarray(n).save(tex/name)
