"""PartUV layout on exact bind triples, no point welding across tiny details."""
from pathlib import Path
import bpy,sys,json,os
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
import uv_atlas
O=P/'review/stop_b/checks'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
assert not (P/'work/frozen.blend').exists()
for part in ['head','body','bill']:
    g=np.load(P/('work/bill.npz' if part=='bill' else 'work/rig.npz'))
    v,f,w=[g[x] for x in ('v','f','w')]
    which=np.arange(len(f))
    if part!='bill':
        centre=v[f].mean(1)
        head=(centre[:,2]>1.44)&(abs(centre[:,0])<.135)
        which=which[head==(part=='head')]
    idx,tri=np.unique(f[which],return_inverse=True)
    tri=tri.reshape(-1,3)
    me=bpy.data.meshes.new(part)
    me.from_pydata(v[idx].tolist(),[],tri.tolist())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    for k,a in zip(g['names'],w[idx].T):
        group=obj.vertex_groups.new(name=str(k))
        for i in np.flatnonzero(a):group.add([int(i)],float(a[i]),'REPLACE')
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    uvfile=P/f'work/{part}_uv.npz'
    if uvfile.exists():
        saved=np.load(uvfile)
        assert np.array_equal(saved['pos'],v[f[which]])
        uv=saved['uv']
        layer=me.uv_layers.new()
        layer.data.foreach_set("uv",np.ascontiguousarray(uv,'f4').ravel())
        continue
    size=1024
    print('LAYOUT',part,flush=True)
    report=uv_atlas.unwrap(obj,size=size,margin_px=2,weld=0,sparrow_seconds=18,sparrow_runs=3)
    (O/f'{part}_pack.json').write_text(json.dumps(report,indent=2))
    print(report['use'],report['seams'],flush=True)
    assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
    assert np.array_equal([p.vertices[:] for p in me.polygons],tri)
    uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
    assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
    assert np.all(abs(uv_atlas._signed(uv))>0)
    np.savez(uvfile,uv=uv,which=which,pos=v[f[which]],size=size)
bpy.ops.wm.save_as_mainfile(filepath=str(P/'work/layout.blend'))
