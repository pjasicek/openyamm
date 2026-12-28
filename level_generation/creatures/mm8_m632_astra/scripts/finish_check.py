"""Audit the metallic-roughness textures in the delivered GLBs, including all variants."""
from surface import load, g, b, final, P
from pose import pieces
import numpy as np

assert final
metal_parts = set('Hauberk Scales MailCuff Helm Rim Comb Socket Guard Ring Boss BeltStud StudL StudR Point Rail Limb Nock Tie Ferrule Butt'.split())
for glb in (g, b):
    for material in glb.j['materials']:
        if material['name'] == 'Shadow':
            continue
        pbr = material['pbrMetallicRoughness']
        assert pbr['metallicFactor'] == pbr['roughnessFactor'] == 1
        assert material['extras']['openyamm_specular_mask'] and material['extras']['openyamm_specular'] == 1
        pixels = load(glb, pbr['metallicRoughnessTexture']['index'])
        assert pixels.shape == load(glb, pbr['baseColorTexture']['index']).shape
        assert pixels[:,:,2].max() <= 192 and pixels[:,:,2].min() == 0
        print(material['name'], len(pixels), 'metal bytes', *np.percentile(pixels[:,:,2],[0,90,100]).astype(int))
        if 'normalTexture' not in material:
            continue
        atlas = material['name'].split('_')[0]
        if material['name'] in ('Body_b','Body_c'):
            continue
        with np.load(P/'work/tmp'/(atlas+'Bake.npz')) as bake:
            xyz = pixels.reshape(-1,3)[bake['pixels']]
            group = np.array([p[0] for p in pieces])[bake['field'][:,0].astype(int)]
        for label in np.unique(group):
            samples = xyz[group==label]
            if label.startswith('Bracer'):
                rough=samples[:,1]/255.
                assert rough.min()>=.55 and rough.max()<=.70
                print(' ',label,len(rough),'roughness min / median / max',np.percentile(rough,[0,50,100]).round(4))
            if label in metal_parts:
                assert samples[:,2].min()>=127 and samples[:,1].min()>=89 and samples[:,1].max()<=153
                print(' ',label,len(samples),'specular / roughness / metallic min mean max')
                print(' ',samples.min(0),samples.mean(0).round(1),samples.max(0))
            elif label != 'Belt':
                assert samples[:,2].max()==0, label
            else:
                assert 0<np.mean(samples[:,2]>0)<.1
print('All visible variants and metal masks passed.')
