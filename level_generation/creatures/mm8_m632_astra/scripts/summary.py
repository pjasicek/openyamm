from pathlib import Path
import numpy as np
from collections import defaultdict
r=Path(__file__).resolve().parents[1]/('review/b' if 'M632_FINAL' in __import__('os').environ else 'review/a')
def lines(name):return (r/(name+'.log')).read_text().splitlines()
a=defaultdict(list)
for s in lines('arm'):
    if 'x = his left' in s:clip=s.split()[0]
    if s.strip() and s.strip()[0].isdigit():
        v=s.split('|')
        a[clip].append((float(v[7].split()[1]),v[0]))
print('Arm in torso, cm per clip. Frame of greatest depth')
for c,v in a.items():print(c,len(v),max(v,key=lambda z:z[0]))
for m in ('robe','front cloth','locks'):
    rows=[s for s in lines('wobble') if m in s]
    print(m,'max p95, max wobble and top reversing %',max(float(s.split('95%')[1].split()[0]) for s in rows),
          max(float(s.split('max')[1].split()[0]) for s in rows),max(max(map(float,s.split('frame:')[1].split())) for s in rows))
for m in ('Skirt','Front','Braid','Lock'):
    v=[]
    for s in lines('cloth'):
        if s.startswith('=='):label=s.split()[3].strip(':')
        if s and s[0].isdigit() and label==m:v.append([float(s.split('|')[0].split()[3]),float(s.split('|')[1])])
    print(m,'peak mm/frame and max reversing %',np.max(v,axis=0))
print('spin peak single step',np.max([abs(float(s.split('|')[1].split()[0])) for s in lines('spin') if s and s[0].isdigit()]))
print('energy')
print(*lines('energy')[:2],sep='\n')

from read import g
for clip in ('Standing','Attack','Hit','Fidget'):
    t,w=g.world(clip)
    for s in 'RL':
        hip,knee,foot=[w['B_'+s+'_'+k][:,:3,3] for k in ('Thigh','Calf','Foot')]
        leg=foot-hip
        leg/=np.linalg.norm(leg,axis=1)[:,None]
        bend=knee-hip
        bend-=np.sum(bend*leg,axis=1)[:,None]*leg
        toe=w['B_'+s+'_Foot'][:,:3,2]
        angle=lambda d:np.unwrap(np.arctan2(d[:,0],d[:,2]))
        d=np.degrees(angle(bend)-angle(toe))
        print(clip,s,len(t),'knee relative to foot in degrees %.2f..%.2f max step %.2f'%(min(d),max(d),abs(np.diff(d)).max()))
        assert np.isfinite(d).all() and len(t)>1
