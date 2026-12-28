"""The few boards of the last round: final_boards.py [01 02 ...] -> review/claude/final/. Before = ready/ of STOP B2 (kept in work/stop_b2_keep/ready), now = the folder of NATF_NOW (default work/cand/ready). Same light and camera (other.py)."""
import os,sys
WANT=sys.argv[1:]; NOW=os.getenv('NATF_NOW','work/cand/ready'); sys.argv=['x',NOW,'none']
import stop_b_boards as b
from stop_b_boards import *
b.O=O=P/'review/claude/final'; O.mkdir(exist_ok=True); do=lambda k: not WANT or k in WANT; OLD='work/stop_b2_keep/ready'
def pair(clip): return natf(OLD).load(clip),natf(NOW).load(clip)
near=lambda q,t:int(np.argmin(abs(np.asarray(q.s.t)-t)))
def nat(name,W=420,res=470,h=300,pal=796): return sprite(name,pal,h,W,res,(res-h)/2)
if do('00'):
    I=[]; L=[]
    def row(clip,t,az,el,at,size,name):
        for q,w in zip(pair(clip),('before','now')):
            i=near(q,t*(q.s.t[-1] if t<=1 and clip in ('Jog','Sprint','Walk2') else 1)); I.append(q.render(i,az,el,at,size,520,.9,2,0,1)); L.append(f'{name}, {w}, {clip} {q.s.t[i]:.2f} s')
    row('Jog',.8,-90,0,(0,0,.75),1.7,'1 calf and thigh'); row('Sprint',.8,-90,0,(0,0,.75),1.7,'1 calf and thigh'); row('Death',.6,90,0,(0,.15,.6),1.6,'1 calf and thigh'); row('Attack',.3,0,0,(0,-.2,1.0),2.2,'2 shield in the lift'); row('Hit',.35,0,0,(0,0,.95),2.0,'3 second half')
    for q,w in zip(pair('Death'),('before','now')):      # camera of reviewer 3, R3-1
        cam,tar=(C@np.array(v) for v in ((.985758,-1.692370,1.698510),(-.088361,.226556,-.342076))); d=un(cam-tar); at=tuple(cam-d*(np.linalg.norm(cam-tar)*.5)) if 0 else tuple(tar); az=np.degrees(np.arctan2(d[0],-d[1])); el=np.degrees(np.arcsin(d[2])); I.append(q.render(17,az,el,at,.3,520,.9,2,0,1)); L.append(f'12 slit in the lining, {w}, Death key 17, from below, 300 mm')
    board(I,4,'00_before_after.png',L)
if do('01'):
    I=[]; res=1000; W=600; size=2.0
    for i in range(5): I.append(sprite(f'sta{i}',796,top*res/size,W,res,res/2-(top-.9)*res/size))
    for i in range(5): I.append(m.render(0,-45*i,0,(0,0,.9),size,res,W/res,2,0,1))
    board(I,5,'01_five_views.png',['original '+t for t in ('front','45','right','135','back')]+['now '+t for t in ('front','45','right','135','back')])
if do('02'):
    q=natf(NOW).load('Attack'); I=[q.render(i,0,0,(0,-.25,1.05),2.25,400,.9,1,0,1) for i in range(0,28,2)]+[q.render(i,90,0,(0,-.35,1.0),2.4,400,.9,1,0,1) for i in range(0,28,2)]
    N=('ata0','atb0','atc0','atd0','ate0','atf0'); I+=[sprite(n,796,330*(Image.open(NV/f'natf{n}_796.png').getbbox()[3]-Image.open(NV/f'natf{n}_796.png').getbbox()[1])/253*.86,360,400,40) for n in N]
    board(I,7,'02_attack_film.png',[f'front {i}  {q.s.t[i]:.3f} s' for i in range(0,28,2)]+[f'left {i}  {q.s.t[i]:.3f} s' for i in range(0,28,2)]+['original '+n for n in N])
if do('03'):
    q=natf(NOW).load('Hit'); e=q.s.t[-1]; N=[f'wi{c}0' for c in 'abcdef']; ks=[near(q,e*(k+.5)/6) for k in range(6)]
    bb=[Image.open(NV/f'natf{n}_796.png').getbbox() for n in N]; I=[sprite(n,796,(x[3]-x[1])*1.5,440,560,520-(x[3]-x[1])*1.5) for n,x in zip(N,bb)]+[q.render(i,0,0,(0,0,.93),2.5,560,440/560,2,0,1) for i in ks]
    board(I,6,'03_hit_beside_native.png',['original '+n for n in N]+[f'now {i}  {q.s.t[i]:.3f} s' for i in ks])
if do('05'):      # every level at the size where the game shows it, and the same enlarged
    G_=natf(NOW).load('Standing'); I=[]; L=[]; PXH={0:700,1:350,2:140,3:70}
    for clip,t,az in (('Standing',0,0),('Standing',0,-135),('Attack',.3,0),('Sprint',.2,-90),('Dead',0,30)):
        for l in range(4):
            for o in [G_]: o.level=l
            G_.load(clip); i=near(G_,t); hp=G_.s.point('B_Pelvis',i); at=(hp[0],hp[1],.93) if clip!='Dead' else (hp[0],hp[1],.3); im=G_.render(i,az,12 if clip=='Dead' else 0,at,2.4,PXH[l],1,2,0,1); big=Image.new('RGB',(540,480),(51,56,64)); e=im.resize((480,480),Image.NEAREST if l>1 else Image.LANCZOS); big.paste(e,(60,0))
            if l: s_=im.resize((PXH[l],PXH[l])).crop((PXH[l]//5,0,PXH[l]*4//5,PXH[l])) if l>1 else None
            if l>1: big.paste(s_,(2,2))
            I.append(big); L.append(f'LOD{l} {clip} {t} s, shown at {PXH[l]*3//4} px body height'+(', small: true size' if l>1 else ''))
    G_.level=0; board(I,4,'05_levels.png',L)
if do('04'):      # one day and one dungeon picture out of work/film (game.sh looks_day looks_dark sprite_day sprite_dark)
    import game_boards as gb
    gb.O=O
    for light,name in (('day','day'),('dark','dungeon')): gb.board([[(gb.pic(f'{k}_{light}','row',(.08,.12,.92,.88),640),f'{t}, {name}: looks 604, 605, 606')] for k,t in (('sprite','original sprite'),('looks','final candidate'))],f'04_game_{name}.png')
