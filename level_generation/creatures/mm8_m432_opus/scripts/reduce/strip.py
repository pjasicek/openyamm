"""strip.py <model.glb> <out.glb>: LOD0 with its clips, materials and textures only: the source the lighter levels are collapsed from."""
import sys; from pathlib import Path; P = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
from glblib import Glb; from splice_lods import compact; from build_actor_lods import write_glb
a = Glb(sys.argv[1]); d = a.d; d['meshes'] = d['meshes'][:1]; d['meshes'][0].pop('extras', 0); n = next(i for i, m in enumerate(d['materials']) if '_LOD' in m['name']); d['materials'] = d['materials'][:n]
used = set()
def walk(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k.lower().endswith('texture') or k == 'openyamm_region_mask': used.add(v['index'] if isinstance(v, dict) else v)
            walk(v)
    elif isinstance(x, list): [walk(v) for v in x]
walk(d['materials']); assert used == set(range(max(used) + 1)), used; d['textures'] = d['textures'][:max(used) + 1]; s = {t['source'] for t in d['textures']}; assert s == set(range(max(s) + 1)); d['images'] = d['images'][:max(s) + 1]
B = compact(d, a.B); write_glb(Path(sys.argv[2]), d, bytes(B)); print(sys.argv[2], [m['name'] for m in d['materials']], len(d['images']), 'textures', len(d['animations']), 'clips')
