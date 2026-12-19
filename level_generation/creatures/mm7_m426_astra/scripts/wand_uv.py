"""Lay out the staff independently, splitting the shaft at turned sections."""
from pathlib import Path
import bpy,sys,numpy as np,json,tempfile
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
tempfile.tempdir=str(work)
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(work/'wand.npz')
V,T=d['v']*.001,d['tri']
me=bpy.data.meshes.new('Wand')
me.from_pydata(V.tolist(),[],T.tolist())
me.update()
obj=bpy.data.objects.new('Staff',me)
bpy.context.collection.objects.link(obj)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
report=uv_atlas.unwrap(obj,size=512,height_share=.5,sparrow_seconds=12,sparrow_runs=4)
uv=np.array([c.uv[:] for c in me.uv_layers.active.data]).reshape(-1,3,2)
assert np.array_equal([p.vertices[:] for p in me.polygons],T)
if report['use']<.325:
    # Compact the nine existing charts on this small, locally painted sheet.
    islands=uv_atlas._islands(uv,T)
    packed,k=uv_atlas._sparrow(uv,islands,512,.5,3,12,5,.675)
    if np.linalg.det(packed[:,1:]-packed[:,:1]).sum()/2>report['use']:
        uv=packed
        report.update(use=float(np.linalg.det(uv[:,1:]-uv[:,:1]).sum()/2),sparrow_k=k,margin_px=1.5)
uv=np.stack((2*uv[:,:,1],1-uv[:,:,0]),2)
assert uv.min()>=0 and uv.max()<=1
me.uv_layers.active.data.foreach_set("uv",uv.astype('f').ravel())
report['use']*=2
print(report)
(P/'review/s3/wand_pack.json').write_text(json.dumps(report,indent=2))
np.savez(work/'wand_uv.npz',uv=uv,positions=V[T],tags=d['tag'],normals=d['normals'])
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(work/'wand_uv.blend'))
