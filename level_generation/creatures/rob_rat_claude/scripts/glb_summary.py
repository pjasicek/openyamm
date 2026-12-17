"""Summarise a creature GLB: variants, materials (region ramps, emission), meshes and primitives (triangles, materials
per variant), animations, images. Read only.

    glb_summary.py <model.glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402

doc, binary = xt.read(sys.argv[1])
variants = [v['name'] for v in doc.get('extensions', {}).get('KHR_materials_variants', {}).get('variants', [])]
print('variants:', variants)
for i, m in enumerate(doc.get('materials', [])):
    ex = m.get('extras', {})
    ramps = ex.get('openyamm_region_ramps')
    pbr = m.get('pbrMetallicRoughness', {})
    print(f'mat {i} {m.get("name")}: base tex {pbr.get("baseColorTexture", {}).get("index")}, '
          f'mask {ex.get("openyamm_region_mask", {}).get("index")}, ramps {len(ramps) if ramps else 0}, '
          f'emissive {m.get("emissiveFactor")}, alpha {m.get("alphaMode")}, double {m.get("doubleSided")}, '
          f'extras {[k for k in ex if k not in ("openyamm_region_mask", "openyamm_region_ramps")]}')
for mi, mesh in enumerate(doc['meshes']):
    for pi, p in enumerate(mesh['primitives']):
        tris = doc['accessors'][p['indices']]['count'] // 3 if 'indices' in p else 0
        maps = p.get('extensions', {}).get('KHR_materials_variants', {}).get('mappings', [])
        mp = {variants[v]: m['material'] for m in maps for v in m['variants']}
        print(f'mesh {mi} {mesh.get("name")} prim {pi}: {tris} tris, material {p.get("material")}, variants {mp}')
print('animations:', [(a.get('name'), len(a['channels'])) for a in doc.get('animations', [])])
for i, im in enumerate(doc.get('images', [])):
    print('image', i, im.get('name'), im.get('mimeType'), doc['bufferViews'][im['bufferView']]['byteLength'])
print('nodes:', len(doc['nodes']), 'skins:', len(doc.get('skins', [])), 'extras:', doc.get('extras'))
print('scene extras:', [s.get('extras') for s in doc.get('scenes', [])])
