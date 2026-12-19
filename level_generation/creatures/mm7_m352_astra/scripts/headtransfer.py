from pathlib import Path
import numpy as np,sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import transfer_textures as tt
w=P/'work/s4'
d,b=tt.read_glb(w/'reduced.glb')
p=d['meshes'][0]['primitives'][1]
for l in map(int,sys.argv[1:]):
    q=d['meshes'][l]['primitives'][1]
    atlas=np.load(w/f'bake/lod{l}.npz')
    tri,uv=tt.unwrapped_uvs(d,b,q,1,atlas)
    hint=tt.floats(d,b,q['attributes']['TEXCOORD_0'])[tri]
    maps,coverage=tt.transfer(d,b,p,q,tri,uv,int(atlas['p1_size']),param_uv=hint)
    for k,img in maps.items():img.save(w/f'bake/lod{l}_p1_{k}.png')
    print(l,coverage,flush=True)
