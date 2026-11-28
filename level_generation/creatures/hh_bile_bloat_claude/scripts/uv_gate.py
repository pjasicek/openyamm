#!/usr/bin/env python3
"""Gate a static upload's layout with claude_shared/texture_quality.py (it needs a base-colour texture: a 2K grey
placeholder is attached to a copy). Usage: uv_gate.py <upload.glb> <out prefix>"""
import io, subprocess, sys
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(P.parents[2] / 'tools'), str(P.parent / 'claude_shared')]
from build_actor_lods import read_glb, write_glb
from split_attachment import add_view
src, prefix = Path(sys.argv[1]), sys.argv[2]
doc, raw = read_glb(src); b = bytearray(raw)
buf = io.BytesIO(); Image.new('RGB', (2048, 2048), (128, 128, 128)).save(buf, format='PNG')
doc.setdefault('images', []).append({'mimeType': 'image/png', 'bufferView': add_view(doc, b, buf.getvalue())})
doc.setdefault('textures', []).append({'source': len(doc['images']) - 1})
doc.setdefault('materials', []).append({'name': 'Gate', 'pbrMetallicRoughness': {'baseColorTexture': {'index': len(doc['textures']) - 1}}})
for m in doc['meshes']:
    for p in m['primitives']:
        p['material'] = len(doc['materials']) - 1
doc['buffers'][0]['byteLength'] = len(b)
tmp = Path(prefix + '_gate.glb'); write_glb(tmp, doc, b)
subprocess.run([sys.executable, str(P.parent / 'claude_shared/texture_quality.py'), str(tmp), '--json', prefix + '_quality.json',
                '--heatmap', prefix + '_heat'], check=True)
