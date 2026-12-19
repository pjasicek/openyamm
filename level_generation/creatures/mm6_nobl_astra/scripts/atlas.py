"""Run once per texture set on the final bind. The upload is a static, neutral Blender export."""
from pathlib import Path
import bpy,sys,json,tempfile
import numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
tempfile.tempdir=str(work)
target=sys.argv[sys.argv.index('--')+1]
assert target in ('head','body','sword') and not (work/'uv.blend').exists()
size=2048 if target=='body' else 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(work/('bound_sword.npz' if target=='sword' else 'bound.npz'))
V,T,tag,W=[d[k] for k in ('v','tri','tag','W')]
keys=d['names'].tolist()
head=d['head']
def make(part):
    which=np.where(head==(part=='head'))[0]
    corners=T[which].copy()
    if part=='sword':
        # Divide the long blade at its two shoulders on the charting mesh only.
        band=np.digitize(V[corners,1].mean(1),[.19001,.54001])
        corners+=len(V)*band[:,None]
    idx,t=np.unique(corners,return_inverse=True)
    idx%=len(V)
    t=t.reshape(-1,3)
    me=bpy.data.meshes.new(part)
    me.from_pydata(V[idx].tolist(),[],t.tolist())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    for k,w in zip(keys,W[idx].T):
        group=obj.vertex_groups.new(name=k)
        for i in np.flatnonzero(w): group.add([int(i)],float(w[i]),'REPLACE')
    return obj,which,idx,t
other=None if target=="sword" else make('head' if target=='body' else 'body')[0]
obj,which,idx,t=make(target)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
report=uv_atlas.unwrap(obj,size=size,weld=0,vis_objects=[other] if other else [],seam_rounds=4 if target!='body' else 6,
                       sparrow_seconds=18 if target!='sword' else 12,sparrow_runs=4)
print('LAYOUT',report,flush=True)
(P/f'review/s3/{target}_pack.json').write_text(json.dumps(report,indent=2))
assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
me=obj.data
assert np.array_equal([p.vertices[:] for p in me.polygons],t)
assert np.allclose([v.co[:] for v in me.vertices],V[idx],atol=1e-8)
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
np.savez(work/f'{target}_uv.npz',uv=uv,which=which,positions=V[T[which]],tags=tag[which],weights=W[np.unique(T[which])])
