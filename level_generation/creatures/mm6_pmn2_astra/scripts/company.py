"""LOD0 comparison data, in the same Standing sample as inputs.py and the contact test."""
import numpy as np
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
w=P/'work'
out=w/'s3b/company'
out.mkdir(exist_ok=True)
for model in ['gua','pfem','pman']:
    path=P.parent/f'mm6_{model}_astra/export/mm6_{model}_astra.glb'
    g=Glb(path)
    m=Model(g)
    obj=g.json
    pos=np.vstack([q for q,t in m.skinned_positions(m.world(m.sample('Standing',0)))])[:,[0,2,1]]*[1,-1,1]
    first=0
    palette=m.world(m.sample('Standing',0))[m.joints]@m.inverse_binds
    for i,src in enumerate(obj['meshes'][0]['primitives']):
        p=m.primitives[i]
        stem=model+('_head' if i else '')
        normal=g.accessor(src['attributes']['NORMAL'])
        normal=np.einsum('vk,vkij,vj->vi',p['weights'],palette[p['joints']][:,:,:3,:3],normal)
        normal=normal[:,[0,2,1]]*[1,-1,1]
        uv=g.accessor(src['attributes']['TEXCOORD_0'])
        uv[:,1]=1-uv[:,1]
        tri=p['triangles']
        np.savez(out/(stem+'.npz'),v=pos[first:first+len(uv)],tri=tri,uv=uv[tri],n=normal)
        first+=len(uv)
        mat=obj['materials'][src['material']]
        (out/(stem+'.json')).write_text(json.dumps(mat['extras'].get('openyamm_region_ramps',[])))
        assert mat['extras']['openyamm_specular_mask'] and mat['extras']['openyamm_specular']==1
        for key,entry in [('region_mask',mat['extras'].get('openyamm_region_mask')),('normal',mat['normalTexture']),
                          ('basecolor',mat['pbrMetallicRoughness']['baseColorTexture']),
                          ('orm',mat['pbrMetallicRoughness']['metallicRoughnessTexture'])]:
            if not entry: continue
            image=obj['images'][obj['textures'][entry['index']]['source']]
            view=obj['bufferViews'][image['bufferView']]
            start=view.get('byteOffset',0)
            (out/f'{stem}_{key}.png').write_bytes(g.bin[start:start+view['byteLength']])
    assert first==len(pos)
