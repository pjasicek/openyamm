"""LOD0 comparison data, in the same Standing sample as inputs.py and the contact test."""
import numpy as np
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb
w=P/'work'
ref=np.load(w/'reference.npz')
for path in [w/'before_install/mm6_gua.glb',w/'mm6_gua_halberd.glb']:
    g=Glb(path)
    m=Model(g)
    pole=not m.joints
    obj=g.json
    pos=ref['x' if pole else 'v']
    first=0
    if not pole:
        palette=m.world(m.sample('Standing',0))[m.joints]@m.inverse_binds
    for i,src in enumerate(obj['meshes'][0]['primitives']):
        p=m.primitives[i]
        stem='pole' if pole else ('old','old_head')[i]
        normal=g.accessor(src['attributes']['NORMAL'])
        if pole:
            rot=np.linalg.lstsq(np.c_[p['positions'],np.ones(len(pos))],pos,rcond=None)[0][:3]
            normal=normal@rot
        else:
            normal=np.einsum('vk,vkij,vj->vi',p['weights'],palette[p['joints']][:,:,:3,:3],normal)
            normal=normal[:,[0,2,1]]*[1,-1,1]
        uv=g.accessor(src['attributes']['TEXCOORD_0'])
        uv[:,1]=1-uv[:,1]
        tri=p['triangles']
        out=dict(v=pos[first:first+len(uv)],tri=tri,uv=uv[tri],n=normal)
        if pole:
            out['posed']=np.load(w/'Standing_prop.npy')[0]/1000
            matrix=np.linalg.lstsq(np.c_[pos,np.ones(len(pos))],out['posed'],rcond=None)[0]
            assert np.max(abs(out['posed']-pos@matrix[:3]-matrix[3]))<1e-5
            out['posed_n']=normal@matrix[:3]
        first+=len(uv)
        np.savez(w/(stem+'.npz'),**out)
        mat=obj['materials'][src['material']]
        assert mat['pbrMetallicRoughness']['metallicFactor']==mat['extras']['openyamm_specular']==0
        variants=src['extensions']['KHR_materials_variants']['mappings']
        ramps=[obj['materials'][a['material']]['extras']['openyamm_region_ramps'] for a in variants]
        (w/(stem+'.json')).write_text(json.dumps(ramps))
        for key,entry in [('region_mask',mat['extras']['openyamm_region_mask']),('normal',mat['normalTexture']),
                          ('basecolor',mat['pbrMetallicRoughness']['baseColorTexture']),
                          ('orm',mat['pbrMetallicRoughness']['metallicRoughnessTexture'])]:
            image=obj['images'][obj['textures'][entry['index']]['source']]
            view=obj['bufferViews'][image['bufferView']]
            start=view.get('byteOffset',0)
            (w/f'{stem}_{key}.png').write_bytes(g.bin[start:start+view['byteLength']])
    assert first==len(pos)
