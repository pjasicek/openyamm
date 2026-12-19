"""Constrain the Lich fall to the ground. The arms keep the donor fling."""
from weights import *
def land(positions,rotations):
    knee_time=34
    last=54
    down=rotations[last,0]
    back=-down@Z
    hip0=positions[18,0,2]
    h=.431
    # Gravity during loss of support, then rotate over planted knees.
    speed=(hip0-h-.5*9.81*(16/60)**2)/(16/60)
    for f,(p,r) in enumerate(zip(positions,rotations)):
        if f<18:continue
        t=(f-18)/60
        a=smooth((f-18)/16)
        b=smooth((f-knee_time)/(last-knee_time))
        drop=hip0-speed*t-4.905*t*t if f<knee_time else mix(h,.156,b)
        p[:,2]+=drop-p[0,2]
        p[:]+=back*(.36*a*(1-b))
        for l,sign,side in hands:
            k='B_'+l+'_'
            A,B,C,D=[idx(k+n) for n in ('Thigh','Calf','Foot','Toe0')]
            boot=part('Heel','Sole')
            boot=boot[V[boot,0]*sign>0]
            orient=slerp(I,down@rot(X,-np.pi/2),a)
            heading=orient@rot(Z,sign*(.63+.13*sign)*b)
            r[C]=r[D]=heading@rot(X,2.88*smooth((f-18)/34))
            floor=max(.055,-((V[boot]-H[C])@r[C][2]).min())
            # Knee begins ahead of the pelvis and trails it after contact.
            leg=norm(H[A]-H[B])
            shin=norm(H[B]-H[C])
            old=unit(p[B]-p[A])
            angle=mix(-.11,1.365,b**.45)
            if f<knee_time:
                knee_dir=unit(mix(old,-Z-.11*back,a))
            else:
                knee_dir=unit(-Z*np.cos(angle)+back*np.sin(angle)+down@X*sign*.08*b)
            legids=np.unique(T[G=='Leg'])
            legids=legids[V[legids,0]*sign>0]
            below=part('Boot','Heel','Sole','Cuff')
            below=below[V[below,0]*sign>0]
            trail=unit(mix(unit(p[C]-p[B]),back+down@X*sign*.12,a)*[1,1,0])
            p[B]=p[A]+knee_dir*leg
            for _ in range(6):
                p[C]=p[B]+trail*np.sqrt(max(.001,shin**2-(floor-p[B,2])**2))
                p[C,2]=floor
                p[D]=p[C]+r[C]@(H[D]-H[C])
                for i,j in [(A,B),(B,C)]:
                    r[i]=aim(orient@(H[j]-H[i]),p[j]-p[i])@orient
                if f>=knee_time:
                    diff=.002-skin(p,r,legids)[:,2].min()
                    p[B,2]+=.82*diff
                    axis=unit((p[B]-p[A])*[1,1,0])
                    reach=np.sqrt(max(.0004,leg**2-(p[B,2]-p[A,2])**2))
                    p[B,:2]=p[A,:2]+axis[:2]*reach
                gap=skin(p,r,below)[:,2].min()
                floor+=np.clip(.001-gap,-.032,.032)
            # Catch the torso with the hands before it settles onto the cloak.
            upper,elbow,hand=[idx(k+n) for n in ('UpperArm','Forearm','Hand')]
            arm=[idx(k+n) for n in ('Hand','ForearmTwist')]+[idx('Socket_Palm_'+side)]
            arm.extend(idx(k+n+str(j)) for n in digits for j in (1,2,3))
            reach=smooth((f-39)/8)
            ids=part('Hand','Nail')
            ids=ids[V[ids,0]*sign>0]
            gap=skin(p,r,ids)[:,2].min()
            wanted=max(.004,mix(gap,.004,reach))
            for _ in range(5):
                vec=p[hand]-p[upper]
                next_z=np.clip(vec[2]+wanted-gap,-.91*norm(vec),norm(vec))
                target=unit(vec*[1,1,0])*np.sqrt(max(0,vec@vec-next_z**2))+Z*next_z
                rotation=aim(vec,target)
                for i in [upper,elbow,*arm]:
                    r[i]=rotation@r[i]
                    p[i]=p[upper]+rotation@(p[i]-p[upper])
                gap=skin(p,r,ids)[:,2].min()
            twist=idx(k+'UpperArmTwist')
            r[twist]=slerp(r[upper],r[elbow],.5)
            p[twist]=p[elbow]+r[twist]@(H[twist]-H[elbow])
