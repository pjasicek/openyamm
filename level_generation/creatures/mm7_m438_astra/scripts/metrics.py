"""Summarise the frame traces from the exported GLBs. Fail on any pad/body contact or missing clip."""
from pathlib import Path
import numpy as np,sys,os
D=Path(__file__).resolve().parents[1]/'review'/os.environ.get('M438_REVIEW','stopB2')
if 'a3' in sys.argv:D=D/'a3'
def rows(key):return (D/(key+'.txt')).read_text().splitlines()
def trace(key):return [[np.fromstring(a.strip().replace('*',''),sep=' ') for a in line.split('|')] for line in rows(key) if line.lstrip()[:1].isdigit()]
energy=trace('attack_energy')
for j,name in enumerate('Pelvis Chest UpperArm Forearm Club'.split()):
    v=np.array([r[-2][j] for r in energy]); print(name,int(v.max()),'frame',v.argmax())
print('Min free shoulder-elbow height difference, min L forearm/hand clearance in cm',round(min((r[-1][2]-r[6][2])*100 for r in energy)),min(r[-1][0] for r in energy))
a=trace('arm_in_body')
print('arm_in_body samples',len(a),'max inside',max(r[-2][0] for r in a),'max depth',max(r[-2][1] for r in a))
print('contact samples',sum(int(r.split()[1]) for r in rows('contacts') if 'samples,' in r),'intersections',sum('deepest' in r for r in rows('contacts')))
print('head tests',sum(int(r.split()[1]) for r in rows('corner_overlap')))
assert len(a)==436 and not any(r[-2][0] for r in a)
assert not any('deepest' in r for r in rows('contacts'))
print('tip speed m/s',max(r[3][0] for r in energy))
highest={}
for r in rows('cloth_motion'):
    if r.startswith('== '):
        key=r.split()[2:4]
        highest[tuple(key)]=[0,0]
    elif r[:1].isdigit():
        x,y,*_=r.split('|');m=highest[tuple(key)]
        m[0]=max(m[0],float(x.split()[-1]));m[1]=max(m[1],int(y))
assert len(highest)==22
for k in list(highest)[::2]:print(k[0],'pants and knot max mm / reversal %',highest[k],highest[k[0],'Knot:'])
if D.name!='a3':
    for k in range(4):
        r=rows(f'coverage{k}')[1:]
        assert len(r)==11
        print('LOD',k,'keys hits holes',np.sum([[int(x) for x in line.split()[1:]] for line in r],axis=0))
