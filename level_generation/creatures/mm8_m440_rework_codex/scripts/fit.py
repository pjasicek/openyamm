"""Fit the true-handed Trellborg core and its motion to the MM8 mesh in glTF (+Y up, +Z forward)."""
from pathlib import Path
import sys, json, hashlib
import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
import yaml

P = Path(__file__).resolve().parents[1]
C = P.parent
REPO = C.parents[1]
B = P/'work/before_rework'
SRC = C/'mm9_trellborg_claude/source/true/trellborg1_true.glb'
BODY = B/'mm8_m440.glb'
OUT = P/'export/mm8_m440.glb'
sys.path[:0] = [str(C/'claude_shared/floor'), str(REPO/'tools'), str(C/'mm7_m398_rework_codex/scripts')]
from glb_pose import Model, Glb, slerp
from merge_head_material import compact
from boots import swing, direction
import review_mesh

def write(g, path):
    g.json, g.bin = compact(g.json,g.bin)
    g.json['buffers'][0]['byteLength'] = len(g.bin)
    g.write(path)

def basis(a,b):
    x=direction(a)
    y=direction(b-x*np.dot(x,b))
    return np.column_stack((x,y,np.cross(x,y)))

def angle_blend(a,b,t):
    return R.from_quat(slerp(R.from_matrix(a).as_quat(),R.from_matrix(b).as_quat(),t)).as_matrix()

def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

def build():
    assert hashlib.sha256(BODY.read_bytes()).hexdigest()=='5fedd0d74c1cf003331648caa1f01c79a3e29747a6cde0de1b6d087bd2d31a8a'
    g=Glb(BODY); old=Model(g); d=Model(Glb(SRC))
    nodes=g.json['nodes']; names=[n['name'] for n in nodes]; ix={n:i for i,n in enumerate(names)}
    dn={n['name']:i for i,n in enumerate(d.glb.json['nodes'])}
    mapped={i:dn['Bip01 '+n[2:].replace('_',' ')] for i,n in enumerate(names)
            if n.startswith('B_') and 'Finger' not in n and 'Twist' not in n}
    inv={j:i for i,j in mapped.items()}
    ow=old.world({}); dw=d.world({}); native=old.world(old.sample('Standing',0))
    rest=ow.copy(); parent=list(old.parent)
    for i,j in mapped.items():
        parent[i]=inv.get(d.parent[j],ix['Rig'])
        rest[i,:3,:3]=dw[j,:3,:3]
    for side in 'LR':
        for a,b in [('Clavicle','UpperArm'),('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot'),('Foot','Toe0')]:
            i,k=[ix['B_'+side+'_'+n] for n in (a,b)]
            rest[i,:3,:3]=swing(dw[mapped[k],:3,3]-dw[mapped[i],:3,3],ow[k,:3,3]-ow[i,:3,3])@dw[mapped[i],:3,:3]
    # The donor has a single mitten joint on each side. Graft the MM8 skin's fifteen weighted
    # joints per hand, four twist helpers and the actual Club socket onto the fitted core.
    for n in nodes: n.pop('children',None)
    for i,j in enumerate(parent):
        if j<0: continue
        nodes[j].setdefault('children',[]).append(i)
        local=np.linalg.solve(rest[j],rest[i])
        nodes[i].update(translation=local[:3,3].tolist(),rotation=R.from_matrix(local[:3,:3]).as_quat().tolist())
    ib=np.linalg.inv(rest[old.joints]).transpose(0,2,1).reshape(-1,16)
    g.json['skins'][0]['inverseBindMatrices']=g.append_accessor(ib,'MAT4')
    rig=Model(g); assert np.max(abs(rig.world({})[rig.joints]@rig.inverse_binds-np.eye(4)))<1e-5
    donor_guard=d.world(d.sample('stand',0))
    club=Model(Glb(B/'mm8_m440_club.glb')); prop=club.skinned_positions(club.world({}))[0][0]
    tip=prop[np.linalg.norm(prop,axis=1).argmax()]
    dclub=d.primitives[-1]['positions']; yc=dn['Yclub']
    dtip=dclub[np.linalg.norm(dclub-dw[yc,:3,3],axis=1).argmax()]
    daxis=dw[yc,:3,:3].T@(dtip-dw[yc,:3,3])
    h=ix['B_R_Hand']; sock=ix['Club']
    # Preserve the measured digit poses and shaft placement in the wrist's coordinate frame.
    held=np.linalg.solve(native[h],native[sock])
    local_axis=held[:3,:3]@tip
    native_shaft=native[sock,:3,:3]@tip
    pelvis=ix['B_Pelvis']
    gait={'Walking':(1.59,.84,.105,.50,.75),'Running':(1.84,.62,.148,.44,.17),
          'Jog':(1.81,.61,.140,.47,.17),'Sprint':(2.12,.43,.185,.40,.17)}
    roles={'Standing':('stand',2.),'Walking':('walk',.84),'Running':('run',.62),'Jog':('run',.61),'Sprint':('run',.43),
           'Attack':('Hattack1',1.45),'Hit':('wince1',.625),'Fidget':('fidget1',1.75),'Death':('die1',1.3),'Dead':('die1',1.)}
    # A monotone action-time curve gives the raised pose room before the MM8 downswing.
    clock=PchipInterpolator([0,.42,.69,.955,1.15,1.45],[0,.105,.19,.333,.462,.6])
    free=[i for i,n in enumerate(names) if 'B_L_Finger' in n]
    hand_ids=[i for i,n in enumerate(names) if 'Finger' in n or n=='Club']
    basis_change=ow[:,:3,:3].transpose(0,2,1)@rest[:,:3,:3]
    posed_old={r:old.clip_times(r)[-1] for r in roles}
    feet={s:[ix['B_'+s+'_'+n] for n in ('Thigh','Calf','Foot','Toe0')] for s in 'LR'}
    guard=old.sample('Standing',0)
    actions=[]
    for role,(src,duration) in roles.items():
        rt=np.linspace(0,duration,max(2,round(duration*60)+1))
        sd=d.clip_times(src)[-1]
        phases=rt/duration; times=clock(rt) if role=='Attack' else phases*sd
        if role in gait:
            cycle=np.array([d.world(d.sample(src,float(v))) for v in np.linspace(0,sd,32,endpoint=False)])
            heights={}
            for side,(th,ca,ft,toe) in feet.items():
                samples=cycle[:,mapped[ft],1,3]
                heights[side]=(np.min(samples),np.ptp(samples))
            mean={j:R.from_matrix(cycle[:,j,:3,:3]).mean().as_matrix() for j in [*mapped.values(),yc]}
        fidget0=d.world(d.sample(src,0)) if role=='Fidget' else None
        previous={}
        clearance=np.zeros(len(rt))
        local_t=np.zeros((len(rt),len(nodes),3));local_q=np.zeros((len(rt),len(nodes),4))
        for k,(t,u,st) in enumerate(zip(rt,phases,times)):
            wd=d.world(d.sample(src,float(sd if role=='Dead' else st)))
            source=old.sample(role,float(u*posed_old[role]))
            npose=old.world(source); Q=rest[:,:3,:3].copy()
            # Map directions in world space. A local quaternion copy would mix the two shoulder frames.
            for i,j in mapped.items():
                offset=wd[j,:3,:3]@donor_guard[j,:3,:3].T@native[i,:3,:3]@basis_change[i]
                if role in ('Death','Dead'):
                    frac=smooth(st/.48)
                elif role=='Attack':
                    frac=smooth(st/.09)*smooth((sd-st)/.095)
                elif role in gait:
                    frac=.72 if any(x in names[i] for x in ('Arm','Hand','Clavicle')) else .82
                else:
                    frac=.2 if role=='Standing' else .45
                # Direct orientations are expressed in the fitted donor rest frame. Rest fit is
                # already accounted for by the offsets from each pivot to its child.
                direct=wd[j,:3,:3]
                Q[i]=angle_blend(offset,direct,float(frac))
                if role=='Hit':
                    # The stockier MM8 left gauntlet collides when it follows the full mitten recoil.
                    amount=.62
                    Q[i]=angle_blend(native[i,:3,:3]@basis_change[i],Q[i],amount)
                if role=='Fidget' and 'B_L_' in names[i] and any(x in names[i] for x in ('Clavicle','Arm','Hand','Forearm')):
                    # Follow the donor's continuous orientation relative to its first fidget pose.
                    delta=R.from_matrix(wd[j,:3,:3]@fidget0[j,:3,:3].T).as_quat()
                    if delta@previous.get(i,np.array([0.,0.,0.,1.]))<0:delta=-delta
                    previous[i]=delta
                    v=delta[:3]; theta=2*np.arctan2(np.linalg.norm(v),delta[3])
                    change=R.from_rotvec(v*(.28*theta/max(1e-10,np.linalg.norm(v)))).as_matrix()
                    Q[i]=change@native[i,:3,:3]@basis_change[i]
                if role in gait and any(v in names[i] for v in ('Arm','Forearm','Hand','Clavicle')):
                    sway=wd[j,:3,:3]@mean[j].T
                    Q[i]=angle_blend(np.eye(3),sway,.32)@native[i,:3,:3]@basis_change[i]
            if role in roles:
                # Copy the donor club's axis to a wrist holding a rigid club. Twist about that
                # axis stays near the mapped anatomical wrist, including during follow-through.
                aim=wd[yc,:3,:3]@daxis
                idle_aim=wd[yc,:3,:3]@donor_guard[yc,:3,:3].T@native_shaft
                if role in ('Attack','Death','Dead'):
                    f=smooth(st/.09)*(smooth((sd-st)/.1) if role=='Attack' else 1)
                else: f=.32
                target=angle_blend(np.eye(3),swing(idle_aim,aim),float(f))@idle_aim
                if role in gait:
                    target=angle_blend(np.eye(3),wd[yc,:3,:3]@mean[yc].T,.28)@native_shaft
                target_wrist=Q[h]@basis_change[h].T
                Q[h]=swing(target_wrist@local_axis,target)@Q[h]
            # Late in the blow, carry the elbow a little outward as the hand passes the apron.
            if role=='Attack':
                angle=.13*np.exp(-((t-1.205)/.12)**2)
                raised=R.from_rotvec([0,0,-angle]).as_matrix()
                for part in ('UpperArm','Forearm','Hand'):
                    i=ix['B_R_'+part];Q[i]=raised@Q[i]
            if role=='Walking':
                i=ix['B_L_Hand']
                palm=direction(np.cross(ow[ix['B_L_Finger1'],:3,3]-ow[i,:3,3],ow[ix['B_L_Finger4'],:3,3]-ow[i,:3,3]))*-1
                facing=Q[i]@rest[i,:3,:3].T@palm
                goal=direction(np.array([-1.,0.,-.18]))
                Q[i]=angle_blend(np.eye(3),swing(facing,goal),.43)@Q[i]
            for i in rig.order:
                par=parent[i]
                if i in hand_ids:
                    if i==sock: rel=held[:3,:3]
                    elif i in free: rel=np.linalg.solve(npose[par,:3,:3],npose[i,:3,:3])
                    else: rel=np.linalg.solve(native[par,:3,:3],native[i,:3,:3])
                    Q[i]=Q[par]@basis_change[par].T@rel
                elif 'Twist' in names[i]:
                    child=ix[names[par].replace('UpperArm','Forearm') if 'UpperArm' in names[i] else names[par].replace('Forearm','Hand')]
                    # Half of the child's axial rotation, without dragging the elbow or wrist.
                    delta=Q[par].T@Q[child]@rest[child,:3,:3].T@rest[par,:3,:3]
                    axis=direction(rest[par,:3,:3].T@(ow[child,:3,3]-ow[par,:3,3]))
                    q=R.from_matrix(delta).as_quat(); tq=np.r_[axis*(q[:3]@axis),q[3]]
                    half=slerp(np.array([0,0,0,1.]),tq/np.linalg.norm(tq),.5)
                    Q[i]=Q[par]@R.from_quat(half).as_matrix()@rest[par,:3,:3].T@rest[i,:3,:3]
            root=native[pelvis,:3,3]+.69*(wd[mapped[pelvis],:3,3]-donor_guard[mapped[pelvis],:3,3])
            # Scale the donor's sway onto the broad MM8 stance and solve knees in their donor planes.
            if role in gait:
                stride,_,lift,stance,start=gait[role]
                root[2]=-.035
                root[1]=(.772 if role=='Walking' else .70)+(.012 if role=='Walking' else .018)*np.cos(4*np.pi*(u-start-.18))
            pos=rest[:,:3,3].copy()
            def fk_positions():
                for i in rig.order:
                    par=parent[i]
                    if i==pelvis: pos[i]=root
                    elif par>=0: pos[i]=pos[par]+Q[par]@rig.rest[i][0]
            fk_positions()
            grounded=role in gait or role in ('Standing','Attack','Fidget','Hit')
            if grounded:
                targets={}
                for side,(th,ca,ft,toe) in feet.items():
                    target=native[ft,:3,3].copy()
                    height=0.
                    if role in gait:
                        phase=(u-start-(.5 if side=='R' else 0))%1.
                        # Constant stance velocity joins the returning foot with matching velocity.
                        slide=stride*(stance/2-phase)
                        if phase>stance:
                            v=(phase-stance)/(1-stance)
                            slide+=stride*(v**3*(10+v*(-15+6*v)) if role=='Sprint' else smooth(v))
                            # Preserve the donor heel-lift profile in swing, blending into a level planted sole.
                            low,span=heights[side]
                            donor_lift=np.clip((wd[mapped[ft],1,3]-low)/max(.001,span),0,1)
                            height=lift*(.70*donor_lift+.30*np.sin(np.pi*v)**2)*smooth(v/.18)*smooth((1-v)/.18)
                            if role=='Sprint':
                                height=lift*(.45*donor_lift+.55*np.sin(np.pi*v)**1.4)*smooth(v/.085)*smooth((1-v)/.085)
                        target[2]=-.04+slide
                        target[0]=ow[ft,0,3]
                    elif role=='Attack' and side=='L':
                        height=.245*np.sin(np.pi*np.clip((st-.03)/.30,0,1))**2
                        target[2]+=.055*np.sin(np.pi*np.clip((st-.03)/.30,0,1))**2
                    target[1]=ow[ft,1,3]+height
                    targets[side]=target
                    offset=target-pos[th]
                    length=np.linalg.norm(pos[ca]-pos[th])+np.linalg.norm(pos[ft]-pos[ca])
                    max_y=np.sqrt(max(.01,(length*.985)**2-np.dot(offset[[0,2]],offset[[0,2]])))
                    root[1]=min(root[1],target[1]+max_y-(pos[th,1]-pos[pelvis,1]))
                if role=='Sprint':clearance[k]=min(targets[s][1]-ow[feet[s][2],1,3] for s in 'LR')
                fk_positions()
                for side,(th,ca,ft,toe) in feet.items():
                    hip,knee,ankle=pos[[th,ca,ft]]
                    goal=targets[side]; ray=direction(goal-hip)
                    a=np.linalg.norm(knee-hip);b=np.linalg.norm(ankle-knee);length=np.linalg.norm(goal-hip)
                    along=(a*a+length*length-b*b)/(2*length)
                    pole=knee-hip-ray*((knee-hip)@ray)
                    if pole[2]<.01: pole=np.array([0.,0.,1.])-ray*ray[2]
                    newk=hip+ray*along+direction(pole)*np.sqrt(max(0,a*a-along*along))
                    Q[th]=swing(knee-hip,newk-hip)@Q[th]
                    Q[ca]=swing(ankle-knee,goal-newk)@Q[ca]
                    Q[ft]=rest[ft,:3,:3];Q[toe]=rest[toe,:3,:3]
            for i in rig.order:
                par=parent[i]; lq=Q[par].T@Q[i] if par>=0 else Q[i]
                local_q[k,i]=R.from_matrix(lq).as_quat()
                local_t[k,i]=root if i==pelvis else rig.rest[i][0]
                if i==sock: local_t[k,i]=basis_change[h].T@held[:3,3]
                if i in hand_ids and i!=sock and parent[i] in (h,ix['B_L_Hand']):
                    local_t[k,i]=basis_change[par].T@(guard.get(i,old.rest[i])[0])
        if role=='Dead':
            local_t[:]=end_t;local_q[:]=end_q
        else:
            for i in rig.joints:
                q=local_q[:,i]
                for k in range(1,len(q)):
                    if q[k]@q[k-1]<0:q[k]*=-1
                mode='wrap' if role in gait or role=='Standing' else 'nearest'
                if mode=='wrap':
                    q[-1]=q[0]
                    q[:-1]=gaussian_filter1d(q[:-1],.85,axis=0,mode='wrap');q[-1]=q[0]
                else:q[:]=gaussian_filter1d(q,1.,axis=0,mode=mode)
                q/=np.linalg.norm(q,axis=1)[:,None]
            for k in range(len(rt)):
                pose={i:(local_t[k,i],local_q[k,i],np.ones(3)) for i in rig.joints}
                points=rig.skinned_positions(rig.world(pose))[0][0]
                low=points[:,1].min()
                local_t[k,pelvis,1]-=low
                if role in ('Running','Jog','Sprint','Death'):
                    local_t[k,pelvis,1]+=.0034+.68*clearance[k]
                # Lift the club head through the wrist when the downswing or fall grazes the floor.
                pose[pelvis]=(local_t[k,pelvis],local_q[k,pelvis],np.ones(3))
                w=rig.world(pose)
                club_points=prop@w[sock,:3,:3].T+w[sock,:3,3]
                bottom=club_points[club_points[:,1].argmin()]
                if bottom[1]<.018:
                    ray=bottom-w[h,:3,3]
                    target=ray.copy();target[1]=max(target[1],.020-w[h,1,3])
                    along=direction(ray[[0,2]])*np.sqrt(max(0,ray@ray-target[1]**2))
                    target[[0,2]]=along
                    corrected=swing(ray,target)@w[h,:3,:3]
                    local_q[k,h]=R.from_matrix(w[parent[h],:3,:3].T@corrected).as_quat()
            for i in rig.joints:
                q=local_q[:,i]
                for k in range(1,len(q)):
                    if q[k]@q[k-1]<0:q[k]*=-1
            if role=='Death': end_t=local_t[-1].copy();end_q=local_q[-1].copy()
        ti=g.append_accessor(rt,'SCALAR');anim=dict(name=role,channels=[],samplers=[])
        for i in rig.joints:
            for kind,path,val,r in [('VEC3','translation',local_t[:,i],rig.rest[i][0]),('VEC4','rotation',local_q[:,i],rig.rest[i][1])]:
                if np.allclose(val,r,atol=2e-6) or path=='rotation' and np.allclose(val,-r,atol=2e-6):continue
                oi=g.append_accessor(val,kind)
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
                anim['samplers'].append(dict(input=ti,output=oi,interpolation='LINEAR'))
        actions.append(anim)
    g.json['animations']=actions
    # Simplify each painted mesh in its own chart space, while retaining shaft contacts,
    # load-bearing sole triangles and the near head silhouette.
    review_mesh.P=P
    sys.path.insert(0,str(C/'claude_shared'))
    from reduction_uv_audit import Charts
    meshes=g.json['meshes']; skin_names=np.array([names[i] for i in rig.joints])
    for level,mesh in enumerate(meshes):
        a,f=review_mesh.geom(g,mesh); pos=a['POSITION']
        labels=skin_names[a['JOINTS_0'][np.arange(len(pos)),a['WEIGHTS_0'].argmax(1)]]
        locks=np.char.startswith(labels,'B_R_Finger')|(labels=='B_R_Hand')|(pos[:,1]<.011)
        # Prevent edge collapses from interpolating across unrelated islands of the 4K paint.
        _,inverse,count=np.unique(pos.round(6),axis=0,return_inverse=True,return_counts=True)
        seam=count[inverse]>1
        if level==0:locks|=(pos[:,1]>1.39)&(pos[:,2]>.095)
        locks=locks.astype('B')
        # meshoptimizer's Protect bit preserves a discontinuity while letting its edge simplify.
        locks[seam & (locks==0)]=1 if level==0 else 2
        from re import search
        idx=int(search(r'LOD(\d)',mesh['name']).group(1)) if 'LOD' in mesh['name'] else 0
        target=[8950,4650,2250,1350][idx]
        faces=review_mesh.simplify(a,f,target,locks)
        if level==0:
            # Protect the source neighbourhood of a collapsed face that left its painted island.
            uv=a['TEXCOORD_0']
            charts=Charts([(uv,f)],(2048,2048),2)
            for attempt in range(12):
                escaped=charts.test(uv,faces,.02)[0]
                if not escaped.any():break
                boundary=np.unique(faces[escaped])
                region=np.unique(f[np.isin(f,boundary).any(1)])
                if np.all(locks[region]==1):
                    faces=f;break
                locks[region]=1
                faces=review_mesh.simplify(a,f,target,locks)
            from texture_quality import raster_union
            for extra in (.78,.82,.86,.90,.94,1.):
                if raster_union(uv[faces]).mean()>=.551 and not charts.test(uv,faces,.02)[0].any():break
                faces=review_mesh.simplify(a,f,max(len(faces)+1,round(len(f)*extra)),locks)
                for _ in range(8):
                    escaped=charts.test(uv,faces,.02)[0]
                    if not escaped.any():break
                    locks[np.unique(f[np.isin(f,np.unique(faces[escaped])).any(1)])]=1
                    faces=review_mesh.simplify(a,f,max(len(faces),round(len(f)*extra)),locks)
            assert raster_union(uv[faces]).mean()>=.55 and not charts.test(uv,faces,.02)[0].any()
            near_faces=faces.copy()
        elif idx==0 and 'Shadow' in mesh['name'] and np.array_equal(f,near_original):
            faces=near_faces
        if level==0:near_original=f.copy()
        review_mesh.put(g,mesh,a,faces)
    write(g,OUT)
    (P/'work/rig-fit.json').write_text(json.dumps({names[i]:{'abc':d.glb.json['nodes'][j]['name'],'parent':names[parent[i]],
        'pivot':rest[i,:3,3].tolist(),'frame':rest[i,:3,:3].tolist()} for i,j in mapped.items()},indent=2))
    cfg=json.loads((P/'gates.json').read_text())
    cfg['hands']={}
    for side in 'LR':
        u,f,h=[dw[dn['Bip01 '+side+' '+seg]] for seg in ('UpperArm','Forearm','Hand')]
        normal=direction(np.cross(f[:3,3]-u[:3,3],h[:3,3]-f[:3,3]))
        cfg['hands'][side]={'elbow_hinge_axis':(u[:3,:3].T@normal).tolist()}
    (P/'gates.json').write_text(json.dumps(cfg,indent=2)+'\n')
    rows=yaml.safe_load((B/'mm8_actors.yml').read_text());m=Model(Glb(OUT))
    for row in rows:
        row['scale']=round(229.599016/m.highest('Standing',0),6)
        row['animation'].update(stride_length=gait['Walking'][0],run_stride_length=gait['Jog'][0],
                sprint_stride_length=gait['Sprint'][0],upper_body_root='B_Spine1')
        row['animation']['look']['nodes']=['B_Head']
    (P/'integration/mm8_actors.yml').write_text(yaml.safe_dump(rows,sort_keys=False))
    assert set(m.clips)==set(old.clips)
    print(OUT,rows[0]['scale'],flush=True)
if __name__=='__main__':build()
