"""Recruit F5. Update the three body skins on the pre-F4 mesh before the visibility split."""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from glb import Glb, png
import texlib

project = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(project.parent / 'rise_of_baa/scripts'))
from l6_head_split import dump_pieces

g = Glb(sys.argv[1])
doc = g.doc
p = doc['meshes'][0]['primitives'][0]
pos = g.accessor(p['attributes']['POSITION'])
uv = g.accessor(p['attributes']['TEXCOORD_0'])
t = g.accessor(p['indices']).reshape(-1, 3)
d = dict(np.load(project / 'work/lod0_before.npz'))
dist, near = cKDTree(d['pos'][d['tri']].mean(1)).query(pos[t].mean(1))
assert dist.max() < .0001
tri, bary = texlib.raster(uv[t], 1024, grow=2)
q = tri >= 0
part = dump_pieces(d)[near[tri[q]]]
xyz = (pos[t[tri[q]]] * bary[q][:, :, None]).sum(1)
x, y, z = xyz.T
hip = np.isin(part, [31, 33, 34, 36])
assert 9000 < hip.sum() < 20000 and .67 < y[hip].min() < .70
# Sample grain from the existing back scabbard. Darker edges on the leather, steel trim and rivets.
leather = hip & (part == 31) & (y > .701) & (y < .929)
steel = hip & ~leather
edge = np.clip(np.abs(x + .193 - .116 * (y - .82)) / .03, 0, 1)
for mapping in p['extensions']['KHR_materials_variants']['mappings']:
    m = doc['materials'][mapping['material']]
    tier = m['name'].removeprefix('M226_')
    assert tier in ('A', 'B', 'C')
    pbr = m['pbrMetallicRoughness']
    ids = [doc['textures'][v['index']]['source'] for v in
           (pbr['baseColorTexture'], m['extras']['openyamm_region_mask'], pbr['metallicRoughnessTexture'],
            m['normalTexture'])]
    maps = [np.array(g.image(i)) for i in ids]
    assert all(a.shape[:2] == q.shape for a in maps)
    base, weights, metal, normal = [a[q] for a in maps]
    donor = (part == 37) & (y > .9) & (y < 1.27)
    # Project onto the local coordinates of the long diagonal scabbard.
    u = x - .54 * (y - 1.15)
    target = np.column_stack((np.median(u[donor]) + x[leather] + .193 - .116 * (y[leather] - .82),
                              y[leather] + .245))
    _, j = cKDTree(np.column_stack((u, y))[donor]).query(target)
    grain = base[donor][j, :3].mean(1)
    tone = np.clip(.93 + (grain - np.median(grain)) / 65, .61, 1.35) * (1 - .42 * edge[leather])
    base[leather, :3] = tone[:, None] * [89, 53, 32]
    shine = np.clip(.96 + .20 * np.sin(y[steel] * 130) - .22 * edge[steel], .55, 1.17)
    base[steel, :3] = shine[:, None] * [164, 170, 179]
    weights[hip, :3] = 0
    metal[leather, 1:3] = [176, 0]
    metal[steel, 1:3] = [95, 220]
    normal[hip, :3] = [128, 128, 255]
    r, green, b = base[:, :3].astype(float).T
    # Clean the yellow cast projected onto the adjacent trousers and the fastening strap.
    spill = np.isin(part, [2, 32, 41]) & (x < -.122) & (x > -.222) & (y > .624) & (y < .972) & (z > .02)
    spill &= (green > .77 * r) & (b < .71 * green) & (r > 43)
    weights[spill, :3] = 0
    base[spill, :3] = [19, 16, 15]
    if tier == 'B':
        # The neck-wrap mask caught the lower torso. Keep the black harness and the silver hardware.
        chest = (part == 2) & (abs(x) < .202) & (y > 1.036) & (y < 1.351)
        skin = chest & (r > b * 1.27) & (r > 60) & (green > 38)
        assert skin.sum() > 9000
        weights[skin, :3] = [0, 255, 0]
        tone = np.clip(1 + .26 * (r[skin] / 116 - 1), .88, 1.13)
        base[skin, :3] = tone[:, None] * [156, 112, 82]
    if tier == 'C':
        thigh = (part == 2) & (x > .052) & (x < .242) & (y > .609) & (y < .96)
        bright = thigh & (base[:, :3].max(1) > 15)
        weights[bright, :3] = 0
        base[bright, :3] = [10, 9, 10]
        metal[bright, 1:3] = [174, 0]
        normal[bright, :3] = [128, 128, 255]
    print(tier, 'hip', hip.sum(), 'colour changes', np.count_nonzero(np.any(maps[0][q] != base, axis=1)))
    for i, a, changed in zip(ids, maps, (base, weights, metal, normal)):
        a[q] = changed
        g.set_image(i, png(a))
g.save(sys.argv[2])
