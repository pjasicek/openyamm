from film import *
from native import sprite
from pose import pose,skin_pose
import show
assert final
def pic(data):
    return Image.fromarray((data.clip(0,1)*255).astype('u1'))
def stand(tier,res=432):
    show.tier=tier
    v,w=frame('Standing',0)
    bg=(95,96,98)
    page=Image.new('RGB',(res*4,3*(res+24)),bg)
    pen=ImageDraw.Draw(page)
    for i,angle in enumerate([0,-45,-90,-135,180]):
        x0,y0=i%2*res*2,i//2*(res+24)
        bitmap=sprite('sa'+str(i),tier)
        bmp=bitmap.resize((round(res*bitmap.width/bitmap.height),res),Image.Resampling.NEAREST)
        page.paste(bmp,(x0+(res-bmp.width)//2,y0+24),bmp)
        horiz=np.array([np.cos(np.radians(angle)),0,-np.sin(np.radians(angle))])
        center=horiz*sum([min(v@horiz),max(v@horiz)])*.5+[0,700.3,0]
        cell=draw(v,angle,0,center,1400.6,res,2,bg=np.array(bg)/255)
        page.paste(pic(cell),(x0+res,y0+24))
        pen.rectangle((x0,y0,x0+res*2,y0+23),fill=(43,42,44))
        pen.text((x0+12,y0+5),f'm632sa{i}     Pal{633+tier}     /     {abs(angle)}°',fill='white')
        pen.text((x0+res+12,y0+5),'Dark Dwarf '+'ABC'[tier]+'     /     LOD0',fill='white')
    # View into the opposite armhole and down the throat of the boot.
    for i,angle in enumerate((55,108)):
        page.paste(pic(draw(v,angle,7,[0,720,70],1540,res,2,bg=np.array(bg)/255)),((2+i)*res,2*(res+24)+24))
    page.save(r/('tier'+'ABC'[tier]+'.jpg'),quality=95)
    page=Image.new('RGB',(440*4,880),bg)
    for i,az in enumerate([0,-45,-90,180]):
        k=[0,1,2,4][i];bmp=sprite('sa'+str(k),tier)
        w0=bmp.width
        # Sprite horn to lowest beard tip is 54 percent of full height.
        cx=int(w0*[.615,.53,.57,.45][i])
        crop=round(bmp.height*.55)
        bmp=bmp.crop((cx-crop//2,0,cx-crop//2+crop,crop)).resize((440,440),Image.Resampling.NEAREST)
        page.paste(bmp,(i*440,0),bmp)
        page.paste(pic(draw(v,az,1,[0,1028,96],770,440,2)),(i*440,440))
    page.save(r/('face'+'ABC'[tier]+'.jpg'),quality=96)
def studies():
    show.tier=0
    v,w=frame('Standing',0)
    save([[draw(v,az,el,[0,1134,106],611,540,2) for az,el in row] for row in [[(0,0),(-38,0),(-90,0),(180,0)],[(9,26),(44,12),(90,-3),(141,19)]]],'head.jpg')
    save([[draw(v,az,el,[0,730,40],887,540,2) for az,el in row] for row in [[(0,0),(-52,5),(100,0)],[(180,10),(120,60),(-70,-40)]]],'mail.jpg')
    save([[draw(v,az,el,[0,387,35],907,436,2) for az,el in row] for row in [[(0,10),(-95,8),(165,3)],[(20,-50),(92,-52),(180,-65)]]],'boots.jpg')
    x,w=frame('Attack',1.05)
    for s in 'RL':
        mask=handmask(s,'Attack')
        hand=pose('Standing',0,opened=True)
        vv=skin_pose(hand)[:,[0,2,1]]*float(np.load(P/'work/groups.npz')['fac'])*1000
        opened=np.vstack((vv,v[len(V):]))
        views=[28,-62,102,-139]
        y,z=frame('Standing',0)
        rows=[]
        for pts,keep in [(opened,names=='Palm'+s),(y,handmask(s,'Standing')),(x,mask)]:
            center=pts[names=='Palm'+s].mean(0)
            rows.append([draw(pts,az,9,center,296,386,2,mask=keep) for az in views])
        save(rows,'hand'+s+'.jpg')
    keep=np.isin(names,('Quarrel','Point','String','Flight'))|(np.arange(len(names))>=len(V))
    ctr=x[keep].mean(0)
    ctr[2]=(x[keep,2].min()+x[keep,2].max())*.5
    save([[draw(x,az,el,ctr,808,485,2,mask=keep) for az,el in row] for row in [[(0,90),(-90,0)],[(15,14),(-130,-35)]]],'bow.jpg')
if __name__=='__main__':
    for i in range(3):stand(i)
    studies()
