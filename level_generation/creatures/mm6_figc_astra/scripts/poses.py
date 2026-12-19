from bind import *
from math import pi
def sat(x):return min(1,max(0,x))
def ease(x):
    u=sat(x)
    return u*u*(3-2*u)
def arc(a,b,q):return a+(b-a)*q
class Pose:
    def __init__(self):
        self.X=heads.copy()
        self.R=np.tile(I,(len(keys),1,1))
    def put(self,k,R,x=None):
        j=keys.index(k)
        self.R[j]=R
        if x is not None:self.X[j]=x
    def at(self,k,v):
        j=keys.index(k)
        return self.X[j]+self.R[j]@(v-heads[j])
    def leg(self,s,thigh,shin,foot,hip=None,end=None,bend=None):
        b=sides[s]
        upper,lower,heel=b+'Thigh',b+'Calf',b+'Foot'
        if hip is None:hip=self.at(pelvis,H[upper])
        self.put(upper,thigh,hip)
        knee=self.at(upper,H[lower])
        a=Rotation.from_matrix(thigh.T@shin).magnitude()*180/pi
        hinge=np.array([0,46*ease((a-45)/65) if bend is None else bend,0])
        self.put(lower,shin,knee+(thigh-shin)@hinge)
        mid=mix(thigh,shin,.5)
        knee=knee+(thigh-mid)@hinge
        self.put(b+'Knee',mid,knee)
        self.put(b+'Fold',mid,knee+mid@[0,66,0])
        tilt=Rotation.from_matrix(shin.T@foot).magnitude()*180/pi
        ankle=self.at(lower,H[heel])+shin@[0,0,-max(0,tilt-8)*.96]
        if end is not None:ankle=end
        self.put(heel,foot,ankle)
        self.put(b+'Toe0',foot,self.at(heel,H[b+'Toe0']))
    def arm(self,s,elbow,wrdir,Q,cap=I,shift=None,lift=0,pump=0,shoulder=None):
        b,name=sides[s],props[s]
        up,fore,hand=b+'UpperArm',b+'Forearm',b+'Hand'
        start=self.at(chest,H[up])
        x=self.at(chest,H[b+'Clavicle'])
        self.put(b+'Clavicle',self.R[keys.index(chest)],x)
        self.put(b+'Plate',cap,self.at(chest,H[b+'Plate'])+self.R[keys.index(chest)]@np.array([(1-2*s)*32,0,-5])+(np.zeros(3) if shift is None else shift))
        M=self.R[keys.index(chest)]
        start=start+M@np.array([(1-2*s)*47*lift,-12*lift,6*lift])
        elbow=start+(elbow-start)*arc(1,289/mag(elbow-start),ease(lift*2))
        top=aim(M@(H[fore]-H[up]),elbow-start)@M
        upper=mix(M,top,lift)@rx(pump)
        # Carry part of the weapon roll up the sleeve on the wind-up.
        if s and lift>0:
            upper=upper@Rotation.from_rotvec(unit(H[fore]-H[up])*np.radians(62*lift)).as_matrix()
        if shoulder is not None:
            start,upper=shoulder
        # The sleeve root stays seated in the armhole as the rest swings out.
        if s:
            root=b+'Shoulder'
            self.put(root,mix(M,upper,.54),self.at(chest,H[root])+M@np.array([15*lift,0,lift]))
        self.put(up,upper,start)
        self.put(up+'Twist',upper,self.at(up,H[up+'Twist']))
        low=aim(Q@(H[hand]-H[fore]),wrdir)@Q
        hinge=np.array([0,-40*ease((np.linalg.norm(low-upper)-1.6)/.6),0])
        if s and lift:hinge=hinge+np.array([30,-8,14])*lift
        elbow=elbow+(upper-low)@hinge
        self.put(fore,low,elbow)
        self.put(fore+'Twist',low,self.at(fore,H[fore+'Twist']))
        wrist=self.at(fore,H[hand])
        self.put(hand,Q,wrist)
        for k in keys:
            if k.startswith(b+'Finger'):self.put(k,Q,self.at(hand,H[k]))
        for j,t in enumerate([.03,.19,.4,.7,1],3):
            k=b+'Sleeve'+str(j)
            M=upper
            v=self.at(up,H[k])
            h=v+(elbow-(M-low)@hinge-self.at(up,H[fore]))*[.28,.49,.73,.92,1][j-3]
            self.put(k,mix(M,low,t),arc(h,self.at(fore,H[k]),t))
        u=Q@handR[s].T
        self.put(name,u@mount[s],wrist+u@offset[s])
    def carry(self,s):
        Q=rz([-7,-16][s])@rx([-3,-11][s])@handR[s]
        self.arm(s,np.array([[296,-55,1141],[-284,-12,1129]][s]),[[4,-233,-53],[-26,-52,-233]][s],Q)
    def points(self):return points(self.X,self.R)
def flex(t):
    p=Pose()
    for s,b in enumerate(sides):
        p.leg(s,I,rx(t*100),rx(t*100))
        p.arm(s,H[b+'Forearm'],rx(-110*t)@(H[b+'Hand']-H[b+'Forearm']),rx(-110*t))
    return p

plateFaces=np.isin(tags,['Knee','Shin','Calf','Thigh'])
plateFaces|=np.isin(tags,['Steel','Trim','Strap','Lining'])&(T.min(1)>=1772)&(T.max(1)<3312)
plateFaces|=(T.min(1)>=4975)&(T.max(1)<5223)
plateEdges=np.unique(np.sort(np.vstack([T[plateFaces][:,[i,i-2]] for i in range(3)]),axis=1),axis=0)
def strain(q,E):
    a,b=E.T
    return mag(q[a]-q[b])/mag(V[a]-V[b])
if __name__=='__main__':
    tests=[]
    for t in np.linspace(0,1,41):
        p=flex(t)
        q=p.points()
        pairs=hits(q)
        pairs=pairs[(pairs[:,0]<8676)&(pairs[:,1]<8676)]
        tests.append([len(pairs),np.max(abs(strain(q,plateEdges)-1))])
    print("Bend",len(plateEdges),np.max(tests,axis=0))
    assert np.max(tests,axis=0)[0]==0 and max(x[1] for x in tests)<.01
    (work/'flex.json').write_text(json.dumps(dict(samples=len(tests),edges=len(plateEdges),max_strain=max(x[1] for x in tests),hits=0)))
    np.save(work/'flex.npy',q)
