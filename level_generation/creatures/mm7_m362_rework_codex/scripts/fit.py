"""Fit the PeasantMale hierarchy to the installed anatomy without serializing its meshes or paints."""
import json
from scipy.spatial.transform import Rotation
from common import *

g = Glb(BASE)
old = Model(g)
donor = Model(Glb(DONOR))
on = [n['name'] for n in g.json['nodes']]
dn = [n['name'] for n in donor.glb.json['nodes']]
ow = dict(zip(on,old.world({})))
dw = dict(zip(dn,donor.world({})))
rename = dict(zip(('B_Pelvis','B_Spine','B_Spine1','B_Spine2','B_Neck','B_Head'),
                  ('Bip01 Spine','Bip01 Spine1','Bip01 Spine2','Bip01 Spine3','Bip01 Neck','Bip01 Head')))
aliases = {}
digit_ref = {}
for side in 'LR':
    for part in ('Thigh','Calf','Foot','Toe0','Clavicle','UpperArm','Forearm','Hand','ForearmTwist','UpperArmTwist'):
        rename[f'B_{side}_{part}'] = f'Bip01 {side} {part}'
    for i, digit in enumerate(['Thumb','Index','Middle','Ring','Pinky']):
        for k in range(3):
            suffix = str(k) if k else ''
            if side=='R' and i==0 and k: suffix = f'.00{k}'
            n = f'Bip01 {side} {digit}{k+1}'
            rename[f'B_{side}_Finger{i}{suffix}'] = n
            ref = f'Bip01 {side} Finger{min(i,1)}' + ('1' if k else '')
            digit_ref[n] = ref
            aliases[n] = [ref, (.32 if i==0 else .44) * (.7 if k==2 else 1), 'delta']
assert set(rename)=={on[i] for i in old.joints}
# The skin slot indices stay valid at every LOD; only their inverse binds and hierarchy change.
bones = [rename[on[i]] for i in old.joints]
bones += [dn[i] for i in donor.joints if dn[i] not in bones]
native = {new:orig for orig,new in rename.items()}
parent = {dn[i]:dn[donor.parent[i]] for i in donor.joints if donor.parent[i]>=0}
for b,orig in native.items():
    if b not in parent: parent[b] = rename[on[old.parent[on.index(orig)]]]
fit = {}
ends = dict(UpperArm='Forearm',Forearm='Hand',Thigh='Calf',Calf='Foot',Hand='Index1')
for i in donor.joints:
    b = dn[i]
    w = dw[b].copy()
    if b in native: w[:3,3] = ow[native[b]][:3,3]
    elif b=='root_bone': w[:3,3] += ow['B_Pelvis'][:3,3]-dw['Bip01 Spine'][:3,3]
    elif b in parent: w = fit[parent[b]] @ np.linalg.inv(dw[parent[b]]) @ w
    part = b.split()[-1]
    if part in ends:
        c = b.rsplit(' ',1)[0]+' '+ends[part]
        v = ow[native[c]][:3,3]-w[:3,3]
        a = dw[digit_ref.get(c,c)][:3,3]-dw[b][:3,3]
        rot,_ = Rotation.align_vectors([v/np.linalg.norm(v)],[a/np.linalg.norm(a)])
        w[:3,:3] = rot.as_matrix()@dw[b][:3,:3]
    fit[b] = w
for b,orig in native.items():
    if b in fit: continue
    w = ow[orig].copy()
    if b in digit_ref: w[:3,:3] = dw[digit_ref[b]][:3,:3]
    fit[b] = w
# The original rapier and scabbard are rigid on the pelvis. Give the complete assembly a belt pivot.
from scipy.spatial import cKDTree
armature_pivot='Belt hanger'
bones.append(armature_pivot)
parent[armature_pivot]='Bip01 Spine'
fit[armature_pivot]=np.eye(4)
fit[armature_pivot][:3,3]=[.146,.978,.086]
pr0=old.primitives[0]
weapon=np.isin(shells(pr0),[31,32,34,36,38,39])
tree=cKDTree(pr0['positions'])
for mi,mesh in enumerate(g.json['meshes']):
    pr=mesh['primitives'][0]; attrs=pr['attributes']
    pos=g.accessor(attrs['POSITION']).astype(float)
    tri=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    labels=shells(dict(positions=pos,triangles=tri))
    nearest=weapon[tree.query(pos)[1]]
    pick=np.isin(labels,[q for q in set(labels) if nearest[labels==q].mean()>.55])
    assert pick[tri[:,0]].sum()==[500,263,55,17][mi%4]
    joint=g.json['accessors'][attrs['JOINTS_0']];view=g.json['bufferViews'][joint['bufferView']]
    from glb_pose import COMPONENTS
    arr=np.ndarray((len(pos),4),dtype=COMPONENTS[joint['componentType']],buffer=g.bin,
        offset=view.get('byteOffset',0)+joint.get('byteOffset',0))
    weights=g.accessor(attrs['WEIGHTS_0'])
    assert (arr[pick][weights[pick]>.0001]==0).all()
    arr[pick & (weights[:,0]>.9999),0]=bones.index(armature_pivot)
    assert (arr[pick,0]==bones.index(armature_pivot)).all()
    joint.update(min=arr.min(0).tolist(),max=arr.max(0).tolist())
nodes=[]
for b in bones:
    w = fit[b] if b not in parent else np.linalg.solve(fit[parent[b]],fit[b])
    nodes.append(dict(name=b,rotation=Rotation.from_matrix(w[:3,:3]).as_quat().tolist(),translation=w[:3,3].tolist()))
for child,par in parent.items(): nodes[bones.index(par)].setdefault('children',[]).append(bones.index(child))
nodes.append(dict(name='M362',skin=0,mesh=0))
g.json['nodes']=nodes
g.json['scenes']=[dict(nodes=[bones.index('Scene Root'),len(bones)])]
ibm = np.linalg.inv(np.array([fit[b] for b in bones])).transpose(0,2,1)
g.json['skins']=[dict(joints=list(range(len(bones))),inverseBindMatrices=g.append_accessor(ibm,'MAT4'),name='PeasantMale Human2')]
g.json.pop('animations')
g.write(P/'work/fitted.glb')
assert np.max(np.abs(Model(g).skinned_positions(Model(g).world({}))[0][0]-old.primitives[0]['positions'])) < 1e-6
import yaml
spec=json.loads((P.parent/'mm7_m352_rework_codex/scripts/roles.json').read_text())
spec['finger_alias']=aliases
native_frames={}
for palette in range(363,372):
    rows=yaml.safe_load((ROOT/f'assets_dev/engine/rendering/sprite_frames/monsters/m{palette}.yml').read_text())['sprites']
    native_frames[palette]={r['sprite_name'][-1]:[(f['texture_name'],f['frame_length_raw']) for f in r['frames']] for r in rows}
for name,key in dict(Walking='w',Fidget='f',Hit='n',Death='d').items():
    durations={sum(length for _,length in row[key])/16 for row in native_frames.values()}
    assert len(durations)==1
    r=spec['roles'][name]
    r['seconds']=durations.pop()
    r['rate']=max(donor.clip_times(r['clips'][0]))/r['seconds']
spec['roles']['Jog'].update(seconds=.72, periodic_sigma_frames=1.6)
spec['roles']['Standing']['periodic_sigma_frames']=2.
(P/'work/native_frames.json').write_text(json.dumps(native_frames,indent=1))
(P/'scripts/roles.json').write_text(json.dumps(spec,indent=1))
print(len(bones),'joints, all geometry, weights and materials retained')
