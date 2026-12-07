"""Retarget the boot contacts without propagating foot impacts into the shoulders. Preserve the authored knee plane."""
from pathlib import Path
import sys
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial.transform import Rotation
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
src=Glb(P/'work/06_clips.glb');m=Model(src);out=Glb(P/'work/09_preclearance.glb')
names=[n['name'] for n in src.json['nodes']]; W0=m.world({}); up=np.array([0.,1.,0.])
def align(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
    return Rotation.from_quat(np.r_[np.cross(a,b),1+np.dot(a,b)]).as_matrix()
def settrack(an,node,kind,values):
    ch=next(c for c in an['channels'] if c['target']==dict(node=node,path=kind))
    out_i=an['samplers'][ch['sampler']]['output'];acc=out.json['accessors'][out_i];v=out.json['bufferViews'][acc['bufferView']]
    v0=v.get('byteOffset',0)+acc.get('byteOffset',0);data=np.asarray(values,dtype='<f4')
    assert len(data)==acc['count'] and np.isfinite(data).all()
    out.bin[v0:v0+data.nbytes]=data.tobytes()
    if 'min' in acc:acc['min']=data.min(0).tolist();acc['max']=data.max(0).tolist()
pr=m.primitives[0];dominant=pr['joints'][np.arange(len(pr['weights'])),pr['weights'].argmax(1)]
legs={s:[names.index('Bip01 '+s+' '+k) for k in ['Thigh','Calf','Foot','Toe0']] for s in 'LR'}
boots={s:np.isin(dominant,ids[2:]) for s,ids in legs.items()}
for an in out.json['animations']:
    clip=an['name'];ts=np.asarray(m.clip_times(clip)); poses=[m.sample(clip,t) for t in ts]
    worlds=np.array([m.world(p) for p in poses]); additions={}
    if clip=='Walking':
        for channel in an['channels']:
            target=channel['target'];node=target['node'];path=target['path']
            additions[node,path]=[pose[node][0 if path=='translation' else 1] for pose in poses]
    for s in 'LR':
        h=names.index('Bip01 '+s+' Hand');rq=Rotation.from_quat(m.rest[h][1])
        vec=(rq.inv()*Rotation.from_quat([p[h][1] for p in poses])).as_rotvec();angles=np.linalg.norm(vec,axis=1)
        # Keep small wrist gestures intact; smoothly compress excursions beyond 37 degrees.
        base,room=np.radians([37,21]);new=np.minimum(angles,base)+room*np.tanh(np.maximum(angles-base,0)/room)
        additions[h,'rotation']=(rq*Rotation.from_rotvec(vec*(new/np.maximum(angles,1e-10))[:,None])).as_quat()
    if clip in ('Standing','Fidget','Hit','Death','Dead'):
        clav=names.index('Bip01 L Clavicle');par=m.parent[clav]
        # The MM7 tunic is wider at the sleeve. Place the left shoulder 24 mm out along the chest axis.
        additions[clav,'translation']=[p[clav][0]+W0[par,:3,:3].T@np.array([.008 if clip=='Hit' else .024,0,0]) for p in poses]
    if clip in ('Walking','Jog','Death','Dead'):
        lateral=np.zeros(len(ts))
        feet=np.array([[points[0][0][boots[s],1].min() for s in 'LR'] for points in [m.skinned_positions(w) for w in worlds]])
        if clip=='Walking':
            lift=-gaussian_filter1d(feet.min(1)[:-1],4,mode='wrap');lift=np.r_[lift,lift[0]]-.037
            # The donor holds its pelvis on the midline. Transfer weight over each supporting foot.
            lateral=.029*np.cos(2*np.pi*(ts/ts[-1]-.0625))
            for si,s in enumerate('LR'):
                hip,knee,ankle,toe=legs[s];qs=[[],[],[]]
                # The donor's support leg is straight, so the off-line knee residual gives no bend direction and the
                # 37 mm drop bent the knees outward (bow legs, Discord 2026-12-07). Take the knee hinge from the deepest
                # swing bend in the thigh's frame and use it wherever the donor leg is nearly straight.
                HK=worlds[:,knee,:3,3]-worlds[:,hip,:3,3];KA=worlds[:,ankle,:3,3]-worlds[:,knee,:3,3]
                cosflex=np.einsum('ij,ij->i',HK,KA)/np.linalg.norm(HK,axis=1)/np.linalg.norm(KA,axis=1)
                flex=np.degrees(np.arccos(np.clip(cosflex,-1,1)));deep=int(flex.argmax())
                hinge=np.cross(HK[deep],KA[deep]);hinge=worlds[deep,hip,:3,:3].T@(hinge/np.linalg.norm(hinge))
                straight=np.clip((15.-flex)/10.,0,1);straight*=straight*(3-2*straight)
                # Plant the toe at a constant ground speed from heel strike through toe-off.
                phase=((ts-(.06 if s=='L' else .56)+.5)%1)-.5
                stance=np.abs(phase)<.21
                step_speed=1.35
                anchor=np.median(worlds[stance,toe,2,3]+step_speed*phase[stance])
                for i,w in enumerate(worlds):
                    H,K,A=w[[hip,knee,ankle],:3,3]
                    diff=feet[i,si]-feet[i].min()
                    influence=np.clip(1.-diff/.065,0,1);influence*=influence*(3-2*influence)
                    dy=(-feet[i].min()-lift[i])*influence
                    fade=np.clip((.30-abs(phase[i]))/.09,0,1);fade*=fade*(3-2*fade)
                    fore=(anchor-step_speed*phase[i]-w[toe,2,3])*fade
                    V=A+up*dy-H+np.array([-lateral[i]*influence,0,fore]);axis=V/np.linalg.norm(V)
                    l1=np.linalg.norm(K-H);l2=np.linalg.norm(A-K);distance=np.clip(np.linalg.norm(V),abs(l1-l2)+1e-7,l1+l2-1e-6)
                    along=(l1*l1-l2*l2+distance**2)/(2*distance)
                    bend=K-H-axis*np.dot(K-H,axis);bend/=np.linalg.norm(bend)
                    hinged=np.cross(axis,w[hip,:3,:3]@hinge);hinged/=np.linalg.norm(hinged)
                    bend=(1-straight[i])*bend+straight[i]*hinged;bend/=np.linalg.norm(bend)
                    newK=H+axis*along+bend*np.sqrt(max(0,l1*l1-along*along));newA=H+axis*distance
                    rh=align(K-H,newK-H)@w[hip,:3,:3];rk=align(A-K,newA-newK)@w[knee,:3,:3]
                    for q,mat in zip(qs,[w[m.parent[hip],:3,:3].T@rh,rh.T@rk,rk.T@w[ankle,:3,:3]]):
                        q.append(Rotation.from_matrix(mat).as_quat())
                for joint,q in zip([hip,knee,ankle],qs):additions[joint,'rotation']=q
        elif clip=='Jog':
            # Running has an airborne phase. Preserve it and place the lowest contact on the ground.
            lift=np.full(len(ts),-feet.min())
        else:
            low=m.lowest('Dead',0.)
            f=ts/max(ts[-1],1e-8);f=f*f*(3-2*f)
            lift=-low*np.ones(len(ts)) if clip=='Dead' else -.0237*(1-f)-low*f
        for ri in m.root_joints:
            additions[ri,'translation']=[p[ri][0]+up*dy+np.array([sx,0,0]) for p,dy,sx in zip(poses,lift,lateral)]
    for (node,kind),values in additions.items():
        values=np.array(values)
        if clip=='Walking':
            if kind=='rotation':
                for i in range(1,len(values)):
                    if np.dot(values[i-1],values[i])<0:values[i]*=-1
            values[-1]=values[0]
        settrack(an,node,kind,values)
out.write(P/(sys.argv[1] if len(sys.argv)>1 else 'work/10_clear.glb'))
