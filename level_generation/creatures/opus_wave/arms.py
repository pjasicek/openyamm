import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave')
from sway import *
S=R/'assets_source/worlds/mm8/models'
def old(n): return next(x for x in (C/f'{n}_opus/work/before_install').rglob(n+'.glb') if 'assets_source' in str(x))
for tag,p in (('elf man new',S/'mm8_m424.glb'),('elf man old',old('mm8_m424')),('elf woman new',S/'mm8_m428.glb'),('pirate new',S/'mm8_m412.glb')):
    d,_=load(p)
    for c in [a['name'] for a in d['animations']]:
        P,T=pose(p,c,20); g=lambda n: np.array([f[n] for f in P])
        o=[]
        for s in 'RL':
            e=g(f'B_{s}_Forearm') if f'B_{s}_Forearm' in P[0] else None; h=g(f'B_{s}_Hand'); sh=g(f'B_{s}_UpperArm') if f'B_{s}_UpperArm' in P[0] else None; pel=g('B_Pelvis')
            o.append(f'{s} hand above pelvis {100*(h-pel)[:,1].mean():.0f} cm, sideways {100*abs((h-pel)[:,0]).mean():.0f}, forward {100*(h-pel)[:,2].mean():.0f}, travel {100*np.linalg.norm(np.ptp(h,0)):.0f}')
        print(f'{tag:14}{c:12}{T:.2f}s ',' | '.join(o))
