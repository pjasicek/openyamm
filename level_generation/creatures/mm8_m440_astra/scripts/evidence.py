"""Comparison at the real level boundaries and the artist's close-ups. Read only the assembled GLBs."""
from boards import *
import csv
from scipy import ndimage
def inspect(tiers):
    w=419;h=399
    im=board(4*w,6*h,'440    /    Faces at 1 m and 3 m',
             'Pairs of rows   /   PAL441, 442 and 443    ·    installed above Astra    ·    front and quarter    ·    same head, harness and helmet across tiers')
    for tier,pair in enumerate(tiers):
        for k,q in enumerate(pair):
            v=q.pose('Standing',0)[0][np.isin(q.owner,['B_Head','Jaw'])]
            c=(v.min(0)+v.max(0))/2
            for j,(d,a) in enumerate([(1,0),(1,45),(3,0),(3,45)]):
                tile(im,q.draw('Standing',0,a,(w-2,h-2),.55*d,c+[0,-.045*(d-1),0],persp=d),j*w,72+(tier*2+k)*h)
    save(im,'tier_heads')
    w=451;h=486
    im=board(6*w,h*3,'440    /    Cloth dyes and silhouettes',
             'PAL441, 442 and 443    ·    sprite, installed and Astra for each    ·    front, back')
    for i,pair in enumerate(tiers):
        for j in range(2):
            col=(i*2+j)*w
            tile(im,sorted_crop(native/f'm440sa{j*4}_{441+i}.png',w-2,h-8,True),col,72)
            for k,q in enumerate(pair):
                tile(im,figure(q,180*j,w-2,h-3,False),col,72+(k+1)*h)
    save(im,'palettes')
    w=418;h=436
    im=board(w*5,h*6,'440    /    Surfaces at arm’s length',
          'PAL441, 442 and 443 in pairs   /   installed above Astra    ·    grip, loose hand, shoulder, scale mail and cords')
    for tier,pair in enumerate(tiers):
        for k,q in enumerate(pair):
            y=72+h*(2*tier+k)
            for j,(side,az) in enumerate([('R',75),('L',-104)]):
                tile(im,hand(q,'Standing',0,side,az,w-3),w*j,y)
            for j,(bone,shift,az,width) in enumerate([('B_Spine2',[0,0,-.08],180,1.08),('B_Pelvis',[0,-.068,0],159,.83),
                                                     ('B_L_Forearm',[.035,-.106,0],-46,.56)]):
                c=q.world('Standing')[1][bone][0,:3,3]+shift
                tile(im,q.draw('Standing',0,az,(w-2,h-2),width,c,exclude=True),w*(j+2),y)
    save(im,'detail_sets')
    # Hold the largest installed colour level beside the candidate for the close silhouette.
    im=board(3200,1460,'440    /    LOD0 close    ·    1,400 px standing height','Installed    /    Astra       ·       full resolution')
    for k,q in enumerate(tiers[0]):
        tile(im,figure(q,0,1598,1416,False),1600*k,78)
    save(im,'near')
def metric(a,b):
    ca,da=a
    cb,db=b
    use=(da>-90)|(db>-90)
    diff=abs(np.asarray(ca,float)[use]-np.asarray(cb,float)[use]).mean(1)
    return round(diff.mean(),2),round(np.percentile(diff,99),2),round(((da>-90)&(db>-90)).sum()/use.sum(),5)
def levels(tiers):
    stream=(OUT/'differences.csv').open('w')
    writer=csv.writer(stream)
    writer.writerow(['lod','tier','clip','view','bounds_px','camera_m','comparison','mean_0_255','p99_0_255','outline_iou'])
    scale=[874,550,220,88]
    prev=tiers
    for level,diam in enumerate(scale):
        lineup=tiers if not level else [[Model(old,level,j),Model(new,level,j)] for j in range(3)]
        w=round(diam*1.58);h=round(diam*.93)
        rows=[('Standing',0,0),('Standing',0,90),('Standing',0,180),('Walking',.24,90),
              ('Running',.49,32),('Attack',.42,52),('Death',.56,65),('Dead',0,66)]
        im=board(6*(w+3),len(rows)*(h+3),f'440    /    LOD{level}    ·    {diam} px projected bounds',
                 'Green, blue, red   /   installed left and Astra right   ·   guard, walk, run, attack, fall and corpse' if level<3 else '441, 442, 443   ·   installed and Astra')
        for r,(clip,phase,az) in enumerate(rows):
            center,d=bounds(m,clip,pose_idx(m,clip,phase))
            px=diam*1.5 if clip=='Dead' and level else diam
            distance=d*(960/px+.5)
            if clip in ('Death','Dead'):center[2]=-.12
            if clip=='Dead':
                center[1]=.19
                # Centre both fallen figures including the installed club tip, preserving camera range.
                center+=.26*np.array([np.cos(np.radians(az)),0,np.sin(np.radians(az))])
            def shot(q):return q.draw(clip,pose_idx(q,clip,phase),az,(w,h),w*distance/960,center,
                                      persp=distance,elev=21 if clip=='Dead' else 0,paint=True)
            for tier,pair in enumerate(lineup):
                p=list(map(shot,pair))
                def record(name,a,b):writer.writerow([level,441+tier,clip,az,px,round(distance,3),name,*metric(a,b)])
                record('old_new',*p)
                for k,frame in enumerate(p):
                    mask=frame[1]>-90
                    assert not (mask[[0,-1]].any() or mask[:,[0,-1]].any()),(level,tier,clip,k)
                    tile(im,frame[0],(w+3)*(2*tier+k),72+r*(h+3))
                    if level:record(['old_step','new_step'][k],shot(prev[tier][k]),frame)
        save(im,f'level_{level}')
        if level:
            if level==1:
                for j in range(3):
                    pair=im.crop((j*2*(w+3),72,(j+1)*2*(w+3),im.height))
                    pair.resize((pair.width*3,pair.height*3),Image.Resampling.NEAREST).save(
                        OUT/f'level_1_{441+j}_3x.jpg',quality=92)
            else:
                im.resize((im.width*3,im.height*3),Image.Resampling.NEAREST).save(OUT/f'level_{level}_3x.jpg',quality=92)
        prev=lineup
    stream.close()
tiers=[models]+[[Model(old,tier=k),Model(new,tier=k)] for k in (1,2)]
if '--levels-only' not in sys.argv:inspect(tiers)
levels(tiers)
