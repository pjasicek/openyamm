"""Fit MM9's true-handed hierarchy to the MM7 bind mesh and author its gameplay clips."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys
import numpy as np
from scipy.spatial.transform import Rotation
import yaml
from scipy.ndimage import gaussian_filter1d
from boots import boot_data, fit_step
from hand_clearance import fit_contacts

P = Path(__file__).resolve().parents[1]
C = P.parent
REPO = C.parents[1]
REF = C / 'mm9_skeletonwarrior_claude'
SRC = REF / 'source/war1/skelwar1_true.glb'
BACKUP = P / 'work/before_rework'
OUT = P / 'export/mm7_m398.glb'
METRICS = P / 'review/metrics'
sys.path.extend(map(str, [C/'claude_shared/floor', C/'claude_shared/postprocess', REF/'scripts',
                          REPO/'tools', REPO/'tools/mm9_import_discovery',
                          next((C/'claude_shared/gltf_venv/lib').glob('python*/site-packages'))]))
from glb_pose import Glb, Model, trs_matrix
import clips_mm9 as mm9
from convert_abc_model import read_abc
from merge_head_material import compact
import stride_audit


def write_json(name, data):
    (METRICS/name).write_text(json.dumps(data, indent=2) + '\n')


def unit(v):
    return v / np.linalg.norm(v)


def frame(primary, secondary):
    a = unit(primary)
    b = unit(secondary - a * (a @ secondary))
    return np.column_stack((a, b, np.cross(a, b)))


def finger_name(name):
    match = re.fullmatch(r'B_([LR])_Finger([0-4])(?:\.00)?([12])?', name)
    side, digit, segment = match.groups()
    return f'Bip01 {side} {("Thumb","Index","Middle","Ring","Pinky")[int(digit)]}{segment or ""}'


def build():
    source_hash = hashlib.sha256((BACKUP/'mm7_m398.glb').read_bytes()).hexdigest()
    assert source_hash == '0d4896cb7b3fa9b2d2d7142afcac49639d6a53789597c6482d07a4ecd821a913'
    abc = read_abc(REPO/'mm9/extracted/MODELS/MODELS/SKELETONWARRIOR.abc')
    events = {a.name: {k.event: k.time_ms/1000 for k in a.keyframes if k.event} for a in abc.animations}
    contact = events['Hattack1']['Rattack']
    g = Glb(BACKUP/'mm7_m398.glb')
    donor = Model(Glb(SRC))
    old = Model(g)
    doc = g.json
    nodes = doc['nodes']
    original = {n['name']: i for i,n in enumerate(nodes)}
    old_names = list(original)
    donor_names = [n['name'] for n in donor.glb.json['nodes']]
    dindex = {n:i for i,n in enumerate(donor_names)}
    od, dd = old.world({}), donor.world({})
    renamed = {}
    for name in old_names:
        if 'Finger' in name:
            renamed[name] = finger_name(name)
        elif name.startswith('B_'):
            renamed[name] = 'Bip01 '+name[2:].replace('_',' ')
    renamed['B_Spine2'] = 'Bip01 Spine3'
    for name, new in renamed.items():
        nodes[original[name]]['name'] = new
    ix = {n['name']:i for i,n in enumerate(nodes)}
    for j in donor.joints:
        name = donor_names[j]
        if name not in ix:
            ix[name] = len(nodes)
            nodes.append({'name':name})
    worlds = {nodes[i]['name']:w.copy() for i,w in enumerate(od)}
    worlds['Scene Root'] = dd[0].copy()
    # The donor has four spine joints. Put the additional pivot between our thoracic pivots.
    spine2 = dd[dindex['Bip01 Spine2']].copy()
    spine2[:3,3] = (worlds['Bip01 Spine1'][:3,3]+worlds['Bip01 Spine3'][:3,3])/2
    worlds['Bip01 Spine2'] = spine2
    old_stand = old.sample('Standing', 0)
    for j in donor.joints:
        name = donor_names[j]
        parent = donor_names[donor.parent[j]]
        if name not in worlds:
            worlds[name] = worlds[parent] @ np.linalg.solve(dd[donor.parent[j]],dd[j])
        worlds[name][:3,:3] = dd[j,:3,:3]
    for side in 'LR':
        prefix = 'Bip01 '+side+' '
        for a,b in [('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot'),('Foot','Toe0')]:
            pa,pb = prefix+a,prefix+b
            src = dd[dindex[pb],:3,3]-dd[dindex[pa],:3,3]
            tgt = worlds[pb][:3,3]-worlds[pa][:3,3]
            align = Rotation.align_vectors([unit(tgt)],[unit(src)])[0]
            worlds[pa][:3,:3] = align.as_matrix() @ dd[dindex[pa],:3,:3]
        # Align the actual MM7 hilt and wrist-to-knuckles plane with the donor hilt and palm.
        mirror = np.diag([1 if side=='R' else -1,1,1])
        hilt9 = mirror @ np.array([-.005,.104,.079])
        palm9 = dd[dindex[prefix+'Finger0'],:3,3]-dd[dindex[prefix+'Hand'],:3,3]
        palm7 = worlds[prefix+'Middle'][:3,3]-worlds[prefix+'Hand'][:3,3]
        align = frame(mirror @ od[original['Sword'],:3,1],palm7) @ frame(hilt9,palm9).T
        worlds[prefix+'Hand'][:3,:3] = align @ dd[dindex[prefix+'Hand'],:3,:3]
    # Keep the original weight indices on every LOD; reparent their nodes to the ABC hierarchy.
    parent_of = {nodes[i]['name']:nodes[j]['name'] for i,j in enumerate(old.parent) if j>=0}
    for j in donor.joints:
        parent_of[donor_names[j]] = donor_names[donor.parent[j]] if donor.parent[j]>=0 else 'Rig'
    for n in nodes:
        n.pop('children',None)
    for name,parent in parent_of.items():
        nodes[ix[parent]].setdefault('children',[]).append(ix[name])
        local = np.linalg.solve(worlds[parent],worlds[name])
        nodes[ix[name]].update(translation=local[:3,3].tolist(),rotation=Rotation.from_matrix(local[:3,:3]).as_quat().tolist())
        nodes[ix[name]].pop('scale',None)
    skin = doc['skins'][0]
    skin['joints'] = old.joints[:] + [ix[donor_names[j]] for j in donor.joints if ix[donor_names[j]] not in old.joints]
    skin['skeleton'] = ix['Scene Root']
    inv = [np.linalg.inv(worlds[nodes[j]['name']]).T.reshape(16) for j in skin['joints']]
    skin['inverseBindMatrices'] = g.append_accessor(inv,'MAT4')
    rig = Model(g)
    assert np.max(abs(rig.world({})[rig.joints] @ rig.inverse_binds - np.eye(4))) < 1e-5
    rest = {nodes[i]['name']:(rig.rest[i][0],rig.rest[i][1]) for i in rig.joints}
    _, drest, sources = mm9.source_clips(str(SRC))
    mm9.THIN = True
    scale = (worlds['Bip01 Pelvis'][1,3]-worlds['Bip01 R Toe0'][1,3])/(dd[1,1,3]-dd[dindex['Bip01 R Toe0'],1,3])
    source_stand = donor.sample('stand',0)[1][0]
    # Source fingerprint: clip lengths must match the ABC sampled by the mirrored conversion.
    for a in abc.animations:
        assert abs(sources[a.name.lower()][1] - a.keyframes[-1].time_ms/1000) < .001
    roles = {'Standing':('stand',2.),'Walking':('walk',1.),'Running':('run',.67),'Jog':('run',.74),
             'Sprint':('run',.60),'Attack':('Hattack1',.75+(.9-contact)), 'Hit':('wince1',.75),
             'Fidget':('fidget1',1.),'FidgetLong':('fidget1',2.25),'Death':('die1',.75)}
    doc['animations'] = []
    boots = boot_data(rig)
    first_pose = {}
    last_pose = {}
    report = {}
    # Use local MM7 joint angles for the closed sword fist and relaxed free hand.
    fixed = {}
    for name,i in original.items():
        new = nodes[i]['name']
        if new not in rest or new in dindex:
            continue
        if 'Finger' in name:
            old_local = trs_matrix(*old.rest[i])
            posed = trs_matrix(*old_stand.get(i,old.rest[i]))
            local = trs_matrix(*rig.rest[i]) @ np.linalg.solve(old_local,posed)
            fixed[new] = local[:3,3],Rotation.from_matrix(local[:3,:3]).as_quat()
    for role,(clip,duration) in roles.items():
        channels,ds = sources[clip.lower()]
        ts = np.linspace(0,duration,round(duration*48)+1)
        source_times = ts/duration*ds
        if role=='Attack':
            source_times = np.interp(ts,[0,.36,.75,duration],[0,.025,contact,ds])
        pose = mm9.sample_clip(channels,ds,list(rest),source_times,rest,drest,scale,{'Bip01 Pelvis'})
        for name,(t,q) in pose.items():
            if name=='Bip01 Pelvis':
                t -= scale*(source_stand-drest[name][0])
            else:
                t[:] = rest[name][0]  # the MM7 plates and their joint ends have fixed lengths
            if name in fixed:
                t[:],q[:] = fixed[name]
            if name in dindex and role in ('Attack','Fidget','FidgetLong','Death','Hit'):
                sigma = .043*48
                q[:] = mm9.qnorm(gaussian_filter1d(mm9.quat_continuous(q),sigma,axis=0,mode='nearest'))
                t[:] = gaussian_filter1d(t,sigma,axis=0,mode='nearest')
            if role in ('Walking','Jog','Sprint','Running','Standing'):
                u = (ts/duration)[:,None]
                t -= u*(t[-1]-t[0])
                q[:]=mm9.qnorm(q - u*(q[-1]-q[0])) if q[-1]@q[0]>0 else mm9.qnorm(q-u*(q[-1]+q[0]))
            elif role in ('Attack','Hit','Death','Fidget','FidgetLong'):
                end = np.ones(len(ts)) if role=='Death' else (duration-ts)/.14
                blend = np.minimum(np.clip(ts/.12,0,1),np.clip(end,0,1))
                for k,amount in enumerate(blend):
                    if amount >= 1: continue
                    w = amount*amount*(3-2*amount)
                    t[k] = (1-w)*first_pose[name][0]+w*t[k]
                    q[k] = mm9.slerp(first_pose[name][1],q[k],w)
            if name.endswith(' Hand'):
                neutral = Rotation.from_quat(rest[name][1])
                angles = (neutral.inv()*Rotation.from_quat(q)).as_rotvec()
                length = np.linalg.norm(angles,axis=1)
                # The MM7 wrist rings have less clearance than the donor's mitten.
                limit = np.radians(41.)
                taper = np.radians(4.)
                cap = np.minimum(length,limit) + taper * np.tanh(np.maximum(length-limit,0.)/taper)
                q[:] = (neutral * Rotation.from_rotvec(angles*(cap/np.maximum(length,1e-12))[:,None])).as_quat()
            if role in ('Walking','Jog','Sprint') and any(name.endswith(' '+j) for j in ('Thigh','Calf','Foot')):
                # Scale the run excursion around its cycle centre to distinguish trot and sprint.
                gain = {'Walking':1.26,'Jog':.88,'Sprint':1.16}[role]
                mid = Rotation.from_quat(q).mean()
                q[:] = (mid * Rotation.from_rotvec((mid.inv()*Rotation.from_quat(q)).as_rotvec()*gain)).as_quat()
        # Lift the assembled mesh by the same root translation throughout each frame.
        for k in range(len(ts)):
            local = {ix[n]:(t[k],q[k],np.ones(3)) for n,(t,q) in pose.items()}
            w = rig.world(local)
            if role in ('Standing','Walking','Jog','Sprint','Running'):
                fit_step(rig,pose,k,w,boots,role)
                local = {ix[n]:(t[k],q[k],np.ones(3)) for n,(t,q) in pose.items()}
                w = rig.world(local)
            low = min(v[:,1].min() for v,_ in rig.skinned_positions(w))
            pose['Bip01 Pelvis'][0][k,1] -= low
        if role=='Standing':
            first_pose = {n:(t[0].copy(),q[0].copy()) for n,(t,q) in pose.items()}
        if role=='Death':
            last_pose = {n:(np.repeat(t[-1:],2,axis=0),np.repeat(q[-1:],2,axis=0)) for n,(t,q) in pose.items()}
        add_animation(g,ix,rest,role,ts,pose)
        report[role] = dict(source=clip,seconds=duration,source_seconds=ds,events=events[clip])
    add_animation(g,ix,rest,'Dead',np.array([0.,1.]),last_pose)
    # Smooth corrections on the actual MM7 hands and gauntlets where the donor crosses the body.
    raw = P/'work/donor-before-clearance.glb'
    corrected = P/'work/donor-clearance.glb'
    g.write(raw)
    subprocess.run([sys.executable,str(C/'mm9_skeleton_claude/scripts/arm_clear.py'),str(raw),str(corrected),
                    '--side','L= L ','--side','R= R ','--clips','Attack,Hit,Death,Fidget,FidgetLong',
                    '--root','Bip01 Pelvis','--test','arm','--outer-only','--margin','.021',
                    '--tol','.002','--sigma','1.25'],check=True)
    g = Glb(corrected)
    fit_contacts(g)
    # The donor accelerates before its blade enters the forward cone. Emphasize the contact
    # without moving the native event or altering the clip endpoints and follow-through.
    attack = next(a for a in g.json['animations'] if a['name']=='Attack')
    inputs = {}
    for sampler in attack['samplers']:
        source = sampler['input']
        if source not in inputs:
            ts = g.accessor(source)[:,0]
            offset = ts-.75
            timed = ts-.36*offset*np.exp(-(offset/.030)**2)
            assert np.all(np.diff(timed)>0)
            inputs[source] = g.append_accessor(timed,'SCALAR')
        sampler['input'] = inputs[source]
    rig = Model(g)
    for name in ('Death','Dead'):
        anim = g.json['animations'][rig.clips[name]]
        if name=='Dead':
            death = rig.sample('Death',rig.clip_times('Death')[-1])
            for ch in anim['channels']:
                n,path = ch['target']['node'],ch['target']['path']
                value = death.get(n,rig.rest[n])[0 if path=='translation' else 1]
                anim['samplers'][ch['sampler']]['output'] = g.append_accessor([value,value],'VEC3' if path=='translation' else 'VEC4')
        root = next(ch for ch in anim['channels'] if ch['target']=={'node':ix['Bip01 Pelvis'],'path':'translation'})
        samp = anim['samplers'][root['sampler']]
        times = g.accessor(samp['input'])[:,0]
        values = g.accessor(samp['output'])
        for k,t in enumerate(times):
            values[k,1] -= rig.lowest(name,float(t))
        samp['output'] = g.append_accessor(values,'VEC3')
    # A circular hilt permits rolling the straight double-edged blade in the closed fist.
    # Measure which way the blade travels during the ABC strike with the grip and tip in socket space.
    swing_times = np.arange(0,roles['Attack'][1],1/48)
    sword = ix['Sword']
    transforms = np.array([rig.world(rig.sample('Attack',float(t)))[sword] for t in swing_times])
    points = transforms @ np.array([0,.55,0,1.])
    speed = np.diff(points[:,:3],axis=0)*48
    blade_direction = transforms[:-1,:3,1]+transforms[1:,:3,1]
    forward = blade_direction[:,2]/np.linalg.norm(blade_direction,axis=1)
    blow = np.argmax(np.where(forward>np.cos(np.radians(70)),np.linalg.norm(speed,axis=1),0))
    swing_axes = transforms[blow,:3,:3]+transforms[blow+1,:3,:3]
    roll = np.arctan2(-speed[blow]@swing_axes[:,2],speed[blow]@swing_axes[:,0])
    fixed_sword = Rotation.from_quat(rig.rest[sword][1])*Rotation.from_rotvec([0,roll,0])
    g.json['nodes'][sword]['rotation'] = fixed_sword.as_quat().tolist()
    # Sword has zero skin weight; keep its inverse bind and default transform mutually inverse.
    ib = g.accessor(skin['inverseBindMatrices']).reshape(-1,4,4)
    ib[skin['joints'].index(sword)] = np.linalg.inv(Model(g).world({})[sword]).T
    skin_index = g.json['skins'][0]
    skin_index['inverseBindMatrices'] = g.append_accessor(ib.reshape(-1,16),'MAT4')
    report['blade'] = dict(contact=0.75,measured=(int(blow)+.5)/48,roll_degrees=float(np.degrees(roll)))
    doc,g.bin = compact(g.json,g.bin)
    doc['buffers'][0]['byteLength'] = len(g.bin)
    g.write(OUT.with_suffix('.partial'))
    OUT.with_suffix('.partial').replace(OUT)
    result = Model(Glb(OUT))
    assert set(result.clips)==set(old.clips)|{'FidgetLong'}
    rows = yaml.safe_load((BACKUP/'actors_entries.yml').read_text())
    motion = {}
    for role in ('Walking','Jog','Sprint'):
        stride,contact_share = stride_audit.measure(result,role)
        feet = stride_audit.measure_feet(result,role)
        assert stride and stride>0
        motion[role] = dict(stride=stride,foot_stride=feet,contact_share=contact_share)
    for row in rows:
        row['scale'] = round(207.6/result.highest('Standing',0),2)
        if row['descriptor']=='Skeleton Warrior A':
            row['clips']['fidget']='FidgetLong'
        a = row['animation']
        a.update(upper_body_root='Bip01 Spine1',stride_length=round(motion['Walking']['stride'],4),
                 run_stride_length=round(motion['Jog']['stride'],4),sprint_stride_length=round(motion['Sprint']['stride'],4))
        a['look']['nodes']=['Bip01 Head']  # donor clavicles share the neck; keep look out of the sword arm
        for e in a['events'].values(): e['impact']=.75
    (P/'actors_entries.yml').write_text(yaml.safe_dump(rows,sort_keys=False))
    write_json('clips.json',dict(roles=report,dead='held last Death pose',stride=motion,source_sha256=source_hash,
                                 donor_sha256=hashlib.sha256(SRC.read_bytes()).hexdigest(),leg_scale=scale))
    write_json('bone_map.json',renamed)
    print(OUT, motion, flush=True)


def add_animation(g,indices,rest,role,times,pose):
    ti = g.append_accessor(times,'SCALAR')
    animation = {'name':role,'samplers':[],'channels':[]}
    for name,(t,q) in pose.items():
        for path,kind,v,bind in [('translation','VEC3',t,rest[name][0]),('rotation','VEC4',mm9.quat_continuous(q),rest[name][1])]:
            if np.allclose(v,bind,atol=2e-6) or path=='rotation' and np.allclose(v,-bind,atol=2e-6): continue
            vi = g.append_accessor(v,kind)
            animation['channels'].append({'sampler':len(animation['samplers']),'target':{'node':indices[name],'path':path}})
            animation['samplers'].append({'input':ti,'output':vi,'interpolation':'LINEAR'})
    g.json['animations'].append(animation)


if __name__=='__main__':
    build()
