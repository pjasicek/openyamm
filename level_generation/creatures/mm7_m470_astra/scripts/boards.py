"""STOP A evidence. All posed geometry comes from the GLB."""
from measure import *
import subprocess
bg=(89,95,103)
angles=[0,-45,-90,-135,180]
def sprite(x,h):
    # Full height of the alpha silhouette, matched to a common orthographic scale.
    refs=[]
    for i,ang in enumerate(angles):
        src=Image.open(C/f'mm7_m470/native/m470sa{i}.png').convert('RGBA')
        src=src.crop(src.getbbox())
        assert src.height>175
        height=680
        src=src.resize((round(height*src.width/src.height),height),Image.Resampling.NEAREST)
        card=Image.new('RGB',(374,720),bg)
        card.paste(src.convert('RGB').point(lambda k:255*(k/255)**(1/1.4)),((374-src.width)//2,20),src)
        im=draw(x,ang,0,[0,h/2,0],h*720/height,720).crop((173,0,547,720))
        refs.extend([(card,f'Native   {i}'),(im,f'Ghoul   {ang}°')])
    board('sprite',refs,4)

def turnaround():
    _,p=g.world('Standing')
    x=skin(p,0)
    h=x[:,1].max()
    sprite(x,h)
    master=Image.open(P/'review/lead_native/masters.png').convert('RGB')
    views=[]
    for label,idx,ang,height in [('Front',1,0,518),('Three-quarter',0,45,594),('Profile',4,-90,530),('Back',2,180,574)]:
        slot=master.crop((413*idx,0,413*idx+413,620))
        im=draw(x,ang,0,[0,h/2,0],h*620/height,620).crop((104,0,517,620))
        views.extend([(slot,'HD   '+label),(im,'Clay   '+label)])
    board('master',views,4)
    board('head',[(draw(x,a,3,[0,1.56,.027],.50,548,1.2),str(a)+'°') for a in [0,-43,-90,180]],4)
    board('first',[(draw(x,a,4,[0,.86,0],1.90,828).crop((177,0,651,828)),str(a)+'°')
                   for a in (0,-45,-90,-135,180)],5)
    with (OUT/'proportions.tsv').open('w') as f:
        print('feature native_percent model_percent',file=f)
        for k,r,v in [('crest_to_chin',36,h-x[select('Skull'),1].min()),
                      ('shoulder_width',58,np.ptp(x[select('LArm','RArm')&(x[:,1]>1.35),0])),
                      ('ears',37,np.ptp(x[select('Ear'),0])),
                      ('narrow_waist_height',121,x[select('Suit')&(abs(V[:,1]-1.09)<.012),1].mean()),
                      ('knee_height',56,p['B_R_Calf'][0,1,3]),
                      ('feet_width',64,np.ptp(x[x[:,1]<.08,0])),
                      ('hand_span',96,np.ptp(x[:,0]))]:
            print(k,round(r/1.98,2),round(v/h*100,2),file=f)

def film(a3=False):
    for clip in (['Death','Dead','Standing'] if a3 else roles):
        t,p=g.world(clip)
        fs=np.rint(np.linspace(0,len(t)-1,10)).astype(int)
        if clip=='Dead': fs=[0,len(t)-1]
        if clip=='Attack': fs=[0,5,9,12,14,15,16,17,18,19,20,21,22,23,24,25,26,28,34,43]
        if clip=='Death': fs=[0,3,6,9,12,13,14,15,16,18,19,20,21,23,26,28,30,32,36,42]
        pics=[]
        for a in [0,-90]:
            for i in fs:
                x=skin(p,i)
                size=2.06; at=[0,.90,0]
                if clip=='Attack':
                    size=2.23
                    at=[0,1.02,.42]
                    assert np.max(abs(x-at))<size/2-.01, i
                if clip=='Death': size=2.38; at=[0,.84,-.43]
                if clip=='Dead': size=2.28; at=[0,.44,-.35]
                pic=draw(x,a,0,at,size,420 if clip=='Dead' else 342)
                pics.append((pic,f'{clip}   {a}°   f{i}   {t[i]:.2f}s'))
        board(('a3_' if a3 else '')+clip,pics,2 if clip=='Dead' else 5)
    _,p=g.world('Death')
    x=skin(p,-1)
    board('ground',[(draw(x,a,e,[0,.16,-.35],2.38,590),f'{a}°  /  {e}°') for a,e in
                    [(0,82),(-55,18),(-90,0),(90,0)]],2)

def hand_board():
    t,w=g.world('Attack')
    views=[]
    for s,sign in SIDES:
        for i in [0,14,19 if s=='R' else 24]:
            x=skin(w,i)
            pts=x[hands[s]]
            mid=(pts.max(0)+pts.min(0))/2
            for ang in [sign*36,sign*108]:
                views.append((draw(x,ang,9,mid,.40,382),f'{s}   f{i}   {ang}°'))
    board('hands',views,4)
    for clip in ('Attack','Hit','Death'):
        poses=[]
        ticks,world=g.world(clip)
        for k in range(len(ticks)):
            x=skin(world,k)
            for s,sign in SIDES:
                at=world['B_'+s+'_Hand'][k,:3,3]
                poses.append((draw(x,sign*58,19,at,.30,151),f'{s}   f{k}'))
        board('wrists_'+clip,poses,8)
    angles=(0,-45,45,-90,90)
    board('shoulders',[(draw(skin(w,i),a,4,w['B_Spine2'][i,:3,3]+[0,.175,0],1.20,328),
                        f'Attack   {a}°   f{i}') for i in (12,16,19,22,24) for a in angles],5)
    views=[]
    for role,frame in [('Standing',0),('Walking',7),('Running',8),('Sprint',4),
                       ('Attack',12),('Attack',19),('Hit',6),('Fidget',21)]:
        _,w=g.world(role)
        for y,b in options(35,15)[1:]:
            x=skin(w,frame,y,b)
            at=x[select('Skull')].mean(0)-[0,.070,0]
            views.append((draw(x,y*.35,5,at,.63,286),f'{role}   f{frame}   {y}° / {b}°'))
    board('corners',views,4)


def player(x,res):
    # Straight along -Z at 1.48 m, 2.15 m in front of the origin.
    return draw(x,0,0,[0,1.48,0],2.16,res,2.15)
def attack():
    t,w=g.world('Attack')
    board('victim',[(player(skin(w,i),378),f'{"Right" if i<=21 else "Left"}   f{i}   {t[i]:.3f}s')
                      for i in range(17,27)],5)
    views=[]
    for a in [0,-90]:
        for s,f in [('R',19),('L',24)]:
            x=skin(w,f)
            hand,tip=track(t,w,s)
            at=A([0,1.05,.37])
            res=644; size=2.22
            im=draw(x,a,0,at,size,res)
            d=ImageDraw.Draw(im)
            def project(q):
                v=(q-at)[:,[0 if a==0 else 2,1]]
                return [tuple(x) for x in v*A([1,-1])*res/size+res/2]
            for p,col in [(hand,'#95dfff'),(tip,'#ffd174')]:
                line=project(p)
                d.line(line,fill=col,width=2)
                for i,(u,v) in enumerate(line):
                    r=6 if i==f else 2
                    d.ellipse((u-r,v-r,u+r,v+r),fill=col if i!=f else 'white',outline=col)
            views.append((im,f'{s}   f{f}   {a}°    •    cyan wrist     gold middle talon     white contact'))
    board('trajectory',views,2)
    hit=19/30
    native=.625
    game=np.arange(0,native+t[-1]-hit+.016,1/60)
    q=channels(g,'Attack',np.where(game<native,game*hit/native,hit+game-native)/t[-1],linear=True)
    film=W/'film'
    film.mkdir(exist_ok=True)
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1440x480',
         '-r','60','-i','-','-an','-vcodec','libx264','-threads','3','-crf','16','-pix_fmt','yuv420p',
         str(film/'attack.mp4')]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as video:
        for i in range(len(game)):
            x=skin(q,i)
            assert np.max(abs(x-[0,1.02,.42]))<2.23/2-.01, i
            row=[draw(x,a,0,[0,1.02,.42],2.23,480) for a in [0,-90]]+[player(x,480)]
            video.stdin.write(np.hstack(row).tobytes())
    assert video.returncode==0
if __name__=='__main__':
    for job in (turnaround,hand_board,film,attack):
        job()
        print(job.__name__,flush=True)
