"""Hand coordinates in the guard's frame. The knuckle line follows the leather grip."""
from bind import *
guard=np.array([193.,-78.,1004.])
blade=unit(np.array([-.128,-.579,.849]))
lateral=unit(np.cross(blade,[0,1,0]))
palm_axis=unit(H['L Pinky1']-H['L Index1'])
long_axis=unit(H['L Middle1']-H['L Hand'])
back=unit(np.cross(long_axis,palm_axis))
palm=np.array([palm_axis,back,np.cross(palm_axis,back)])
def fit(theta,depth,offset,height):
    reach=rot(blade*np.radians(theta))@lateral
    dorsal=np.cross(reach,-blade)
    turn=np.stack([-blade,dorsal,reach],axis=1)@palm
    wrist=guard+offset*dorsal-depth*reach+height*blade
    return wrist,turn
