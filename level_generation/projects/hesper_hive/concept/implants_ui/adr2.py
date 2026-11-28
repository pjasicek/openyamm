import math,sys
exec(open('/tmp/claude-1000/-home-pjasicek-github-OpenYAMM/dd81cfa1-fa90-473b-b9ae-8181ed6f2cc5/scratchpad/adr.py').read().split('cases=')[0])
G=0.15
def held(t):
    R=t/60; return 1/(max(1,math.ceil(R/G-1e-9))*G)
def cut(v,s): return int(v*(1-s))
def rows(std, S50=None, H50=None):
    # list of (name, recovery cut a, reflex r, stat cut s, hp/sp cut h)
    out=[('none',0,0,0,0)]
    for L in (25,50):
        for st in (1,2):
            if std:
                a=(3+0.3*L)*st/100; k=(6+0.6*L)/36*(0.5 if st==1 else 1)
                s=S50/100*k; h=H50/100*k
            else:
                a=(3+0.6*L)*st/100; s=(1.5+0.3*L)*st/100; h=0
            out.append((f"Adr {'I' if st==1 else 'II'} {L}",a,0,s,h))
            if st==2: out.append((f"Adr II {L} + Reflex II {L}",a,(2+0.2*L)/100,s,h))
    out.append(('Reflex II 50',0,0.12,0,0))
    return out
def std_melee(a,r,s,h):
    M,E,Sp,Ac,Lu=[cut(x,s) for x in (250,250,150,150,50)]
    pre=90-pb(Sp)-50-60-25; f=(1-a)*(1-r)
    t=max(pre,30)*f; tb=max(pre,30)*f
    dmg=130+pb(M); p=hitP(pb(Ac)+110,80)
    hp=(35+8*(120+pb(E))+800)*(1-h); mh=monHit(pb(Sp)+137); pt=1-resisted(pb(Lu))
    return dict(t=t,tb=tb,dps=60/t*dmg*p,tbd=60/tb*dmg*p,hit=p,hp=hp,ehp=hp/(mh*pt),ac=pb(Sp)+137)
def std_bow(a,r,s,h):
    M,E,Sp,Ac,Lu=[cut(x,s) for x in (100,120,200,250,60)]
    pre=100-pb(Sp)-50-25; f=(1-a)*(1-r)
    t=max(pre,5)*f; tb=max(pre,30)*f
    p=hitP(pb(Ac)+50,80); hp=(30+6*(120+pb(E))+450)*(1-h)
    mh=monHit(pb(Sp)+90); pt=1-resisted(pb(Lu))
    return dict(t=t,tb=tb,dps=60/t*140*p,tbd=60/tb*140*p,hit=p,hp=hp,ehp=hp/(mh*pt),ac=pb(Sp)+90)
def std_cast(a,r,s,h):
    I,E,Sp,Lu=[cut(x,s) for x in (250,60,100,60)]
    f=(1-a)*(1-r); t=90*f; tb=max(90,30)*f
    sp=(25+6*(120+pb(I))+600)*(1-h); hp=(20+3*(120+pb(E)))*(1-h)
    mh=monHit(pb(Sp)+60); pt=1-resisted(pb(Lu))
    rate=60/t
    return dict(t=t,tb=tb,dps=rate*415,tbd=60/tb*415,hp=hp,ehp=hp/(mh*pt),sp=sp,dry=sp/(rate*30),pool=sp/30*415)
def mdelay(base,bonus): return base/((100+bonus)/100)/1.196
def maw_melee(a,r,s,h):
    M,E,Ac,Sp,Lu=[cut(x,s) for x in (900,700,600,600,400)]
    pre=mdelay(110,144+Sp//10); f=(1-a)*(1-r); t=pre*f; tb=max(pre,30)*f
    dmg=(600+M/5)*(1+M/1000); crit=1+(Lu/2000+0.05)*(0.5+Ac/1000)
    hit=min(1,max(0.25,0.75+0.5*(Ac/5-120)/510))
    hp=(300+E/5+192)*(1+E/1000); chb=1/(1+Sp/780*0.5)
    return dict(t=t,tb=tb,dps=60/t*dmg*crit*hit,tbd=60/tb*dmg*crit*hit,hit=hit,hp=hp,ehp=hp/chb,chb=chb)
def maw_bow(a,r,s,h):
    M,E,Ac,Sp,Lu=[cut(x,s) for x in (500,400,900,800,500)]
    pre=mdelay(140,96+Sp//10); f=(1-a)*(1-r); t=pre*f; tb=max(pre,30)*f
    dmg=500*(1+M/1000)+(M/5)*(M/1000); crit=1+(Lu/2000+0.05)*(0.5+Ac/1000)
    hit=min(1,max(0.25,0.75+0.5*(Ac/5-180)/510))
    hp=(300+E/5+96)*(1+E/1000); chb=1/(1+Sp/780*0.5)
    return dict(t=t,tb=tb,dps=60/t*dmg*crit*hit,tbd=60/tb*dmg*crit*hit,hit=hit,hp=hp,ehp=hp/chb,chb=chb)
def maw_cast(a,r,s,h):
    I,P,E,Sp,Lu=[cut(x,s) for x in (900,700,400,500,400)]
    pre=90/(1+(Sp//20)/100)/1.196; f=(1-a)*(1-r); t=pre*f; tb=max(pre,30)*f
    dm=(1+max(I,P)/1000)*(1+(Lu/2000+0.05)*(0.5+I/4000))
    sp=300+2*(P//5); cost=0.99**(P/28)
    hp=(300+E/5)*(1+E/1000); chb=1/(1+Sp/780*0.5)
    rate=60/t
    return dict(t=t,tb=tb,dps=rate*dm,tbd=60/tb*dm,hp=hp,ehp=hp/chb,sp=sp,dry=sp/(cost*rate),pool=sp/cost*dm)
def table(title,fn,rs,keys):
    print("##",title); base=fn(*rs[0][1:])
    for n,a,r,s,h in rs:
        d=fn(a,r,s,h)
        parts=[f"{n:24s} ticks {d['t']:5.1f} {60/d['t']:5.2f}/s held {held(d['t']):4.2f}"]
        for k in keys:
            if k in('t','tb'): continue
            v=d[k]; b=base[k]
            parts.append(f"{k} {v:7.1f} ({(v/b-1)*100:+4.0f}%)" if k not in('hit','chb') else f"{k} {v:.3f}")
        parts.append(f"TB {d['tb']:5.1f}t")
        print(' | '.join(parts))
mode=sys.argv[1]
if mode=='grid':
    for S in (50,66,80):
        for H in (10,15,20,25):
            rs=rows(True,S,H); n=[x for x in rs if x[0]=='Adr II 50'][0]
            m=std_melee(*n[1:]);m0=std_melee(0,0,0,0);b=std_bow(*n[1:]);b0=std_bow(0,0,0,0);c=std_cast(*n[1:]);c0=std_cast(0,0,0,0)
            print(f"S{S} H{H}: melee dps {m['dps']/m0['dps']-1:+.0%} ehp {m['ehp']/m0['ehp']-1:+.0%} | bow dps {b['dps']/b0['dps']-1:+.0%} ehp {b['ehp']/b0['ehp']-1:+.0%} | cast dps {c['dps']/c0['dps']-1:+.0%} ehp {c['ehp']/c0['ehp']-1:+.0%} dry {c['dry']/c0['dry']-1:+.0%} pool {c['pool']/c0['pool']-1:+.0%}")
elif mode=='std':
    S,H=float(sys.argv[2]),float(sys.argv[3]); rs=rows(True,S,H)
    table('Std melee',std_melee,rs,['dps','tbd','hit','hp','ehp','ac'])
    table('Std bow',std_bow,rs,['dps','tbd','hit','hp','ehp','ac'])
    table('Std caster',std_cast,rs,['dps','tbd','hp','ehp','sp','dry','pool'])
else:
    rs=rows(False)
    table('MAW melee',maw_melee,rs,['dps','tbd','hit','hp','ehp','chb'])
    table('MAW bow',maw_bow,rs,['dps','tbd','hit','hp','ehp','chb'])
    table('MAW caster',maw_cast,rs,['dps','tbd','hp','ehp','sp','dry','pool'])
