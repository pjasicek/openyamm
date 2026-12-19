"""Fit civilian source trajectories to the villager in millimetres."""
from bind import *

sole=[np.array([i for i in parts('Shoe','Sole') if (V[i,0]<0)==s]) for s in range(2)]

def pitch(a):return rot([a,0,0])
def yaw(a):return rot([0,0,a])
def roll(a):return rot([0,a,0])
def vector(p,j):return p[j,:,3]
def relative(p,j):
    return Rotation.from_matrix(p[j,:,:3]@rest[j,:,:3].T).as_matrix()
def angles(p,j):
    return Rotation.from_matrix(relative(p,j)).as_euler('xyz')

idle=source['Standing'][0]
fall=source['Death'][0]
flat=pitch(-np.pi/2)
class Pose:
    def __init__(self,role,W0,f):
        self.X={}
        self.R={}
        self.f=f
        self.role=role
        self.orig=W0
        self.lay=float(ease((f-21)/8)) if role=='Death' else 0
        self.down=float(ease((f-25)/16)) if role=='Death' else 0
        self.body()
    def child(self,p,k):
        return self.X[p]+self.R[p]@(H[k]-H[p])
    def put(self,k,x,R):
        self.X[k]=x
        self.R[k]=R
    def body(self):
        lay=self.lay
        p=self.orig
        f=self.f
        role=self.role
        fall_in=ease(f/6)
        gait=role in ('Walking','Jog')
        running=role=='Jog'
        if role=='Death':
            # Transfer die1 relative to its own opening frame. The root of the MM9 asset is at hip height.
            def turn(j):
                return Rotation.from_matrix(p[j,:,:3]@fall[j,:,:3].T).as_matrix()
            rp=blend(I,turn(1),fall_in)
            back=blend(I,turn(3),fall_in)
            head=back@pitch(.14*ease((f-7)/11))
            hip=H['Pelvis']+(vector(p,0)-vector(fall,0))*[.7,.87,1.08]*fall_in
            hip[:2]=mix(hip[:2],[22,835],ease((f-24)/8))
            hip[2]+=lay*(130-hip[2])+7*np.exp(-((f-33)/2.5)**2)*lay
            bend=unit((vector(p,11)+vector(p,19))*.5-vector(p,0))
            align=swing(-I[2],bend)
            rp=blend(rp,align,.61*fall_in)
            rp=blend(rp,flat,lay)
            back=blend(back,flat@pitch(-.108),lay)
            head=blend(head,flat@pitch(-.112)@yaw(-.25-.15*ease((f-29)/9)),lay)
        elif gait:
            hip=H['Pelvis']+(vector(p,0)-[14,-24,918 if running else 910])*[.9,.26,.61]
            hip[2]-=36 if running else 20
            ax,ay,az=angles(p,0)
            rp=yaw(.84*(az-.045))@pitch(.62*ax)@roll(.5*ay)
            tx,ty,tz=angles(p,3)
            back=yaw(.68*(tz-.04)-.31*(az-.045))@pitch(.05+tx*.55 if running else .012+tx*.56)
            head=blend(I,relative(p,5),.49)
        else:
            hip=H['Pelvis']+(vector(p,0)-vector(idle,0))*[.74,.61,.8]
            ax,ay,az=angles(p,0)-angles(idle,0)
            rp=yaw(.42*az)@pitch(.57*ax)@roll(.37*ay)
            ax,ay,az=angles(p,3)-angles(idle,3)
            back=yaw(.53*az)@pitch(ax*(.61 if role=='Hit' else .7))
            head=blend(I,relative(p,5)@relative(idle,5).T,.43 if role=='Fidget' else .62)
        self.put('Pelvis',hip,rp)
        prev='Pelvis'
        for k,r in zip(['Spine','Spine1','Spine2','Neck','Head'],
                       [blend(rp,back,.18),blend(rp,back,.61),back,blend(back,head,.47),head]):
            x=self.child(prev,k)
            if k=='Head':x[2]-=13*lay
            self.put(k,x,r)
            prev=k
        shifts=[]
        for s,side in enumerate(sides):
            sign=1-2*s
            a=side+' '
            for part in ['Clavicle','UpperArm']:
                self.put(a+part,self.child('Spine2',a+part),back)
            thigh,calf,foot,toe=[a+k for k in ['Thigh','Calf','Foot','Toe0']]
            A=self.child('Pelvis',thigh)
            j=8*s
            K=np.array([sign*116.,-13.,516.])+.45*(hip-H['Pelvis'])
            F=np.array([sign*117.,50.-sign*13.,96.])
            rf=yaw(-sign*.112)
            w=self.down
            if gait:
                k=vector(p,j+11)
                b=vector(p,j+12)
                K=np.array([sign*(106+.32*(sign*k[0]-120)),k[1]*.92+37,k[2]+26])
                if running:K[2]-=63*ease((k[2]-466)/112)
                F=np.array([sign*(91+.43*(sign*b[0]-98)),b[1]*(1.13 if running else 1.)+35,b[2]-28])
                if running:
                    # Carry the ankle back over the ball through the end of stance.
                    phase=(2*f-23*s)%46
                    F[1]+=56*ease((phase-21)/10)*ease((40-phase)/9)
                    F[2]+=53*ease((phase-30)/9)*ease((46-phase)/7)
                t=angles(p,j+12)
                rf=yaw(-sign*.21+.4*t[2])@pitch(.86*(t[0]+(.205 if running else .12)))
            elif role=='Death':
                k,b=vector(p,j+11),vector(p,j+12)
                K=mix(K,hip+(k-vector(p,0))*[.94,1.04,1.065],fall_in)
                K[0]=hip[0]+sign*max(115,sign*(K[0]-hip[0]))
                K=mix(K,hip+[sign*131,-407,34+12*s],w)
                B=hip+(b-vector(p,0))*[.94,1.12,1.075]
                F=mix(F,B,fall_in)
                ref=unit(b-k)
                F=mix(F,K+ref*417,ease((f-9)/8))
                F=mix(F,hip+[sign*166,-807+22*s,-60],w)
                rf=blend(rf,turn(j+12)@rf,fall_in)
                rf=blend(rf,flat@yaw(sign*(.65 if s==0 else .22)),w)
                # The shoe follows the shin through impact, with limited ankle flexion.
                base=swing(H[foot]-H[calf],F-K)
                rf=blend(rf,base,ease((f-10)/9)*(.93-.55*w))
                # Pivot the falling shoe about the heel that touches down.
                offset=V[sole[s]]-H[foot]
                final=flat@yaw(sign*(.65 if s==0 else .22))
                final=blend(final,swing(H[foot]-H[calf],[sign*35,-400+22*s,-94-12*s]),.38)
                heel=offset[np.argmin(offset@final[2])]
                anchor=np.array([22,835])+[sign*166,-807+22*s]+((final-rf)@heel)[:2]
                F[:2]=mix(F[:2],anchor,ease((f-20)/6))
            rt=swing(rp@(H[calf]-H[thigh]),K-A)@rp
            z=(V[sole[s]]-H[foot])@rf[2]+F[2]
            target=0.
            if gait:target=max(0,z.min()-8)
            if role=='Death':
                airborne=max(0,z.min())*ease((f-11)/6)*(1-w)
                target=airborne*(1-ease((f-21)/5))
            F[2]+=target-z.min()
            rc=swing(rt@(H[foot]-H[calf]),F-K)@rt
            if running:
                rf=blend(rf,rc,.48*ease((F[2]-164)/92))
            self.put(thigh,A,rt)
            delta=rp.T@(K-A)-(H[calf]-H[thigh])
            delta[0]*=.12
            delta[2]*=.17
            delta[1]=np.clip(delta[1],-202,184)
            self.put(calf,K,rc)
            self.put(foot,F,rf)
            self.put(a+'Shin',F+rc@(H[a+'Shin']-H[foot]),rc)
            self.put(toe,self.child(foot,toe),rf)
            # Keep generous cloth on the inside of a bent knee by turning along a circular arc
            # between the tangent points on either side. The knee itself stays at the MM9 pivot.
            angle=np.arccos(np.clip(unit(K-A)@unit(F-K),-1,1))
            pre=K-unit(K-A)*170
            load=ease((-(rp.T@(K-A))[1]-120)/170)
            for z in [624,560,520,469,418,350]:
                t=(690-z)/340
                key=calf+'_H' if z==520 else a+'Knee'+str(z)
                b=np.tan(t*angle*.5)/max(np.tan(angle*.5),1e-8)
                point=pre+170*b*(unit(K-A)+unit(blend(rt,rc,t)@rt.T@(K-A)))
                if z==624:
                    self.put(key,point+rp@[0,24*load,-38*load],blend(rp,blend(rt,rc,t),1-.42*load))
                else:self.put(key,point,blend(rt,rc,t))
            # The hip panels shear with the thigh centre. Retain the full width across the seat.
            for letter in 'FSB':
                k='Skirt_'+letter+side
                for j,u in [('',.162),('2',.36)]:
                    pos=self.child('Pelvis',k+j)+rp@delta*u
                    self.put(k+j,pos,rp)
            shifts.append(delta)
        travel=np.mean(shifts,0)*.36
        travel[1]-=.05*abs(shifts[0][1]-shifts[1][1])
        for side in sides:
            k='Skirt_Centre'+side
            settle=ease((self.f-23)/8) if self.role=='Death' else float(self.role=='Dead')
            self.put(k,self.child('Pelvis',k)+rp@(travel+[0,5*settle,4*settle]),rp)
        k='Skirt_Seat'
        travel=np.mean([self.X['Skirt_B'+s+'2']-self.child('Pelvis','Skirt_B'+s+'2') for s in sides],0)
        self.put(k,self.child('Pelvis',k)+travel+rp@[0,0,5*self.down**2],rp)

        for s,side in enumerate(sides):
            self.arm(s,side)
    def arm(self,s,side):
        a=side+' '
        sign=1-2*s
        j=7+8*s
        p=self.orig
        f=self.f
        back=self.R['Spine2']
        role=self.role
        upper,fore,hand=[a+k for k in ['UpperArm','Forearm','Hand']]
        S=self.X[upper]
        def bend(q,i):
            v=vector(q,i+1)-vector(q,i)
            return np.arctan2(v[1],-v[2])
        up=bend(p,j)-bend(idle,j)
        low=bend(p,j+1)-bend(idle,j+1)
        lift,flare,wrist=0.,0.,0.
        if role=='Death':
            # Let the arms open from the recoil into a low splay on the floor.
            def local(i):
                d=back.T@(vector(p,i+1)-vector(p,i))
                return np.arctan2(-d[1],np.hypot(d[0],d[2])),np.arctan2(sign*d[0],-d[2])
            start=ease(f/7)
            u,r=local(j)
            l,t=local(j+1)
            up=mix(-u*.47*start,.16,self.down)
            low=mix(-l*.37*start,.31,self.down)
            flare=1.18*ease((f-3)/15)+.21*np.exp(-((f-4.8)/3)**2)*ease(f/3.5)
            wrist=.15*start
        elif role=='Walking':
            up=.64*up
            low=.59*low
            flare=.06+.07*abs(up)
        elif role=='Jog':
            up=.74*up
            low=.74*low
            flare=.12
            wrist=-.22
        elif role=='Hit':
            lift=ease(f/4)*ease((15-f)/6)
            up=.6*up
            low=.74*low
            flare=.24*lift
        else:
            up*=.55
            low*=.52
        # Keep the sleeve cap narrow and let the forearm clear the turned slit.
        extra=(.184-.077*ease((abs(up)-.185)/.17) if role=='Walking' else .116)*(1-self.lay) if role!='Jog' else .067
        ru=pitch(up)@roll(sign*(np.deg2rad(32)-flare-.16*extra))
        rl=pitch(low+.128)@roll(sign*(np.deg2rad(32)-.5*flare-extra))
        reach=max(0.,-up)
        shift=back@np.array([sign*(2+16*reach),0,-3])
        U=back@ru
        E=S+shift+U@(H[fore]-H[upper])
        R=back@rl
        X=E+R@(H[hand]-H[fore])
        if role=='Death':
            t=self.lay
            E=mix(E,S+[sign*212,-55,-39],t)
            X=mix(X,S+[sign*432,-105,-25],t)
            # Finish with one elbow bent and one loose. The hands drop after the sweep.
            sweep=ease((f-22)/11)
            fold=ease((f-24)/12)
            u=yaw(-sign*np.deg2rad(35.45 if s==0 else 5.45)*sweep)
            l=yaw(-sign*np.deg2rad(62 if s==0 else 16)*fold)
            wrist_vector=X-E
            E=S+u@(E-S)
            X=E+l@wrist_vector
            E[2]+=24*ease((f-20)/5)*(1-ease((f-31)/5))
            X[2]+=45*ease((f-20)/6)*(1-ease((f-34)/6))-(5.8+1.9*s)*ease((f-36)/5)
            U=swing(U@(H[fore]-H[upper]),E-S-shift)@U
            R=swing(R@(H[hand]-H[fore]),X-E)@R
        self.put(upper,S,U)
        self.put(upper+'_H',S+shift,U)
        for i,t in enumerate([.14,.4,.66]):
            key=a+'UpperArmCap'+str(i)
            r=blend(back,U,t)
            settle=back@np.array([-sign*(4+1.65*i),0,-2.5])*(1-self.lay)
            self.put(key,S+shift*t+settle+r@(H[key]-H[upper]),r)
        cuff=a+'UpperArmCuff'
        self.put(cuff,S+shift+U@(H[cuff]-H[upper]),U)
        self.put(fore+'_H',E,blend(U,R,.48-.18*self.down))
        axis=unit(X-E)
        roll_delta=rot(-axis*sign*(.39+wrist))
        twist=roll_delta@R
        self.put(fore,E,twist)
        palm=swing(twist@hands[s][:,2],unit(axis+back@[.02*sign,.14,0]))@twist
        self.put(hand,X,palm)
        for i in range(1,7):
            t=i/7
            q=mix(E,X,t)
            r=blend(R,twist,t)
            self.put(a+'Twist'+str(i),q,blend(r,palm,ease((t-.53)/.47)))
        curl={'Walking':1.,'Jog':1.,'Hit':lift,'Death':ease((f-18)/15)}.get(role,0.)
        # The palm is mirrored on the right. First adduct, then hinge each phalanx toward the palm.
        for j,digit in enumerate(digits):
            prev=hand
            for i in range(3):
                k=a+digit+str(i+1)
                flex=([6,7,5] if j==0 else [9,15,7]) if role!='Jog' else ([10,14,9] if j==0 else [25,42,20])
                bend=flex[i]+max(0,j-1)*[2,3,1][i]
                angle=mix(.03 if j==0 else .105,np.deg2rad(bend),curl)
                adduct=np.deg2rad([14,8,2,-4,-7][j] if i==0 else [0,6,2,-3,-12][j] if i==1 else 0)*curl
                r=self.R[prev]@rot(hands[s][:,1]*adduct*sign)@rot(hands[s][:,0]*angle*sign)
                self.put(k,self.child(prev,k),r)
                prev=k
    def result(self):
        return np.array([self.X[k] for k in keys]),np.array([self.R[k] for k in keys])
