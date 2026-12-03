"""Fit each arm in its measured elbow plane, then distribute axial rotation along the forearm."""
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation as R

def unit(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-10)

def turn(a,b):
    cross=np.cross(a,b)
    return R.from_rotvec(unit(cross)*np.arctan2(np.linalg.norm(cross,axis=-1),np.sum(a*b,axis=-1))[...,None]).as_matrix()

def smooth(matrix,sigma):
    q=R.from_matrix(matrix).as_quat()
    q*=np.r_[1,np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))][:,None]
    return R.from_quat(gaussian_filter1d(q,sigma,axis=0,mode='nearest')).as_matrix()

def twist(relative,axis):
    q=R.from_matrix(relative).as_quat()
    angle=2*np.arctan2(q[:,:3]@axis,q[:,3])
    return (angle+np.pi)%(2*np.pi)-np.pi

def fit(world,rest,names,old_standing,native_ref,role,phases):
    rot=world[:,:,:3,:3]
    for full,side in [('Left','L'),('Right','R')]:
        si,ui,fi,hi=[names.index(full+n) for n in ('Shoulder','Arm','ForeArm','Hand')]
        targets=world[:,hi].copy()
        children=[i for i,n in enumerate(names) if n.startswith('Bip01 '+side+' ') and
                  any(d in n for d in ('Thumb','Index','Middle','Ring','Pinky'))]
        children += [names.index(n) for n in (('Staff','Socket_Staff_Head') if side=='L' else ('Socket_Palm_R',))]
        u0=rest[fi,:3,3]-rest[ui,:3,3]; f0=rest[hi,:3,3]-rest[fi,:3,3]
        ul=unit(rest[ui,:3,:3].T@u0); fl=unit(rest[fi,:3,:3].T@f0)
        ub=old_standing[fi,:3,3]-old_standing[ui,:3,3]; fb=old_standing[hi,:3,3]-old_standing[fi,:3,3]
        hinge_local=(old_standing[ui,:3,:3]@native_ref[ui]).T@unit(np.cross(ub,fb))
        rot[:,si]=smooth(rot[:,si],1.3)
        u=(smooth(rot[:,ui],3.8 if role=='Jog' else 1.8)@ul)
        observed=(smooth(rot[:,fi],2.0)@fl)
        neutral=rot[:,si]@rest[si,:3,:3].T@rest[ui,:3,:3]
        arm=turn(neutral@ul,u)@neutral
        h=arm@hinge_local; actual=unit(np.cross(u,observed))
        signed=np.arctan2(np.sum(u*np.cross(h,actual),axis=1),np.sum(h*actual,axis=1))
        # Near-straight elbows have a poorly determined normal. Bound twist before fitting the hinge.
        signed=gaussian_filter1d(signed.clip(-.92,.92),4.4 if role=='Jog' else 2.2,mode='nearest')
        arm=R.from_rotvec(u*signed[:,None]).as_matrix()@arm
        h=unit(arm@hinge_local)
        bend=np.arccos(np.clip(np.sum(u*observed,axis=1),-1,1)).clip(.105,2.50)
        v=R.from_rotvec(h*bend[:,None]).apply(u)
        elbow=world[:,ui,:3,3]+u*np.linalg.norm(u0)
        wrist=elbow+v*np.linalg.norm(f0)
        if side=='R' and role in ('Death','Dead'):
            # Aim the reach at the reviewed wrist placement so the falling body settles on its trunk.
            goal=targets[:,:3,3].copy()
            if side=='R':goal[:,1]+=.035*(phases if role=='Death' else 1.)
            sh=world[:,ui,:3,3]
            correction=R.from_matrix(turn(unit(wrist-sh),unit(goal-sh))).as_rotvec()
            settle=np.ones(len(phases)) if role=='Dead' else np.clip((phases-.68)/.27,0,1)
            settle=settle*settle*(3-2*settle)
            adjustment=R.from_rotvec(correction*settle[:,None]*.63).as_matrix()
            arm=adjustment@arm;elbow=sh+(adjustment@(elbow-sh)[:,:,None]).squeeze(2)
            wrist=sh+(adjustment@(wrist-sh)[:,:,None]).squeeze(2);v=(adjustment@v[:,:,None]).squeeze(2)
        if side=='R' and role in ('Death','Dead'):
            delta=twist(neutral.transpose(0,2,1)@arm,ul)
            shoulder=world[:,ui,:3,3]
            axis=unit(elbow-shoulder)
            untwist=R.from_rotvec(axis*(delta.clip(-.96,.96)-delta)[:,None]).as_matrix()
            arm=untwist@arm;v=(untwist@v[:,:,None]).squeeze(2)
            wrist=elbow+(untwist@(wrist-elbow)[:,:,None]).squeeze(2)
        fore=arm@rest[ui,:3,:3].T@rest[fi,:3,:3]
        fore=turn(fore@fl,v)@fore
        hand=smooth(rot[:,hi],2.1)
        if side=='L' and role=='Death':
            # Turn the projecting ankh past the ribs during the turn onto the front.
            lead=.65*np.exp(-((phases-.711)/.072)**2)
            hand=R.from_rotvec(lead[:,None]*[0,1,0]).as_matrix()@hand
        if side=='R' and role=='Walking':
            normal=hand@(rest[hi,:3,:3].T@np.array([1.,0,0]))
            goal=world[:,names.index('RightUpLeg'),:3,3]-wrist;goal[:,1]=0
            desired=turn(normal,unit(goal))
            hand=R.from_rotvec(.85*R.from_matrix(desired).as_rotvec()).as_matrix()@hand
        neutral=fore@rest[fi,:3,:3].T@rest[hi,:3,:3]
        rel=neutral.transpose(0,2,1)@hand
        axis=unit(rest[hi,:3,:3].T@f0)
        axial=gaussian_filter1d(twist(rel,axis).clip(-1.35,1.35),1.8,mode='nearest')
        fore=R.from_rotvec(v*axial[:,None]).as_matrix()@fore
        neutral=fore@rest[fi,:3,:3].T@rest[hi,:3,:3]
        rel=neutral.transpose(0,2,1)@hand
        fingers=[names.index('Bip01 '+side+' '+d) for d in ('Thumb','Index','Middle','Ring','Pinky')]
        line=unit(rest[hi,:3,:3].T@(rest[fingers,:3,3].mean(0)-rest[hi,:3,3]))
        angle=twist(rel,line)
        sw=R.from_matrix(rel@R.from_rotvec(-line*angle[:,None]).as_matrix()).as_rotvec()
        sw*=np.minimum(1.,1.05/np.maximum(np.linalg.norm(sw,axis=1),1e-8))[:,None]
        hand=neutral@(R.from_rotvec(sw)*R.from_rotvec(line*angle.clip(-.64,.64)[:,None])).as_matrix()
        rot[:,ui]=arm;rot[:,fi]=fore;rot[:,hi]=hand
        world[:,fi,:3,3]=elbow;world[:,hi,:3,3]=wrist
        delta=world[:,hi]@np.linalg.inv(targets)
        for i in children:world[:,i]=delta@world[:,i]
