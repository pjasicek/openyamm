"""Recheck the shared scanner's arm alerts against triangles, including small trim on the torso."""
from stage import *
from scipy.spatial import cKDTree
import csv
s=Stage()
torso=np.isin(s.own,['B_Pelvis','B_Spine','B_Spine1'])
triangles=s.f[torso[s.f].all(1)]
arms={k:np.char.startswith(s.own,'B_'+k+'_UpperArm')|np.char.startswith(s.own,'B_'+k+'_Forearm')|
      (s.own=='B_'+k+'_Hand') for k in 'RL'}
with (A/'proximity.csv').open('w') as log:
    w=csv.writer(log)
    w.writerow(['clip','frame','side','arm','nearest centre','projected depth mm','nearest face','true distance mm'])
    for clip in s.clips:
        s.load(clip)
        for i in range(len(s.t)):
            v=s.pose(i)
            tree=Tree(v,triangles)
            cen=v[triangles].mean(1)
            near=cKDTree(cen)
            axis=cKDTree(np.linspace(s.point('B_Pelvis',i),s.point('B_Spine1',i),9))
            n=tree.fn.copy()
            n*=np.sign(((cen-axis.data[axis.query(cen)[1]])*n).sum(1))[:,None]
            for k,arm in arms.items():
                a=s.point('B_'+k+'_UpperArm',i)
                b=s.point('B_'+k+'_Forearm',i)
                idx=np.where(arm&(((v-a)@un(b-a))>.09))[0]
                d,j=near.query(v[idx])
                depth=((cen[j]-v[idx])*n[j]).sum(1)
                flag=(d<.12)&(depth>.004)
                distance,t,*_=tree.near(v[idx[flag]])
                for m,y,f,x in zip(idx[flag],j[flag],t,distance):
                    projected=(cen[y]-v[m])@n[y]
                    assert x>=0
                    w.writerow([clip,i,k,s.labels[m],s.labels[triangles[y,0]],round(projected*1000,3),
                                s.labels[triangles[f,0]],round(float(x)*1000,3)])
