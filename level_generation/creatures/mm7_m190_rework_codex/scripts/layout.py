"""UVs from shared PartUV/seam/packing route. Preserve the face order for barycentric paint transfer."""
from pathlib import Path
import bpy,sys,numpy as np,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
for lod,size in enumerate((2048,1024,512,256)):
    src=np.load(P/f'work/mesh{lod}.npz')
    # Join only UV-split vertices at identical positions on the charting proxy.
    vertices,idx=np.unique(src['pos'].astype(np.float32),axis=0,return_inverse=True)
    faces=idx.reshape(-1)[src['tri']]
    mesh=bpy.data.meshes.new('Dwarf');mesh.from_pydata(vertices[:,[0,2,1]]*[1,-1,1],[],faces.tolist());mesh.update()
    ob=bpy.data.objects.new('Dwarf',mesh);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    head=ob.vertex_groups.new(name='Head');head.add(np.where(vertices[:,1]>.99)[0].tolist(),1.,'REPLACE')
    r=uv_atlas.unwrap(ob,size=size,head_groups=['Head'],head_factor=1.35,margin_px=2,weld=0,
                      sparrow_seconds=10,sparrow_runs=2,seam_rounds=3 if lod==0 else 1)
    uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data]).reshape(-1,3,2)
    assert np.isfinite(uv).all() and len(uv)==len(faces)
    np.save(P/f'work/uv{lod}.npy',uv*[1,-1]+[0,1])
    (P/f'review/metrics/packing{lod}.json').write_text(json.dumps(r,indent=2,default=float))
    bpy.data.objects.remove(ob,do_unlink=True)
