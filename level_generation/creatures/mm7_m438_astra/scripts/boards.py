"""Audit boards from both exports. All dimensions in metres."""
from view import *
from audit import head,arms,club,corners,select,stride

def save(im,key):im.save(D/(key+'.jpg'),quality=95,subsampling=0)
def crop(img):
    data=np.asarray(img)
    ix=np.argwhere(np.any(data!=bg,axis=2))
    t,l=ix.min(0);b,r=ix.max(0)
    return img.crop((l,t,r+1,b+1))
def scaled(src,H,nearest=False):
    return src.resize((round(src.width*H/src.height),H),Image.Resampling.NEAREST if nearest else Image.Resampling.LANCZOS)
def native(i,H):
    a=Image.open(P.parent/f'mm7_m438/native/m438sa{i}.png').convert('RGBA')
    a=a.crop(a.getchannel('A').getbbox())
    return scaled(a,H,True)
def comparison():
    start=pose('Standing',0)
    v=start[0]
    H=np.ptp(v[:,2])
    belt=v[parts=='Rope',2].mean()
    width=np.ptp(v[select('L arm|R arm')&(v[:,2]>1.295),0])
    print('stature, head, shoulder width, belt, knee',H,np.ptp(v[head,2])/H,width/H,belt/H,point('Standing','B_R_Calf',0)[2]/H)
    h=525
    im=Image.new('RGB',(3*2*328,2*(h+42)),bg)
    masters=Image.new('RGB',(4*405,2*630),bg)
    sil=Image.new('RGB',(5*156,354),bg)
    for i,az in enumerate([0,-45,-90,-135,180]):
        bit=native(i,h)
        pic=crop(render(start,az,center=(0,0,.88),span=1.86,size=820))
        new=scaled(pic,h)
        x=i%3*656;y=i//3*(h+42)
        draw(im,x+38,y+8,['Front','Right three-quarter','Right profile','Rear three-quarter','Back'][i]+'     /     sprite      +      '+('tier A' if textured else 'clay')+'',16,gold)
        im.paste(bit,(x+164-bit.width//2,y+36),bit)
        im.paste(new,(x+492-new.width//2,y+36))
        for height,yy in [(96,32),(200,152)]:
            p=scaled(crop(render(start,az,center=(0,0,.88),span=1.86,size=640,mode='sil')),height)
            sil.paste(p,(i*156+78-p.width//2,yy))
        # Centred-box overlap after normalising height, no limb warping.
        X=np.zeros((h,h,2),bool)
        for k,r in enumerate([np.asarray(bit)[:,:,3]>0,np.any(np.asarray(new)!=bg,2)]):
            l=(h-r.shape[1])//2;X[:,l:l+r.shape[1],k]=r
        print(az,'native sil IoU',round(X.all(2).sum()/X.any(2).sum(),3))
    draw(sil,8,7,'96 px   /   200 px                     LOD0   with attachment',15,gold)
    draw(im,1350,h+140,'MM7     /     438',27,gold)
    draw(im,1350,h+195,'Same height from soles to crown. Native palette.',18)
    draw(im,1350,h+227,'The front and back show his own left and right.',18)
    draw(im,1350,h+259,'No perspective or shoulder alignment applied.',18)
    for i,(az,name) in enumerate([(0,'01_front'),(-45,'00_three_quarter'),(-90,'04_right'),(180,'02_back')]):
        a=Image.open(P.parent/f'mm7_m438_claude/references_hd/{name}.png').convert('RGBA')
        a=scaled(a.crop(a.getchannel('A').point(lambda x:255 if x>100 else 0).getbbox()),554)
        b=scaled(crop(render(start,az,center=(0,0,.88),span=1.86,size=855,mode='stone')),554)
        x=i%2*810;y=i//2*630
        draw(masters,x+34,y+10,'October reference     /     current form, unpainted',18,gold)
        masters.paste(a,(x+202-a.width//2,y+43),a)
        masters.paste(b,(x+607-b.width//2,y+43))
    save(im,'native');save(masters,'clay');sil.save(D/'silhouettes.png')
def detail():
    v=pose('Standing',0)
    d=pose('Dead',0)
    im=Image.new('RGB',(4*396,3*416),bg)
    hand=select('Thumb|Palm|Digit1|Digit2|Digit3|Digit4')
    stump=select('Stump|Stump splinters')
    for j,(mesh,az,el,center,span,mask,name) in enumerate([
        (v,-18,18,v[0][hand].mean(0),.24,hand|club|select('L arm'),'Left  /  inside grip'),
        (v,95,-18,v[0][hand].mean(0),.26,None,'Left  /  outside'),
        (d,0,-85,d[0][hand].mean(0),.265,None,'Released'),
        (d,125,42,d[0][hand].mean(0),.265,None,'Released  /  palm'),
        (v,80,4,v[0][club].mean(0),.64,club,'Club  /  full length'),
        (v,-56,-25,v[0][stump].mean(0),.26,None,'Right  /  broken forearm'),
        (v,-44,4,(-.08,0,1.17),.37,select('Torso|Ribs|Lesions'),'Flank  /  arm hidden'),
        (v,176,3,(0,0,1.32),.58,None,'Shoulder blades'),
        (v,12,0,(-.19,0,.31),.6,None,'Right shin'),
        (v,50,5,(.19,0,.44),.76,None,'Left trouser'),
        (v,-30,-24,(0,-.05,.05),.66,None,'Feet'),
        (v,-15,6,(0,-.12,.93),.36,None,'Belt')]):
        x=j%4*396;y=j//4*416
        im.paste(render(mesh,az,el,center,span,388,396,mask=mask,aa=2),(x,y+28))
        draw(im,x+14,y+3,name,16,gold)
    save(im,'details')
    im=Image.new('RGB',(1800,680),bg)
    for j,(az,el) in enumerate([(0,-87),(-95,-8)]):
        im.paste(render(d,az,el,(.32,.37,.14),2.6 if j==0 else 2.45,680,900,aa=2),(900*j,0))
    save(im,'corpse')
def cornersheet():
    picks=[('Standing',0),('Walk2',8),('Walking',26),('Jog',6),('Running',18),('Sprint',11),('Attack',14),('Attack',21),('Hit',9),('Fidget',35)]
    im=Image.new('RGB',(4*308,235*len(picks)),bg)
    for i,(label,k) in enumerate(picks):
        k*=4 if label in stride else 1
        for j,(yaw,pitch) in enumerate(corners):
            mesh=pose(label,k,turn(yaw,pitch))
            center=mesh[0][head].mean(0)-[0,0,.045]
            x=j*308;y=i*235
            im.paste(render(mesh,yaw,-pitch*.45,center,.52,211,308,aa=2),(x,y+24))
            draw(im,x+9,y+3,f'{label}   {k}     {yaw:+}°   {pitch:+}°',14,gold)
    save(im,'corners')
def hands(label):
    t,m=frames(label)
    steps=np.rint(np.linspace(0,len(t)-1,12)).astype(int)
    if label=='Attack':steps=[0,5,9,12,13,14,15,16,17,18,19,20,23,27,36,51]
    if label=='Death':steps=[0,5,8,10,11,12,13,16,24,30,39,44]
    cols=len(steps)//2
    im=Image.new('RGB',(cols*292,8*350),bg)
    for col,i in enumerate(steps):
        mesh=pose(label,i)
        for row,(side,az) in enumerate([('L',75),('L',-45),('R',-80),('R',45)]):
            hand=point(label,'B_'+side+'_Hand',i)
            if side=='L':hand=mesh[0][select('Palm|Thumb|Digit1|Digit2|Digit3|Digit4')].mean(0)
            mask=club|select('L arm|Palm|Thumb|Digit1|Digit2|Digit3|Digit4') if side=='L' else select('R arm|Stump|Stump splinters')
            x=col%cols*292;y=(row*2+col//cols)*350
            im.paste(render(mesh,az,6,hand,.39,322,292,mask=mask,aa=2),(x,y+22))
            draw(im,x+4,y+2,f'{side} {az:+}°    {i}',13,gold)
    save(im,label+'_hands')
if __name__=='__main__':
    comparison();detail()
    if "preview" in sys.argv:sys.exit(0)
    cornersheet()
    for label in labels:
        print(label,flush=True)
        hands(label)
