"""Repeat the actual Stage 2 contact checks on each surviving triangle."""
from sets5 import *
from study import F,groups,roles
from contacts import fn
from ladder5 import cuts
def check(tag):
    a=np.load(D/f'mesh_{tag}.npz')
    src=a['src_index']
    body=src[a['faces']]
    tri=np.ascontiguousarray(np.vstack((body,F+len(v))),'i')
    h=np.empty((10000,2),'i')
    regions=a['region']
    status=dict(sword={},hem={},arm={},joint={},floor_delta_mm=0,keys=0)
    for role in roles:
        pts=posed(role)
        prop=np.load(W/f'{role}_prop.npy')
        delta=pts[:,src,2].min(1)-pts[:,:,2].min(1)
        status['floor_delta_mm']=max(status['floor_delta_mm'],float(abs(delta).max()))
        for k,(b,p) in enumerate(zip(pts,prop)):
            q=np.ascontiguousarray(np.vstack((b,p)),'d')
            n=fn(len(tri),q.ctypes.data,tri.ctypes.data,len(body),len(tri),h.ctypes.data,len(h))
            assert n>=0
            status['keys']+=1
            for i,j in h[:n]:
                g=groups[tri[[i,j],0]]
                if j>=len(body):name='sword'
                elif 'Skirt' in g or 'panels' in regions[[i,j]]:name='hem'
                elif set(g)&set('Hand Ring1 Middle1 Pinky1 Thumb1 Index1 Forearm'.split()) and set(g)&set('Spine Spine1 Spine2 Spine3 Head Calf Pelvis Thigh'.split()):name='arm'
                else:name='joint'
                key=role+' '+str(i)+'/'+str(j)
                status[name].setdefault(key,[]).append(k)
    print(tag,status['keys'],status['floor_delta_mm'],[(k,len(status[k])) for k in ('hem','arm','sword','joint')],flush=True)
    status['joint_pair_frames']=len(status.pop('joint'))
    status['triangles']=len(body)
    return status
result={}
for tag in cuts:
    result[tag]=check(tag)
(out/'sweep.json').write_text(json.dumps(result,indent=1))
assert all(d['keys']==690 for d in result.values())
pick=result['safe']
assert not any(pick[key] for key in ('hem','arm','sword','floor_delta_mm'))
