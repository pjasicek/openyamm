import hashlib,io,json,yaml
from PIL import Image
from common import *
a,b=[Glb(path) for path in (BASE,OUT)]
def img(g,i):
    v=g.json['bufferViews'][i['bufferView']];off=v['byteOffset']
    return bytes(g.bin[off:off+v['byteLength']])
proof={}
images={}
for x,y in zip(a.json['images'],b.json['images'],strict=True):
    original,candidate=img(a,x),img(b,y);assert original==candidate
    images[x['name']]=hashlib.sha256(candidate).hexdigest()
    if 'mask' in x['name']:assert not np.array(Image.open(io.BytesIO(candidate)))[:,:,2].any()
proof['images']=images
for x,y in zip(a.json['materials'],b.json['materials'],strict=True):
    assert x.get('extras')==y.get('extras')
assert a.json['extensions']==b.json['extensions']
tris=[]
for x,y in zip(a.json['meshes'],b.json['meshes'],strict=True):
    px,py=x['primitives'][0],y['primitives'][0]
    assert x.get('extras')==y.get('extras') and px.get('extensions')==py.get('extensions')
    assert set(px['attributes'])==set(py['attributes'])
    for k,i in px['attributes'].items():
        if k!='JOINTS_0':assert np.array_equal(a.accessor(i),b.accessor(py['attributes'][k])),(x['name'],k)
    assert np.array_equal(a.accessor(px['indices']),b.accessor(py['indices']))
    tris.append(len(a.accessor(px['indices']))//3)
proof['triangles']=tris
assert tris==[8180,4085,2044,1022]*2
m=Model(b);head=b.json['nodes'].index(next(n for n in b.json['nodes'] if n['name']=='Bip01 Head'))
parents={n['name']:b.json['nodes'][m.parent[i]]['name'] for i,n in enumerate(b.json['nodes']) if m.parent[i]>=0}
assert parents['Bip01 Head']=='Bip01 Neck' and parents['Bip01 L Clavicle']==parents['Bip01 R Clavicle']=='Bip01 Spine3'
roles=json.loads((P/'scripts/roles.json').read_text())['roles'];events=yaml.safe_load((P.parent/'mm9_peasantm1_claude/source/mm9_lib/pmale.model.yml').read_text())['animations']
timing={}
for clip in m.clips:
    d=next(e for e in events if e['name']==(roles[clip]['clips'][0] if clip!='Dead' else 'die1'))
    duration=max(m.clip_times(clip))
    timing[clip]=dict(seconds=duration,source=d['name'],source_seconds=d['durationMs']/1000,
        donor_events=[dict(event=q['event'],seconds=round(duration*q['timeMs']/d['durationMs'],6)) for q in d['events']] if clip!='Dead' else [])
(P/'integration/timings.json').write_text(json.dumps(timing,indent=2))
# Follow runtime head-look nodes while the neutral arm, cuff and hanging weapon stay fixed.
from scipy.spatial.transform import Rotation
pos=m.primitives[0]['positions'];lab=shells(m.primitives[0]);names=[n['name'] for n in b.json['nodes']]
pose=m.sample('Standing',0);pre=m.skinned_positions(m.world(pose))[0][0]
neck=names.index('Bip01 Neck')
for j,angle in [(neck,20),(head,30)]:
    pose[j][1]=(Rotation.from_quat(pose[j][1])*Rotation.from_rotvec([0,np.radians(angle),0])).as_quat()
post=m.skinned_positions(m.world(pose))[0][0]
still=np.isin(lab,[0,1,3,31,32,33,34,36,38,39,40,41])
shift=np.linalg.norm(pre-post,axis=1)
assert shift[still].max()<1e-5 and shift[lab==21].max()>.015
proof['head_look_test_mm']=dict(hands_cuffs_boots_sheath_max=1000*shift[still].max(),eye_max=1000*shift[lab==21].max())
pr=m.primitives[0]
used=set(pr['joints'][pr['weights']>.0001].tolist())
proof['finger_chain_direct_weights']={}
for side in 'LR':
    for digit in ['Thumb','Index','Middle','Ring','Pinky']:
        chain=[names.index(f'Bip01 {side} {digit}{q}') for q in range(1,4)]
        assert all(child in b.json['nodes'][parent]['children'] for parent,child in zip(chain,chain[1:]))
        direct=[m.joints.index(i) in used for i in chain]
        assert direct[0] and direct[2]  # The middle joint also articulates all distal weights.
        proof['finger_chain_direct_weights'][side+digit]=direct
proof.update(beard_mask_nonzero=[0,0,0],fit_joints=len(m.joints),poses=list(m.clips),triangles=tris)
(P/'review/gates/appearance.json').write_text(json.dumps(proof,indent=2))
