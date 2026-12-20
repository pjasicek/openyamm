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
assert target in ('head','body') and not (work/'uv.blend').exists()
size=2048 if target=='body' else 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(work/'bound.npz')
V,T,tag,W=[d[k] for k in ('v','tri','tag','W')]
keys=np.load(work/'actions.npz')['names'].tolist()
head=d['head']
def make(part):
    which=np.where(head==(part=='head'))[0]
    idx,t=np.unique(T[which],return_inverse=True)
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
other=make('head' if target=='body' else 'body')[0]
obj,which,idx,t=make(target)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
vis=uv_atlas._visibility(obj,t,[other])
x,y,z=V[T[which]].mean(1).T
vis[np.isin(tag[which],['Lip','Eye','Face','Brow','Moustache'])&(y<-.07)]*=6
vis[(tag[which]=='Hair')&(y>.035)]*=.3
vis[(tag[which]=='Arm')&(abs(x)<.255)]*=.25
report=uv_atlas.unwrap(obj,size=size,vis=vis,partuv_threshold=1.105 if target=='head' else 1.25,
                       seam_rounds=3 if target=='head' else 6,seam_stretch=1.35 if target=='head' else 1.25,
                       sparrow_seconds=10 if target=='head' else 36,sparrow_fill=.61 if target=='head' else .66)
print('LAYOUT',report,flush=True)
(P/f'review/s3/{target}_pack.json').write_text(json.dumps(report,indent=2))
assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
me=obj.data
assert np.array_equal([p.vertices[:] for p in me.polygons],t)
assert np.allclose([v.co[:] for v in me.vertices],V[idx],atol=1e-8)
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
name='head_partuv' if target=='head' else 'body_partuv'
np.savez(work/f'{name}.npz',uv=uv,island=uv_atlas._islands(uv,t),which=which,positions=V[T[which]],tags=tag[which],weights=W[idx])
