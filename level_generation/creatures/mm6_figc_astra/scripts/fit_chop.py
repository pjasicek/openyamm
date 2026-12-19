"""Fit dwarf arm directions to a fixed-grip axe and the fighter's elbow hinge."""
from capture import *
# Each sample supplies a shoulder, the upper arm in chest space and the forearm in world space.
vals=[body(i) for i in range(91)]
B=np.stack([p.R[cx] for p,*rest in vals])
shoulders,top,low=[np.array([v[j] for v in vals]) for j in (1,2,3)]
from scipy.optimize import least_squares
def rot3(axis,v):return Rotation.from_rotvec(axis*np.radians(v)[:,None]).as_matrix()
def rotate(a,b):
    v=np.cross(a,b)
    return Rotation.from_rotvec(v*(np.arctan2(mag(v),dot(a,b))/np.maximum(1e-10,mag(v)))[:,None]).as_matrix()
xx,yy,zz=I
a0=unit(H['B_R_Forearm']-H['B_R_UpperArm'])
f0=H['B_R_Hand']-H['B_R_Forearm']
across=unit(H['B_R_Finger1']-H['B_R_Finger4'])
normal=unit(np.cross(across,H['B_R_Finger2']-H['B_R_Hand']))
u=ref['Axe'][np.argmin(ref['Axe'][:,0])]
tipoff=gripBasis.T@handR[1].T@(offset[1]+mount[1]@u)
knots=np.r_[0,12,22,32,39,42:58,60,65,68,72,76,80,85,90]
# Seed in degrees. Upper arm heading and elevation, haft yaw, pitch and roll,
# then two forearm angles in the axe frame. End knots pin the Standing joins.
key=PchipInterpolator([0,12,22,32,39,43,46,48,49,50,51,52,54,57,60,65,68,72,76,80,85,90],[
[-71,-75,-16,11,22,3,-19],
[-80,-56,-32,37,24,7,-24],
[-77,-32,-47,84,32,10,-16],
[-70,3,-25,119,30,9,0],
[-70,8,-20,125,27,8,2],
[-66,12,-16,124,27,8,2],
[-60,13,-12,110,24,9,-3],
[-53,11,-8,87,18,14,-6],
[-44,9,-7,68,13,16,-11],
[-33,5,-4,40,9,21,-15],
[-27,2,-1,8,6,26,-18],
[-24,-3,1,-5,6,26,-21],
[-24,-8,3,-12,5,21,-24],
[-24,-13,4,-12,5,18,-23],
[-24,-18,4,-11,5,16,-22],
[-27,-27,4,-8,5,15,-24],
[-30,-33,6,-6,5,14,-26],
[-35,-43,9,-4,5,12,-28],
[-46,-54,11,0,6,10,-30],
[-59,-64,5,5,12,8,-24],
[-68,-72,-10,10,20,4,-20],
[-71,-75,-16,11,22,3,-19],
])(knots)
L=CubicSpline(knots,np.eye(len(knots)),bc_type='clamped')(np.arange(91))
def maximum(x):return np.maximum(0,x)
def spillage(x,low,high):return maximum(x-high)-maximum(low-x)
i=np.arange(91)
T=slice(47,55)
def pose(a):
    ua,up,hy,hp,roll,bend,side=a.T
    Upper=mv(rot3(zz,ua)@rot3(xx,-up),-yy)
    M=rot3(zz,hy)@rot3(xx,-hp)@rot3(yy,roll)@chop
    F=mv(M@rot3(yy,-bend)@rot3(zz,side),xx)
    Q=M@gripBasis.T
    dev=np.degrees(np.arcsin(dot(F,mv(Q,across))))
    ext=np.degrees(np.arcsin(dot(F,mv(Q,normal))))
    arm=mv(B,Upper)
    lift=np.clip((Upper[:,2]*289+246)/242,0,1)
    twist=lift*lift*(3-2*lift)*55
    A=B@Rotation.from_rotvec(Upper*np.radians(twist)[:,None]).as_matrix()@rotate(a0,Upper)
    Hinge=rotate(mv(Q,unit(f0)),F)@Q
    t=np.clip((np.linalg.norm(Hinge-A,axis=(1,2))-1.6)/.6,0,1)
    elbow=shoulders+289*arm+(A-Hinge)[:,:,1]*(-40*t*t*(3-2*t))[:,None]
    wrist=elbow+mag(f0)*F
    tip=wrist+mv(M,tipoff)
    vel=.06*np.gradient(tip,axis=0)
    speed=mag(vel)
    edge,flat,shaft=mv(trans(M),vel).T

    hand=mag(np.diff(wrist,axis=0))*.06
    # Match the strike and recovery while limiting wrist travel and mail extension.
    target=np.array([1.3,1.9,2.7,3.8,5.5,8,10,13,16,21,26,19,12,5.6,3.2,2,1.3,1,.6])
    high=np.where((i>=45)&(i<=66),33.4,23.5)
    Fideal=low.copy()
    Fideal[46:77,0]*=.42
    r=np.r_[
      ((a-L@key)*[.105,.075,.05,.04,.05,.04,.055]).ravel(),spillage(a[48:57,0],-55,-16)*.5, maximum(-a[48:54,6]-38)*.17, maximum(-a[49:53,0]-43)*.45,
      (Upper[32:75]-top[32:75]).ravel()*1.8,(F[32:75]-Fideal[32:75]).ravel()*1.55,
      np.diff(a,n=2,axis=0).ravel()*.16,
      np.diff(elbow,n=2,axis=0).ravel()*.009,np.diff(tip,n=2,axis=0).ravel()*.007,
      np.diff(wrist,n=2,axis=0).ravel()*.007,
      spillage(dev,-16,high)*2,spillage(ext,-52,32)*1.5,
      maximum(np.abs(flat[T])-.16*edge[T])*4,flat[T]*.7,
      maximum(vel[51,2]+.83*speed[51])*4,maximum(abs(vel[T,0])-.24*speed[T])*4,
      maximum(vel[48:52,1]+.08*speed[48:52])*2,maximum(vel[52:55,1]-.11*speed[52:55])*2.4,
      maximum(vel[48:55,2]+.57*speed[48:55])*3,maximum(abs(shaft[51])-edge[51]+2),
      (speed[41:60]-target)*1.15,maximum(.4-np.diff(speed[40:52]))*6,maximum(.3+np.diff(speed[51:59]))*3,
      maximum(speed[50]+1-speed[51])*4,maximum(speed[52]+1-speed[51])*4,maximum(14.7-hand[49])*4,maximum(5.6-speed[54])*7,
      spillage(a[48:67,2],-16,16),spillage(a[67:76,2],-22,22),
      spillage(a[51,3],-3,10)*2,spillage(a[54:67,3],-26,-5),
      spillage(a[51:76,4],0,8)*.5,
      spillage(tip[53:67,0],-103,-37)*.12,spillage(tip[51,2],926,1120)*.05,maximum(vel[51:56,2]+1)*1.4,spillage(tip[54:67,2],475,765)*.08,
      spillage(tip[54:65,1],-1100,-860)*.09,
      spillage(tip[66:76,0],-175,-35)*.06,spillage(tip[51:53,0],-180,-50)*.07,
      maximum(elbow[50:67,0]+126)*.07,spillage(a[30:57,1],-50,5)*1.25,
      maximum(wrist[72:81,0]+np.array([155,181,224,246,261,274,282,285,290]))*.18,
      maximum(wrist[71:76,1]+np.array([435,419,389,357,305]))*.12,
      maximum(tip[53:55,1]+975)*.03,spillage(a[56:70,4],-3,6)*.5,
      maximum(np.sum(arm*F,axis=1)-.995)*15,
      np.diff(Hinge,axis=0,n=2).ravel()*1.25]
    return r

def controls(x):
    v=key.copy()
    v[3:-3]=x.reshape(-1,7)
    return v

if __name__=='__main__':
    result=least_squares(lambda x:pose(L@controls(x)),key[3:-3].ravel(),ftol=1.e-5,max_nfev=55)
    assert result.success, result.message
    np.savez(work/'s8/chop.npz',v=controls(result.x),knots=knots)
