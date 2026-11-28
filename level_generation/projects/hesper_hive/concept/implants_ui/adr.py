import math
TH=[500,400,350,300,275,250,225,200,175,150,125,100,75,50,40,35,30,25,21,19,17,15,13,11,9,7,5,3,0]
VA=[30,25,20,19,18,17,16,15,14,13,12,11,10,9,8,7,6,5,4,3,2,1,0,-1,-2,-3,-4,-5,-6]
def pb(v):
    for t,b in zip(TH,VA):
        if v>=t: return b
    return -6
def sec(t): return t/60.0
def resisted(b):  # GameMechanics averageResistedDamageShare
    if b<=0: return 0
    h=b/(b+30); reach=1; share=0
    for k in range(4):
        share+=reach*(1-h)/(1<<k); reach*=h
    share+=reach/16
    return 1-share
def hitP(A,AC,mode=1):
    U=max(1,AC+2*A+30); neg=AC+15 if mode==1 else ((AC+15)//2+AC+15 if mode==2 else 2*AC+30)
    return max(0,U-1-neg)/U
def monHit(AC,L=80,b=0):
    U=AC+2*L+10; return max(0,U-(AC+5-b))/U
cases=[('none',0,0),('Adr I 25',0.18,0),('Adr I 50',0.33,0),('Adr II 25',0.36,0),('Adr II 50',0.66,0),
       ('Adr II 50 + Reflex II 50',0.66,0.12),('Reflex I 50',0,0.06),('Reflex II 50',0,0.12),('old Adr I 50 (18%)',0.18,0),('old Adr II 50 (36%)',0.36,0)]
def tf(a,r): return (1-a)*(1-r)
def statcut(v,a): return int(v*(1-a))
print("=== Standard")
# Melee Champion L120
for name,a,r in cases:
    s=a if 'Reflex' not in name or 'Adr' in name else 0
    M,E,Sp,Ac,Lu=[statcut(x,s) for x in (250,250,150,150,50)]
    pre=90+0-pb(Sp)-50-60-25
    ticks=max(pre,30)*tf(a,r)
    rate=1/sec(ticks)
    dmg=130+pb(M); A=pb(Ac)+50+60; p=hitP(A,80)
    hp=35+8*(120+pb(E))+800
    ac=pb(Sp)+137; mh=monHit(ac)
    phys=1-resisted(pb(Lu)); fire=1-resisted(100+pb(Lu))
    print(f"MELEE {name:26s} pre={pre} ticks={ticks:5.1f} {rate:4.2f}/s dmg={dmg} hit={p:.3f} dps={rate*dmg*p:6.1f} HP={hp} AC={ac} monHit={mh:.3f} physTaken={phys:.3f} fireTaken={fire:.3f}")
for name,a,r in cases:
    s=a if 'Adr' in name or name.startswith('old') else 0
    M,E,Sp,Ac,Lu=[statcut(x,s) for x in (100,120,200,250,60)]
    for haste in (25,0):
        pre=100-pb(Sp)-50-haste
        ticks=max(pre,5)*tf(a,r)
        rate=1/sec(ticks)
        A=pb(Ac)+50; p=hitP(A,80); dmg=2*70
        hp=30+6*(120+pb(E))+6*15*5
        if haste: print(f"BOW   {name:26s} haste pre={pre} ticks={ticks:5.2f} {rate:5.2f} shots/s hit={p:.3f} dps={rate*dmg*p:7.1f} HP={hp} AC+{pb(Sp)} physTaken={1-resisted(pb(Lu)):.3f}")
        else: print(f"      {'':26s} nohaste pre={pre} ticks={ticks:5.2f} {rate:5.2f}/s dps={rate*dmg*p:7.1f}")
for name,a,r in cases:
    s=a if 'Adr' in name or name.startswith('old') else 0
    I,E,Sp,Lu=[statcut(x,s) for x in (250,60,100,60)]
    sp=25+6*(120+pb(I))+6*20*5; hp=20+3*(120+pb(E))
    for spell,t,c,d in (('Incin',90,30,15+50*8),('LBolt',70,10,50*4.5)):
        ticks=t*tf(a,r); rate=1/sec(ticks)
        print(f"CAST  {name:26s} {spell} {ticks:5.1f}t {rate:4.2f}/s dps={rate*d:6.0f} SP/s={rate*c:5.1f} SP={sp} dry={sp/(rate*c):5.1f}s HP={hp} TBclamped={'yes' if ticks<30 else 'no'}")
print("=== MAW L300")
def mstat(v): return v//5 if v>=25 else 0
def mawDelay(base,bonus,haste=0.196): return base/((100+bonus)/100)/(1+haste)
for name,a,r in cases:
    s=a if 'Adr' in name or name.startswith('old') else 0
    M,E,Ac,Sp,Lu=[statcut(x,s) for x in (900,700,600,600,400)]
    d=mawDelay(110,96+48+Sp//10)*tf(a,r)
    dmg=(600+M/5)*(1+M/1000)
    crit=1+(Lu/2000+0.05)*(0.5+Ac/1000)
    hit=min(1,max(0.25,0.75+0.5*(Ac/5-120)/510))
    hp=(300+E/5+192)*(1+E/1000); chb=1/(1+Sp/780*0.5)
    print(f"MAW MELEE {name:26s} delay={d:5.1f}t {1/sec(d):4.2f}/s dmg={dmg:6.0f} crit={crit:.3f} hit={hit:.3f} dps={dmg*crit*hit/sec(d):7.0f} HPidx={hp:6.0f} beHit={chb:.3f} ehp={hp/chb:6.0f} resLuck={Lu//5}")
for name,a,r in cases:
    s=a if 'Adr' in name or name.startswith('old') else 0
    M,E,Ac,Sp,Lu=[statcut(x,s) for x in (500,400,900,800,500)]
    d=mawDelay(140,96+Sp//10)*tf(a,r)
    dmg=500*(1+M/1000)+(M/5)*(M/1000)
    crit=1+(Lu/2000+0.05)*(0.5+Ac/1000)
    hit=min(1,max(0.25,0.75+0.5*(Ac/5-180)/510))
    hp=(300+E/5+96)*(1+E/1000); chb=1/(1+Sp/780*0.5)
    print(f"MAW BOW   {name:26s} delay={d:5.1f}t {1/sec(d):4.2f}/s dmg={dmg:6.0f} crit={crit:.3f} hit={hit:.3f} dps={dmg*crit*hit/sec(d):7.0f} HPidx={hp:6.0f} beHit={chb:.3f} ehp={hp/chb:6.0f}")
for name,a,r in cases:
    s=a if 'Adr' in name or name.startswith('old') else 0
    I,P,E,Sp,Lu=[statcut(x,s) for x in (900,700,400,500,400)]
    d=90/(1+(Sp//20)/100)/1.196*tf(a,r)
    dm=(1+max(I,P)/1000); crit=1+(Lu/2000+0.05)*(0.5+I/4000)
    spool=300+2*(P//5); cost=0.99**(P/(10+0.06*300))
    rate=1/sec(d)
    print(f"MAW CAST  {name:26s} delay={d:5.1f}t {rate:4.2f}/s dmgx={dm:.3f} crit={crit:.3f} dpsIdx={dm*crit*rate:5.2f} SPidx={spool} costx={cost:.3f} dryIdx={spool/(cost*rate):6.1f}")
print("=== held-key grid (60 fps: 9 frames = 0.15 s), one character alone")
G=0.15
def held(ticks):
    R=ticks/60; n=max(1,math.ceil(R/G-1e-9)); return 1/(n*G)
rows={'Std melee':[30,24.6,20.1,19.2,10.2,9.0,28.2,26.4],'Std bow+haste':[10,9.84,8.71,8.32,5.44,4.79,9.40,8.80],
 'Std Incinerate':[90,73.8,60.3,57.6,30.6,26.9,84.6,79.2],'MAW melee':[30.3,25.7,21.7,20.9,11.8,10.4,28.4,26.6],
 'MAW bow':[42.4,36.8,31.5,30.3,17.8,15.7,39.9,37.3],'MAW cast':[60.2,51.4,43.5,41.5,23.7,20.8,56.6,53.0]}
names=['none','AI25','AI50','AII25','AII50','AII50+RII50','RI50','RII50']
for k,v in rows.items():
    print(k.ljust(15),' '.join(f"{n}:{60/t:.2f}->{held(t):.2f}" for n,t in zip(names,v)))
