"""Fit the SEAMONSTER axial chain to the shark, retaining its jaw socket and MM7 look frames."""
import copy
import sys
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.signal import savgol_filter
from scipy.spatial.transform import Rotation as R
import yaml
from common import ABC, DONOR, OLD, OUT, P, REPO, Glb, Model, save, sha

assert sha(ABC) == yaml.safe_load((DONOR.parent/'import/seaM/source.yml').read_text())['sourceSha256']
assert sha(OLD) == '5f9663a092f67a5b142106956d1f9320645d12fca9229eac0e73b2d5ad1bd37f'
old = Model(Glb(OLD))
g = Glb(OLD)
don = Model(Glb(DONOR))
nodes = g.json['nodes']
orig = old.world({})
drest = don.world({})
ni = {n['name']: i for i, n in enumerate(nodes)}
di = {n['name']: i for i, n in enumerate(don.glb.json['nodes'])}
mapping = dict(Spine1='Bone01', Spine2='Bone06', Head='Bone07', Jaw='Bone08', Fin_L='Bone15', Fin_R='Bone26',
               Tail1='Bone02', Tail2='Bone38', Tail3='Bone39', Tail4='Bone03', Tail5='Bone04',
               TailFork='Bone40', Tail6='Bone05')
# The extra joint separates the narrow caudal peduncle from the fork, as in the donor.
ni['TailFork'] = len(nodes)
nodes.append({'name':'TailFork','children':[ni['Tail6']]})
nodes[ni['Tail5']]['children'] = [ni['TailFork']]
rig = Model(g)
order = [i for i in rig.order if nodes[i]['name'] in mapping]
ids = {i:di[mapping[nodes[i]['name']]] for i in order}
rest = np.concatenate((orig, orig[[ni['Tail5']]]))
rest[-1,:3,3] = (rest[ni['Tail5'],:3,3] + rest[ni['Tail6'],:3,3]) / 2
# Centreline from transverse mesh sections. Keep the native lip hinge and public look/socket bases.
for name,y in dict(Spine2=.372,Head=.304,Tail1=.377,Tail2=.365,Tail3=.388,Tail4=.38,Tail5=.354,
                   TailFork=.35,Tail6=.35).items():
    rest[ni[name],1,3] = y
for i in order:
    if nodes[i]['name'] not in ('Head','Spine2','Jaw'):
        rest[i,:3,:3] = drest[ids[i],:3,:3]
for i in order + [ni['Socket_Mouth']]:
    local = np.linalg.inv(rest[rig.parent[i]]) @ rest[i]
    nodes[i].update(translation=local[:3,3].tolist(),rotation=R.from_matrix(local[:3,:3]).as_quat().tolist())
    nodes[i].pop('scale', None)
skin = g.json['skins'][0]
skin['inverseBindMatrices'] = g.append_accessor(np.linalg.inv(rest[skin['joints']]).transpose(0,2,1).reshape(-1,16),'MAT4')
rig = Model(g)
assert np.max(np.abs(rig.world({})[order] - rest[order])) < 2e-6
assert np.max(np.abs(rig.skinned_positions(rig.world({}))[0][0] -
                     old.skinned_positions(orig)[0][0])) < 2e-6

donor_clips = dict(Standing='standwater', Walking='swim', Attack='Hattackwater1', Hit='wincewater1', Death='diewater2')
root = ni['Spine1']
span = np.ptp(old.primitives[0]['positions'][:,2]) / np.ptp(don.primitives[0]['positions'][:,2])
contact = .593

def smooth(x):
    x = float(np.clip(x,0,1))
    return x*x*(3-2*x)

def mix(a, b, weight):
    return a * R.from_rotvec((a.inv()*b).as_rotvec()*weight)

def delta(world, i):
    return R.from_matrix(world[i,:3,:3]) * R.from_matrix(drest[i,:3,:3]).inv()

def pose_keys(role):
    duration = old.clip_times(role)[-1]
    loop = role in ('Walking','Standing')
    donor_role = donor_clips.get(role,'diewater2')
    length = don.clip_times(donor_role)[-1]
    ticks = np.linspace(0,duration,round(duration*60)+1)
    if role == 'Attack':
        ticks = np.sort(np.append(ticks,contact))
    frames = []
    first = don.world(don.sample(donor_role,0))
    last = don.world(don.sample(donor_role,length))
    swim_mean = {}
    if role == 'Walking':
        worlds = [don.world(don.sample(donor_role,t)) for t in np.linspace(0,length,32,endpoint=False)]
        swim_mean = {j:R.from_rotvec(np.mean([delta(w,j).as_rotvec() for w in worlds],axis=0)) for j in ids.values()}
    for t in ticks:
        u = t/duration
        src = u*length
        if role == 'Attack':
            src = PchipInterpolator([0,.34,contact,.72, duration],[0,.21,.48,.65,length])(t)
        w = don.world(don.sample(donor_role,src))
        oldw = old.world(old.sample(role,t))
        desired = {}
        for i,j in ids.items():
            label = nodes[i]['name']
            d = delta(w,j)
            if loop:
                d = mix(R.identity(),delta(first,j)*delta(last,j).inv(),smooth(u)) * d
            if role == 'Walking':
                d = d * swim_mean[j].inv()
            if label == 'Jaw':
                # MM9's open bind jaw closes ~33 degrees in water. The shark's bind already has its teeth together.
                opening = (delta(w,di['Bone07']).inv()*delta(w,j)).as_rotvec(degrees=True)[0]
                opening = (opening + (25 if role=='Walking' else 33)) * (.44 if loop else .67) + (7 if loop else 5)
                d = desired[ni['Head']] * R.from_rotvec([max(2,opening),0,0],degrees=True)
            elif label.startswith('Fin_'):
                # The donor paddles from shoulders. The shorter fixed shark fins take a fraction of that rotation.
                shoulder_rel = delta(w,di['Bone07']).inv()*delta(w,j)
                d = desired[ni['Spine2']] * R.from_rotvec(shoulder_rel.as_rotvec()*.22)
            if role=='Hit' and label not in ('Jaw','Fin_L','Fin_R'):
                bank = delta(w,di['Bone01']).as_rotvec()[1]*1.3
                d = R.from_rotvec([0,0,bank])*d
            if role in ('Death','Dead'):
                old_i = ni['Tail5'] if label=='TailFork' else i
                native = R.from_matrix(oldw[old_i,:3,:3]) * R.from_matrix(orig[old_i,:3,:3]).inv()
                # Keep the native roll and grounded corpse. Donor recoil rides on it during the first half.
                influence = 0 if role=='Dead' else .42*(1-smooth((u-.22)/.48))
                d = native * R.from_rotvec((delta(w,di['Bone01']).inv()*delta(w,j)).as_rotvec()*influence)
            desired[i] = d
        pos = (w[di['Bone01'],:3,3] - drest[di['Bone01'],:3,3])*span
        if loop:
            pos += (first[di['Bone01'],:3,3]-last[di['Bone01'],:3,3])*span*smooth(u)
        if role=='Attack':
            pos[2] *= 1.95
        if role in ('Death','Dead'):
            pos = oldw[root,:3,3]-orig[root,:3,3]
        else:
            pos[1] += .04
        world = rest.copy()
        local = {}
        for i in order:
            par=rig.parent[i]
            mat=world[par] @ np.linalg.inv(rest[par]) @ rest[i]
            mat[:3,:3] = (desired[i]*R.from_matrix(rest[i,:3,:3])).as_matrix()
            if i==root:
                mat[:3,3] = rest[i,:3,3]+pos
            if role=='Death' and nodes[i]['name'] in ('Head','Jaw'):
                # The native skull and jaw roll as a pair. The donor's independent jaw twists the coarse cheeks.
                mat = oldw[i] @ np.linalg.inv(orig[i]) @ rest[i]
            elif role in ('Death','Dead') and i < len(orig):
                j=i
                # A moved pivot needs its translated pose as well to reproduce the installed carcass exactly.
                native_pos = (oldw[j] @ np.linalg.inv(orig[j]) @ rest[j])[:3,3]
                blend = 1 if role=='Dead' else smooth((u-.35)/.35)
                mat[:3,3] += (native_pos-mat[:3,3])*blend
            world[i]=mat
            lmat=np.linalg.inv(world[par])@mat
            local[i]=[lmat[:3,3].copy(),R.from_matrix(lmat[:3,:3]).as_quat(),np.ones(3)]
        frames.append(local)
    # Keep the native lowest-fin envelope at any swim phase. Filter the loop offset where the lowest fin changes.
    lows=[]
    for f in frames:
        p = rig.skinned_positions(rig.world(f))[0][0]
        lows.append(p[:,1].min())
    if loop:
        diff=np.array([old.lowest(role,t) for t in ticks[:-1]])-lows[:-1]
        correction=savgol_filter(diff,9,3,mode='wrap')
        for f,dy in zip(frames[:-1],correction):
            f[root][0][1] += dy
        frames[-1]=copy.deepcopy(frames[0])
    elif role in ('Attack','Hit','Death'):
        native_floor=np.array([old.lowest(role,t) for t in ticks])
        for f,low,target in zip(frames,lows,native_floor):
            f[root][0][1] += target-low
    return ticks,frames

animations=[]
for role in old.clips:
    ticks,frames=pose_keys(role)
    anim={'name':role,'samplers':[],'channels':[]}
    times=g.append_accessor(ticks,'SCALAR')
    for i in order:
        for k,path,typ in [(0,'translation','VEC3'),(1,'rotation','VEC4')]:
            values=np.array([f[i][k] for f in frames])
            if k==1:
                for n in range(1,len(values)):
                    if values[n-1]@values[n]<0: values[n]*=-1
            if np.allclose(values,rig.rest[i][k],atol=1e-6): continue
            index=len(anim['samplers'])
            anim['samplers'].append({'input':times,'output':g.append_accessor(values,typ),'interpolation':'LINEAR'})
            anim['channels'].append({'sampler':index,'target':{'node':i,'path':path}})
    animations.append(anim)
g.json['animations']=animations
from normals import smooth_shell
smooth_shell(g)
sys.path.insert(0,str(REPO/'tools'))
from merge_head_material import compact
g.json,g.bin=compact(g.json,g.bin)
g.json['buffers'][0]['byteLength']=len(g.bin)
g.write(OUT)
save(P/'review/after/fit.json',dict(abc_sha256=sha(ABC),converted_sha256=sha(DONOR),length_ratio=span,
     bones=mapping,clips=donor_clips,mm9_bite=.48,mm7_bite=contact,source_sha256=sha(OLD),candidate_sha256=sha(OUT)))
