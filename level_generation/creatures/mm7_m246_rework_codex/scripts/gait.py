"""Fit donor knee planes to a MM7 boot trajectory with a fixed loaded stance and the bound travel per cycle."""
from common import *
from scipy.ndimage import gaussian_filter1d
GAITS={'Walking':(1.748,.50,.092,.225),'Jog':(2.3131,.365,.155,.13),'Sprint':(3.7404,.26,.216,.12),'Running':(1.80,.39,.148,.23)}
def aim(a,b):
    a=unit(a);b=unit(b);cross=np.cross(a,b)
    return R.from_rotvec(unit(cross)*np.arctan2(np.linalg.norm(cross,axis=-1),np.sum(a*b,axis=-1))[:,None]).as_matrix()
def gait(clip,times,w,old,ix,donor,dn):
    stride,duty,lift,offset=GAITS[clip];ph=times/times[-1]
    rest=old.world({});pel=ix['B_Pelvis'];v=old.primitives[0];target={};maximum=np.full(len(ph),np.inf)
    donor_clip='Walk' if clip=='Walking' else 'Run'
    donor_end=donor.clip_times(donor_clip)[-1]
    # Sample the original poles in the donor's step cycle and interpolate onto the approved cycle times.
    smooth_ph=np.linspace(0,1,65);dw=np.array([donor.world(donor.sample(donor_clip,t*donor_end)) for t in smooth_ph])
    body_shift=w[:,pel,:3,3]-rest[pel,:3,3]
    for side in 'LR':
        u,k,f,toe=[ix['B_'+side+'_'+n] for n in ('Thigh','Calf','Foot','Toe0')]
        phase=(ph-offset-(.5 if side=='R' else 0))%1; swing=np.clip((phase-duty)/(1-duty),0,1)
        ramp=swing**3*(10+swing*(-15+6*swing))
        # Match backward velocity and zero acceleration on both sides of the stance boundary.
        forward=stride*(duty/2-phase)
        transit=stride*duty*(ramp-.5)-stride*(1-duty)*(swing*np.exp(-(swing/.093)**2)+(swing-1)*np.exp(-((swing-1)/.093)**2))
        ankle=np.broadcast_to(rest[f,:3,3],(len(ph),3)).copy()
        ankle[:,0]=np.sign(ankle[0,0])*(.122 if clip=='Walking' else .133)
        ankle[:,2]=.061+np.where(phase<=duty,forward,transit)
        lift_shape=np.sin(np.pi*swing)**2
        pitch=.34*np.sin(2*np.pi*swing)*lift_shape
        rot=R.from_rotvec(np.c_[pitch,np.zeros((len(ph),2))]).as_matrix()
        ids=np.array(old.joints)[v['joints']];foot=(v['weights']*np.isin(ids,[f,toe])).sum(1)>.55
        footco=v['positions'][foot]-rest[f,:3,3]
        ankle[:,1]=-(rot[:,1,:]@footco.T).min(1)+lift*lift_shape
        thigh=w[:,u,:3,3];upper=np.linalg.norm(rest[k,:3,3]-rest[u,:3,3]);lower=np.linalg.norm(rest[f,:3,3]-rest[k,:3,3])
        limit=(upper+lower)*.983
        max_rel=np.sqrt(np.maximum(.001,limit**2-np.sum((ankle[:,[0,2]]-thigh[:,[0,2]])**2,axis=1)))
        maximum=np.minimum(maximum,ankle[:,1]+max_rel-thigh[:,1])
        a,b,c=[dn['Bip01 '+side+' '+n] for n in ('Thigh','Calf','Foot')]
        axis=unit(dw[:,c,:3,3]-dw[:,a,:3,3]);pole=dw[:,b,:3,3]-dw[:,a,:3,3];pole=unit(pole-axis*(axis*pole).sum(1)[:,None])
        pole=np.column_stack([np.interp(ph,smooth_ph,q) for q in pole.T])
        target[side]=(u,k,f,toe,ankle,rot,upper,lower,pole)
    # A periodic low-pass of the reach envelope keeps the pelvis smooth during the transfer between feet.
    grid=np.linspace(0,1,481)[:-1];needed=np.minimum(np.interp(grid,ph,maximum),0)
    env=gaussian_filter1d(needed,12,mode='wrap');env-=max(0,(env-needed).max())+.002
    shift=np.interp(ph,np.r_[grid,1],np.r_[env,env[0]])
    for i in old.joints:w[:,i,1,3]+=shift
    for side,(u,k,f,toe,ankle,rot,upper,lower,pole) in target.items():
        thigh=w[:,u,:3,3].copy();knee=w[:,k,:3,3].copy();foot=w[:,f,:3,3].copy()
        ray=unit(ankle-thigh);distance=np.linalg.norm(ankle-thigh,axis=1)
        along=(upper**2+distance**2-lower**2)/(2*distance)
        source=unit(knee-thigh-ray*np.sum(ray*(knee-thigh),axis=1)[:,None])
        pole=unit(.34*source+.66*pole);pole=unit(pole-ray*np.sum(ray*pole,axis=1)[:,None])
        solved=thigh+ray*along[:,None]+pole*np.sqrt(np.maximum(0,upper**2-along**2))[:,None]
        w[:,u,:3,:3]=aim(knee-thigh,solved-thigh)@w[:,u,:3,:3]
        w[:,k,:3,:3]=aim(foot-knee,ankle-solved)@w[:,k,:3,:3]
        w[:,k,:3,3]=solved;w[:,f,:3,3]=ankle;w[:,f,:3,:3]=rot@rest[f,:3,:3]
        w[:,toe,:3,:3]=rot@rest[toe,:3,:3];w[:,toe,:3,3]=ankle+rot@(rest[toe,:3,3]-rest[f,:3,3])
    return w
