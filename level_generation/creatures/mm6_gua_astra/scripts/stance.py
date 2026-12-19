"""Translate the axial joints to the new volumes. Preserve the retimed GUARD stride and foot arcs."""
from bind import *
from scipy.ndimage import gaussian_filter1d

sole=[np.array([i for i in parts('Shoe','Sole') if (V[i,0]<0)==s]) for s in range(2)]
def prop_pose(B,G,height):
    return G+B@(propX-[0,0,height]), B@Rotation.from_matrix(propR@axes[11].T).as_matrix()

class Pose:
    def __init__(self,role,W0,f):
        self.X={}
        self.R={}
        self.f=f
        self.role=role
        self.orig=W0
        self.lay=float(ease((f-26)/7)) if role=='Death' else float(role=='Dead')
        self.down=float(ease((f-29)/13)) if role=='Death' else float(role=='Dead')
        self.body()
    def old(self,k):
        j=keys.index(k)
        return self.orig[j,:,3], Rotation.from_matrix(self.orig[j,:,:3]@rest[j,:,:3].T).as_matrix()
    def child(self,p,k):
        return self.X[p]+self.R[p]@(H[k]-H[p])
    def put(self,k,x,R):
        self.X[k]=x
        self.R[k]=R
    def body(self):
        lay=self.lay
        flat=rot([-np.pi/2,0,0])
        self.put('Scene Root',*self.old('Scene Root'))
        hip,rp=self.old('Pelvis')
        hip=hip-rp@[0,25,0]
        end=np.array([0,24,144.6])
        settle=0
        if self.role=='Death':settle=26*np.exp(-((self.f-36)/2.4)**2)
        rp=blend(rp,flat,lay)
        hip=mix(hip,end+[0,0,settle],lay)
        self.put('Pelvis',hip,rp)
        prev='Pelvis'
        for k in ['Spine','Spine1','Spine2','Neck','Head']:
            R=blend(self.old(k)[1],flat,lay)
            if k=='Head':R=blend(R,flat@rot([-.04,0,-.34]),lay)
            if k=='Neck':R=blend(self.R['Spine2'],R,.65)
            x=self.child(prev,k)
            if k=='Spine2':x+=lay*np.array([0,0,11])
            if k=='Head':x+=lay*np.array([0,0,-14])
            self.put(k,x,R)
            prev=k
        for s,side in enumerate(sides):
            sign=1-2*s
            a=side+' '
            for part in ['Clavicle','UpperArm']:
                self.put(a+part,self.child('Spine2',a+part),self.R['Spine2'])
            thigh,calf,foot,toe=[a+k for k in ['Thigh','Calf','Foot','Toe0']]
            A=self.child('Pelvis',thigh)
            K,rc=self.old(calf)
            F,rf=self.old(foot)
            K=K+rp@[12*sign,-26,0]
            F=F+rp@[14*sign,-27,0]
            if self.role=='Jog':F[1]+=.11*(F[1]-30)
            if self.role=='Running':F[1]+=.055*(F[1]-30)
            K-=rp[:,2]*max(0,(rp.T@(K-A))[2]+305)*.54
            w=self.down
            K=mix(K,np.array([sign*156,-364,185+32*s]),w)
            F=mix(F,np.array([sign*201,-765+17*s,84]),w)
            rf=blend(rf,flat@rot([0,0,-sign*.38]),w)
            rt=swing(rp@(H[calf]-H[thigh]),K-A)@rp
            z=(V[sole[s]]-H[foot])@rf[2]+F[2]
            # Floor the support foot. Keep flight on the MM9 run and the upward kick on die1.
            target=max(0,z.min()-12)
            if self.role not in ['Walk2','Walking','Jog','Running','Death','Dead']:target=0
            F[2]+=target*(1-w)-z.min()+6*w
            rc=swing(rt@(H[foot]-H[calf]),F-K)@rt
            self.put(thigh,A,rt)
            delta=rp.T@(K-A)-(H[calf]-H[thigh])
            delta[0]*=.12
            delta[2]*=.4
            self.put(calf,K,rc)
            self.put(foot,F,rf)
            self.put(toe,self.child(foot,toe),rf)
            # Keep generous cloth on the inside of a bent knee by turning along a circular arc
            # between the tangent points on either side. The knee itself stays at the MM9 pivot.
            angle=np.arccos(np.clip(unit(K-A)@unit(F-K),-1,1))
            pre=K-unit(K-A)*170
            load=ease((-(rp.T@(K-A))[1]-120)/170)
            for z in [694,624,560,520,469,418,350]:
                t=(690-z)/340
                key=calf+'_H' if z==520 else a+'Knee'+str(z)
                b=np.tan(t*angle*.5)/max(np.tan(angle*.5),1e-8)
                point=pre+170*b*(unit(K-A)+unit(blend(rt,rc,t)@rt.T@(K-A)))
                if z==694:
                    point=mix(self.child('Pelvis',key)+rp@delta*.605,point,.32+.105*load)
                    self.put(key,point,blend(rp,rt,.37))
                elif z==624:
                    self.put(key,point+rp@[0,10*load,-6*load],blend(rp,blend(rt,rc,t),1-.42*load))
                else:self.put(key,point,blend(rt,rc,t))
            # The hip panels shear with the thigh centre. Retain the full width across the seat.
            helper=thigh+'_H'
            R=blend(rp,rt,.105*load)
            self.put(helper,self.child('Pelvis',helper)+rp@(delta*(.38+.065*load))+(rp-R)@[0,0,-153],R)
            for letter in 'FSB':
                k='Skirt_'+letter+side
                for j,u in [('',.162),('2',.36)]:
                    pos=self.child('Pelvis',k+j)+rp@delta*u
                    self.put(k+j,pos,rp)
            k= 'Skirt_Centre'+side
            settle=ease((self.f-22)/7) if self.role=='Death' else float(self.role=='Dead')
            self.put(k,self.child('Pelvis',k)+rp@(delta*.36+[0,(54-11*self.down)*settle,13*settle]),rp)
        k='Skirt_Seat'
        travel=np.mean([self.X['Skirt_B'+s+'2']-self.child('Pelvis','Skirt_B'+s+'2') for s in sides],0)
        self.put(k,self.child('Pelvis',k)+travel+rp@[0,0,33*self.down**2],rp)
    def hand(self,s,X,Q,u):
        # Q maps palm coordinates to world, including the reflection on the right.
        a=sides[s]+' '
        R=Q@hands[s].T
        self.put(a+'Hand',X,R)
        for digit in digits:
            k=sides[s]+digit
            for i,(A,b) in enumerate(zip(curl[k+'A'],curl[k+'b'])):
                n=a+digit+str(i+1)
                p=hands[s].T@(H[n]-H[a+'Hand'])
                target=A@p+b
                centre=mix(p,target,u)
                if i>0:
                    centre=prev+blend(I,rot0,u)@mix(p-p0,rot0.T@(target-t0),u)
                p0,rot0,t0,prev=p,A,target,centre
                spread=I
                if digit=='Thumb':
                    pivot=np.array([-37.,-7,37])
                    spread=rot([.79,0,-.15])
                    spread=blend(I,spread,ease(u/.20)*ease((1-u)/.48))
                    centre=pivot+spread@(centre-pivot)
                self.put(n,X+Q@centre,Q@spread@blend(I,A,u)@hands[s].T)
    def arm(self,s,E,X,Q,u):
        side=sides[s]
        a=side+' '
        shoulder,elbow,wrist=[a+part for part in ['UpperArm','Forearm','Hand']]
        S=self.X[shoulder]
        chest=self.R['Spine2']
        upper=swing(chest@(H[elbow]-H[shoulder]),E-S)@chest
        self.put(shoulder,S,upper)
        out=chest[:,0]*(1-2*s)
        shift=out*np.clip(26-.18*(out@(E-S)-85),6,34)
        self.put(shoulder+'_H',S+shift,upper)
        for i,t in enumerate([.17,.39,.69]):
            k=a+'UpperArmCap'+str(i)
            p=mix(self.child('Spine2',k),self.child(shoulder,k),t)
            raise_arm=ease((chest[:,2]@(E-S)+179)/167)
            p+=raise_arm*(chest[:,1]*(-7*i)+out*4*i)
            flare=max(0.,-out@(E-S)+70)/140
            self.put(k,p+shift*t+chest[:,2]*flare*(6-4*i),blend(chest,upper,t*(1+.04*raise_arm)))
        self.hand(s,X,Q,u)
        # Distribute wrist rotation over the pronator rings, with swing at both ends.
        hand=self.R[wrist]
        lower=swing(upper@(H[wrist]-H[elbow]),X-E)@upper
        end=swing(hand@(H[wrist]-H[elbow]),X-E)@hand
        # Move any last part of the roll above 87 degrees into residual wrist turn.
        roll_angle=np.linalg.norm(log(end@lower.T))
        swing_angle=np.linalg.norm(log(hand@end.T))
        spare=2*np.arccos(np.clip(np.cos(np.deg2rad(59.5)/2)/np.cos(swing_angle/2),0,1))
        share=min(max(0,roll_angle-np.deg2rad(87)),spare)
        self.put(elbow,E,blend(end,lower,share/max(roll_angle,.001)))
        e1=unit(E-S)
        e2=unit(X-E)
        self.put(elbow+'_H',E+(e2-e1)*25,blend(upper,lower,.5))
        cuff=a+'UpperArmCuff'
        self.put(cuff,E-49*e1+7*(e2-e1)+shift*.22,blend(upper,lower,.25))
        for j in range(1,7):
            t=j/7
            roll=blend(lower,end,t**1.25)
            q=mix(E,X,t)+(e2-e1)*(14 if j==1 else 6 if j==2 else 0)
            self.put(a+'Twist'+str(j),q,blend(blend(upper,roll,.62 if j==1 else .75 if j==2 else 1),hand,ease((t-.53)/.47)))
    def weapon(self,B,G,height):
        self.put('Xbase',*prop_pose(B,G,height))
        self.put('Xmid',self.child('Xbase','Xmid'),self.R['Xbase'])
    def result(self):
        return np.array([self.X[k] for k in keys]),np.array([self.R[k] for k in keys])
