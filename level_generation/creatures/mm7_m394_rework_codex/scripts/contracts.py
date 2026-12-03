"""Audit fitted joints, unchanged geometry/paint on every LOD, role timing and underwater travel."""
import json
import sys
import hashlib
import yaml
import numpy as np
from scipy.spatial.transform import Rotation as R
from common import C, OLD, OUT, P, REPO, Glb, Model, save, sha
sys.path.insert(0,str(C/'claude_shared/postprocess'))
import floor_audit
import gait_audit

def images(g):
    out={}
    for image in g.json['images']:
        v=g.json['bufferViews'][image['bufferView']]
        k=v.get('byteOffset',0)
        out[image['name']]=hashlib.sha256(g.bin[k:k+v['byteLength']]).hexdigest()
    return out

a,b=Glb(OLD),Glb(OUT)
assert images(a)==images(b)
assert a.json['materials']==b.json['materials'] and a.json['textures']==b.json['textures']
assert a.json['extensions']==b.json['extensions']
assert {(n['name']) for n in a.json['nodes']} < {n['name'] for n in b.json['nodes']}
counts={}
for old,new in zip(a.json['meshes'],b.json['meshes'],strict=True):
    assert old['name']==new['name'] and old.get('extras')==new.get('extras')
    count=0
    for op,np_ in zip(old['primitives'],new['primitives'],strict=True):
        assert op['material']==np_['material'] and op.get('extensions')==np_.get('extensions')
        inds=a.accessor(op['indices'])
        count+=len(inds)//3
        assert np.array_equal(inds,b.accessor(np_['indices']))
        assert op['attributes'].keys()==np_['attributes'].keys()
        for attr,k in op['attributes'].items():
            previous,current=a.accessor(k),b.accessor(np_['attributes'][attr])
            if attr=='NORMAL':
                assert not np.array_equal(previous,current),f"{old['name']} still has its original flat normals"
                assert np.max(abs(np.linalg.norm(current,axis=1)-1))<.0001
            else:
                assert np.array_equal(previous,current),(old['name'],attr)
    counts[new['name']]=count
save(P/'review/after/mesh-contract.json',dict(positions_uv_weights_joint_indices_and_triangles_identical=True,counts=counts,
    material_variants=a.json['extensions']['KHR_materials_variants'],images_sha256=images(b)))
for side,path in [('before',OLD),('after',OUT)]:
    rows=[r for r in yaml.safe_load((P/f'work/stage/roots/{side}/worlds/mm7/models/actors.yml').read_text())['actors']
          if r.get('model')=='worlds/mm7/models/mm7_m394.glb']
    for row in rows: row['model']=str(path)
    m=Model(Glb(path))
    names={n['name']:i for i,n in enumerate(m.glb.json['nodes'])}
    for row in rows:
        opts=row['animation']
        assert set(row['clips'].values()) <= set(m.clips)
        assert all(n in names for n in opts['look']['nodes']+[opts['upper_body_root'],opts['sockets']['jaw']['node']])
    floor=floor_audit.audit('mm7','Sea Monster ?',2.5,.01,rows)
    gait=gait_audit.audit('mm7','Sea Monster ?',rows)
    assert len(floor)==len(gait)==3 and not any(r['problems'] for r in floor)
    save(P/f'review/{side}/floor.json',floor)
    save(P/f'review/{side}/gait.json',gait)
    rest=m.world({})
    samples=[]
    times=np.unique(np.r_[np.linspace(0,m.clip_times('Attack')[-1],154),.593])
    for t in times:
        w=m.world(m.sample('Attack',t))
        def direction(label):
            i=names[label]
            return R.from_matrix(w[i,:3,:3]) * R.from_matrix(rest[i,:3,:3]).inv()
        gape=(direction('Head').inv()*direction('Jaw')).as_rotvec(degrees=True)[0]
        vert=m.skinned_positions(w)[0][0]
        jaw=w[names['Jaw']]@np.r_[rows[0]['animation']['sockets']['jaw']['offset'],1.]
        samples.append(dict(t=float(t),gape_degrees=float(gape),nose_z=float(vert[:,2].max()),socket_xyz=jaw[:3].tolist()))
    at=next(v for v in samples if v['t']==.593)
    peak=max(samples,key=lambda v:v['gape_degrees'])
    final=samples[-1]
    result=dict(contact=at,max_gape=peak,furthest=max(samples,key=lambda v:v['nose_z']),recovered=final,
                nose_z_rest=samples[0]['nose_z'])
    assert peak['t']<at['t'] and peak['gape_degrees']>30 and at['gape_degrees']<8
    assert at['nose_z']>samples[0]['nose_z']+.15 and abs(final['nose_z']-samples[0]['nose_z'])<.01
    save(P/f'review/{side}/bite.json',result)
    wdead=m.world(m.sample('Dead',0)); wend=m.world(m.sample('Death',m.clip_times('Death')[-1]))
    err=np.max(abs(m.skinned_positions(wdead)[0][0]-m.skinned_positions(wend)[0][0]))
    assert err<.0005,(side,err)
# Preserve author's exact settled silhouette.
def carcass(g):
    m=Model(g)
    return m.skinned_positions(m.world(m.sample('Dead',0)))[0][0]
assert np.max(abs(carcass(a)-carcass(b)))<.00001
for f,h in json.loads((OLD.parent/'hashes.json').read_text()).items(): assert sha(REPO/f)==h
