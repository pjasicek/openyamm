"""One immutable corner map per material, with the original indexed surface for FK and source transfer."""
from pathlib import Path
import bpy,sys,json,numpy as np,hashlib
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
W=P/'work'
D=P/'review/stopB'
out=W/'frozen'
out.mkdir(exist_ok=True)
for name in ['Head','Body','Arm']:
    source=W/('club.npz' if name=='Arm' else 'body.npz')
    q=np.load(source)
    v,f=q['v'],q['f']
    head=(v[f,2].mean(1)>1.491)&(abs(v[f,0].mean(1))<.122)
    keep=np.ones(len(f),bool) if name=='Arm' else head if name=='Head' else ~head
    dest=out/(name+'.npz')
    sha=hashlib.sha256(source.read_bytes()).hexdigest()
    if dest.exists():
        assert str(np.load(dest)['source'])==sha
        continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    def mesh(label,mask):
        ids,ix=np.unique(f[mask],return_inverse=True)
        data=bpy.data.meshes.new(label)
        data.from_pydata(v[ids].tolist(),[],ix.reshape(-1,3).tolist())
        obj=bpy.data.objects.new(label,data)
        bpy.context.collection.objects.link(obj)
        return obj,ids
    ob,ids=mesh(name,keep)
    other=[mesh('Other',~keep)[0]] if not keep.all() else []
    bpy.context.view_layer.objects.active=ob
    ob.select_set(True)
    me=ob.data
    me.attributes.new('origin','INT','FACE').data.foreach_set('value',np.flatnonzero(keep).astype('i'))
    if name!='Arm':
        for j,key in enumerate(np.load(W/'bind.npz')['names']):
            group=ob.vertex_groups.new(name=key)
            w=np.sum((q['j'][ids]==j)*q['w'][ids],axis=1)
            for i in np.flatnonzero(w):group.add([int(i)],float(w[i]),'REPLACE')
    size=2048 if name=='Body' else 1024
    report=uv_atlas.unwrap(ob,size=size,margin_px=3 if size==2048 else 2,cut_closed=True,vis_objects=other,
                sparrow_seconds=18,sparrow_runs=1)
    (D/(name+'_unwrap.json')).write_text(json.dumps(report,indent=2,default=str))
    assert not report['fallbacks'],report
    fid=np.array([p.value for p in me.attributes['origin'].data])
    assert np.array_equal(np.sort(fid),np.flatnonzero(keep))
    uv=np.empty(len(me.loops)*2,'f')
    me.uv_layers.active.data.foreach_get('uv',uv)
    uv=uv.reshape(-1,3,2)
    exact=np.array([x.co[:] for x in me.vertices])[np.array([p.vertices[:] for p in me.polygons])]
    match=np.linalg.norm(v[f[fid]][:,:,None]-exact[:,None],axis=-1)
    assert match.min(2).max()<1e-5
    uv=np.take_along_axis(uv,match.argmin(2)[:,:,None],axis=1)
    uv[:,:,1]=1-uv[:,:,1]
    area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))/2
    print(name,len(fid),'used',area.sum(),'min',area.min(),'range',uv.min(),uv.max(),flush=True)
    assert area.min()>0 and np.isfinite(uv).all()
    np.savez(dest,source=sha,uv=uv,fid=fid,size=size)
