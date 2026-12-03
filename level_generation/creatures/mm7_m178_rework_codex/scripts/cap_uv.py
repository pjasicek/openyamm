"""Give the web caps their own UVs within the painted, removed branch triangles."""
from common import *
from scipy.spatial import cKDTree
from merge_head_material import compact,append_accessor
g=Glb(Path(sys.argv[1]));old=Glb(ROOT/'work/fitted.glb');counts=json.loads((ROOT/'review/finger-topology.json').read_text())
for l,mesh in enumerate(g.json['meshes']):
    p=mesh['primitives'][0];a=p['attributes'];pos=g.accessor(a['POSITION']);tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
    count=counts[mesh['name']]['cap'];cut=tri[-count:];q=old.json['meshes'][l]['primitives'][0];att=q['attributes']
    source=old.accessor(att['POSITION']);ori=old.accessor(q['indices']).astype(int).reshape(-1,3);old_uv=old.accessor(att['TEXCOORD_0'])
    centers=source[ori].mean(1);near=cKDTree(pos[tri[:-count]].mean(1)).query(centers)[0]<1e-6
    lost=ori[~near];k=cKDTree(source[lost].mean(1)).query(pos[cut].mean(1))[1];uv=old_uv[lost[k]]
    # Each small cap uses a single vacated painted triangle. Its three corners share the same chart.
    u=(uv*.82+uv.mean(1,keepdims=True)*.18).reshape(-1,2)
    for key,ai in list(a.items()):
        v=g.accessor(ai);extra=u if key=='TEXCOORD_0' else v[cut.ravel()]
        desc=g.json['accessors'][ai];v=np.concatenate([v,extra]);a[key]=(g.append_accessor(v,desc['type']) if desc['componentType']==5126 else append_accessor(g.json,g.bin,v.astype('u1' if desc['componentType']==5121 else 'u2'),desc,34962))
    n=len(pos);tri[-count:]=np.arange(n,n+3*count).reshape(-1,3)
    p['indices']=append_accessor(g.json,g.bin,tri.ravel().astype('u2'),dict(type='SCALAR',componentType=5123),34963)
g.json,g.bin=compact(g.json,g.bin);g.write(Path(sys.argv[2]))
