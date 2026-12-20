"""LOD0 comparison data, in the same Standing sample as inputs.py and the contact test."""
import numpy as np
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
w=P/'work'
out=w/'company'
out.mkdir(exist_ok=True)
for model in ['pman','pmn2','mep_staff']:
    path=P.parents[2]/f'assets_source/worlds/mm6/models/mm6_{model}.glb'
    g=Glb(path)
    m=Model(g)
    obj=g.json
    pos=np.load(w/f'{model}.npz')['v']
    first=0
    staff=model=='mep_staff'
    if not staff:palette=m.world(m.sample('Standing',0))[m.joints]@m.inverse_binds
    for i,src in enumerate(obj['meshes'][0]['primitives']):
        p=m.primitives[i]
        stem=model+('_head' if i else '')
        normal=g.accessor(src['attributes']['NORMAL'])
        if not staff:normal=np.einsum('vk,vkij,vj->vi',p['weights'],palette[p['joints']][:,:,:3,:3],normal)
        normal=normal[:,[0,2,1]]*[1,-1,1]
        uv=g.accessor(src['attributes']['TEXCOORD_0'])
        uv[:,1]=1-uv[:,1]
        tri=p['triangles']
        np.savez(out/(stem+'.npz'),v=pos[first:first+len(uv)],tri=tri,uv=uv[tri],n=normal)
        first+=len(uv)
        mat=obj['materials'][src['material']]
        if staff:
            assert np.array_equal(tri,np.load(w/'mep_staff.npz')['tri'])
            for k,tier in enumerate('abc'):
                ramps=obj['materials'][k]['extras']['openyamm_region_ramps']
                (out/f'mep_staff_{tier}.json').write_text(json.dumps(ramps))
        (out/(stem+'.json')).write_text(json.dumps(mat['extras'].get('openyamm_region_ramps',[])))
        print(stem,mat['name'],mat['extras'].get('openyamm_specular',1))
        for key,entry in [('region_mask',mat['extras'].get('openyamm_region_mask')),('normal',mat['normalTexture']),
                          ('basecolor',mat['pbrMetallicRoughness']['baseColorTexture']),
                          ('orm',mat['pbrMetallicRoughness']['metallicRoughnessTexture'])]:
            if not entry: continue
            image=obj['images'][obj['textures'][entry['index']]['source']]
            view=obj['bufferViews'][image['bufferView']]
            start=view.get('byteOffset',0)
            (out/f'{stem}_{key}.png').write_bytes(g.bin[start:start+view['byteLength']])
    assert first==len(pos)
