"""One-off edit of scripts/viewer_rob.py for families without a held prop (rob.json prop_node null, viewer_props {}):
tiers come from rob.json labels, the prop block is skipped. Usage: patch_viewer_noprop.py <viewer_rob.py>"""
import sys
p = sys.argv[1]
s = open(p).read()
rep = [
    ("ji = jn.index(CFG['prop_node'])\nIBM = acc(doc_placeholder", None),
]
s = s.replace("ji = jn.index(CFG['prop_node'])\nIBM = acc(bdoc, bbin, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)\nM = np.linalg.inv(IBM[ji].astype(float))",
              "TIERS = list(props) or list(LABELS)                 # no held prop: tiers from rob.json labels\nif CFG.get('prop_node'):\n    ji = jn.index(CFG['prop_node'])\n    IBM = acc(bdoc, bbin, skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1)\n    M = np.linalg.inv(IBM[ji].astype(float))")
s = s.replace("for t in props]}", "for t in TIERS]}")
s = s.replace("    hdoc, hbin = read_glb(HERE / props[t])\n", "")
s = s.replace("    lod0 = next(nd['mesh'] for nd in doc['nodes'] if 'mesh' in nd and 'skin' in nd)\n    for hp in hdoc['meshes'][0]['primitives']:",
              "    lod0 = next(nd['mesh'] for nd in doc['nodes'] if 'mesh' in nd and 'skin' in nd)\n    hdoc, hbin = read_glb(HERE / props[t]) if t in props else ({'meshes': [{'primitives': []}]}, b'')\n    for hp in hdoc['meshes'][0]['primitives']:")
s = s.replace("    model['label'] += f' · {Path(props[t]).stem}'\n    print('VIEWER', out.name, h[:12], 'prop', props[t])",
              "    if t in props:\n        model['label'] += f' · {Path(props[t]).stem}'\n    print('VIEWER', out.name, h[:12], 'prop', props.get(t))")
assert s.count('TIERS') >= 2 and "props.get(t)" in s and "if t in props else" in s
open(p, 'w').write(s)
print('patched', p)
