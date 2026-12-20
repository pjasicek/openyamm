"""Fit cloth to the animated skeleton. Only the legs and pelvis enter the skirt solve."""
from bind import *

def dress(role,t,x,r,add,down,grip):
    run=role=='Jog';gait=role in ('Jog','Walk2')
    fall=role=='Death'
    root=x['Pelvis'];base=r['Pelvis'] if fall else I
    for j in range(2):
        add('Veil'+str(j),blend(r['Spine3'],r['Head'],.12-.06*j))
        # Drops clear the forward thigh. Their two controls share the belt attachment.
        k='Cord'+str(j)
        motion=r['Spine1']
        tip=x['Spine1']+motion@(H[k]-H['Spine1'])
        drive=max(0,(root-x['R Calf'])[1])
        if run:drive+=130*ease((drive-240)/110)
        if fall:drive=max(0,(r['Pelvis'].T@(root-x['R Calf']))[1])+160*down+200*sin(pi*down)
        if gait or fall:tip+=motion@np.array([-26,-.52*drive,0])*(.12 if j==0 else 1)
        if fall:
            # When the torso folds, carry the drops over the skirt instead of into the thigh.
            bend=ease((-base[:,1]@motion[:,2]-.07)/.42)
            tip+=base@np.array([-92.,-126.,127.])*bend*(.25 if j==0 else 1)
        if role=='Hit':
            tip+=np.array([-18,-144,20])*max(ease((x['Spine2']-root)[1]/104),ease(-motion[1,2]/.38))*(.18 if j==0 else 1)
        add(k,motion,tip)
    if fall:
        avg=.5*(x['L Foot']+x['R Foot'])-root
        base=blend(base,swing(-base[:,2],avg)@base,down)
    feet=np.stack([base.T@(x[s+' Foot']-root) for s in 'LR'])
    knees=np.stack([base.T@(x[s+' Calf']-root) for s in 'LR'])
    for j in range(8):
        a=j*pi/4
        u=sin(a);v=-cos(a)
        for l in range(3):
            k=f'Skirt{j}.{l}'
            pos=H[k]-H['Pelvis']
            dx=dy=dz=0
            if gait or fall:
                targets=(knees,knees,feet)[l]
                front=max(0,-targets[:,1].min())
                back=max(0,targets[:,1].max())
                amount=(.19,1,1)[l]
                if v<-.1:dy=-amount*max(0,front-(10 if l==1 else -18))*abs(v)**.3
                if v>.1:dy=amount*max(0,back-(19 if l==1 else 67))*abs(v)**.3
                if abs(v)<.1:dy=amount*.48*targets[0 if u>0 else 1,1]
                dz=(0,.34,1)[l]*(935-root[2]+(20 if run else 5)) if gait else 0
                if gait:
                    if l==1:
                        dz=max(dz,(targets[:,2].max()+387)*(.88-.15*v))
                        if v<-.1:
                            dy=-max(0,front-67,-.47*feet[:,1].min()+.53*front-102)*abs(v)**.23
                    if l==0:dz=max(dz,targets[:,2].max()+86)
                dx=-root[0]*(.1,.55,.95)[l]
                if run:
                    if l==0:
                        dx+=u*max(0,front-260)*.18
                        dy+=min(0,200-front)*.88*max(0,-v)**.4
                    if l==1:
                        if v>0:dy+=.64*max(0,feet[:,1].max()-back-40)*v
                    if l==2:
                        dy+=min(0,.37*knees[:,1].min()-dy)*max(0,-v)
                        dz+=max(0,front-225)*.86*max(0,-v)
                if fall:
                    dy-=max(0,-v)**.4*max(0,-feet[:,1].min()-60)*(0,.6,.87)[l]
                    flat=(.11,.47 if v>0 else .35,.782 if v>0 else .39)[l]
                    dy=dy*(1-down)+down*(-pos[1]*flat)
                    if l==2:
                        dy+=down*max(0,-v)*-44
                        dy+=v*110*sin(pi*down)
                    if l==1:dy+=v*280*sin(pi*down)-max(0,-v)**.35*down*max(0,front-1)
                    if l==0:dy-=max(0,-v)**.35*down*max(0,front-25)*.41
                    if l==1:dy+=min(v,0)*45*down
                    if l==2:dy+=v*64*sin(pi*down)
                    dz=(0,.44,1)[l]*max(0,940-root[2])*min(1,1.35*(1-down))
                    dz+=down*(0,0,81)[l]
                    dx+=u*max(0,np.max(np.abs(knees[:,0]))-115)*(.32,.93,.35)[l]
                    dx+=u*down*(6,30,42)[l]
            else:
                dz=(935-root[2])*(0,.35,1)[l]
                if role=='Hit':
                    dy=-max(0,-knees[:,1].min()-44)*(.33,.90,.38)[l]*max(0,-v)**.4
            add(k,base,root+base@(pos+[dx,dy,dz]))
    # Take up the lining over the knee while the outer layer carries the flute profile.
    for j in (0,1,7):
        a=j*pi/4
        shift=np.array([sin(a)*14,-(22 if j else 19),0]) if gait else 0
        if fall:shift=base@np.array([22*sin(a),-16.,0])*down
        add(f'Lining{j}',base,x[f'Skirt{j}.1']+shift)
    for h,(side,s) in enumerate(sides):
        d=side+' ';origin=x[d+'Forearm']
        axis=unit(x[d+'Hand']-origin)
        # Carry the opening around the forearm. Its lower edge drops vertically from the forearm.
        gravity=np.array([s*(55 if not run else 102),99,-462.])
        gravity[0]+=s*102*grip[h]
        gravity[0]+=s*max(0,(297-abs(origin[0]))*1.43)
        gravity+=max(0,-axis[2])*.34*(axis*445-gravity)
        hang=ease((axis[1]-.13)/.24)*ease((-axis[2]-.5)/.37)
        gravity+=hang*np.array([-s*24.,31.,-74.])
        if axis[2]>.25:gravity+=(axis[2]-.25)*np.array([s*343,65,215])
        if gait:
            back=ease((axis[1]+.24)/.42)
            gravity[1]+=back*(48 if run else 18)
            gravity[2]-=49*back
            gravity[0]+=back*(375*axis[0]-gravity[0])*.65
            if run:gravity[0]+=s*max(0.,345-abs(origin[0]))*1.15
        if role=='Hit':gravity[1]+=max(0.,axis[2]) * 90
        if role in ('Standing','Hit','Fidget','Death'):
            gravity[2]-=67*(1-grip[h])*ease((-axis[2]-.65)/.25)*ease((.04-axis[1])/.23)
        gravity[2]=max(gravity[2],100-origin[2]-axis[2]*92)
        if down:
            gravity=gravity*(1-down)+down*np.array([s*105,-290.,-4.])
        # Rotation minimizing transverse basis, eased towards the low side of the opening.
        R=swing(-Z,axis)
        guide=gravity-axis*(gravity@axis)
        upper=unit(origin-x[d+'UpperArm'])
        flex=ease((.8-upper@axis)/1.1)
        # Avoid rolling the hem through the wrist when the forearm passes vertical.
        lateral,back,_=R.T@guide
        if role in ('Hit','Fidget','Death'):
            sign=1 if role=='Fidget' else -1
            opening=ease((.39-axis[1])/.38)*(1-down)
            bias=s*sign*opening*max(0.,148-abs(back)*.45)
            lateral+=bias
            gravity+=R[:,0]*bias*.42
        low=unit(R@np.array([-lateral-18*s,74.*hang-back,0]))
        # Carry the opening around the hand as the arm leaves and returns to hanging.
        f=t*roles[role]
        angle=None
        if role=='Hit':
            if f<3:
                angle=18-59*f
                if f==1:
                    angle=-30 if s==1 else -18
                    gravity[0]-=23 if s==1 else -39
            elif f>23:angle=18-(49 if s==1 else 37)*(26-f)
        elif fall:
            if f<4:angle=22-(44 if s==1 else 36)*f
            elif s==1 and f<19:
                angle=np.degrees(np.arctan2(-low@R[:,0],low@R[:,1]))
                angle=max(-159,angle if angle<0 else angle-360)
            if s==1 and f<6:gravity[0]+=8*sin(pi*f/6)
        elif role=='Fidget' and f>88:angle=20+38*(91-f)
        if angle is not None:low=rot(axis,-s*angle)@R[:,1]
        wide=s*np.cross(axis,low)
        R=np.stack([wide*s,low,-axis],1)
        # Ease from the deltoid through the two elbow supports, then seat the return around the arm.
        mid=unit(upper+axis)
        B=swing(axis,mid)@R
        B=B@swing(np.array([s*22,0,-55]),-Z)
        turn=blend(r[d+'UpperArm'],B,.54+.29*flex)
        mid_shift=flex*mid
        anchor=origin+(axis-upper)*flex*10+mid_shift*7
        add(d+'Bend',turn,origin-9*upper*flex+mid_shift*3)
        add(d+'XhalfForearm',B,anchor)
        for k,rail,z in [('Return',sec['bell'][9],16),('Inner',range(sec['forearm'],sec['forearm']+14),34),('Round',range(sec['forearm']+14,sec['forearm']+28),76)]:
            center=V[side_ids(rail,s)].mean(0)
            seat=R@swing(np.array([s*9,8,-40]),-Z)
            quat=blend(seat,r[d+'Forearm'],{'Round':.6,'Inner':.25,'Return':.04}[k])
            add(d+k,quat,origin+axis*(z+(20 if k=='Round' else 24)*flex)+quat@(H[d+k]-center))
        # A long fold closes over the lining at rest and opens as the arm rises.
        tuck=1.
        if role=='Fidget':tuck=1-ease(grip[h]/.21)
        if role=='Standing' or role=='Fidget':gravity+=np.array([-55*s,-6,0])*tuck
        if role=='Hit' or fall:tuck=0
        # The right hem starts trailing as the wrist turns out, just before the arm rises.
        if role=='Hit' and f==1:gravity+=np.array([76,0,0] if s==1 else [-23,20,10])
        if role=='Hit' and f==2 and s==-1:gravity+=[0,-25,-35]
        if fall:gravity-=16*low*ease((f-7)/4)*ease((21-f)/5)
        flip=np.diag([s,1,1])
        transport=R@flip@cuff_basis.T@flip
        for k,c in zip(['Sleeve1','Sleeve2','BellFront','BellSide'],cage):
            k=d+k
            delta=(wide*c[0]+gravity*c[1])*tuck+(gravity-540*axis)*c[2]
            if role=='Hit' and f==2 and s==-1:delta+=50*X*c[1]
            delta-=transport@flip@(np.r_[1,c]@cuff_shift)
            # Keep the inner crook clear of the upper arm in tight bends.
            inset=ease((.46-upper@axis)/1.07)
            delta+=axis*(64*inset)+low*(2*grip[h])
            delta+=np.array([s*20.,0.,-16.])*grip[h]
            add(k,transport,origin+delta+transport@(H[k]-H[d+'Forearm']))
