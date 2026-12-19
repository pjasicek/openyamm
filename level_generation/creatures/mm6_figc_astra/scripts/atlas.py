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
keys=np.load(work/'motion.npz')['names'].tolist()
head=T.max(1)<1772
def make(part):
    which=np.where(head==(part=='head'))[0]
    # Split out the front garment on this temporary UV mesh so that a large torso
    # chart cannot absorb the embroidery allocation. The source stays welded.
    x,y,z=V[T[which]].mean(1).T
    bib=(tag[which]=='Tabard')&(z>1.094)&(y<0)
    idx,t=np.unique(T[which]+len(V)*bib[:,None],return_inverse=True)
    t=t.reshape(-1,3)
    me=bpy.data.meshes.new(part)
    me.from_pydata(V[idx%len(V)].tolist(),[],t.tolist())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    for k,w in zip(keys,W[idx%len(V)].T):
        group=obj.vertex_groups.new(name=k)
        for i in np.flatnonzero(w): group.add([int(i)],float(w[i]),'REPLACE')
    return obj,which,idx,t
other=make('head' if target=='body' else 'body')[0]
obj,which,idx,t=make(target)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
# Use a temporary paint priority group on the anterior tabard. Leave the rig weights alone.
if target=='body':
    g=obj.vertex_groups.new(name='Embroidery')
    g.add(np.flatnonzero(idx>=len(V)).tolist(),1.,'REPLACE')
report=uv_atlas.unwrap(obj,size=size,weld=0 if target=='body' else 1e-5,group_factors={"Embroidery":1.55},vis_objects=[other],seam_rounds=2 if target=='head' else 6,
                       sparrow_seconds=20 if target=='head' else 19, sparrow_runs=3 if target=='head' else 4)
print('LAYOUT',report,flush=True)
(P/f'review/s3/{target}_pack.json').write_text(json.dumps(report,indent=2))
assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
me=obj.data
assert np.array_equal([p.vertices[:] for p in me.polygons],t)
assert np.allclose([v.co[:] for v in me.vertices],V[idx%len(V)],atol=1e-8)
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
np.savez(work/f'{target}_uv.npz',uv=uv,which=which,positions=V[T[which]],tags=tag[which],weights=W[np.unique(T[which])])
