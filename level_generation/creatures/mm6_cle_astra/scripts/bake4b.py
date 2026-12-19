"""Transfer revised LOD0 colour on the existing far UVs. Geometry is read only."""
import sys,shutil
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'lod_repair_claude/scripts'),str(P.parent/'claude_shared')]
from region_variants import read_glb,write_glb
from transfer_textures import main
from far_maps import balance

w=P/'work/s4b'
if __name__=='__main__':
    shutil.copytree(P/'work/locked/bake',w/'bake',dirs_exist_ok=True)
    doc,binary=read_glb(P/'work/reduced.glb')
    binary=bytearray(binary)
    for image in doc['images']:
        v=doc['bufferViews'][image['bufferView']]
        new=(P/'textures'/(image['name']+'.png')).read_bytes()
        binary.extend(bytes(-len(binary)%4))
        v.update(byteOffset=len(binary),byteLength=len(new))
        binary.extend(new)
    # Leave unchanged normal, mask and ORM maps from the previous bake in place.
    for m in doc['materials']:
        if not m['name'].startswith('cle_head'):
            m.pop('normalTexture')
        m['pbrMetallicRoughness'].pop('metallicRoughnessTexture')
        m['extras'].pop('openyamm_region_mask',None)
    write_glb(w/'input.glb',doc,binary)
    sys.argv=['transfer_textures.py',str(w/'input.glb'),'Cleric',str(w/'bake')]
    main()
    balance(w,P/'review/s4b/means.json',separate_buckle=True)
