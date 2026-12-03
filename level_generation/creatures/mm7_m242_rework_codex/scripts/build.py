"""Fit MM9 GHOST joint frames to the MM7 bone shell; keep the six MM7 tatter chains."""
from common import *
from hands import fit_digits
from scipy.spatial.transform import Rotation as R
from scipy.interpolate import PchipInterpolator
from convert_abc_model import read_abc
from merge_head_material import compact
import hashlib

def unit(v):return v/np.linalg.norm(v)
def between(a,b):
    return R.align_vectors([unit(b)],[unit(a)])[0].as_matrix()
def mix(a,b,x):
    return a@R.from_rotvec(R.from_matrix(a.T@b).as_rotvec()*x).as_matrix()
def ease(x):
    x=np.clip(x,0.,1.);return x*x*(3-2*x)
def rigid(m):
    # Blender's GLB exporter can leave roundoff in its node scales.
    return R.from_matrix(m[:3,:3]).as_matrix()

def axial_part(matrix,axis):
    q=R.from_matrix(matrix).as_quat()
    angle=2*np.arctan2(q[:3]@axis,q[3])
    return (angle+np.pi)%(2*np.pi)-np.pi

def hinge(name,local,fit,idx):
    # The radius/ulna may roll, but the rigid humerus and forearm can only bend in one plane.
    s=name[2]
    u,f,h=[fit[idx[f'B_{s}_{v}']] for v in ('UpperArm','Forearm','Hand')]
    upper=unit(f[:3,3]-u[:3,3]);lower=unit(h[:3,3]-f[:3,3])
    upper_local=rigid(u).T@upper
    if name.endswith('UpperArm'):
        parent=fit[idx[f'B_{s}_Clavicle']]
        neutral=rigid(parent).T@rigid(u)
        roll=axial_part(neutral.T@local,upper_local)
        return local@R.from_rotvec(upper_local*(np.clip(roll,-.96,.96)-roll)).as_matrix()
    neutral=rigid(u).T@rigid(f)
    normal=unit(rigid(u).T@np.cross(upper,lower)); axis=rigid(f).T@lower
    aim=local@axis
    def flex(vec):return np.arctan2(normal@np.cross(upper_local,vec),upper_local@vec)
    bend=np.clip(flex(aim),np.radians(3),np.radians(135))-flex(neutral@axis)
    roll=np.clip(axial_part(neutral.T@local,axis),-1.30,1.30)
    return R.from_rotvec(normal*bend).as_matrix()@neutral@R.from_rotvec(axis*roll).as_matrix()

def build():
    assert hashlib.sha256(OLD.read_bytes()).hexdigest()=='bd539b8aadb9e88030160b13af577078b3817efcc5aae1858916063b4a6b8023'
    old=Model(Glb(OLD)); g=Glb(OLD);donor=Model(Glb(DONOR))
    nodes=g.json['nodes']; names={n['name']:i for i,n in enumerate(nodes)}
    di={n['name']:i for i,n in enumerate(donor.glb.json['nodes'])}
    abc=read_abc(REPO/'mm9/extracted/MODELS/MODELS/GHOST.abc')
    events={a.name:{k.event:k.time_ms/1000 for k in a.keyframes if k.event} for a in abc.animations}
    assert all(abs(donor.clip_times(a.name)[-1]-a.keyframes[-1].time_ms/1000)<1e-5 for a in abc.animations)
    impact=1.164;strike=events['HattackAir1']['Rattack']
    ref=old.world({}); fit=ref.copy()
    # Reflect the source across the sagittal plane, as in the MM9 GHOST runtime.
    mirror=np.diag([-1.,1.,1.,1.])
    dr=mirror@donor.world({})@mirror
    mapping={'B_Pelvis':'XCENTER','B_Spine':'Xspine','B_Spine1':'Xspine1','B_Spine2':'Xspine2','B_Head':'Xhead'}
    for side,end in [('L',''),('R','01')]:
        for own,other in [('Clavicle','Zarmbase'),('UpperArm','Zarmpiv'),('Forearm','Zarm'),('Hand','Zhand')]:
            mapping[f'B_{side}_{own}']=other+end
    robe={}
    donor_chains={'CF':['Yfront','YfA','YfB','YfC'],'CB':['Yback','YbA','YbB','YbC'],
        'LF':['Yfrontrit','YfrA','YfrB','YfrC'],'RF':['Yfrontleft','YflA','YflB','YflC'],
        'LB':['Yrit','YbrA','YbrB','YbrC'],'RB':['Yleft','YblA','YblB','YblC']}
    for column,chain in donor_chains.items():
        for k,d in enumerate(chain):
            n=f'Robe_{column}_{k+1}'
            robe[n]=d
            child=di[d]+1 if k!=3 else di[d]
            parent=di[d] if k!=3 else di[d]-1
            aim=dr[child,:3,3]-dr[parent,:3,3]
            fit[names[n],:3,:3]=between(aim,[0,-1.,0.])@dr[di[d],:3,:3]
    rest_air=mirror@donor.world(donor.sample('standair',0))@mirror
    chains=fit_digits(g,old,fit,names)
    children={'B_Pelvis':'B_Spine','B_Spine':'B_Spine1','B_Spine1':'B_Spine2'}
    for s in 'LR':
        for a,b in [('Clavicle','UpperArm'),('UpperArm','Forearm'),('Forearm','Hand')]:children[f'B_{s}_{a}']=f'B_{s}_{b}'
    for n,d in mapping.items():
        i,j=names[n],di[d];align=np.eye(3)
        if n in children:
            c=children[n]
            align=between(dr[di[mapping[c]],:3,3]-dr[j,:3,3],fit[names[c],:3,3]-fit[i,:3,3])
        elif n.endswith('_Hand'):
            align=between(dr[j+2,:3,3]-dr[j,:3,3],fit[names[n.replace('Hand','Finger2')],:3,3]-fit[i,:3,3])
        fit[i,:3,:3]=align@dr[j,:3,:3]
    for i in old.joints:
        j=old.parent[i]
        loc=np.linalg.solve(fit[j],fit[i])
        nodes[i].update(translation=loc[:3,3].tolist(),rotation=R.from_matrix(loc[:3,:3]).as_quat().tolist())
        nodes[i].pop('scale',None)
    g.json['skins'][0]['inverseBindMatrices']=g.append_accessor(np.linalg.inv(fit[old.joints]).transpose(0,2,1).reshape(-1,16),'MAT4')
    import cloth_fit
    cloth_fit.apply(g)
    cloth_fit.weights(g)
    rig=Model(g)
    assert np.max(abs(rig.world({})[old.joints]@rig.inverse_binds - np.eye(4)))<1e-5
    save('fit.json',dict(donor_sha256=hashlib.sha256(DONOR.read_bytes()).hexdigest(),events=events,joints={
        n:dict(donor=d,pivot=fit[names[n],:3,3].tolist(),basis=fit[names[n],:3,:3].tolist()) for n,d in (mapping|robe).items()},phalanges=chains))
    g.json['animations']=[]
    roles={'Standing':'standair','Walking':'Flap','Attack':'HattackAir1','Hit':'winceAir1','Fidget':'fidgetair1','Death':None,'Dead':None}
    rest=rig.world({});start={};I=np.eye(3)
    for role,src in roles.items():
        duration=old.clip_times(role)[-1];ts=np.unique(np.r_[np.linspace(0,duration,round(duration*48)+1),impact if role=='Attack' else 0])
        if role=='Attack':
            warp=PchipInterpolator([0,.53,.88,impact,1.44,duration],[0,.09,.19,strike,.65,.8])
            lung=PchipInterpolator([0,.58,.88,impact,1.33,duration],[0,-.045,-.06,.53,.39,0])
        channels={};dt=donor.clip_times(src)[-1] if src else 0
        for t in ts:
            phase=t/duration
            ow=old.world(old.sample(role,float(t)))
            if src:
                donort=float(warp(t)) if role=='Attack' else phase*dt
                dw=mirror@donor.world(donor.sample(src,donort))@mirror
            matrices={}; native_local={};corpse_parents={}
            for i in old.order:
                j=old.parent[i];name=nodes[i]['name']
                if i not in old.joints:
                    matrices[i]=fit[i];continue
                # Express the old motion in the new bone basis. Fixed-length fingers follow their rigid palm in the native collapse.
                anchor=i
                if 'Finger' in name:anchor=names[name.split('Finger')[0]+'Hand']
                native=rigid(ow[anchor])@rigid(ref[anchor]).T@rigid(fit[i])
                native_local[i]=native
                nat_parent=native_local.get(j,rigid(fit[j]))
                desired=nat_parent.T@native
                loc=np.linalg.solve(fit[j],fit[i])[:3,3]
                if name=='B_Pelvis':
                    loc=ow[i,:3,3].copy()
                    if src and role!='Attack':
                        loc[1]+=.22*(dw[di['XCENTER'],1,3]-dr[di['XCENTER'],1,3])
                    if role=='Attack':loc[2]=ref[i,2,3]+float(lung(t))
                if src and name in mapping:
                    d=di[mapping[name]]
                    # Compare target and donor in the parent's animated frame. Head follows the MM7 neck.
                    if name=='B_Head':
                        # The donor head floats freely and can spin through the jacket. The skull is attached:
                        # borrow facing and lift inside the repaired cowl's range, in the MM7 neck frame.
                        forward=dw[d,:3,:3]@dr[d,:3,:3].T@np.array([0.,0.,1.])
                        target=desired@R.from_rotvec(rigid(fit[i]).T@np.array([-forward[1]*.32,forward[0]*.35,0])).as_matrix()
                    else:
                        dp=donor.parent[d]
                        target=rigid(fit[j]).T@dr[dp,:3,:3]@dw[dp,:3,:3].T@dw[d,:3,:3] if j not in native_local else dw[dp,:3,:3].T@dw[d,:3,:3]
                    gain=({'Attack':.92,'Walking':.54,'Standing':.59,'Hit':.85,'Fidget':.83}[role]
                          if name.endswith(('UpperArm','Forearm','Hand','Clavicle')) else .38)
                    if name=='B_Head':gain=.65
                    if role=='Attack' and name in ('B_Pelvis','B_Spine','B_Spine1','B_Spine2'):
                        gain=.70
                    if name=='B_Pelvis' and role=='Walking':gain=.18
                    if name.endswith('Hand'):
                        neutral=rigid(fit[j]).T@rigid(fit[i])
                        delta=R.from_matrix(neutral.T@target).as_rotvec()
                        target=neutral@R.from_rotvec(delta*min(1.,np.radians(47)/max(np.linalg.norm(delta),1e-9))).as_matrix()
                    desired=mix(desired,target,gain)
                if role=='Attack' and name.endswith(('UpperArm','Forearm')):
                    c=children[name]; d=di[mapping[name]];dc=di[mapping[c]]
                    axis=rigid(fit[i]).T@(fit[names[c],:3,3]-fit[i,:3,3])
                    parent=rigid(matrices[j])
                    posed=parent@desired@axis
                    aim=dw[dc,:3,3]-dw[d,:3,3]
                    reach=ease((t-.85)/.30)*ease((1.48-t)/.31)
                    aim=unit(aim)+np.array([0,.38,.50])*reach
                    adjust=between(posed,aim)
                    desired=parent.T@mix(I,adjust,.80)@parent@desired
                if role in ('Death','Dead'):
                    settle=1. if role=='Dead' else ease((phase-.33)/.59)
                    # Continue the original forward collapse. The claws open on the floor and the empty train
                    # fans out behind the pelvis; the whole posed mesh sets its final vertical translation.
                    fall=R.from_euler('yx',[146,86],degrees=True).as_matrix()
                    if name=='B_Neck':fall=fall@R.from_euler('y',4,degrees=True).as_matrix()
                    if name=='B_Head':fall=fall@R.from_euler('y',9,degrees=True).as_matrix()
                    if name.endswith(('UpperArm','Forearm','Hand')) or 'Finger' in name:
                        side=1 if '_L_' in name else -1
                        fall=R.from_euler('z',side*.19).as_matrix()@fall
                    corpse=fall@rigid(fit[i])
                    corpse_local=corpse_parents.get(j,I).T@corpse
                    corpse_parents[i]=corpse
                    desired=mix(desired,corpse_local,settle)
                if src and 'Finger' in name:
                    side=name[2];suf='' if side=='L' else '01'
                    digit=int(name.split('Finger')[1][0]);seg=sum('Finger' in nodes[k]['name'] for k in [j,old.parent[j]])
                    d=di['Zfing'+'ABC'[seg]+suf];dp=donor.parent[d]
                    delta=R.from_matrix((dr[dp,:3,:3].T@dr[d,:3,:3]).T@(dw[dp,:3,:3].T@dw[d,:3,:3])).as_rotvec()
                    # The phalanges already curve inward at bind. Retain the curl excursion about their measured transverse axis.
                    ax=unit(np.cross([1 if side=='L' else -1,0,.4],[0,-1,0]))
                    motion=np.clip((dr[d,:3,:3]@delta)@ax,-.65,.65)*(.34 if digit==0 else .60)
                    desired=desired@R.from_rotvec(rigid(fit[i]).T@ax*motion).as_matrix()
                if name=='B_Pelvis' and role not in ('Death','Dead'):
                    loc[1]-=.020
                if role not in ('Walking','Standing','Dead'):
                    amount=ease(t/.18)
                    if role!='Death':amount=min(amount,ease((duration-t)/.18))
                    if amount<1:
                        st,sr=start[i]
                        desired=mix(sr,desired,amount)
                        loc=(1-amount)*st+amount*loc
                if role=='Fidget' and name=='B_R_UpperArm':
                    factor=np.exp(-((t-2.12)/.28)**2)
                    parent=rigid(matrices[j])
                    desired=parent.T@R.from_rotvec([0,-.24*factor,-.12*factor]).as_matrix()@parent@desired
                if name in robe:
                    # All six columns share a cross-section transform. A living tail follows the donor-driven
                    # second ring; its inherited bind curvature supplies the tapered end of the flying train.
                    center=names['Robe_CB_1'];drive=names['Robe_CB_2'];pelvis=names['B_Pelvis']
                    turn=rigid(ow[drive])@rigid(ref[drive]).T
                    if src:
                        d=di[robe['Robe_CB_2']]
                        turn=mix(I,rigid(dw[d])@rigid(rest_air[d]).T,.09)@turn
                    else:
                        settle=1. if role=='Dead' else ease((phase-.33)/.59)
                        turn=mix(turn,R.from_euler('yx',[146,86],degrees=True).as_matrix(),settle)
                    if role=='Standing' and t==0:standing_turn=turn.copy()
                    if role not in ('Walking','Standing','Dead'):
                        amount=ease(t/.18)
                        if role!='Death':amount=min(amount,ease((duration-t)/.18))
                        turn=mix(standing_turn,turn,amount)
                    pivot=matrices[pelvis][:3,3]+rigid(matrices[pelvis])@rigid(fit[pelvis]).T@(fit[center,:3,3]-fit[pelvis,:3,3])
                    dst=pivot+turn@(fit[i,:3,3]-fit[center,:3,3])
                    desired=rigid(matrices[j]).T@turn@rigid(fit[i])
                    loc=rigid(matrices[j]).T@(dst-matrices[j][:3,3])
                if name.endswith(('UpperArm','Forearm')):
                    desired=hinge(name,desired,fit,names)
                if role=='Standing' and t==0:start[i]=(loc.copy(),desired.copy())
                mat=np.eye(4);mat[:3,:3]=desired;mat[:3,3]=loc
                matrices[i]=matrices[j]@mat
                channels.setdefault(i,[]).append((loc,R.from_matrix(desired).as_quat()))
            if role in ('Death','Dead'):
                settle=1. if role=='Dead' else ease((phase-.33)/.59)
                if settle:
                    # Use real LOD0 geometry, since holding the pre-collapse pelvis leaves the empty robe floating.
                    points=rig.skinned_positions(np.stack([matrices[k] for k in range(len(nodes))]))[0][0]
                    low=points[:,1].min()
                    channels[names['B_Pelvis']][-1][0][1]-=min(low,settle*low)
        anim=dict(name=role,samplers=[],channels=[])
        times=g.append_accessor(ts,'SCALAR')
        for i,entries in channels.items():
            for k,(path,kind) in enumerate([('translation','VEC3'),('rotation','VEC4')]):
                values=np.array([v[k] for v in entries])
                if k:
                    flip=np.sign(np.sum(values[1:]*values[:-1],axis=1));values[1:]*=np.cumprod(flip)[:,None]
                if k and role in ('Hit','Fidget','Attack','Death') and nodes[i]['name'].endswith(('UpperArm','Forearm','Hand','Clavicle','Spine','Spine1','Spine2','Neck','Head')):
                    from scipy.ndimage import gaussian_filter1d
                    smooth=gaussian_filter1d(values,2.1,axis=0,mode='nearest')
                    gain=ease(ts/.12)*ease((duration-ts)/.12)
                    values=(1-gain[:,None])*values+gain[:,None]*smooth
                    values/=np.linalg.norm(values,axis=1)[:,None]
                if role in ('Walking','Standing'):
                    if k and values[-1]@values[0]<0: last=-values[0]
                    else:last=values[0]
                    values+=ease(ts/duration)[:,None]*(last-values[-1])
                    if k:values/=np.linalg.norm(values,axis=1)[:,None]
                if np.allclose(values,rig.rest[i][k],atol=2e-6) or (k and np.allclose(values,-rig.rest[i][k],atol=2e-6)):continue
                a=g.append_accessor(values,kind)
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
                anim['samplers'].append(dict(input=times,output=a,interpolation='LINEAR'))
        g.json['animations'].append(anim)
    from far_geometry import repair
    repair(g,rig)
    g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin)
    g.write(OUT)
if __name__=='__main__':build()
