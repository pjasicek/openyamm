"""Fit the corrected DWARF.abc rig/clip route to MM7. Preserve its public joint and clip names."""
from common import *
from scipy.spatial.transform import Rotation as R
from glb_pose import slerp
from merge_head_material import compact
from convert_abc_model import read_abc
import yaml,shutil
import stride_audit
import pose_fit
import skin as skin_fit

def rotation(m):
    return R.from_matrix(m[:3,:3]).as_matrix()

def between(a,b):
    return R.align_vectors([normalize(b)],[normalize(a)])[0].as_matrix()

def mix(a,b,f):
    return a@R.from_rotvec(R.from_matrix(a.T@b).as_rotvec()*f).as_matrix()

def add_clip(g,rig,name,ts,locals_):
    time=g.append_accessor(np.asarray(ts),'SCALAR');anim=dict(name=name,samplers=[],channels=[])
    for i in rig.order:
        for j,(path,kind) in enumerate([('translation','VEC3'),('rotation','VEC4')]):
            v=np.array([p[i][j] for p in locals_]);rest=rig.rest[i][j]
            if j:
                for k in range(1,len(v)):
                    if v[k]@v[k-1]<0:v[k]*=-1
                if v[0]@rest<0:v*=-1
            if np.allclose(v,rest,atol=1.e-6):continue
            si=len(anim['samplers']);vi=g.append_accessor(v,kind)
            anim['samplers'].append(dict(input=time,output=vi,interpolation='LINEAR'))
            anim['channels'].append(dict(sampler=si,target=dict(node=i,path=path)))
    assert anim['channels']
    g.json['animations'].append(anim)

def main():
    g=Glb(P/'work/body.glb');old=Model(Glb(OLD));donor=Model(Glb(GRAFT))
    raw=Model(Glb(DONOR));oi=index(old);di=index(donor)
    ow=old.world({});dw=donor.world({});fits=graft_frames(old,donor)
    nodes=g.json['nodes']; names=[n['name'] for n in nodes];mapping=bone_map()
    # The donor Neck is the shoulder ring, separate from the MM7 head-look neck.
    # B_Spine1 and both clavicles keep diffusing this motion through the sleeveless mail.
    for new,parent in [('Scene Root','Rig'),('RHand1','B_R_Hand'),('LHand1','B_L_Hand')]:
        ni=len(nodes);nodes.append(dict(name=new));oi[new]=ni;names.append(new)
        nodes[oi[parent]].setdefault('children',[]).append(ni)
    nodes[oi['Rig']]['children'].remove(oi['B_Pelvis']);nodes[oi['Scene Root']]['children']=[oi['B_Pelvis']]
    rest=np.concatenate([ow,np.repeat(np.eye(4)[None],3,0)])
    # Fit the donor frames to the MM7 segment directions at the measured pivots.
    for n,d in mapping.items():rest[oi[n],:3,:3]=rotation(dw[di[d]])
    for s in 'LR':
        pref='B_'+s+'_'; dp='Bip01 '+s+' '
        for a,b in [('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot'),('Foot','Toe0')]:
            i,k=oi[pref+a],oi[pref+b];j,l=di[dp+a],di[dp+b]
            rest[i,:3,:3]=between(dw[l,:3,3]-dw[j,:3,3],ow[k,:3,3]-ow[i,:3,3])@rotation(dw[j])
        rot,wr,tar=fits[s]
        for n,d in [(n,d) for n,d in mapping.items() if n.startswith(pref+'Finger') or n==pref+'Hand']+[(s+'Hand1',s+'Hand1')]:
            i,j=oi[n],di[d];rest[i,:3,:3]=rot@rotation(dw[j]);rest[i,:3,3]=rot@(dw[j,:3,3]-wr)+tar
    # Axis toward the double blade is measured from the fitted donor's actual handle. Its edge plane is read from the head.
    gripdata=json.loads((C/'mm9_dwarf_claude/work/grips.json').read_text())
    u=np.array(gripdata['R']['U'])[[0,2,1]]*[1,1,-1]
    axe_prim=donor.glb.json['meshes'][0]['primitives'][3];av=donor.glb.accessor(axe_prim['attributes']['POSITION'])
    origin=dw[di['RHand1'],:3,3]
    distal=av[(av-origin)@u>.10];assert len(distal)>12
    radial=(distal-origin)-np.outer((distal-origin)@u,u)
    edge=np.linalg.svd(radial,full_matrices=False)[2][0]
    sx,sy,sz=axes(edge,u).T
    rest[oi['Sword'],:3,:3]=fits['R'][0]@np.column_stack([sx,sy,sz]);rest[oi['Sword'],:3,3]=rest[oi['RHand1'],:3,3]
    model=Model(g)
    for i in model.order:
        pa=model.parent[i];mr=rest[i] if pa<0 else np.linalg.solve(rest[pa],rest[i])
        nodes[i].update(translation=mr[:3,3].tolist(),rotation=R.from_matrix(mr[:3,:3]).as_quat().tolist())
        nodes[i].pop('scale',None)
    skin=g.json['skins'][0]
    skin['inverseBindMatrices']=g.append_accessor(np.linalg.inv(rest[skin['joints']]).transpose(0,2,1).reshape(-1,16),'MAT4')
    corrections=skin_fit.fix_trunk(g)
    rig=Model(g);assert np.max(abs(rig.world({})[rig.joints]@rig.inverse_binds-np.eye(4)))<1.e-5
    g.json['animations']=[]
    source_clips={a.name:a for a in read_abc(ROOT/'mm9/extracted/MODELS/MODELS/DWARF.abc').animations}
    assert set(bone_map().values()) >= {'Bip01 Spine','Bip01 Head'} and 'Bip01 Spine' in index(raw)
    assert len(source_clips)==17
    # Native MM7's one-second axe wind-up, followed by the donor's full recovery.
    roles={'Standing':('Standing','Stand',1.3),'Walking':('Walking','Walk',1.05),'Walk2':('Walking','Walk',.70),
           'Running':('Running','Run',.53),'Sprint':('Running','Run',.36),'Attack':('AttackMelee','WAttack1',1.8),
           'Hit':('Hit','Wince1',.50),'Fidget':('Fidget','Fidget1',2.5),'Death':('Death','Die1',1.8)}
    receipt={}
    masks=pose_fit.feet(rig);src_masks=pose_fit.feet(donor)
    for role,(clip,abc,duration) in roles.items():
        src=source_clips[abc];ms=src.keyframes[-1].time_ms;ds=max(donor.clip_times(clip))
        hz=180 if role in ('Running','Sprint') else 60
        ts=np.linspace(0,duration,round(duration*hz)+1)
        if role=='Attack':
            when=next(k.time_ms/1000 for k in src.keyframes if k.event.lower()=='rattack')
            raw_knots=[0,.07,when,ms/1000];out_knots=[0,.47,1.,duration]
        else:
            raw_knots=[0,ms/1000];out_knots=[0,duration]
        ct=np.interp(ts,out_knots,raw_knots)*ds/(ms/1000)
        receipt[role]=dict(donor=abc,seconds=duration,source_seconds=ms/1000,events=[
            dict(name=k.event,source=k.time_ms/1000,seconds=float(np.interp(k.time_ms/1000,raw_knots,out_knots)))
            for k in src.keyframes if k.event])
        all_local=[]
        for t,st in zip(ts,ct):
            sw=donor.world(donor.sample(clip,float(st)));target=rest.copy()
            for n,d in mapping.items():
                target[oi[n],:3,:3]=rotation(sw[di[d]])
            if role=='Death':
                upper=oi['B_Spine2'];mid=oi['B_Spine']
                pelvis=oi['B_Pelvis']
                straight=target[pelvis,:3,:3]@rest[pelvis,:3,:3].T@rest[mid,:3,:3]
                target[mid,:3,:3]=mix(straight,target[mid,:3,:3],.50)
                unbent=target[mid,:3,:3]@rest[mid,:3,:3].T@rest[upper,:3,:3]
                target[upper,:3,:3]=mix(unbent,target[upper,:3,:3],.68)
                # Reduce the closing angle at the belt as the donor folds over its much longer thighs.
                fade=np.clip((t-.18)/.2,0,1)*np.clip((1.44-t)/.32,0,1)
                for side in 'LR':
                    root=oi['B_'+side+'_Thigh']
                    frame=target[pelvis,:3,:3]@rest[pelvis,:3,:3].T@rest[root,:3,:3]
                    soften=mix(target[root,:3,:3],frame,.43*fade)@target[root,:3,:3].T
                    for part in ('Thigh','Calf','Foot','Toe0'):
                        j=oi['B_'+side+'_'+part];target[j,:3,:3]=soften@target[j,:3,:3]
            if role in ('Attack','Death'):
                head,chest=oi['B_Head'],oi['B_Spine2']
                chest_frame=target[chest,:3,:3]@rest[chest,:3,:3].T@rest[head,:3,:3]
                target[head,:3,:3]=mix(chest_frame,target[head,:3,:3],.65)
            for s in 'LR':
                pose_fit.wrists(target,rest,oi,s)
                pr='B_'+s+'_';dp='Bip01 '+s+' '
                # Move every auxiliary with its anatomical chain in world space.
                for helper,base,tip,f in [('Clavicle','B_Spine2',pr+'UpperArm',.10),
                        ('ForearmTwist',pr+'Forearm',pr+'Hand',.47),('UpperArmTwist',pr+'UpperArm',pr+'Forearm',0.)]:
                    b,h=oi[base],oi[tip]
                    de=mix(target[b,:3,:3]@rest[b,:3,:3].T,target[h,:3,:3]@rest[h,:3,:3].T,f)
                    target[oi[pr+helper],:3,:3]=de@rest[oi[pr+helper],:3,:3]
                if role in ('Walk2','Running','Sprint'):
                    gain={'Walk2':1.24,'Running':1.,'Sprint':1.}[role]
                    for part in ('Thigh','Calf','Foot','Toe0'):
                        i=oi[pr+part]
                        neutral=rotation(dw[di[dp+part]])
                        target[i,:3,:3]=mix(neutral,target[i,:3,:3],gain)
            for n,a,b,f in [('B_Spine1','B_Spine','B_Spine2',.50),('B_Neck','B_Spine2','B_Head',.44)]:
                ia,ib=oi[a],oi[b]
                d=mix(target[ia,:3,:3]@rest[ia,:3,:3].T,target[ib,:3,:3]@rest[ib,:3,:3].T,f)
                target[oi[n],:3,:3]=d@rest[oi[n],:3,:3]
            # Inherit the weapon and the two hand sockets rigidly from the corresponding posed hands.
            for n in ('Sword','RHand1','LHand1'):
                i=oi[n];j=rig.parent[i]
                target[i,:3,:3]=target[j,:3,:3]@rest[j,:3,:3].T@rest[i,:3,:3]
            local={}
            hip=oi['B_Pelvis'];dh=di['Bip01 Spine']
            for i in rig.order:
                pa=rig.parent[i];q=target[i,:3,:3] if pa<0 else target[pa,:3,:3].T@target[i,:3,:3]
                tr=rig.rest[i][0].copy()
                if i==hip:tr+=(sw[dh,:3,3]-dw[dh,:3,3])*1.04
                local[i]=[tr,R.from_matrix(q).as_quat(),np.ones(3)]
            if role=='Fidget':
                h=oi['B_L_UpperArm'];w=rig.world(local);pr=rig.parent[h]
                phase=np.clip((t-.18)/.30,0,1)*np.clip((2.26-t)/.35,0,1)
                bump=np.deg2rad(22)*(.5-.5*np.cos(np.pi*phase))
                d=R.from_rotvec(normalize(w[oi['B_Spine2'],:3,:3]@rest[oi['B_Spine2'],:3,:3].T@[0,0,1])*bump).as_matrix()
                local[h][1]=R.from_matrix(w[pr,:3,:3].T@d@w[h,:3,:3]).as_quat()
            pose_fit.ground(local,rig,donor,sw,oi,di,masks,src_masks,role,t/duration)
            posed=rig.world(local);low=min(v[:,1].min() for v,_ in rig.skinned_positions(posed))
            if role in ('Death','Dead'):
                av7=GlbAxePoints
                points=(av7@posed[oi['Sword']].T)[:,:3]
                grip=posed[oi['B_R_Hand'],:3,3]
                v=points[points[:,1].argmin()]-grip
                for correction in range(3):
                    if grip[1]+v[1]>=low+.012:break
                    horizontal=np.linalg.norm(v[[0,2]])
                    delta=np.arcsin(np.clip((low+.012-grip[1])/np.linalg.norm(v),-1,1))-np.arctan2(v[1],horizontal)
                    axis=normalize(np.cross(v,[0,1,0]))
                    li=oi['B_R_Hand'];parent=rig.parent[li]
                    local[li][1]=R.from_matrix(posed[parent,:3,:3].T@R.from_rotvec(axis*delta).as_matrix()@posed[li,:3,:3]).as_quat()
                    posed=rig.world(local);low=min(v[:,1].min() for v,_ in rig.skinned_positions(posed))
                    points=(av7@posed[oi['Sword']].T)[:,:3];v=points[points[:,1].argmin()]-grip
            low=min(v[:,1].min() for v,_ in rig.skinned_positions(rig.world(local)))
            local[hip][0][1]-=low
            all_local.append(local)
        if role in ('Standing','Walking','Walk2','Running','Sprint'):
            all_local[-1]=all_local[0]
        if role in ('Running','Sprint'):
            all_local=pose_fit.smooth_running_cycle(rig,all_local,oi)
        add_clip(g,rig,role,ts,all_local)
        if role=='Death': add_clip(g,rig,'Dead',[0,1],[all_local[-1],all_local[-1]])
        print(role,flush=True)
    grip=skin_fit.fit_grip(g);save(MET/'skin.json',dict(trunk=corrections,grip=grip))
    # Keep the published rig scale and strides independent of how low the standing pose crouches.
    factor=1.0067934546000095
    nodes[oi['Rig']]['scale']=[factor]*3
    g.json['animations'].sort(key=lambda animation:old.clips[animation['name']])
    g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin);g.write(OUT)
    shutil.copyfile(AXE,OUT.with_name(AXE.name))
    m=Model(Glb(OUT));assert set(m.clips)==set(old.clips)
    height=m.highest('Standing',0)-m.lowest('Standing',0)
    assert abs(height-1.3860)<.0001
    for role in m.clips:
        for t in m.clip_times(role):
            w=m.world(m.sample(role,t))
            across=w[oi['B_L_Thigh'],:3,3]-w[oi['B_R_Thigh'],:3,3]
            forward=np.cross(across,w[oi['B_Spine'],:3,3]-w[oi['B_Pelvis'],:3,3])
            for side in 'RL':
                h,k,a=(w[oi['B_'+side+'_'+part],:3,3] for part in ('Thigh','Calf','Foot'))
                axis=normalize(a-h)
                assert (k-h-axis*np.dot(k-h,axis))@forward>0, (role,t,side)
    motion={c:stride_audit.measure(m,c) for c in ('Walking','Walk2','Running','Sprint')}
    rows=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
    impact=next(e['seconds'] for e in receipt['Attack']['events'] if e['name']=='Rattack')
    for row in rows:
        a=row['animation']
        for k,c in [('stride_length','Walk2'),('run_stride_length','Running'),('sprint_stride_length','Sprint')]:
            a[k]=round(motion[c][0],4)
        for e in a['events'].values():e['impact']=impact
    (P/'integration/mm7_actors.yml').write_text(yaml.safe_dump(rows,sort_keys=False))
    save(MET/'timing.json',dict(roles=receipt,strides=motion,uniform_scale=factor,standing_height=height,
         source_animations=list(source_clips),binding_impact=impact))
    save(MET/'donor-joints.json',mapping)
if __name__=='__main__':
    a=Model(Glb(AXE));v=np.vstack([v for v,_ in a.skinned_positions(a.world({}))]);GlbAxePoints=np.c_[v,np.ones(len(v))]
    main()
