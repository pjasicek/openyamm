"""The crescent fan as an actors.yml attachment on Socket_Back: the model-space export (export_wings.py) moved into the
joint's space with the runtime body's inverse bind matrix (engine/models/ModelInstance.h ModelAttachment), node
transform cleared, the material set to the runtime conventions (metal 0, specular 0; the normal map is authored in the
glTF convention by wings_texture.py), node and mesh named Crescents.
Usage: wings_attachment.py <wings model-space glb> <runtime body glb> <out glb>"""
import sys
import numpy as np
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from glb import Glb

W = Glb(sys.argv[1])
B = Glb(sys.argv[2])
bd = B.doc
names = [n.get('name') for n in bd['nodes']]
skin = bd['skins'][0]
k = [names[i] for i in skin['joints']].index('Socket_Back')
ibm = B.accessor(skin['inverseBindMatrices'])[k].reshape(4, 4).T     # glTF column-major
wd = W.doc
node = next(n for n in wd['nodes'] if 'mesh' in n)
assert not any(key in node for key in ('translation', 'rotation', 'scale', 'matrix')), node
lin = ibm[:3, :3]
for p in wd['meshes'][node['mesh']]['primitives']:
    pos = W.accessor(p['attributes']['POSITION'])
    W.set_accessor(p['attributes']['POSITION'], pos @ lin.T + ibm[:3, 3])
    nrm = W.accessor(p['attributes']['NORMAL'])
    nrm = nrm @ np.linalg.inv(lin)  # inverse transpose
    W.set_accessor(p['attributes']['NORMAL'], nrm / np.linalg.norm(nrm, axis=1, keepdims=True))
    if 'TANGENT' in p['attributes']:
        del p['attributes']['TANGENT']
node['name'] = 'Crescents'
wd['meshes'][node['mesh']]['name'] = 'Crescents'
for m in wd['materials']:
    pbr = m.setdefault('pbrMetallicRoughness', {})
    pbr['metallicFactor'] = 0
    pbr.pop('metallicRoughnessTexture', None)
    pbr['roughnessFactor'] = 0.55
    m.setdefault('extras', {})['openyamm_specular'] = 0
W.save(sys.argv[3])
print('ATTACHMENT', sys.argv[3], 'joint', k, 'scale', np.linalg.det(lin) ** (1 / 3))
