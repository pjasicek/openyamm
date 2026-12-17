#!/usr/bin/env python3
"""Merge glTF textures that name the same image with the same sampler, and point every material at the first of each
set. mm6_wdm's body and head-set materials share their images through separate textures (base 1/4, mask 6/7, burn
8/9); xeen_tiers_claude/add_region.py groups materials by texture index, so it would classify the shared mask twice
and stop ("channel already used"), and its `bounds` would only rasterise half the mesh into each pass. After this the
body and head materials form one group over one atlas. Nothing else changes (images, meshes, clips).

    dedupe_textures.py <in.glb> <out.glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'xeen_tiers_claude'))
import xeen_tiers as xt  # noqa: E402


def main(src, dst):
    doc, binary = xt.read(src)
    first = {}
    remap = {}
    for i, tex in enumerate(doc['textures']):
        key = (tex.get('source'), tex.get('sampler'))
        remap[i] = first.setdefault(key, i)

    def walk(node, owner):
        if isinstance(node, dict):
            for k, v in node.items():
                if k == 'index' and isinstance(v, int) and node is not owner:
                    node[k] = remap[v]
                else:
                    walk(v, owner)
        elif isinstance(node, list):
            for v in node:
                walk(v, owner)

    for mat in doc['materials']:
        for key in ('pbrMetallicRoughness', 'normalTexture', 'occlusionTexture', 'emissiveTexture', 'extras'):
            if key in mat:
                walk(mat[key], mat)
    merged = sum(1 for i, j in remap.items() if i != j)
    xt.write(dst, doc, binary)
    print(f'merged {merged} duplicate textures (now unreferenced; compacted by the next add_region.py) -> {dst}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
