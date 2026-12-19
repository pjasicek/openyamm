"""Apply a single anatomical binding to the accepted export without repacking any binary data."""
from pathlib import Path
import hashlib, json
import numpy as np
from scipy.spatial import cKDTree
from anatomy import C, V, T, tags, work, P, Model, Glb

out=P/'review/look'
source=work/'before_s5/mm6_pman_astra.glb'
target=P/'export/mm6_pman_astra.glb'
baseline='83592054c05bf40d04b2c3d226293709266939219f9e6347e2c3026d74e9b8ac'
rigid=np.unique(T[np.isin(tags,'Face Ear Lip Hair Brow Lash Eye Iris Pupil Limbus'.split())])
neck=np.unique(T[tags=='Neck'])
tree=cKDTree(V)
bones=['B_Spine2','B_Neck','B_Head']

def influences():
    weights=np.zeros((len(V),3))
    weights[rigid,2]=1
    for i,values in json.loads((P/'scripts/throat.json').read_text()).items():
        weights[int(i)]=values
    assert np.array_equal(np.flatnonzero(weights.sum(1)),np.union1d(rigid,neck))
    assert (weights>=0).all() and (weights[rigid,2]==1).all()
    assert np.allclose(weights[np.union1d(neck,rigid)].sum(1),1)
    return weights

def joint_ids(g):
    return [next(i for i,j in enumerate(g.json['skins'][0]['joints']) if g.json['nodes'][j]['name']==b) for b in bones]

def attr(g,mesh,key):
    return np.vstack([g.accessor(pr['attributes'][key]) for pr in mesh['primitives']])

def topology(g,level):
    mesh=g.json['meshes'][level]
    v=attr(g,mesh,'POSITION')@C.T*1000
    ref=v
    # Match the shadow to the exact source order before the caster was inset.
    if level>4:
        raw=Glb(work/('lods.glb' if level==5 else 'reduced.glb'))
        colour=raw.json['meshes'][level-4]
        ref=attr(raw,colour,'POSITION')@C.T*1000
        assert np.linalg.norm(ref-v,axis=1).max()<8
        for key in ('WEIGHTS_0','JOINTS_0'):
            assert np.array_equal(attr(raw,colour,key),attr(Glb(source),mesh,key))
    d,ids=tree.query(ref)
    assert np.max(d[np.isin(ids,neck)])<.001
    faces=[]
    offset=0
    for pr in mesh['primitives']:
        faces.append(g.accessor(pr['indices']).astype(int).reshape(-1,3)+offset)
        offset+=g.json['accessors'][pr['attributes']['POSITION']]['count']
    assert offset==len(v)
    return v,ids,np.vstack(faces)

def export(weights,dest):
    assert (weights>=0).all()
    original=source.read_bytes()
    assert hashlib.sha256(original).hexdigest()==baseline
    g=Glb(source)
    raw=bytearray(original)
    start=len(raw)-len(g.bin)
    assert raw[start:]==g.bin
    allowed=np.zeros(len(raw),bool)
    palette=joint_ids(g)
    result={}
    for l,mesh in enumerate(g.json['meshes']):
        v,ids,faces=topology(g,l)
        group=np.isin(ids,rigid)
        change=weights[ids].sum(1)>0
        slots=np.argsort(-weights[ids],axis=1)
        w=np.take_along_axis(weights[ids],slots,axis=1)
        j=np.where(w>0,np.array(palette)[slots],0)
        edited=np.zeros(len(ids),bool)
        k=0
        for pr in mesh['primitives']:
            for key,values,dtype,code in [('WEIGHTS_0',w,'<f4',5126),('JOINTS_0',j,'u1',5121)]:
                acc=g.json['accessors'][pr['attributes'][key]]
                view=g.json['bufferViews'][acc['bufferView']]
                assert acc['componentType']==code and acc['type']=='VEC4' and 'byteStride' not in view
                assert not acc.get('normalized') and 'min' not in acc and 'max' not in acc
                offset=start+view.get('byteOffset',0)+acc.get('byteOffset',0)
                count=acc['count']
                rows=np.ndarray((count,4),dtype,raw,offset)
                mask=change[k:k+count]
                new=np.zeros_like(rows)
                new[:,:3]=values[k:k+count]
                edited[k:k+count]|=mask&(new!=rows).any(1)
                allowed[offset:offset+rows.nbytes].reshape(count,-1)[mask]=True
                rows[mask]=new[mask]
            k+=count
        assert k==len(ids)
        result[mesh['name']]=dict(rigid_rows=int(group.sum()),rigid_points=len(np.unique(v[group],axis=0)),
                                   edited_rows=int(edited.sum()))
    diffs=np.frombuffer(raw,'u1')!=np.frombuffer(original,'u1')
    assert diffs.any() and not diffs[~allowed].any()
    result.update(source=baseline,sha256=hashlib.sha256(raw).hexdigest(),changed_bytes=int(diffs.sum()),
                  outside_skin_rows=int(diffs[~allowed].sum()))
    dest.write_bytes(raw)
    assert Glb(dest).json==g.json
    print(result,flush=True)
    return result

if __name__=='__main__':
    weights=influences()
    np.savez(work/'turn_weights.npz',weights=weights,rigid=rigid,bones=bones)
    result=export(weights,target)
    (out/'parity.json').write_text(json.dumps(result,indent=2)+'\n')
