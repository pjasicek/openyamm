"""Print trace maxima with the frame indices. Run after the gates."""
from pathlib import Path
import numpy as np
from collections import defaultdict
from fk import PROJECT,FINAL
Q=PROJECT/('review/stop_b' if FINAL else 'review/stop_a')
def read(f): return (Q/(f+'.txt')).read_text().splitlines()
def rows(f):
    for line in read(f):
        words=line.split()
        if words and words[0].isdigit(): yield line.split('|')
peak={}
for r in rows('attack_energy'):
    f=int(r[0].split()[0])
    for key,v in zip(('pelvis','chest','upper','forearm','arrow'),map(float,r[-2].split())):
        peak[key]=max(peak.get(key,(0,0)),(v,f))
print('peak angular deg/s incl. retrieval, frame',peak)
groups=defaultdict(list)
for line in read('arm_in_body'):
    words=line.split()
    if len(words)==2 and words[1] in ('L','R'): label=line
    if words and words[0].isdigit():
        n,d=line.split('|')[-2].split()
        groups[label].append((float(d),int(words[0]),int(n)))
for label,values in groups.items():
    print(label,'signed max cm/frame/vertices',max(values),'flagged frames',sum(bool(x[2]) for x in values),'/',len(values))
cloth=defaultdict(list)
for line in read('cloth_motion'):
    if line.startswith('== '):
        name=' '.join(line.split()[2:4]).strip(':')
    elif line[:1].isdigit():
        cols=line.replace('|',' ').split()
        cloth[name].append(tuple(map(float,cols[1:5])))
for k,v in cloth.items(): print(k,'peak median p95 max reverse%',np.max(v,axis=0))
aim=np.loadtxt(Q/'aim.txt',skiprows=1)
assert len(aim)==54 and aim[33,2] and not aim[34,2]
print('visible',int(aim[:,2].sum()),'off 30 to 33',aim[30:34,3],'impact socket',aim[33,6:9])
print('max off last 100ms',aim[30:34,3].max())

speed={}
for line in read('arm_spin'):
    col=line.split('|')
    if not col[0][0].isdigit():
        label=tuple(col[0].split()[:2])
        continue
    for part,i in [('upper',1),('forearm',3),('hand',4)]:
        value=abs(float(col[i].split()[0]))
        speed[part]=max(speed.get(part,(0,)),(value,label,int(col[0].split()[0])))
print('max axial degrees in one frame',speed)
for first,last in [(21,33),(34,53)]:
    pack=[r for r in rows('attack_energy') if first<=int(r[0].split()[0])<=last]
    print('angular peaks degree/s and frame',first,last,[max((float(r[-2].split()[i]),int(r[0].split()[0])) for r in pack) for i in range(5)])
