"""A review copy of a GLB with one material's image replaced (head set or grade comparisons without a re-export): the
material named <material> gets a new PNG image in <slot> (baseColorTexture, the default, or metallicRoughnessTexture),
at the same texture coordinate set. Args: <in glb> <out glb> <material> <png> [slot]"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
from pathlib import Path
from glb_pose import Glb

src, dst, mat, png = sys.argv[1:5]; slot = sys.argv[5] if len(sys.argv) > 5 else 'baseColorTexture'
g = Glb(src); doc = g.json
data = Path(png).read_bytes()
g.bin += b'\0' * (-len(g.bin) % 4)
doc['bufferViews'].append({'buffer': 0, 'byteOffset': len(g.bin), 'byteLength': len(data)}); g.bin += data
doc['buffers'][0]['byteLength'] = len(g.bin)
doc['images'].append({'bufferView': len(doc['bufferViews']) - 1, 'mimeType': 'image/png', 'name': Path(png).stem})
doc['textures'].append({'source': len(doc['images']) - 1})
m = next(x for x in doc['materials'] if x.get('name') == mat)
old = m['pbrMetallicRoughness'].get(slot, {})
m['pbrMetallicRoughness'][slot] = {**old, 'index': len(doc['textures']) - 1}
g.write(dst); print('SWAPPED', mat, slot, '->', Path(png).name)
