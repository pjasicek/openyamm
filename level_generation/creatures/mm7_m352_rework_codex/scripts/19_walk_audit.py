"""Measure the raw and integrated cycles at equal phase, and contact at Standard wander speed."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

P = Path(__file__).resolve().parents[1]
R = P / 'review/walk_revision1'
sys.path.insert(0, str(P.parent / 'claude_shared/floor'))
from glb_pose import Glb, Model

def digest(data):
    return hashlib.sha256(data).hexdigest()

def peak(v):
    return dict(max=round(float(v.max()), 5), phase=round(int(v.argmax()) / len(v), 4),
                seam=round(float(v[0]), 5), midpoint=round(float(v[len(v)//2]), 5))

def measure(path, clip, stride=None):
    g = Glb(path)
    m = Model(g)
    names = {node.get('name'): i for i, node in enumerate(g.json['nodes'])}
    def bone(name, alternate):
        return names[name] if name in names else names[alternate]
    joints = {'hip': bone('Bip01 Spine','B_Pelvis'), 'torso': bone('Bip01 Spine2','B_Spine2'),
              'head': bone('Bip01 Head','B_Head')}
    for side in 'LR':
        for name in ['Thigh','Calf','Foot','Toe0','UpperArm','Forearm','Hand']:
            joints[side+name] = bone(f'Bip01 {side} {name}', f'B_{side}_{name}')
    keys = np.asarray(m.clip_times(clip))
    period = keys[-1]
    n = 48
    phase = np.arange(n)/n
    poses = [m.sample(clip, t*period) for t in phase]
    worlds = np.array([m.world(p) for p in poses])
    frame = worlds[:,:,:3,3]
    height = abs(m.world({})[joints['head'],1,3]-m.world({})[joints['LFoot'],1,3])
    anim = g.json['animations'][m.clips[clip]]
    result = dict(sha256=digest(path.read_bytes()), seconds=period, keys_s=keys.round(5).tolist(),
                  head_boot_height=height, joints={})
    for name,i in joints.items():
        xyz = frame[:,i]
        move = np.roll(xyz,-1,axis=0)-xyz
        accel = np.linalg.norm(move-np.roll(move,1,axis=0),axis=1)
        rot = Rotation.from_quat([p.get(i,m.rest[i])[1] for p in poses])
        angular = (rot.inv()*Rotation.from_quat(np.roll(rot.as_quat(),-1,axis=0))).as_rotvec()*180/np.pi
        channel = next((c for c in anim['channels'] if c['target']==dict(node=i,path='rotation')),None)
        signs = {}
        if channel:
            q = g.accessor(anim['samplers'][channel['sampler']]['output']).astype(float)
            q /= np.linalg.norm(q,axis=1)[:,None]
            dots = np.sum(q[:-1]*q[1:],axis=1)
            raw_times = g.accessor(anim['samplers'][channel['sampler']]['input'])[:,0]
            key_speed=np.degrees(2*np.arccos(np.clip(abs(dots),0,1)))/np.diff(raw_times)
            index=int(key_speed.argmax())
            signs = dict(fastest_interval_s=raw_times[index:index+2].astype(float).round(5).tolist(),
                         fastest_interval_deg_s=round(float(key_speed[index]),3),
                         negative_dot_intervals_s=raw_times[:-1][dots<0].astype(float).round(5).tolist(),adjacent_negative=int((dots<0).sum()), min_raw_dot=float(dots.min()),
                         seam_signed_dot=float(q[0]@q[-1]),
                         endpoint_degrees=float(np.degrees(2*np.arccos(np.clip(abs(q[0]@q[-1]),0,1)))))
        result['joints'][name] = dict(speed_heights_per_cycle=peak(np.linalg.norm(move,axis=1)*n/height),
            acceleration_heights_per_cycle2=peak(accel*n*n/height), step_mm=peak(np.linalg.norm(move,axis=1)*1000),
            second_diff_mm=peak(accel*1000), local_deg_per_s=peak(np.linalg.norm(angular,axis=1)*n/period),
            local_deg_per_s2=peak(np.linalg.norm(angular-np.roll(angular,1,axis=0),axis=1)*(n/period)**2),
            rotation_keys=signs, xyz_at_twelfths=xyz[::4].round(5).tolist())
    result['raw_sign_changes']={}
    for channel in anim['channels']:
        if channel['target']['path']!='rotation':continue
        sampler=anim['samplers'][channel['sampler']]
        q=g.accessor(sampler['output'])
        neg=np.sum(q[1:]*q[:-1],axis=1)<0
        if neg.any():
            name=g.json['nodes'][channel['target']['node']]['name']
            result['raw_sign_changes'][name]=g.accessor(sampler['input'])[:-1,0][neg].astype(float).round(5).tolist()
    if stride:
        result['standard'] = dict(model_speed=140/103.739, stride=stride, cycles_per_s=140/(103.739*stride),feet={})
        pr=m.primitives[0]
        dominant=np.asarray(m.joints)[pr['joints'][np.arange(len(pr['weights'])),pr['weights'].argmax(1)]]
        vertices=[m.skinned_positions(w)[0][0] for w in worlds]
        sole=np.array([[v[np.isin(dominant,[joints[s+'Foot'],joints[s+'Toe0']]),1].min() for s in 'LR'] for v in vertices])
        result['standard']['floor_mm']=(sole.min(axis=1)*1000)[[sole.min(axis=1).argmin(),sole.min(axis=1).argmax()]].round(3).tolist()
        for si,(s,centre) in enumerate(zip('LR',[.06,.56])):
            delta=(phase-centre+.5)%1-.5
            ids=np.argsort(delta)
            stance=ids[np.abs(delta[ids])<=.19]
            pos=frame[:,joints[s+'Toe0']].copy()
            pos[:,2]+=stride*delta
            reach = frame[:,joints[s+'Foot']]-frame[:,joints[s+'Thigh']]
            upper=frame[:,joints[s+'Calf']]-frame[:,joints[s+'Thigh']]
            lower=reach-upper
            cos=np.sum(upper*lower,axis=1)/(np.linalg.norm(upper,axis=1)*np.linalg.norm(lower,axis=1))
            result['standard']['feet'][s]=dict(stance_samples=len(stance),
                stance_foreaft_span_mm=round(float(np.ptp(pos[stance,2])*1000),2),
                stance_lateral_span_mm=round(float(np.ptp(pos[stance,0])*1000),2),
                stance_sole_range_mm=(np.array([sole[stance,si].min(),sole[stance,si].max()])*1000).round(2).tolist(),
                knee_flexion_deg=np.percentile(np.degrees(np.arccos(np.clip(cos,-1,1))),[0,100]).round(2).tolist())
    return result

def preserved(before, after):
    a,b=Glb(before),Glb(after)
    clip=next(c for c in a.json['animations'] if c['name']=='Walking')
    permitted={s['output'] for s in clip['samplers']}
    include=[s['input'] for c in a.json['animations'] for s in c['samplers']]
    include += [s['output'] for c in a.json['animations'] if c!=clip for s in c['samplers']]
    assert permitted.isdisjoint(include)
    views=a.json['bufferViews']
    spans=sorted((v.get('byteOffset',0), v.get('byteOffset',0)+v['byteLength']) for v in views)
    assert all(prev[1]<=nxt[0] for prev,nxt in zip(spans,spans[1:]))
    for i in permitted:
        view=a.json['accessors'][i]['bufferView']
        assert sum(x.get('bufferView')==view for x in a.json['accessors'])==1
        assert not any(image.get('bufferView')==view for image in a.json['images'])
    changed=0
    for i in permitted:
        if np.array_equal(a.accessor(i),b.accessor(i)):continue
        changed+=1
        for g in (a,b):
            acc=g.json['accessors'][i]
            v=g.json['bufferViews'][acc['bufferView']]
            assert acc.get('byteOffset',0)==0 and not v.get('byteStride') and v['byteLength']==g.accessor(i).nbytes
            start=v.get('byteOffset',0)
            g.bin[start:start+v['byteLength']]=bytes(v['byteLength'])
            if 'min' in acc:
                for k in ('min','max'):del acc[k]
    assert changed>0 and a.bin==b.bin and a.json==b.json
    return dict(changed_walk_outputs=changed,walk_outputs=len(permitted),identical_masked_buffer_sha256=digest(a.bin),
        identical_masked_json_sha256=digest(json.dumps(a.json,sort_keys=True).encode()),
        bit_identical_clips=[c['name'] for c in a.json['animations'] if c!=clip])

if __name__=='__main__':
    import yaml
    old=R/'v1/mm7_m352.glb'
    revised=P/'export/mm7_m352.glb'
    runtime=P/'work/runtime_root/worlds/mm7/models/mm7_m352.glb'
    stride=yaml.safe_load((P/'integration/mm7_actors.yml').read_text())[0]['animation']['stride_length']
    evidence={k:measure(path,clip,step) for k,path,clip,step in [
        ('donor',P/'work/01_pmale.glb','walk3',None),('installed',P/'work/before_rework/mm7_m352.glb','Walking',None),
        ('v1',old,'Walking',1.6719),('revised',revised,'Walking',stride),('private',runtime,'Walking',stride)]}
    evidence['preservation']=preserved(old,revised)
    source,cooked=Glb(revised),Glb(runtime)
    for clip,other in zip(source.json['animations'],cooked.json['animations'],strict=True):
        assert clip['name']==other['name'] and clip['channels']==other['channels']
        for left,right in zip(clip['samplers'],other['samplers'],strict=True):
            assert left.get('interpolation','LINEAR')==right.get('interpolation','LINEAR')
            for key in ('input','output'):
                assert np.array_equal(source.accessor(left[key]),cooked.accessor(right[key]))
    evidence['preservation']['private_verified_clip_count']=len(source.json['animations'])
    a,b=evidence['revised'],evidence['private']
    assert a['joints']==b['joints'] and a['standard']==b['standard']
    for name in a['joints']:
        assert a['joints'][name]['rotation_keys']['adjacent_negative']==0
    for name in ('hip','torso','head','LHand','RHand','LFoot','RFoot'):
        assert a['joints'][name]['acceleration_heights_per_cycle2']['max'] < evidence['v1']['joints'][name]['acceleration_heights_per_cycle2']['max']
    assert max(abs(x) for x in a['standard']['floor_mm'])<12
    assert all(v['stance_foreaft_span_mm'] < 10 for v in a['standard']['feet'].values()), a['standard']
    (R/'walk_audit.json').write_text(json.dumps(evidence,indent=2)+'\n')
