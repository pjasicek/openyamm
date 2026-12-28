"""Update the original bind surface and retain all authored animation samples verbatim."""
from export import *
g=Glb(W/'clay.glb')
order=[]
for p in g.d['meshes'][0]['primitives']:
    m=g.d['materials'][p['material']]['name']
    ix=np.flatnonzero(mats==m)
    order.extend(ix)
    assert np.array_equal(ix[g.acc(p['indices']).reshape(-1,3)],f[mats[f[:,0]]==m])
    for key,arr in [('POSITION',v),('NORMAL',n),('JOINTS_0',j),('WEIGHTS_0',w)]:
        a=g.d['accessors'][p['attributes'][key]]
        buf=g.d['bufferViews'][a['bufferView']]
        off=buf['byteOffset']
        values=arr[ix].astype('<u2' if key=='JOINTS_0' else '<f4')
        assert len(values)==a['count'] and values.nbytes==buf['byteLength']
        g.B[off:off+values.nbytes]=values.tobytes()
        if 'min' in a:a.update(min=values.min(0).tolist(),max=values.max(0).tolist())
np.save(W/'tags.npy',tags[order])
g.write(model)
