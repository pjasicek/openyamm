"""Shared atlas per material. Each level keeps its own charts with a smaller texel density."""
import sys,json,bpy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from view import *
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
work=P/'work'
target=sys.argv[sys.argv.index('--')+1]
assert target in ('head','body','club')
label='Club' if target=='club' else 'M440'
out=work/(target+'_uv.npz')
assert not out.exists()
bpy.ops.wm.read_factory_settings(use_empty=True)
m=Model(new)
rig=json.loads((work/'rig.json').read_text())
bind=np.linalg.inv(m.ib)
rest=np.array([v[1] for v in rig.values()])
bind[:,:3,3]-=(bind[:,:3,:3]@rest[...,None])[...,0]
V=[];T=[];weights=[];levels=[];indices=[]
for i,scale in enumerate([1.,.43,.245,.155]):
    d=dict(np.load(work/(label+('_LOD'+str(i) if i else '')+'.npz')))
    v,f,j,w=(d[k] for k in ('v','f','j','w'))
    if target=='club':
        use=np.arange(len(f))
    else:
        mat=np.einsum('ij,ijkl->ikl',w,bind[j])
        v=(mat[:,:3,:3]@v[...,None])[...,0]+mat[:,:3,3]
        mask=np.isin(d['parts'],['Face','Eyes','Tusk','Horn','Helmet','Crest','Crest stud','Ear','Mouth','Nostril'])
        use=np.where((mask[f].sum(1)>=2)==(target=='head'))[0]
    idx,tri=np.unique(f[use].ravel(),return_inverse=True)
    T.extend(tri.reshape(-1,3)+len(V))
    V.extend(v[idx][:,[0,2,1]]*[scale,-scale,scale]+[i*3,0,0])
    levels.extend([i]*len(use))
    indices.extend(use)
    weights.extend(zip(j[idx],w[idx]))
me=bpy.data.meshes.new(target)
me.from_pydata(np.array(V).tolist(),[],np.array(T).tolist())
me.update()
assert not me.validate()
obj=bpy.data.objects.new(target,me)
bpy.context.collection.objects.link(obj)
if target!='club':
    groups=[obj.vertex_groups.new(name=k) for k in rig]
    for i,(js,ws) in enumerate(weights):
        for j,w in zip(js,ws):
            if w:groups[j].add([i],float(w),'REPLACE')
obj.select_set(True)
bpy.context.view_layer.objects.active=obj
report=uv_atlas.unwrap(obj,weld=0,size=4096,margin_px=2,sparrow_seconds=18,
                       sparrow_runs=4,sparrow_fill=.61,seam_rounds=3)
print('atlas',target,report['use'],report['charts'],report['fallbacks'],flush=True)
(OUT/(target+'_pack.json')).write_text(json.dumps(report,indent=2))
assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
assert report['use']>=.65
assert np.array_equal([p.vertices[:] for p in me.polygons],T)
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
uv[:,:,1]=1-uv[:,:,1]
np.savez(out,uv=uv,level=levels,idx=indices)
