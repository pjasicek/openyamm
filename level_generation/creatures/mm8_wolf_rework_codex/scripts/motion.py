"""Resample fitted donor frames. Keep MM8 footfall distances, airborne bite and the dying-to-corpse handoff."""
from fit import *
from glb_pose import trs_matrix

src=Model(Glb(OLD)); dst=Model(Glb(P/'work/rig.glb')); donor=Model(Glb(DONOR))
ns,nt,nd=map(names,(src,dst,donor))
sr,fr,dr=[m.world({}) for m in (src,dst,donor)]
donorName={n:d for d,n in MAP.items()}
def rot(m):return R.from_matrix(m[:3,:3])
def mix(a,b,x):return R.from_rotvec((b*a.inv()).as_rotvec()*x)*a
def aim(a,b):
    a=a/np.linalg.norm(a);b=b/max(np.linalg.norm(b),1e-10)
    axis=np.cross(a,b)
    return R.from_rotvec(axis/max(np.linalg.norm(axis),1e-9)*np.arctan2(np.linalg.norm(axis),np.dot(a,b)))
def vec(x):return x/max(np.linalg.norm(x),1e-10)
def smooth(v):v=np.clip(v,0,1);return v*v*(3-2*v)
roles={'Walk2':'Walking','Walking':'Walking','Run2':'Trot','Running':'Running','Sprint':'Running',
       'Standing':'Standing','Attack':'AttackMelee','Fidget':'Fidget','Hit':'Hit','Death':'Death','Dead':'Dead'}
g=dst.glb;joints=dst.joints;nodeNames={i:n for n,i in nt.items()};order=[i for i in dst.order if i in joints]
nativeRest={n:rot(sr[i]) for n,i in ns.items()}
fittedRest={n:rot(fr[i]) for n,i in nt.items()}
donorRest={n:rot(dr[i]) for n,i in nd.items()}
gait={'Walk2','Walking','Run2','Running','Sprint'}
def sole_masks(model):
    x,y,z=model.primitives[0]['positions'].T
    return {(kind,s):(x*(1 if s=='L' else -1)>0)&((z>.115) if kind=='Front' else (z<-.11))&(y<.042)
            for s in 'LR' for kind in ('Front','Hind')}
oldsoles,newsoles=sole_masks(src),sole_masks(dst)
for name,source in roles.items():
    T=max(src.clip_times(name));D=max(donor.clip_times(source))
    times=np.unique(np.round(np.r_[np.linspace(0,T,round(48*T)+1),src.clip_times(name)],6))
    # Keep the donor bite contact aligned with the MM8 jaw snap.
    def donor_t(t):
        return np.interp(t,[0,.48,.875,T],[0,.17,.414,D]) if name=='Attack' else t/T*D
    records=[]
    for t in times:
        u=t/T;old=src.world(src.sample(name,t));d=donor.world(donor.sample(source,donor_t(t)))
        world=fr.copy()
        gain={'Standing':.57,'Fidget':.42,'Hit':.35,'Death':.16,'Dead':.16,'Attack':.18}.get(name,.84)
        if name in ('Death','Dead'):
            # Preserve the exact native collapsed pose, with donor wince early in the fall.
            gain=0 if name=='Dead' else gain*np.sin(np.pi*u)**2
        if name=='Attack':gain*=np.sin(np.pi*u)**2
        for i in order:
            n=nodeNames[i];pi=dst.parent[i];dn=donorName.get(n)
            world[i]=world[pi]@trs_matrix(*dst.rest[i])
            if n=='Root':continue
            if n not in ns:
                # The fitted child uses its MM9 motion relative to its fitted parent.
                di=nd[dn];dp=donor.parent[di]
                rel=(rot(d[dp]).inv()*rot(d[di]))*(rot(dr[dp]).inv()*rot(dr[di])).inv()
                world[i,:3,:3]=(rot(world[pi])*R.from_rotvec(rel.as_rotvec()*gain)*rot(fr[pi]).inv()*rot(fr[i])).as_matrix()
                continue
            j=ns[n]; oldDelta=rot(old[j])*nativeRest[n].inv()
            delta=oldDelta
            if dn:
                dd=rot(d[nd[dn]])*donorRest[dn].inv()
                weight=gain
                if n.startswith('Tail'):weight*=.43 # upcurled MM8 tail rests across the flank
                if name=='Attack':
                    weight=0 if n not in ('Neck1','Head','Tail3','Tail4','Tail5') else weight*.55
                if n=='Jaw' and name=='Attack':weight=0
                delta=mix(oldDelta,dd,weight)
            elif n=='Tail6':
                delta=(rot(world[pi])*rot(fr[pi]).inv())*(rot(old[src.parent[j]])*rot(sr[src.parent[j]]).inv()).inv()*oldDelta
            world[i,:3,:3]=(delta*rot(fr[i])).as_matrix()
            if name=='Attack' and n=='Jaw':
                # Drive the hinge relative to the retargeted skull so the accepted 30-degree opening survives.
                world[i,:3,:3]=(rot(world[pi])*rot(fr[pi]).inv()*rot(sr[ns['Head']])*rot(old[ns['Head']]).inv()
                                *rot(old[j])*rot(sr[j]).inv()*rot(fr[i])).as_matrix()
            if n=='Spine1':
                p=old[j,:3,3].copy()
                if name in gait or name in ('Standing','Fidget','Hit'):
                    p+=(d[nd['Bone33'],:3,3]-dr[nd['Bone33'],:3,3])*[.09,.08,.04]
                world[i,:3,3]=p
            else:
                # MM8's original bone translations include the sub-key offsets of its authored attack and death.
                par=src.parent[j]
                local=rot(old[par]).inv().apply(old[j,:3,3]-old[par,:3,3])
                world[i,:3,3]=world[pi,:3,3]+(rot(world[pi])*rot(fr[pi]).inv()*rot(sr[par])).apply(local)
        if name in gait|{'Standing','Hit','Fidget'}:
            # Preserve the measured stance tracks; use the donor's elbow/hock plane and swing articulation.
            for s in 'LR':
                for kind,up,lo in [('Front','UpperArm','ForeArm'),('Hind','Thigh','Shin')]:
                    upper,lower,paw,toe=[nt[a+'_'+s] for a in (up,lo,kind+'Paw',kind+'Toe')]
                    was=ns[kind+'Paw_'+s];goal=old[was,:3,3].copy();origin=world[upper,:3,3]
                    if name=='Sprint':
                        # The MM8 recovery tucked the wrist into the elbow. Lengthen the free swing.
                        height=max(0,goal[1]-sr[was,1,3]);goal[1]-=.42*height*smooth(height/.075)
                    ab=fr[lower,:3,3]-fr[upper,:3,3];bc=fr[paw,:3,3]-fr[lower,:3,3]
                    L1,L2=map(np.linalg.norm,(ab,bc));line=vec(goal-origin)
                    length=np.clip(np.linalg.norm(goal-origin),abs(L1-L2)+.0001,L1+L2-.0001)
                    along=(L1**2-L2**2+length**2)/(2*length)
                    # Whole-limb swing lies in the donor's sagittal plane.
                    pole=np.array([.12*(1 if s=='L' else -1),0,-1 if kind=='Front' else 1])
                    perp=vec(pole-line*np.dot(pole,line))
                    elbow=origin+line*along+perp*np.sqrt(max(0,L1**2-along**2))
                    end=origin+line*length
                    for joint,v,direction in [(upper,ab,elbow-origin),(lower,bc,end-elbow)]:
                        initial=rot(world[joint])*rot(fr[joint]).inv()
                        world[joint,:3,:3]=(aim(initial.apply(v),direction)*initial*rot(fr[joint])).as_matrix()
                    world[lower,:3,3]=elbow;world[paw,:3,3]=end
                    # Keep toes flat in stance, adopt donor paw roll during flight.
                    swing=smooth((old[was,1,3]-sr[was,1,3]-.004)/.07)
                    oldP=rot(old[was])*rot(sr[was]).inv()*rot(fr[paw])
                    oldToe=rot(fr[paw]).inv()*rot(fr[toe])
                    toeRel=rot(world[paw]).inv()*rot(world[toe])
                    world[paw,:3,:3]=mix(oldP,rot(world[paw]),.60*swing).as_matrix()
                    world[toe,:3,:3]=(rot(world[paw])*mix(oldToe,toeRel,swing)).as_matrix()
                    world[toe,:3,3]=end+(rot(world[paw])*rot(fr[paw]).inv()).apply(fr[toe,:3,3]-fr[paw,:3,3])
        # Preserve the native floor/flight curve, with the fitted paws and sole geometry evaluated here.
        oldp=src.skinned_positions(old)[0][0]
        if name in gait:
            newp=dst.skinned_positions(world)[0][0]
            for (kind,s),mask in newsoles.items():
                oldy=oldp[oldsoles[kind,s],1].min()
                weight=1-smooth((oldy-.013)/.035)
                correction=(oldy-newp[mask,1].min())*weight
                up,lo=('UpperArm','ForeArm') if kind=='Front' else ('Thigh','Shin')
                # A reaching foreleg glides at the scapula; keep the loaded sole on its native track.
                world[[nt[n+'_'+s] for n in (up,lo,kind+'Paw',kind+'Toe')],1,3]+=correction
        oldLow=oldp[:,1].min()
        low=dst.skinned_positions(world)[0][0][:,1].min()
        world[joints,1,3]+=max(0,oldLow) - low
        records.append([decompose(np.linalg.inv(world[dst.parent[i]])@world[i]) for i in order])
    anim={'name':name,'channels':[],'samplers':[]}
    ti=g.append_accessor(times,'SCALAR')
    for ji,i in enumerate(order):
        for k,path,typ in [(0,'translation','VEC3'),(1,'rotation','VEC4')]:
            values=np.array([r[ji][k] for r in records])
            if k==1:
                for a in range(1,len(values)):
                    if np.dot(values[a],values[a-1])<0:values[a]*=-1
            rest=dst.rest[i][k]
            if np.max(abs(values-rest))<2e-6:continue
            anim['channels'].append({'sampler':len(anim['samplers']),'target':dict(node=i,path=path)})
            anim['samplers'].append(dict(input=ti,output=g.append_accessor(values,typ),interpolation='LINEAR'))
    g.json['animations'].append(anim)
    print(name,len(times),flush=True)
# Compact superseded source animation accessors, retaining custom material maps/references.
sys.path.insert(0,str(REPO/'tools'))
from merge_head_material import compact
g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin);g.write(OUT)
