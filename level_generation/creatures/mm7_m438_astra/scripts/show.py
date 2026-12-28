"""Final readback at play scale and enlarged. White and black variants use actual GLB mask and ramp values."""
from view import *
from boards import native,scaled,crop
if not level:
    m=pose('Standing',0)
    head=point('Standing','B_Head',0)+[0,-.045,.07]
    im=Image.new('RGB',(2020,3*436),bg)
    for k in range(3):
        for j,az in enumerate([0,-40,-90,180]):
            im.paste(render(m,az,center=head,span=.342,size=408,w=424,dist=1,aa=2,tier=k),(424*j,436*k+25))
        im.paste(render(m,0,center=head,span=1.026,size=408,w=310,dist=3,aa=2,tier=k),(1696,436*k+25))
        draw(im,8,k*436+4,'ABC'[k]+'    /    1 m',17,gold)
        draw(im,1710,k*436+4,'3 m',17,gold)
    im.save(D/'head.jpg',quality=97,subsampling=0)
    im=Image.new('RGB',(3340,3*534),bg)
    for k in range(3):
        for i,az in enumerate([0,-45,-90,-135,180]):
            sprite=Image.open(P.parent/f'mm7_m438/native/m438sa{i}.png').convert('RGBA')
            sprite=scaled(sprite.crop(sprite.getchannel('A').getbbox()),460,True)
            im.paste(sprite,(i*668+163-sprite.width//2,k*534+42),sprite)
            im.paste(render(m,az,center=(0,0,.865),span=1.82,size=490,w=345,aa=2,tier=k),(i*668+323,k*534+24))
            draw(im,i*668+14,k*534+4,f'Sprite A      /      {"ABC"[k]}    {az}°',16,gold)
    im.save(D/'tiers.jpg',quality=96,subsampling=0)
w=488
for k in range(3):
    im=Image.new('RGB',(w*4,904),bg)
    for j,(clip,i,az) in enumerate([('Standing',0,0),('Standing',0,-90),('Standing',0,180),('Attack',14,-28)]):
        m=pose(clip,i)
        center=(m[0].max(0)+m[0].min(0))*.5
        span=max(1.86,np.ptp(m[0],axis=0).max()+.12)
        im.paste(render(m,az,center=center,span=span,size=626,w=w,aa=2,tier=k),(w*j,28))
        for H,x in [(216,0),(88,242)]:
            im.paste(render(m,az,center=center,span=span,size=H,w=H,aa=2,tier=k),(w*j+x,667))
        draw(im,w*j+12,4,f'LOD {level}   /   {"ABC"[k]}   /   {clip}  {i}    {az}°',16,gold)
    im.save(W/f'row_{level}_{k}.jpg',quality=97,subsampling=0)
for label,i in [('Attack',14),('Sprint',7),('Death',21)]:
    v,nrm=m=pose(label,i)
    center=(v.max(0)+v.min(0))*.5
    span=np.max(np.ptp(v,axis=0))+.16
    render(m,-45,10,center,span,435,435,aa=2).save(W/f'{label}_{level}.png')
if level==3:
    for k in range(3):
        im=Image.new('RGB',(w*4,904*4),bg)
        for l in range(4):im.paste(Image.open(W/f'row_{l}_{k}.jpg'),(0,904*l))
        im.save(D/f'levels_{"abc"[k]}.jpg',quality=95,subsampling=0)
    im=Image.new('RGB',(435*4,465*3),bg)
    for l in range(4):
        for j,label in enumerate(['Attack','Sprint','Death']):
            im.paste(Image.open(W/f'{label}_{l}.png'),(435*l,465*j+29))
            draw(im,435*l+16,465*j+6,f'{label}    /   LOD {l}',16,gold)
    im.save(D/'switch.jpg',quality=95)
