"""Playback at four extreme yaw and pitch pairs on all living keys. Half the world turn on each node."""
from stage import *
import csv
s=Stage()
def turn(i,yaw,pitch):
    T=Rotation.from_euler('YX',[yaw,-pitch],degrees=True)
    U=Rotation.from_rotvec(.5*T.as_rotvec()).as_matrix()
    H=s.M[i].copy()
    a,b=[s.names.index(n) for n in ('B_Neck','B_Head')]
    def pivot(o):
        D=np.eye(4);D[:3,:3]=U;D[:3,3]=o-U@o
        return D
    L=pivot(s.B['B_Neck'][i,:3,3])
    H[a]=L@H[a]
    H[b]=L@pivot(s.B['B_Head'][i,:3,3])@H[b]
    return s.pose(i,H),H
from contact import gap,topo
seams={'chin':((s.own=='B_Head')&(s.labels=='Skin')),
       'hair':s.labels=='Hair','ring':np.isin(s.labels,['Collar','Necklace']),'cap':np.char.startswith(s.labels,'Cap')}
seams={k:topo(s.f,mask) for k,mask in seams.items()}
limits=[]
labels=[];cells=[];rows=[]
from scipy.spatial import cKDTree
face=s.own=='B_Head'
arm=np.array([any(k in n for k in ('Forearm','Finger','Hand')) for n in s.own])
nf=len(face)
mesh=np.vstack((s.f,s.props['ForearmBlade'][1]+nf,s.props['LeafShield'][1]+nf+len(s.props['ForearmBlade'][0])))
prop=mesh.max()+1-nf
headtop=topo(mesh,np.r_[face,np.zeros(prop,bool)])
if Production.name=='ready':
    from show import Studio
    studio=Studio()
targets={name:topo(mesh,np.r_[mask,np.full(prop,name=='gear')]) for name,mask in [('gear',arm&False),('arms',arm)]}
for k in s.clips:
    if k in ['Dead','Death']:continue
    s.load(k)
    if Production.name=='ready':studio.load(k)
    j=round(.5*len(s.t))
    if k=='Hit':j=7
    if k=='Cast':j=13
    if k=='Attack':j=10
    for yaw,pitch in [(-25,-12),(25,-12),(-25,12),(25,12)]:
        mins=[]
        tests=[]
        for i in range(len(s.t)):
            v,H=turn(i,yaw,pitch)
            q=np.vstack((v[arm],s.prop('ForearmBlade',i),s.prop('LeafShield',i)))
            a=cKDTree(q).query(v[face])[0].min()*1000
            mins.append(a)
            trees={}
            posed=np.vstack((v,q[arm.sum():]))
            tests.append([gap(posed,headtop,target,trees) for target in targets.values()])
            for part in ('chin','hair'):
                for adj in ('ring','cap'):
                    d,n=gap(v,seams[part],seams[adj],trees)
                    limits.append((k,yaw,pitch,i,part,adj,round(float(d),3),n))
            if i==j:
                at=s.point('B_Head',i)+[0,0,.065]
                if Production.name=='ready':
                    cells.append(studio.render(i,0,at=at,M=H,keep=['body'],size=.479,res=320,wh=1,ss=1))
                else:cells.append(s.pic(i,0,at=at,body=v,keep=[],size=.479,res=320,wh=1,ss=1))
                labels.append(f'{k}   {s.t[i]:.2f}   {yaw:+} / {pitch:+}')
        dist,crossing=np.asarray(tests).transpose(2,0,1)
        rows.append([k,yaw,pitch,len(mins),np.argmin(mins),round(min(mins),2),*dist.min(0).round(3),int(crossing.sum())])
board(cells,8,A/'look.png' if Production.name=='ready' else P/'work/tmp/13_look.png',labels)
with (A/'corners.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['clip','yaw','pitch','frames','closest frame','min head to arms and gear vertices mm','gear mm','arms mm','crossings'])
    w.writerows(rows)
with (A/'trim.csv').open('w') as f:
    w=csv.writer(f)
    w.writerow(['clip','yaw','pitch','frame','feature','trim','gap mm','crossings'])
    w.writerows(limits)
