"""Check the panel against the reloaded skin at each of its eleven sections."""
from stage import *
import csv
s=Stage()
fabric=s.labels=='Loin'
legs=np.isin(s.labels,['Skin','Lining','HipCord.R','Panel.L','Edging.L'])&(s.v[:,1]<1.04)
legs&=np.array([not n[4:].startswith(('Forearm','Finger','Hand','UpperArm')) for n in s.own])
faces=s.f[legs[s.f].all(1)]
assert fabric.sum()==198 and len(faces)>1000
with (A/'drape.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['clip','frame','delta','maxseg','hemZ','return']+[f'gap{i}' for i in range(11)])
    for name in s.clips:
        s.load(name)
        last=None
        for i in range(len(s.t)):
            v=s.pose(i)
            grid=v[fabric].reshape(2,11,9,3)
            gap=Tree(v,faces).near(grid.reshape(-1,3),1.)[0].reshape(2,11,9).min((0,2))
            row=grid.mean((0,2))
            delta=0 if last is None else np.linalg.norm(row-last,axis=1).max()
            end=row[-1]-row[6]
            angle=np.degrees(np.arctan2(abs(end[1]),-end[2]))
            w.writerow([name,i,round(delta*1000,2),round(np.linalg.norm(np.diff(row,axis=0),axis=1).max()*1000,2),
                        round(grid[:,-1,:,2].min()*1000,2),round(angle,2),*np.round(gap*1000,2)])
            last=row
