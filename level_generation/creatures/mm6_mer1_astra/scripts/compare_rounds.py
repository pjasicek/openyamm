"""Matched cameras for the lead's first and second reviews. First pass before replacing the GLBs."""
from boards import *
from PIL import ImageOps
def views():
    for role,frame,az in [('Standing',0,0),('Standing',0,-45),('Standing',0,-90),('Standing',0,180),
                          ('Attack',16,0),('Attack',23,-40),('Hit',9,0),('Death',25,-38)]:
        m=matrices(role)[frame]
        center=joint(m,'Spine2')*.001+[0,0,.043]
        yield role+' '+str(frame)+'   '+str(az)+'°',pic(draw(scene(m),az,res=448,ss=2,at=center,size=.92)).crop((0,103,448,395))
    m=matrices('Standing')[0]
    for az in (0,-43,-90,180):
        yield 'Head   '+str(az)+'°',pic(draw(scene(m),az,res=448,ss=2,at=(0,-.038,1.574),size=.396,persp=1))
    m=matrices('Attack')[23]
    local=(scene(m)-joint(m,'R_Hand'))@m[ids.index('B_R_Hand'),:3,:3]
    for az in (85,37,-80):
        yield 'Grip   '+str(az)+'°',pic(draw(local,az,res=448,ss=2,at=(.029,0,-.063),size=.225,el=-15))
if __name__=='__main__':
    cache=P/'work/tmp'
    first='--first' in sys.argv
    items=[]
    for i,(label,img) in enumerate(views()):
        old=cache/f'first{i}.jpg'
        if first:
            img.save(old,quality=96)
            continue
        items.extend([('A    '+label,Image.open(old)),('A2    '+label,img)])
        if i in (7,11,14):
            board({7:'shoulders',11:'face_change',14:'grip_change'}[i],'Before and after    /    A then A2    /    identical cameras',items,2 if i==14 else 4)
            items=[]
    if not first:
        details=[]
        for role,keys,az,center,size in [
            ('Fidget',[20,28,33,40,47,55,60,67],-14,(-.147,-.252,.807),.513),
            ('Death',[21,27,34,41,46,49,53,60],-64,(0,-.25,.515),1.96),
            ('Death',[51,60],0,(0,-.86,.23),1.14)]:
            samples=matrices(role)
            for k in keys:
                if role=='Death' and az==0:
                    for side in (-150,-65,0,45):
                        details.append((f'{role}  {k}   /   {side}°',pic(draw(scene(samples[k]),side,res=380,at=center,size=size,el=19))))
                else:
                    details.append((f'{role}  {k}',pic(draw(scene(samples[k]),az,res=380,at=center,size=size,el=12))))
        board('contacts','Purse lift    /    knees and reach    /    shoulder and cheek landing',details,4)
        ref=Image.open(P/'review/ingame/before/01-close.png').convert('RGB')
        x,y=ref.size
        fixed=ref.crop(tuple(round(a*b) for a,b in zip((.68,.412,.9,1),(x,y,x,y))))
        images=[('Installed A    /    game',ImageOps.fit(fixed,(438,680)))]
        for angle in [28,0,-38]:
            im=pic(draw(scene(matrices('Standing')[0]),angle,res=680,el=6,ss=2,at=(0,0,.85),size=1.87,persp=5))
            images.append(('A2    '+str(angle)+'°',im.crop((121,0,559,680))))
        board('installed','Installed green tier in game    /    new shape in block colour',images,4)
