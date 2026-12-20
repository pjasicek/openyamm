"""Patch only the sampled upper-body channels of Attack. Keep all other GLB bytes in place."""
from attack5b import *
import hashlib
base=W/'s5/reviewed.glb'
candidate=D/'attack.glb'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def write():
    digest=sha(base)
    assert digest==json.loads((P/'review/s5/receipt.json').read_text())['sha256']
    pos,rot=targets()
    g=Glb(base)
    model=Model(g)
    names=labels(model)
    clip=next(c for c in g.json['animations'] if c['name']=='Attack')
    used={s['output'] for c in g.json['animations'] if c!=clip for s in c['samplers']}
    modified={}
    for ch in clip['channels']:
        name=names[ch['target']['node']]
        i=index[name]
        j=parent[i]
        path=ch['target']['path']
        if path=='scale' or not (name in chain[2:] or any(s in name for s in ('Clavicle','UpperArm','Forearm','Hand'))):continue
        inv=axes[j].T@trans(rot[:,j])
        sampler=clip['samplers'][ch['sampler']]
        n=sampler['output']
        assert np.allclose(g.accessor(sampler['input']).ravel(),t)
        acc=g.json['accessors'][n]
        view=g.json['bufferViews'][acc['bufferView']]
        original=g.accessor(n)
        if path=='rotation':
            local=Rotation.from_matrix(inv@rot[:,i]@axes[i]).as_quat()
            for k in range(window.start,window.stop):
                prev=local[k-1] if k>window.start else original[k-1]
                if prev@local[k]<0:local[k]*=-1
        else:
            local=mv(inv,pos[:,i]-pos[:,j])*.001
        if np.max(abs(local-original))<.00001:continue
        value=original.copy()
        value[window]=local[window]
        if path=='rotation':assert np.min(abs(dot(value[1:],value[:-1])))>.9,name
        assert view['byteLength']==value.nbytes and not acc.get('byteOffset') and not view.get('byteStride')
        assert n not in used and n not in modified and 'min' not in acc and 'max' not in acc
        offset=view.get('byteOffset',0)
        g.bin[offset:offset+value.nbytes]=value.tobytes()
        modified[n]=name+' '+path
    raw=base.read_bytes()
    assert raw.endswith(Glb(base).bin)
    candidate.write_bytes(raw[:-len(g.bin)]+g.bin)
    old=Glb(base)
    new=Glb(candidate)
    assert old.json==new.json
    for i,accessor in enumerate(old.json['accessors']):
        a,b=old.accessor(i),new.accessor(i)
        if i not in modified:assert np.array_equal(a,b)
        else:assert np.array_equal(a[:28],b[:28]) and np.array_equal(a[85:],b[85:])
    # All actions use the same joint basis. Verify the solve in the written file, including the socket.
    m=Model(new)
    nodes=[names.index(k) for k in keys]
    world=np.array([m.world(m.sample('Attack',s))[nodes] for s in t])
    delta=norm(world[:,:,:3,3]@C.T*1000-pos)
    error=abs(C@world[:,:,:3,:3]-rot@axes)
    print('write',len(modified),'channels',delta.max(),error.max())
    assert delta.max()<.05 and error.max()<.0001
    np.savez(D/'motion.npz',pos=pos,rot=rot)
    (out/'receipt.json').write_text(json.dumps(dict(base=digest,sha256=sha(candidate),keys=len(t),channels=modified,
         world_error_mm=float(delta.max()),unchanged_clips=sorted(set(m.clips)-{'Attack'})),indent=2))
if __name__=='__main__':write()
