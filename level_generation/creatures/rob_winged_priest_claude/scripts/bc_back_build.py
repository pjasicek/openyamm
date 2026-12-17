"""Tiers B and C back part, rigid half (0 credits): the layout (bc_common.layout: crescent, block, rods from the prop
masters and the body), the attachment GLB (crescent plate, mounting block, rods with collars and rings) in
Socket_Back's joint space with one material per tier (KHR_materials_variants rob_b, rob_c: the engine gives an
attachment its carrier's skin), the crescent outline for fan_clear.py / crescent_floor.py, and model-space preview
GLBs of the attachment and the banners' rest shape (render_views.py).
Usage: bc_back_build.py <prop dir> <body glb (skinned, rest)> <out attachment glb> <work dir>"""
import sys, os, json
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bc_common as bc
from glb import Glb

PROP, BODY, OUT, WORK = sys.argv[1:5]
os.makedirs(WORK, exist_ok=True)
prop = json.load(open(os.path.join(PROP, 'prop.json')))
body = Glb(BODY)
bd = body.doc
names = [n.get('name') for n in bd['nodes']]
skin = bd['skins'][0]
mesh_node = next(n for n in bd['nodes'] if 'mesh' in n and 'skin' in n)
pos = body.accessor(bd['meshes'][mesh_node['mesh']]['primitives'][0]['attributes']['POSITION'])
L = bc.layout(prop, pos)
k = [names[i] for i in skin['joints']].index('Socket_Back')
ibm = body.accessor(skin['inverseBindMatrices'])[k].reshape(4, 4).T
L['socket_ibm'] = ibm.tolist()
json.dump(L, open(os.path.join(WORK, 'layout.json'), 'w'), indent=1)
print('LAYOUT', json.dumps({kk: (np.round(v, 4).tolist() if isinstance(v, (list, float)) else v)
                            for kk, v in L.items() if kk not in ('rods', 'socket_ibm')}))
print('RODS', json.dumps(L['rods']))

P, N, UV, T = bc.attachment_mesh(L, prop)
print('ATTACHMENT triangles', len(T), 'verts', len(P), 'z range', P[:, 2].min().round(3), P[:, 2].max().round(3))


def write_attachment(path, joint_space):
    G = bc.new_glb()
    pg = bc.b2g(P)
    ng = bc.b2g(N)
    if joint_space:
        pg = pg @ ibm[:3, :3].T + ibm[:3, 3]
        ng = ng @ np.linalg.inv(ibm[:3, :3])
        ng /= np.linalg.norm(ng, axis=1, keepdims=True)
    prim = bc.add_primitive_arrays(G, pg, ng, UV, T)
    for tier in ('b', 'c'):
        tb = bc.add_texture(G, Image.open(os.path.join(PROP, f'crescent_{tier}_basecolor.png')).convert('RGB'),
                            f'rob_{tier}_crescent_basecolor')
        tn = bc.add_texture(G, Image.open(os.path.join(PROP, f'crescent_{tier}_normal.png')).convert('RGB'),
                            f'rob_{tier}_crescent_normal')
        G.doc['materials'].append({'name': f'Rob_{tier.upper()}_Crescent', 'pbrMetallicRoughness': {
            'baseColorTexture': {'index': tb}, 'metallicFactor': 0, 'roughnessFactor': 0.5},
            'normalTexture': {'index': tn}, 'extras': {'openyamm_specular': 0}})
    prim['material'] = 0
    prim['extensions'] = {'KHR_materials_variants': {'mappings': [{'material': 0, 'variants': [0]},
                                                                  {'material': 1, 'variants': [1]}]}}
    G.doc['extensions'] = {'KHR_materials_variants': {'variants': [{'name': 'rob_b'}, {'name': 'rob_c'}]}}
    G.doc['extensionsUsed'] = ['KHR_materials_variants']
    G.doc['meshes'].append({'name': 'BannerCrescent', 'primitives': [prim]})
    G.doc['nodes'].append({'name': 'BannerCrescent', 'mesh': 0})
    G.doc['scenes'][0]['nodes'] = [0]
    G.save(path)
    print('WROTE', path)


write_attachment(OUT, True)
write_attachment(os.path.join(WORK, 'preview_attachment_model.glb'), False)

# crescent outline for fan_clear.py (its contour/info format: master px, metres per px, centre x, top z, front y)
loop = bc.resample_loop(prop['crescent']['outline_px'], 200)
x0, y0 = loop.min(0); x1, y1 = loop.max(0)
json.dump({'bbox': [float(x0), float(y0), float(x1), float(y1)], 'loops': [{'points': loop.round(3).tolist(),
                                                                             'area': 1.0}]},
          open(os.path.join(WORK, 'contour.json'), 'w'))
xc_bbox = 0.5 * (x0 + x1)
json.dump({'m_per_px': L['k_crescent'], 'socket': [L['x_centre'] - (xc_bbox - L['px_centre']) * L['k_crescent'],
                                                   0.0, 0.0],
           'z_top': L['z_top'] - (y0 - L['px_top']) * L['k_crescent'], 'y_front': L['y_front'], 'plate': bc.PLATE},
          open(os.path.join(WORK, 'crescent_info.json'), 'w'), indent=1)

# banners at rest (model space, unskinned) for the preview render
G = bc.new_glb()
hem_prof = prop['banners']['c']['px_back']['hem_profile']
prims = []
for side, cols in (('L', (0, 1)), ('R', (2, 3))):
    m = bc.banner_mesh(L, side, hem_prof, 16, 14, 64, cols)
    prims.append(bc.add_primitive_arrays(G, bc.b2g(m['positions']), bc.b2g(m['normals']), m['uvs'], m['triangles']))
    print('BANNER', side, 'triangles', len(m['triangles']), 'z', m['positions'][:, 2].min().round(3),
          m['positions'][:, 2].max().round(3), 'y', m['positions'][:, 1].min().round(3), m['positions'][:, 1].max().round(3))
tb = bc.add_texture(G, Image.open(os.path.join(PROP, 'banner_b_basecolor.png')).convert('RGB'), 'banner_b')
G.doc['materials'].append({'name': 'Banner', 'pbrMetallicRoughness': {'baseColorTexture': {'index': tb},
                                                                      'metallicFactor': 0, 'roughnessFactor': 0.85}})
for p in prims:
    p['material'] = 0
G.doc['meshes'].append({'name': 'Banners', 'primitives': prims})
G.doc['nodes'].append({'name': 'Banners', 'mesh': 0})
G.doc['scenes'][0]['nodes'] = [0]
G.save(os.path.join(WORK, 'preview_banners_model.glb'))
print('DONE')
