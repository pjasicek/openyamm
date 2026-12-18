"""Conform the approved source actions to the apron, centre of mass and reach of this bind."""
from bind import *
from math import sin,cos,pi,tau
def rx(a):return rot([a,0,0])
def ry(a):return rot([0,a,0])
def rz(a):return rot([0,0,a])
def homologous(a,b):
    return Rotation.from_matrix(a[:,:3]@b[:,:3].T).as_rotvec()

class Pose:
    def __init__(self,role,p,f):
        self.X={}
        self.R={}
        self.role=role
        self.f=f
        self.p=p
        t=f/roles[role]
        self.phase=a=tau*t
        self.gait=role in ('Walking','Jog')
        self.run=role=='Jog'
        rel=lambda j:homologous(p[j],source[role][0,j])
        self.hit=self.hold=self.sprawl=self.down=self.kneel=0.
        hip=H['Pelvis'].copy()
        self.angle=turn=lean=tilt=neck=sway=0.
        if self.gait:
            # Keep the source's vertical rhythm and counter rotation, attenuated under the cap.
            hip[0]+=(-14 if self.run else -20)*sin(a+.23)
            hip[2]+=(p[0,2,3]-900)*(.49 if self.run else .64)
            sway=.51*(rel(0)[2]+(.18 if self.run else .016))
            turn=-.53*sway+rel(3)[2]*.25
            lean=.104 if self.run else .028
            neck=-.62*turn
        elif role=='Standing':
            hip[0]+=8*sin(a)
            turn=.34*rel(3)[2]
            tilt=-.008*sin(a)
            lean=rel(3)[0]*.39
            neck=rel(5)[2]*.68
        elif role=='Fidget':
            turn=.75*rel(3)[2]
            neck=rel(5)[2]*.85-.15*sin(pi*t)**2
            hip[0]+=9*sin(pi*t)**2
            lean=.037*sin(pi*t)**2
        elif role=='Hit':
            self.hit=ease(f/5)*ease((22-f)/13)
            turn=.64*rel(3)[2]
            tilt=.18*rel(3)[1]
            lean=-.095*self.hit
            neck=.13*rel(5)[2]
            sway=turn*.29
            hip[1]+=39*self.hit
            hip[2]-=25*self.hit
        else:
            # Source turns the knees through the skirt. Separate the kneel from the torso roll.
            self.kneel=ease((f-7)/15)
            self.down=ease((f-21)/18)
            self.sprawl=ease((f-15)/16)
            self.hold=ease(f/9)*(1-self.sprawl)
            self.angle=.22*self.kneel+(pi/2-.22)*self.down
            lean=(.56*ease(f/12)+.18*ease((f-9)/13))*(1-self.down)
            lean+=.181*self.down
            turn=-.11*self.hold
            neck=.97*ease((f-25)/14)
            hip[1]-=120*self.kneel+390*self.down
            hip[2]+=np.interp(f,[0,6,12,22,32,39,45,60],[0,-25,-241,-363,-523,-750,-756,-756])
        self.hip=hip
        self.rp=rz(sway)@rx(self.angle)
        self.back=rb=rx(self.angle)@rz(turn)@ry(tilt)@rx(lean)
        self.put('Pelvis',hip,self.rp)
        self.put('Spine',self.child('Pelvis','Spine'),blend(self.rp,rb,.39))
        self.put('Spine1',self.child('Spine','Spine1'),blend(self.rp,rb,.89))
        self.put('Spine2',self.child('Spine1','Spine2'),rb)
        gaze=lean*(1-.82*self.hold)
        rn=rb@rz(neck*.42)@rx(-.28*gaze)
        rh=rb@rz(neck)@rx(-.62*gaze)
        # Extend the neck during recoil and brace for the landing.
        lift=self.down*20+(10*self.hit+11*self.hold)
        pivot=self.X['Spine2']+rb@(atlas-H['Spine2']+[0,0,lift])
        self.put('Neck',pivot+rn@(H['Neck']-atlas),rn)
        self.put('Head',pivot+rh@(H['Head']-atlas),rh)
        for k,bp,w in [('Ponytail','Spine2',1),('Ponytip','Ponytail',1.45)]:
            self.put(k,self.child(bp,k)+(rb@[0,26,-23] if bp=="Spine2" else 0),rb@rx(.21)@ry((.08 if self.gait else .024)*w*sin(a))@rx(-.04*w*sin(2*a)))
    def child(self,p,k):
        return self.X[p]+self.R[p]@(H[k]-H[p])
    def put(self,k,x,r):
        self.X[k]=x
        self.R[k]=r
    def arm(self,s):
        u=1-2*s
        side=sides[s]+' '
        elbow=H[side+'Forearm']
        wrist=H[side+'Hand']
        pivot=np.array([u*149,-3,1233])
        drop=ry(u*np.radians(stance.drop))
        a=self.phase
        reach=0.
        if self.gait:
            j=9+8*s
            reach=(self.p[j,1,3]-self.p[3,1,3])*(.0011 if self.run else .00089)
        if self.role=='Fidget':reach=.0021*(self.p[9+8*s,1,3]-source['Fidget'][0,9+8*s,1,3])
        reach+=self.hit*(.21 if s else -.24)
        cap=rx(reach)@ry(-u*.26*self.hit)
        extend=rx(reach-.16*self.run)@ry(-u*.16*self.hit)
        e=pivot+cap@(drop@(elbow-pivot)+[-u*10,0,0])
        b=extend@drop
        w=e+b@(wrist-elbow)
        # Pose the elbows first. Bring both palms to the belly before reaching to break the fall.
        if self.role=='Death':
            k=self.sprawl
            gather=ease(self.f/9)
            sideway=sin(pi*k)
            e0=np.array([u*210,-66,1090])
            w0=np.array([u*115,-245+27*u,1086+19*u])
            ed=np.array([u*(346 if not s else 382),-83,1221 if not s else 1111])
            wd=np.array([u*(303 if not s else 574),-55 if not s else -114,1460 if not s else 1218])
            e=mix(e,mix(e0,ed,k)+[u*19*sideway,-52*sideway,0],gather)
            w=mix(w,mix(w0,wd,k)+[u*152*sideway,-138*sideway,0],gather)
            w+=[u*56*sin(gather*pi),-98*sin(gather*pi),0]
            w+=unit(w-e)*max(0,218-mag(w-e))
            cap=swing(drop@(elbow-pivot),e-pivot)
            b=swing(drop@(wrist-elbow),w-e)@drop
        upper=cap@drop
        fore=blend(upper,b,.5)
        # Turn the hand about the forearm, so that the palm faces the cloth.
        axis=unit(w-e)
        goal=np.array([u,0,0.])
        goal=mix(goal,np.array([0.,-1.,0.]),self.hold+self.sprawl)
        n=b@hands[s][:,1]
        twist=np.arctan2(np.cross(n,goal)@axis,n@goal-(n@axis)*(goal@axis))
        b=rot(axis*twist*.83)@b
        # The inside of a bent elbow needs the forward portion of the twist spread along the forearm.
        if self.role=='Death':
            parallel=swing(upper@(wrist-elbow),w-e)@upper
            twist=np.interp(self.f,[0,5,10,16,24,32],[-31,-29,-45,-45,-31,9] if not s else [31,23,29,29,1,-17])
            b=rot(axis*np.radians(twist))@parallel
            fore=blend(upper,b,.57)
        hand=b@rot(hands[s][:,0]*u*.017)
        if self.role in ('Standing','Walking','Jog','Fidget'):
            hand=ry(-u*(.196 if self.role=='Standing' else .109))@hand
        root=H['Spine2']
        def world(k,x,r):
            self.put(side+k,self.X['Spine2']+self.back@(x-root),self.back@r)
        for j,k in enumerate(sleeve[:7]):
            v=H[side+k]
            t=[1,2,3,4,5,2,5][j]
            dx,dz=np.array(stance.settle[t])*1000
            frac=stance.weights[t]
            if j>=5:dx,dz=[(10,6),(-3,2)][j-5]
            r=blend(I,cap,frac)@ry(u*np.radians(stance.drop)*frac)
            x=pivot+r@(v-pivot)+np.array([u*dx,0,dz])
            if t>=2:
                target=e+upper@(v-elbow)
                r=blend(r,upper,.75*ease((t-2)/3))
                x=mix(x,target,ease((t-2)/3)*(.89 if self.role=='Death' else .32))
                if j==3:x[2]-=4*self.hit
            if self.role=='Death':
                f=ease(self.f/7)
                fall=blend(I,upper,[.11,.26,.56,.81,1.,1.][t])
                if t<5:
                    x=mix(x,pivot+fall@(v-pivot)+(e-pivot-upper@(elbow-pivot))*t/5,f)
                    r=blend(r,fall,f)
            if self.role=='Death' and t>=4:
                z=H[side+k]-elbow
                x=mix(x,e+upper@z,ease((t-3)/2)*.94)
                r=blend(r,upper,ease((t-3)/2)*.94)
            if self.hold:
                # The inside seam follows the rib cage while the upper arm
                # turns forward over the belt. Keep the sleeve cap rounded.
                x+=self.hold*np.array([u*[-5,-7,-15,-13,-2,3,4][j],0,[-9,-9,-14,-8,0,-3,0][j]])
            world(k,x,r)
        bend=unit(w-e)-unit(e-pivot)
        world('Forearm',e+25*bend*self.sprawl,fore)
        wt=.72
        world('Twist',mix(e,w,.53),blend(fore,b,wt))
        world('Hand',w,hand)
        curl=(.085+.065*self.run+.037*self.hit+.03*sin(a)*self.gait)*(1-self.hold-self.sprawl)-.09*self.hold-.01*self.sprawl
        for d,digit in enumerate(digits):
            prev=side+'Hand'
            for j in range(3):
                name=side+digit+str(j+1)
                r=rot(u*hands[s][:,0]*curl*(.35 if not d else .82+.08*d))
                self.put(name,self.child(prev,name),self.R[prev]@r)
                prev=name
        for j,k in enumerate(['Ribbon','RibbonEnd']):
            prev='Pelvis' if not j else side+'Ribbon'
            self.put(side+k,self.child(prev,side+k),self.rp@ry(.09*sin(a+.7*u)*(1+j))@rx(.048*sin(2*a)))
    def lower(self):
        a=self.phase
        down=self.down
        settle=ease((self.f-32)/9) if self.role=='Death' else 0.
        bend=self.kneel*(pi/2-self.angle)
        tuck=ease((self.f-9)/8) if self.role=="Death" else 0.
        center=np.array([0,0,516])
        def carried(v,j):
            # Two arcs meet at the knees. Both layers use the same bend and follow the same leg.
            t=np.interp(j,[4,7,9],[0,.47,1])
            r=self.rp@rx(bend*t)
            x=self.hip+self.rp@(center-H['Pelvis'])+r@(v-center)
            return x,r
        lining,lr=carried(H['Lining'],9)
        self.put('Lining',lining,lr)
        def foot_path(t):
            t%=1
            return (1460 if self.run else 1070)*(t-.25-ease(2*t-1))
        for s,side in enumerate(sides):
            sign=1-2*s
            label=side+' '
            th,ca,ft=[label+n for n in ('Thigh','Calf','Foot')]
            ankle=H[ft].copy()
            ankle[0]=sign*104
            ankle[1]=22+13*sign
            rf=rz(-sign*.09)
            if self.gait:
                t=(self.f/roles[self.role]+.31+s*.5)%1
                shift=foot_path(t)
                half=.5
                d=t-half
                if d<=0:
                    lift=pitch=0
                else:
                    t=d/.5
                    lift=(89 if self.run else 55)*sin(pi*t)**2
                    pitch=(.23 if self.run else .14)*sin(t*pi*2)*sin(t*pi)**2
                ankle[1]=shift+19
                ankle[2]+=lift
                rf=rx(pitch)@rf
            if self.role=='Death':
                ankle,rf=carried(ankle,11)
                ankle+=rf@[0,-57*self.kneel,26*self.kneel]
                ankle+=rf@[0,-7*tuck,56*tuck]
                rf=rf@rz(sign*1.03*self.kneel)
            knee=self.child('Pelvis',ca)
            if self.gait:
                q=self.p[11+s*8,:,3]
                knee[1]+=.095*(q[1]-20)+.35*min(0,shift)-.31*lift
            thigh=self.child('Pelvis',th)
            self.put(th,thigh,self.rp if self.role=='Death' else swing(H[ca]-H[th],knee-thigh))
            rc=swing(H[ft]-H[ca],ankle-knee)
            if self.role=='Death':rc=rf
            pivot=ankle+rc@(H[ca]-H[ft])
            if self.gait:
                pivot[1]-=.23*shift
                pivot[2]-=lift*.35
            if tuck:pivot+=rx(pi/2)@[0,7*tuck,-56*tuck]
            self.put(ca,pivot,rc)
            self.put(ft,ankle,rf)
        for (kind,c),chain in chains.items():
            for k in chain[1:]:
                v=H[k]
                j=int(k.split('_')[-1])
                x,r=carried(v,j)
                if self.gait:
                    u=np.tanh(v[0]/105)
                    # Smooth flaring from each knee. The rear follows the foot later.
                    amount=np.interp(j,[0,4,7,9,11],[0,.067,.25,.49,.79])
                    delay=.38*ease((v[1]+60)/210)*amount
                    phase=a-delay
                    travel=[foot_path(phase/tau+.31+s*.5) for s in range(2)]
                    lag=.5*((1+u)*travel[0]+(1-u)*travel[1])
                    x[1]+=amount*(.42*lag+np.tanh(v[1]/110)*(1.09*max(map(abs,travel))))
                    x[0]+=11*amount*sin(phase-.53)
                if self.role=='Death':
                    # Let the back spread and trail beyond the heels. The lateral folds settle as the knees bend.
                    front=np.interp(c,[0,7,13,20,28,35,41],[0,.14,.57,1,1,.57,.14])
                    x+=r@np.array([v[0]*.21,-.31*v[1],0])*self.kneel*min(1,(j-3)/6)
                    # Pull the front hem under the shins, then roll the rear hem over the heels.
                    if j>=9:
                        side=min(c,48-c)
                        if j==11:
                            depth=np.interp(side,[0,7,13,20,24],[221,209,97,-68,-83])
                            drop=np.interp(side,[0,7,13,20,24],[272,232,114,0,0])
                        else:
                            depth=np.interp(side,[0,7,13,20,24],[95,80,39,-10,-10])
                            drop=np.interp(side,[0,7,13,20,24],[12,12,22,0,0])
                        x+=r@np.array([0,-drop,-depth])*self.kneel
                        if j==11:r=r@rx(-.74*(1-front)*self.kneel)
                    if j==9:
                        x[1]+=68*settle*(1-front)
                    if j==11:
                        x[2]-=settle*np.interp(side,[0,7,13,20,24],[101,82,57,15,-2])
                        r=r@rx(-.18*settle*(1-front))@np.diag([1,1-.86*settle,1-.82*settle])
                if kind=='Apron':
                    u=(c-24)/4
                    strength=(j/8)**2
                    lag=a-1.23+.72*u
                    if self.gait:
                        gap=(12+10*sin(lag))*abs(u)+6
                        x+=r@np.array([6*cos(lag),-gap,7*sin(lag+.67)])*strength*(1.38 if self.run else .91)
                    elif self.role!='Death':
                        x+=r@np.array([1.7*cos(lag),-4-2*sin(lag),1.6*sin(lag)])*strength
                self.put(k,x,r)
        if settle:
            # One deformation for the cloth, its return and the concealed legs.
            # The pelvis blends into the first three skirt rows at the waist.
            flatten=self.rp@np.diag([1,1-.48*settle,1])@self.rp.T
            plane=np.array([0,0,-22.])
            for k in keys:
                if k.startswith(('Skirt_', 'Apron_')) or k=='Lining' or k[2:] in ('Thigh','Calf','Foot'):
                    self.X[k]=plane+flatten@(self.X[k]-plane)
                    self.R[k]=(self.R[k]@np.diag([1,1-.48*settle,1]) if k=='Lining' else flatten@self.R[k])
    def result(self):
        for s in range(2):self.arm(s)
        self.lower()
        return np.stack(list(map(self.X.get,keys))),np.stack(list(map(self.R.get,keys)))
