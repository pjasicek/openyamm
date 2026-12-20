"""Audit the delivered bytes, including embedded images, and verify the arm gate's nearest-face result."""
import sys
if 's6' in sys.argv:
    from shoulder6 import *
else:
    from export5b import *
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles

def read(name):return json.loads((out/(name+'.json')).read_text())
receipt=read('receipt')
delivery=P/'export/mm7_m406_astra.glb'
assert sha(delivery)==sha(candidate)==receipt['sha256']
assert sha(base)==receipt['base']
g=Glb(delivery)
m=Model(g)
old=Glb(base)
doc=g.json
counts=[sum(doc['accessors'][p['indices']]['count']//3 for p in mesh['primitives']) for mesh in doc['meshes']]
assert counts==[10560,4998,2020,1202]*2
assert len(m.clips)==10 and len(doc['images'])==24
if 's6' in sys.argv:
    # export6 checks the binary and metadata against 5b before handing off this exact file.
    assert receipt['restored_base'] and doc['animations']==old.json['animations']
    assert read('skin')['keys']==sum(k['keys'] for k in read('reimport').values())
else:
    assert doc==old.json
    attack=next(a for a in doc['animations'] if a['name']=='Attack')
    allowed={s['output'] for s in attack['samplers']}
    restored=bytearray(delivery.read_bytes())
    for n in map(int,receipt['channels']):
        assert n in allowed
        acc=doc['accessors'][n]
        view=doc['bufferViews'][acc['bufferView']]
        assert acc['count']==89 and not acc.get('byteOffset') and view['byteLength']==old.accessor(n).nbytes
        start=len(restored)-len(g.bin)+view['byteOffset']
        step=view['byteLength']//89
        restored[start+28*step:start+85*step]=old.accessor(n)[28:85].tobytes()
    assert restored==base.read_bytes()
viewer=read('viewer')
assert viewer['switched']==160 and not viewer['failed'] and not viewer['consoleErrors']
assert not read('contacts')['contacts']
assert set(read('reimport'))==set(m.clips)
arms=read('arm')['clips']['Attack']
for side in arms.values():
    assert not side['frames_hand_over_1cm'] and not side['forearm_in_body_cm']
    assert side['finger_stretch_p99_max']==[1,1]
# A face normal at a corner can point away from a clear finger. Measure the actual gap to
# all non-arm triangles at the worst reported key, using the same dominant joint groups.
frame=arms['R']['hand_frame48']  # The shared field name is fixed, the gate ran at 60 Hz.
world=m.world(m.sample('Attack',frame/60))
joints=np.array(labels(m))[m.joints]
verts,faces,dominant=[],[],[]
offset=0
for (v,f),pr in zip(m.skinned_positions(world),m.primitives):
    faces.append(f+offset)
    verts.append(v)
    offset+=len(v)
    dominant.extend(joints[pr['joints'][np.arange(len(v)),pr['weights'].argmax(axis=1)]])
v=np.vstack(verts)*1000
f=np.vstack(faces)
digits=('Hand','Thumb','Index','Middle','Ring','Pinky')
def group(parts):return np.array([k.startswith('R ') and any(a in k for a in parts) for k in dominant])
hand=v[group(digits)]
arm=group(digits+('UpperArm','Clavicle','Forearm'))
a,b,c=v[f[~arm[f].any(1)]].transpose(1,0,2)
def gap(x):
    q,_=closest_on_triangles(np.broadcast_to(x,a.shape),a,b,c)
    return norm(x-q).min()
minimum=min(map(gap,hand))
assert minimum>0
result=dict(triangles=counts,images_unchanged=len(doc['images']),
            right_hand_key=frame,hand_points=len(hand),non_arm_faces=len(a),minimum_point_gap_mm=minimum)
result['verified_weight_only_change' if 's6' in sys.argv else 'stage5_restored_exactly']=True
print(result)
(out/'checks.json').write_text(json.dumps(result,indent=2,default=float))
