"""Re-chart the reviewed lower meshes at their delivered texture resolutions."""
from pathlib import Path
import bpy,sys,numpy as np,json
p=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(p.parent/'claude_shared'),str(p.parent/'claude_shared/floor')]
from glb_pose import Glb
import uv_atlas
g=Glb(p/'work/before_rework/mm8_m404.glb')
for l,size in [(1,896),(2,512),(3,256)]:
    pr=g.json['meshes'][l]['primitives'][0];a=pr['attributes'];pos=g.accessor(a['POSITION'])
    xyz,first,inv=np.unique(pos.round(6),axis=0,return_index=True,return_inverse=True)
    faces=inv.ravel()[g.accessor(pr['indices']).astype(int).reshape(-1,3)]
    mesh=bpy.data.meshes.new(f'Warrior_LOD{l}');mesh.from_pydata(pos[first].tolist(),[],faces.tolist());mesh.update()
    obj=bpy.data.objects.new(mesh.name,mesh);bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj;obj.select_set(True)
    head=obj.vertex_groups.new(name='Head');head.add(np.where(xyz[:,1]>1.59)[0].tolist(),1.,'REPLACE')
    r=uv_atlas.unwrap(obj,size=size,head_groups=['Head'],head_factor=1.3,margin_px=1.5,weld=0,sparrow_runs=2,sparrow_seconds=12)
    uv=np.array([v.uv[:] for v in mesh.uv_layers.active.data]).reshape(-1,3,2)
    assert len(uv)==len(faces)
    np.save(p/f'work/layout{l}.npy',uv*[1,-1]+[0,1])
    (p/f'work/layout{l}.json').write_text(json.dumps(r,indent=2))
    bpy.data.objects.remove(obj,do_unlink=True)
