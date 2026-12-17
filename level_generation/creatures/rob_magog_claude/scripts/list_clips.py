import sys, pygltflib, numpy as np
for p in sys.argv[1:]:
    g = pygltflib.GLTF2().load(p)
    print('==', p, 'nodes', len(g.nodes), 'skins', len(g.skins))
    if g.skins:
        print(' joints', len(g.skins[0].joints), [g.nodes[j].name for j in g.skins[0].joints][:200])
    for a in g.animations:
        mx = 0
        for s in a.samplers:
            acc = g.accessors[s.input]
            if acc.max: mx = max(mx, acc.max[0])
        print(' clip', a.name, round(mx, 3))
