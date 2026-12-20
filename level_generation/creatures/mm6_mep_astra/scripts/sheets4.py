"""Native crops. Switch captures use the same projection at every level."""
from compare4 import *
from tier_ramps import families,LUMA
src=w/'10300/lit0'
dest=o
def img(path,key,box=None):
    im=Image.open(path/(key+'.png')).convert('RGBA')
    return bg(im.crop(box) if box else im)
def sheet(key,*rows):
    width=max(sum(i.width for i in ims) for title,ims in rows)
    for title,ims in rows:
        assert len(set(i.height for i in ims))==1
        assert font(16).getlength(title)+24<width,(key,title)
    plate(rows,o/(key+'.png'))
def near(key,box=None):
    return [img(w/k/'lit0',key,box) for k in ['full','10750','10300','9750']]
def picked(key,box=None):
    return img(src,key,box)
def level(i,key,box=None):
    return img(w/f'final/lit{i}' if i else src,key,box)
sheet('01_paint',
    ('S3 and finished A     ·     grip                         /                         S3 and finished C     ·     fingers',
     [img(path,key) for key in ['a_grip','c_hand'] for path in [work/'lit3',src]]),
    ('S3     /     finished A     ·     straps, toes and trouser roll',[img(path,'a_feet') for path in [work/'lit3',src]]),
    ('S3     /     finished C     ·     heels and skin',[img(path,'c_heel') for path in [work/'lit3',src]]))
sheet('02_lineup',('Pman     /     Follower A with staff     /     Pmn2          ·          same floor and scale     ·     456.5 px per metre',
                  [img(w/'lit','pman',(83,0,399,840)),picked('a_armed',(24,0,460,840)),img(w/'lit','pmn2')]))
sheet('03_faces',
    ('A   Follower     /     B   Mystic     /     C   Fanatic     ·     2 m portrait',[picked(t+'_face_0') for t in 'abc']),
    ('2 m     ·     900 px vertical, 52°     ·     C     /     B     /     A     ·     original camera order',
     [picked(t+'_game_0') for t in 'cba']),
    ('A +40° / +16°     ·     C −40° / −16°     ·     nape',
     [picked('a_look_40_16'),picked('c_look_-40_-16'),picked('a_nape',(0,0,352,364))]))
order='11,908 full     /     10,750     /     10,300 selected     /     9,750'
sheet('04_close',('Identity     ·     '+order,near('a_face_-36')),
      ('Fold, straps and toes     ·     '+order,near('a_feet',(27,0,464,332))),
      ('Knot and buttons     ·     '+order,near('a_trim')),
      ('Staff hand     ·     '+order,near('a_grip')))
sheet('05_near',('450 px     ·     '+order,near(poses[0],(110,25,412,498))),
      ('Attack at 1.05 s     ·     '+order,near(poses[1],(96,25,426,498))),
      ('180 px     ·     Walk2     ·     '+order,[bg(read(n,0,poses[2],180)) for n in ['full','10750','10300','9750']]),
      ('72 px     ·     Cast     ·     '+order,[bg(read(n,0,poses[3],72)) for n in ['full','10750','10300','9750']]))
sheet('06_roll',('A     ·     10,300     /     4,768',[level(i,'a_feet') for i in [0,1]]),
      ('Grip     ·     same two levels',[level(i,'a_grip') for i in [0,1]]),
      ('Silhouette and fold     ·     same two levels',[level(i,'a_armed') for i in [0,1]]))
sheet('07_tiers',('A     /     B     /     C     ·     common camera, studio light',[picked(t+'_front') for t in 'abc']))
def switch(name,i,k,height):
    return bg(read(name,i,k,height))
names=['light','standard','final','plus']
for i,px in enumerate([450,180,72],1):
    label=['3,880     /     4,500     /     4,768 selected     /     4,950',
           '1,580     /     1,900     /     1,960 selected     /     2,120',
           '820     /     1,000     /     1,000 selected     /     1,130'][i-1]
    rows=[]
    for k in poses:
        ims=[switch('10300',0,k,px)]+[switch(n,i,k,px) for n in names]
        if i==1:
            x,_,r,_=read('10300',0,k).getchannel('A').getbbox()
            ims=[im.crop((x-15,20,r+15,502)) for im in ims]
        rows.append((k.split('_')[2]+f'     ·     {px} px     ·     L0     /     '+label,ims))
    if i==3:
        rows=[('72 px    ·    L0    /    820    /    1,000    /    1,000 selected    /    1,130',rows[0][1]+rows[1][1]),
              ('Walk2 and Cast     ·     same order',rows[2][1]+rows[3][1])]
    sheet('08_450' if i==1 else '09_180' if i==2 else '10_72',*rows)
# Each pair shows both sides of a switch. Fixed portrait crops below act as a loupe.
rows=[]
for i,px in enumerate([450,180,72],1):
    ims=[]
    for t in 'abc':
        for j in [i-1,i]:
            im=read('final' if j else '10300',j,t+'_pose_Standing_0_0',px)
            x=im.width//2
            ims.append(bg(im.crop((x-73,0,x+73,min(im.height,round(.33*px))))))
    rows.append((f'{px} px     ·     L{i-1} and L{i}     ·     A     /     B     /     C',ims))
rows.append(('Fixed portrait scale     ·     L0 to L3     ·     A and B',
             [level(j,t+'_tiny_0') for t in 'ab' for j in range(4)]))
rows.append(('C     ·     same scale and levels',[level(j,'c_tiny_0') for j in range(4)]))
sheet('11_switch_faces',*rows)
# Same orthographic front view and fixed patches for all variants.
boxes=dict(turban=(221,70,260,88),cheek=(222,113,231,122),beard=(228,149,251,178),coat=(178,212,193,256),
           sash=(227,317,257,347),trousers=(158,517,193,578),forearm=(370,382,387,409))
record=dict(boxes=boxes)
for i,tier in enumerate('abc'):
    im=Image.open(src/f'{tier}_front.png')
    result={}
    for k,box in boxes.items():
        patch=np.array(im.crop(box)).reshape(-1,4)
        assert patch[:,3].min()==255,(tier,k)
        rgb=patch[:,:3].mean(0)
        luma=float(rgb@LUMA)
        saturation=float(np.ptp(rgb)/rgb.max())
        stats=dict(rgb=rgb.round(2).tolist(),luma=round(luma,2),saturation=round(saturation,3))
        if k in families:
            target=families[k]
            stats['luma_error_pct']=round(100*(luma/target[2][i]-1),2)
            assert abs(stats['luma_error_pct'])<10 and abs(saturation-target[3][i])<.055,(k,tier,stats)
        else:assert luma>70 and rgb[0]>rgb[1]>rgb[2]
        result[k]=stats
    record[tier]=result
(dest/'studio.json').write_text(json.dumps(record,indent=2))
