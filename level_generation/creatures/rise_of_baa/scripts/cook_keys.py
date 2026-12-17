"""Cooked texture keys (tools/cook_models.py naming: sha256 of the source image bytes plus its use) of a source GLB,
one per line; the keys a replaced model leaves behind are the old keys not in the new set. Usage: cook_keys.py <glb>"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/tools')
import cook_models as cm

data = open(sys.argv[1], 'rb').read()
document, binary = cm.read_glb(data) if hasattr(cm, 'read_glb') else cm.parse_glb(data)
for material_index, slot, texture_index, semantic, cutoff, blended in cm.texture_uses(document):
    texture = document['textures'][texture_index]
    png = cm.image_bytes(document, binary, texture['source'])
    mips = cm.sampler_uses_mips(document, texture)
    purpose = '|rgba-detail' if cm.role_of(slot) == 'surface_detail' else ''
    print(cm.sha256(png + f'|{semantic}|{cutoff}|{int(mips)}{purpose}'.encode())[:32])
