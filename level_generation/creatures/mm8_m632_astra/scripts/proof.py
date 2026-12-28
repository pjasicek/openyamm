from film import *
from PIL import Image,ImageFont,ImageDraw
def silhouette(detail=None):
    if detail is None:
        v,w=frame('Standing',0)
        pts=xyz(v);f=F;col=color
    else:
        pos,tri,clr=detail
        pts=pos*[1000,-1000,1000];f=tri[:,::-1]
        col=np.zeros_like(pos)
        col[f]=clr[:,None,:]
    native=np.asarray(Image.open(P/'review/lead_native/stand.png').convert('RGB'))
    pairs=Image.new('RGB',(2550,3*724),(76,78,79))
    pen=ImageDraw.Draw(pairs)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
    for i,((lo,hi),az) in enumerate(zip([(0,633),(638,1214),(1220,1532),(1538,1966),(1984,2608)],[0,-45,-90,-135,180])):
        sprite=native[8:672,lo:hi].copy()
        sprite[:6,:62]=native[30,10]
        x=pts@np.array([np.cos(np.radians(az)),np.sin(np.radians(az)),0])
        ctr=xyz(np.array([0,700.3,0]))
        offset=(x.min()+x.max())/2
        ctr[0]+=offset*np.cos(np.radians(az));ctr[1]+=offset*np.sin(np.radians(az))
        model=view(pts,f,col,az,0,ctr,1400.6,664,ss=2,bg=tuple(native[30,10]/255))
        widths=[(650,658),(608,620),(361,448),(480,638),(650,658)]
        # Keep the paired figures at exactly the same number of pixels per metre.
        x0,y0=[(0,0),(0,724),(1232,724),(0,1448),(1132,1448)][i]
        aw,mw=widths[i]
        panel=Image.new('RGB',(aw+mw,664),tuple(native[30,10]))
        panel.paste(Image.fromarray(sprite),((aw-sprite.shape[1])//2,0))
        left=(664-mw)//2
        panel.paste(Image.fromarray((model*255).astype('uint8')).crop((left,0,left+mw,664)),(aw,0))
        pairs.paste(panel,(x0,y0+42))
        pen.text((x0+16,y0+10),'Native   /   '+str(abs(az))+'°',font=font)
        pen.text((x0+aw+16,y0+10),'Detail' if detail else 'Game',font=font)
    for i,s in enumerate(['DARK DWARF   /   632','Native stand   ·   664 px','Mesh   ·   1.4006 m','Crown to mouth    22.0%    /    22.7%','Plate width           53.0%    /    54.2%','Belt centre            44.0%    /    44.6%','Knee centre          22.3%    /    22.8%']):
        pen.text((1382,151+i*55),s,font=font)
    label='sculpt' if detail else 'compare'
    pairs.crop((0,0,2050,1448)).save(r/(label+'1.png'))
    pairs.crop((0,1448,2440,2172)).save(r/(label+'2.png'))
def body():
    v,w=frame('Standing',0)
    save([[draw(v,az,4,[-42,705,48],1582,498,2,fancy=True) for az in (0,-44,-90,180)]],'clay.png')
    save([[draw(v,az,el,[0,1145,114],617,461,2,fancy=True) for az,el in row] for row in [[(0,0),(-38,0),(-90,0),(180,0)],[(9,26),(44,12),(90,-3),(141,19)]]],'head.png')
    distance()
    down,_=frame('Dead',0)
    save([[draw(down,az,el,[-117,253,-510],2270,484,1) for az,el in [(0,80),(-80,21),(90,1),(180,4)]]],'floor.jpg')
def distance():
    v,_=frame('Standing',0)
    rows=[]
    for n in (200,96):
        pad=np.full((n,(200-n)//2,3),(.44,.45,.46))
        rows.append([np.hstack((pad,draw(v,az,4,[-42,705,48],1582,n,2),pad)) for az in (0,-45,-90,-135,180)])
    save(rows,'distance.png')
def hands():
    from pose import pose,skin_pose
    m=pose('Standing',0,opened=True)
    fac=float(np.load(P/'work/groups.npz')['fac'])*1000
    opened=skin_pose(m)[:,[0,2,1]]*fac
    v,w=frame('Attack',1.05)
    rows=[]
    for s in 'RL':
        mask=np.isin(names,['Digit'+s,'Palm'+s])
        center=opened[mask[:len(opened)]].mean(0)
        rows.append([draw(opened,az,6,center,298,338,2,mask,fancy=True) for az in (24,-88,88,155)])
        center=v[mask].mean(0)
        rows.append([draw(v,az,-8,center,309,338,2,handmask(s,"Attack"),fancy=True) for az in (24,-66,72,151)])
    save(rows,'hands.png')
    save([[draw(v,az,el,[-243,1010,409],822,548,2,fancy=True) for az in (0,-73,75)] for el in (14,-27)],'stock.jpg')
    native=Image.open(P/'review/lead_native/attack_side.png').convert('RGB')
    edges=[0,360,798,1206,1566,1917,2298,2646,2904]
    for j in range(2):
        pairs=Image.new('RGB',(2024,1240),native.getpixel((1,87)))
        for i in range(4):
            k=i+j*4
            t=[19,33,63,66,71,82,93,105][k]/60
            img=native.crop((edges[k],0,edges[k+1],native.height))
            pairs.paste(img,(506*i+(506-img.width)//2,0))
            points,_=frame('Attack',t)
            mid=(points[:,2].max()+points[:,2].min())*.5
            render=draw(points,-90,0,[0,741,mid],1662,662,2,bg=tuple(q/255 for q in native.getpixel((1,87))))
            pairs.paste(Image.fromarray((render*255).astype('uint8')).crop((78,0,584,662)),(506*i,575))
            ImageDraw.Draw(pairs).text((506*i+14,583),'%s   %.3f s'%(chr(97+k),t),fill='white')
        pairs.save(r/('shot%d.png'%(j+1)))
if __name__=='__main__':
    if 'hands' not in sys.argv:
        silhouette();body()
    hands()
