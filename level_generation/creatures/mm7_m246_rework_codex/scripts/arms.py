"""Keep the five-finger grip together while routing both arms past the cuirass, hip panels and folded legs."""
from common import *
from gait import aim
def envelope(t,a,b,c,d):
    f=np.clip((t-a)/(b-a),0,1)*np.clip((d-t)/(d-c),0,1)
    return f*f*(3-2*f)
def adjust(clip,t,w,m,ix):
    def chain(i):
        result=[i]
        for j in result:
            result.extend(m.glb.json['nodes'][j].get('children',[]))
        return result
    def rotate(i,rotation):
        ids=chain(i);origin=w[:,i,:3,3].copy()
        w[:,:,:3,3][:,ids]=origin[:,None]+np.einsum('tij,tkj->tki',rotation,w[:,:,:3,3][:,ids]-origin[:,None])
        w[:,ids,:3,:3]=rotation[:,None]@w[:,ids,:3,:3]
    def swing_arm(side,offset):
        i=ix[f'B_{side}_UpperArm'];h=ix[f'B_{side}_Hand'];vec=w[:,h,:3,3]-w[:,i,:3,3]
        rotate(i,aim(vec,vec+offset))
    # The native glove beside the hip needs lateral clearance from its independently skinned tassets.
    lateral=unit(w[:,ix['B_L_UpperArm'],:3,3]-w[:,ix['B_R_UpperArm'],:3,3])
    if clip!='Dead':
        weight=np.ones(len(t)) if clip!='Death' else 1-envelope(t,.26,.54,3.,4.)
        swing_arm('L',lateral*(.088*weight[:,None]))
    if clip=='Attack':
        f=envelope(t,1.14,1.25,1.36,1.57)
        swing_arm('R',np.array([.055,.0,.10])*f[:,None])
    if clip in ('Running','Fidget'):
        swing_arm('R',-.082*lateral)
    if clip=='Death':
        f=envelope(t,.49,.82,1.12,1.48)
        early=envelope(t,-.12,.02,.22,.46)
        swing_arm('R',np.array([-.31,.11,0])*f[:,None]-lateral*(.08*early[:,None]))
        # Carry the blade through free space outside the shoulder on the fall, returning to the held corpse pose.
        hand=ix['B_R_Hand'];s=ix['Sword'];current=unit(w[:,s,:3,1])
        target=unit(np.column_stack((-.85*np.ones(len(t)),.28*np.ones(len(t)),np.interp(t,[.64,.86,1.1,1.33],[.4,.15,-.6,-.95]))))
        rot=R.from_matrix(aim(current,target))
        rotate(hand,R.from_rotvec(rot.as_rotvec()*f[:,None]).as_matrix())
    # The distal thumb used to cross the 8 cm-high guard. Adduct the thumb across the front of the grip.
    sock=w[:,ix['Sword'],:3,:3]
    turn=R.from_euler('z',-61,degrees=True).as_matrix()
    rotate(ix['B_R_Finger0'],sock@turn@sock.transpose(0,2,1))
    return w
