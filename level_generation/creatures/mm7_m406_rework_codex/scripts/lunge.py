"""Translate the donor's lunge event into a recovering left-foot step on the stationary MM7 actor origin."""
from common import *
from scipy.interpolate import PchipInterpolator
# Source seconds. CLANSOLDIER Hattack1 keys lunge at .133 and damage at .320.
def curve(keys):
    return PchipInterpolator(*np.asarray(keys).T)
hip=curve([(0,0),(.133,-.055),(.32,.425),(.45,.46),(.63,.18),(.8,0)])
drop=curve([(0,0),(.133,-.035),(.34,-.13),(.46,-.135),(.66,-.04),(.8,0)])
step=curve([(0,0),(.095,0),(.325,.52),(.475,.52),(.75,0),(.8,0)])
lift=curve([(0,0),(.085,0),(.19,.16),(.32,0),(.475,0),(.60,.105),(.75,0),(.8,0)])
def apply(m,n,loc,w,t,turn):
    time=float(np.clip(t,0,.8))
    # Solve both legs in the donor knee planes. Anchor the rear toe while its heel rolls off.
    shift=np.array([0,float(drop(time)),float(hip(time))])
    i=n['Scene Root']; loc[i][0]+=shift
    start=w.copy(); w=m.world(loc)
    for side in ['L','R']:
        thigh,calf,foot,toe=[n['Bip01 '+side+' '+part] for part in ('Thigh','Calf','Foot','Toe0')]
        A,B,C=w[[thigh,calf,foot],:3,3]
        L1=np.linalg.norm(B-A); L2=np.linalg.norm(C-B)
        frot=start[foot,:3,:3]
        if side=='L':
            target=start[foot,:3,3]+[0,float(lift(time)),float(step(time))]
        else:
            rot=Rotation.from_rotvec([max(0.,float(hip(time)))*1.1,0,0]).as_matrix()
            target=start[toe,:3,3]+rot@(start[foot,:3,3]-start[toe,:3,3])
            frot=rot@frot
        direction=unit(target-A); dist=np.clip(np.linalg.norm(target-A),abs(L1-L2)+1e-5,L1+L2-.0001)
        knee=unit(B-A-direction*((B-A)@direction))
        forward=(L1**2-L2**2+dist**2)/(2*dist)
        bend=A+direction*forward+knee*np.sqrt(max(0,L1**2-forward**2))
        turn(w,loc,thigh,swing(B-A,bend-A)); w=m.world(loc)
        turn(w,loc,calf,swing(w[foot,:3,3]-w[calf,:3,3],A+direction*dist-w[calf,:3,3])); w=m.world(loc)
        loc[foot][1]=Rotation.from_matrix(w[calf,:3,:3].T@frot).as_quat()
        w=m.world(loc)
    return w
