"""One layout per set. Run on the approved bind geometry, before any paint."""
import bpy, json, sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'scripts'))
import uv_atlas
a=np.load(P/'work/shape.npz',allow_pickle=True)
v=a['v']*.001
f=a['f']
labels=a['tags']
target=P/'work/frozen'
target.mkdir(exist_ok=True)
head=np.isin(labels[f[:,0]],'face ear nose nares brow burn nape beard hook cap pupil iris lid eye'.split())
def make(which,mask):
    me=bpy.data.meshes.new(which)
    idx,q=np.unique(f[mask],return_inverse=True)
    me.from_pydata(v[idx].tolist(),[],q.reshape(-1,3).tolist())
    me.attributes.new('fid','INT','FACE').data.foreach_set('value',np.flatnonzero(mask).astype('i'))
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o=bpy.data.objects.new(which,me)
    bpy.context.scene.collection.objects.link(o)
    if which!='rest':
        groups={k:o.vertex_groups.new(name=k) for k in a['bones'].item()}
        for i,weights in enumerate(a['w'][idx]):
            for k,val in weights.items():
                if val>0:groups[k].add([i],val,'REPLACE')
    return o
for name,keep in [('head',head),('body',~head)]:
    path=target/(name+'.npz')
    if path.exists() and (name!='head' or 'refreeze_head' not in sys.argv):continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    o=make(name,keep)
    other=make('rest',~keep)
    bpy.context.view_layer.objects.active=o
    o.select_set(True)
    report=uv_atlas.unwrap(o,cut_closed=True,vis_objects=[other],size=2048,margin_px=2,sparrow_seconds=28,sparrow_runs=4,sparrow_fill=.66)
    assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
    path.with_suffix('.json').write_text(json.dumps(report,indent=2,default=str))
    bpy.data.objects.remove(other,do_unlink=True)
    me=o.data
    fid=np.array([i.value for i in me.attributes['fid'].data])
    assert sorted(fid)==list(np.flatnonzero(keep))
    co=np.array([u.co[:] for u in me.vertices])
    points=co[np.array([p.vertices[:] for p in me.polygons])]
    dist=np.linalg.norm(v[f[fid]][:,:,None]-points[:,None],axis=-1)
    assert dist.min(2).max()<2e-5
    corners=np.array([p.loop_indices[:] for p in me.polygons])
    uv=np.array([i.uv[:] for i in me.uv_layers.active.data])[np.take_along_axis(corners,dist.argmin(2),axis=1)]
    uv[:,:,1]=1-uv[:,:,1]
    tol=np.linalg.det(uv[:,1:]-uv[:,:1])
    print(name,len(fid),'uv area',abs(tol).sum()/2,'min',abs(tol).min(),flush=True)
    assert abs(tol).min()>1e-14
    bpy.ops.wm.save_as_mainfile(filepath=str(path.with_suffix('.blend')))
    np.savez(path,fid=fid,f=f[fid],uv=uv,xyz=v[f[fid]])
