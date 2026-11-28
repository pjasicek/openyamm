"""The Cinder Matriarch's broken horn crown as a rigid attachment on the head joint (binding `attachments: {model,
node: Xheadpiv}`): the placed crown (export/crown_upload.glb, model space in the bind pose) is moved into the joint's
bind frame (v_local = inverse bind matrix x v), with the 4K Meshy paint downsampled once to 2K (gentle grade, no AO),
1K normal and ORM, an ember emission mask from the paint's own cracks, gutter fill. One material, no tiers (only the
Matriarch wears it). LOD1 is a quadric-free index decimation is not done: the crown is 3.9k triangles on one boss.
Usage: build_crown.py <paint job> <out glb>"""
import io, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P / 'scripts')); sys.path.insert(0, str(P.parent / 'claude_shared'))
import glbanim as g  # noqa: E402
from gutter_fill import pad, coverage, uv_triangles  # noqa: E402
SH = P.parent / 'claude_shared'
job, OUT = sys.argv[1], Path(sys.argv[2])
BONE = 'Xheadpiv'
src = P / 'meshy' / job
tex = P / 'textures'

dk, dkb = g.read(P / 'work/dk_runtime.glb')
joints = dk['skins'][0]['joints']
ibm = g.acc(dk, dkb, dk['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)
k = [dk['nodes'][i]['name'] for i in joints].index(BONE)
M = ibm[k]

j, b = g.read(P / 'export/crown_upload.glb')
pr = j['meshes'][0]['primitives'][0]
pos = g.acc(j, b, pr['attributes']['POSITION']).astype(np.float64)
nor = g.acc(j, b, pr['attributes']['NORMAL']).astype(np.float64)
uv = g.acc(j, b, pr['attributes']['TEXCOORD_0'])
ind = g.acc(j, b, pr['indices'])[:, 0].astype(np.uint32)
lp = (np.c_[pos, np.ones(len(pos))] @ M.T)[:, :3]
ln = nor @ M[:3, :3].T
ln /= np.linalg.norm(ln, axis=1, keepdims=True)

# maps
tri = uv_triangles(str(P / 'export/crown_upload.glb'))
cov2, cov1 = coverage(tri, 2048, 2048), coverage(tri, 1024, 1024)
raw = tex / 'crown_base_raw.png'
Image.open(src / 'texture_urls_0_base_color.png').convert('RGB').resize((2048, 2048), Image.LANCZOS).save(raw)
Image.new('L', (2048, 2048), 255).save(tex / 'crown_ao_flat.png')
subprocess.run([sys.executable, SH / 'grade_basecolor.py', '--ao', tex / 'crown_ao_flat.png', '--fine', '1.0', '--local',
                '.3', '--ao-strength', '0', '--contrast', '1.06', '--saturation', '1.15', raw], check=True)
col = np.asarray(Image.open(raw.with_name(raw.stem + '_graded.png')).convert('RGB'), np.float32)
rgb = np.asarray(Image.fromarray(np.uint8(col)).resize((1024, 1024), Image.LANCZOS), np.float32) / 255
r, gg, bb = rgb.transpose(2, 0, 1)
sm = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
heat = gaussian_filter(sm((r - .45) / .3) * sm((gg - .14) / .3) * sm((r - bb - .32) / .25) * sm((gg - bb - .05) / .15), .6)
glow = np.clip((heat - .12) / .88, 0, 1) * cov1
Image.fromarray(pad(np.uint8(np.clip(col, 0, 255)), cov2)).save(tex / 'crown_base.png')
nm = np.asarray(Image.open(src / 'texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS))
Image.fromarray(pad(nm, cov1)).save(tex / 'crown_normal.png')
rough = np.asarray(Image.open(src / 'texture_urls_0_roughness.png').convert('L').resize((1024, 1024)), np.float32)
orm = np.stack([np.full_like(rough, 255), np.clip(rough * .6 + 255 * .4 * .6, 70, 235), np.zeros_like(rough)], -1)
Image.fromarray(pad(np.uint8(orm), cov1)).save(tex / 'crown_orm.png')
Image.fromarray(pad(np.uint8(glow * 255), cov1)).save(tex / 'crown_emission.png')

nj = {'asset': {'version': '2.0', 'generator': 'hh_hellwyrm_claude build_crown.py'}, 'scene': 0,
      'scenes': [{'nodes': [0]}], 'nodes': [{'name': BONE, 'mesh': 0}], 'buffers': [{'byteLength': 0}],
      'bufferViews': [], 'accessors': [], 'samplers': [{'magFilter': 9729, 'minFilter': 9987}], 'images': [],
      'textures': []}
nb = bytearray()


def image(path):
    data = path.read_bytes()
    nb.extend(b'\0' * (-len(nb) % 4))
    nj['bufferViews'].append({'buffer': 0, 'byteOffset': len(nb), 'byteLength': len(data)}); nb.extend(data)
    nj['images'].append({'name': path.stem, 'bufferView': len(nj['bufferViews']) - 1, 'mimeType': 'image/png'})
    nj['textures'].append({'sampler': 0, 'source': len(nj['images']) - 1})
    return {'index': len(nj['textures']) - 1}


attrs = {'POSITION': g.add_acc(nj, nb, lp.astype(np.float32), 'VEC3', True),
         'NORMAL': g.add_acc(nj, nb, ln.astype(np.float32), 'VEC3'),
         'TEXCOORD_0': g.add_acc(nj, nb, uv.astype(np.float32), 'VEC2')}
nb.extend(b'\0' * (-len(nb) % 4))
nj['bufferViews'].append({'buffer': 0, 'byteOffset': len(nb), 'byteLength': ind.nbytes}); nb.extend(ind.tobytes())
nj['accessors'].append({'bufferView': len(nj['bufferViews']) - 1, 'componentType': 5125, 'count': len(ind),
                        'type': 'SCALAR'})
nj['meshes'] = [{'name': 'Crown', 'primitives': [{'attributes': attrs, 'indices': len(nj['accessors']) - 1,
                                                    'material': 0}]}]
emis = [round(c, 4) for c in (.98, .55, .10)]
nj['materials'] = [{'name': 'HwCrown', 'doubleSided': True,
                    'pbrMetallicRoughness': {'baseColorTexture': image(tex / 'crown_base.png'),
                                             'metallicRoughnessTexture': image(tex / 'crown_orm.png'),
                                             'metallicFactor': 0.0, 'roughnessFactor': 1.0},
                    'normalTexture': image(tex / 'crown_normal.png'),
                    'emissiveTexture': image(tex / 'crown_emission.png'), 'emissiveFactor': emis,
                    'extras': {'openyamm_specular': 0, 'openyamm_pulse': [.18, 3.1]}}]
g.write(OUT, nj, nb)
print('CROWN', len(ind) // 3, 'triangles; local bbox', lp.min(0).round(2), lp.max(0).round(2), '; glow',
      round(float((glow[cov1] > .25).mean()), 4))
