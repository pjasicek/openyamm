"""Plant measured boot soles and solve the walking knees against their ankle targets."""
import numpy as np
from scipy.spatial.transform import Rotation as R
from arm_fit import unit,turn

def fit(world,rest,names,mesh,joints,phases,role):
    if role not in ('Walking','Jog','Running','Standing'):return
    xyz=mesh['positions']
    weighted=np.array([names[j] for j in joints])[mesh['joints']]
    goals={}
    pelvis=names.index('Hips')
    for full in ('Left','Right'):
        thigh,knee,ankle,toe=[names.index(full+s) for s in ('UpLeg','Leg','Foot','ToeBase')]
        take=(np.isin(weighted,[full+'Foot',full+'ToeBase'])*mesh['weights']).sum(1)>.3
        foot=xyz[take];foot=np.unique(np.round(foot[foot[:,1]<=foot[:,1].min()+.005],5),axis=0)
        fore=foot[foot[:,2]>=np.quantile(foot[:,2],.7)].mean(0)-foot[foot[:,2]<=np.quantile(foot[:,2],.3)].mean(0)
        yaw=-np.arctan2(fore[0],fore[2])
        peak=phases[np.argmax(world[:,ankle,1,3])]
        swing=np.maximum(0.,np.cos(2*np.pi*(phases-peak)))**1.5
        pitch=.10*np.sin(2*np.pi*(phases-peak))*swing if role!='Standing' else np.zeros(len(phases))
        delta=(R.from_rotvec(pitch[:,None]*[1,0,0])*R.from_rotvec([0,yaw,0])).as_matrix()
        if role=='Jog':
            # Preserve the donor's heel-to-toe rocker and align its travel in the horizontal plane.
            raw=world[:,ankle,:3,:3]@rest[ankle,:3,:3].T
            raw=R.from_rotvec(.65*R.from_matrix(raw).as_rotvec()).as_matrix()
            front=raw@fore
            delta=R.from_rotvec(np.arctan2(-front[:,0],front[:,2])[:,None]*[0,1,0]).as_matrix()@raw
        target=world[:,ankle,:3,3].copy()
        if role=='Walking':
            minheight=((delta@(foot-rest[ankle,:3,3]).T)[:,1,:]).min(1)
            target[:,1]=.098*swing-minheight
            mid=np.mean(target[:,2]);target[:,2]=mid+(target[:,2]-mid)*(1.08)
        goals[full]=(thigh,knee,ankle,toe,target,delta,swing)
    if role=='Walking':
        corrections=[]
        for thigh,knee,ankle,toe,target,delta,swing in goals.values():
            d=target-world[:,thigh,:3,3]; a=np.linalg.norm(rest[thigh,:3,3]-rest[knee,:3,3]); b=np.linalg.norm(rest[ankle,:3,3]-rest[knee,:3,3])
            bend=np.radians(13+36*swing);length2=a*a+b*b+2*a*b*np.cos(bend)
            h=np.sqrt(np.maximum(.001,length2-d[:,0]**2-d[:,2]**2))
            corrections.append(target[:,1]+h-world[:,thigh,1,3])
        correction=np.maximum(np.minimum(corrections[0],corrections[1]),.576-world[:,pelvis,1,3])
        for i,n in enumerate(names):
            if n not in ('Scene Root','Cleric','Cleric_Rig'):world[:,i,1,3]+=correction
    for full,(thigh,knee,ankle,toe,target,delta,swing) in goals.items():
        if role=='Walking':
            start=world[:,thigh,:3,3];oldk=world[:,knee,:3,3].copy()
            a=np.linalg.norm(rest[knee,:3,3]-rest[thigh,:3,3]);b=np.linalg.norm(rest[ankle,:3,3]-rest[knee,:3,3])
            d=target-start;axis=unit(d);length=np.linalg.norm(d,axis=1).clip(abs(a-b)+1e-6,a+b-1e-6)
            along=(a*a-b*b+length*length)/(2*length)
            # The kneecap follows the sagittal plane; both knees point toward the direction of travel.
            pole=np.tile([0.,0.,1.],(len(phases),1));pole=unit(pole-axis*np.sum(axis*pole,axis=1)[:,None])
            kn=start+axis*along[:,None]+pole*np.sqrt(np.maximum(0.,a*a-along*along))[:,None]
            oldankle=world[:,ankle,:3,3].copy()
            world[:,thigh,:3,:3]=turn(unit(oldk-start),unit(kn-start))@world[:,thigh,:3,:3]
            world[:,knee,:3,:3]=turn(unit(oldankle-oldk),unit(target-kn))@world[:,knee,:3,:3]
            world[:,knee,:3,3]=kn;world[:,ankle,:3,3]=target
        else:target=world[:,ankle,:3,3]
        world[:,ankle,:3,:3]=delta@rest[ankle,:3,:3]
        world[:,toe,:3,:3]=delta@rest[toe,:3,:3]
        world[:,toe,:3,3]=target+delta@(rest[toe,:3,3]-rest[ankle,:3,3])
