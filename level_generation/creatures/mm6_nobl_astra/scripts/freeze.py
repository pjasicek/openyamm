"""Preserve original chart coordinates, groups and masks' triangle keys before texturing."""
import bpy,numpy as np,hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
W=P/'work'
manifest=W/'uv.sha256'
bpy.ops.wm.read_factory_settings(use_empty=True)
lines=[]
for part in ['body','head','sword']:
    m,=json.loads((P/f'review/s3/{part}_before.json').read_text())['materials']
    assert m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3 and not m['zero_area']
    file=W/f'{part}_uv.npz'
    lines.append(f'{hashlib.sha256(file.read_bytes()).hexdigest()}  {file.name}\n')
    a=np.load(file)
    d=np.load(W/('bound_sword.npz' if part=='sword' else 'bound.npz'))
    which=a['which']
    idx,t=np.unique(d['tri'][which],return_inverse=True)
    assert np.array_equal(a['positions'],d['v'][d['tri'][which]])
    assert np.array_equal(a['tags'],d['tag'][which]) and np.array_equal(d['W'][idx],a['weights'])
    me=bpy.data.meshes.new(part)
    me.from_pydata(d['v'][idx].tolist(),[],t.reshape(-1,3).tolist())
    me.uv_layers.new().data.foreach_set('uv',a['uv'].astype('f').ravel())
    me.update()
    assert not me.validate()
    for poly in me.polygons:poly.use_smooth=True
    me.normals_split_custom_set(d['normals'][which].reshape(-1,3).tolist())
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    for k,w in zip(d['names'],a['weights'].T):
        group=obj.vertex_groups.new(name=k)
        for i in np.flatnonzero(w):group.add([int(i)],float(w[i]),'REPLACE')
    if part=='sword':obj.location.x=.68
if manifest.exists():
    assert manifest.read_text()==''.join(lines)
else:
    bpy.ops.wm.save_as_mainfile(filepath=str(W/'uv.blend'))
    manifest.write_text(''.join(lines))
