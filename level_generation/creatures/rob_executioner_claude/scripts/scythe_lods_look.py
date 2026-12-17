#!/usr/bin/env python3
"""The scythe's four runtime levels side by side (gltf venv; no Blender): each level's mesh textured with its own
material's base colour, orthographic, the blade face (z-y) and the edge (x-y), plus a close-up of the blade.
Args: <scythe glb> <out png>"""
import io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parent))
from scythe_look import raster  # noqa: E402

src, out = sys.argv[1:3]
data = open(src, 'rb').read()
jl = struct.unpack_from('<I', data, 12)[0]; doc = json.loads(data[20:20 + jl]); binary = data[20 + jl + 8:]
CT = {5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}


def read(i):
    a = doc['accessors'][i]; bv = doc['bufferViews'][a['bufferView']]; n = NC[a['type']]
    arr = np.frombuffer(binary, CT[a['componentType']], a['count'] * n, bv.get('byteOffset', 0) + a.get('byteOffset', 0))
    return arr.reshape(a['count'], n) if n > 1 else arr


def image(mi):
    ti = doc['materials'][mi]['pbrMetallicRoughness']['baseColorTexture']['index']
    bv = doc['bufferViews'][doc['images'][doc['textures'][ti]['source']]['bufferView']]
    return Image.open(io.BytesIO(binary[bv.get('byteOffset', 0):bv.get('byteOffset', 0) + bv['byteLength']]))


lod0 = doc['meshes'][doc['nodes'][0]['mesh']]
levels = [doc['nodes'][0]['mesh']] + lod0['extras']['openyamm_lods']
cols = []
for k, mi in enumerate(levels):
    pr = doc['meshes'][mi]['primitives'][0]
    P = read(pr['attributes']['POSITION']).astype(float); UV = read(pr['attributes']['TEXCOORD_0']).astype(float)
    T = read(pr['indices']).reshape(-1, 3).astype(int); tex = image(pr['material'])
    face = raster(P, UV, T, tex, (2, 0, 1), 700); edge = raster(P, UV, T, tex, (0, 2, 1), 700)
    blade = P[:, 1] > 0.45
    keep = blade[T].all(1)
    close = raster(P, UV, T[keep], tex, (2, 0, 1), 700)
    ims = [face, edge, close]
    w = sum(i.size[0] for i in ims) + 20; h = max(i.size[1] for i in ims) + 24
    col = Image.new('RGB', (w, h), (40, 40, 40)); x = 0
    for i in ims:
        col.paste(i, (x, 24)); x += i.size[0] + 10
    ImageDraw.Draw(col).text((6, 6), f'LOD{k}: {len(T)} triangles, {tex.size[0]} px', fill=(255, 255, 255))
    cols.append(col)
W = max(c.size[0] for c in cols); H = sum(c.size[1] for c in cols)
sheet = Image.new('RGB', (W, H), (40, 40, 40)); y = 0
for c in cols:
    sheet.paste(c, (0, y)); y += c.size[1]
sheet.save(out)
print('LOOK', out, sheet.size)
