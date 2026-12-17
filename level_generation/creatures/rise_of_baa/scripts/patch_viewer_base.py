#!/usr/bin/env python3
"""One-off edit (lane L8, 2026-12-10): a family row flagged before tiering can show its base model instead of a
candidate: rob_review_viewer.py takes "viewer_source" (path from the repo root) and "viewer_models" ([skin, label]
pairs of the base's own skins) from the row; the composite's "Shown" line says so. Atomic writes."""
import os
from pathlib import Path

S = Path(__file__).resolve().parent
p = S / 'rob_review_viewer.py'
t = p.read_text()
old = """    installed = bool(row.get('installed'))
    src = (REPO / 'assets_source/engine/models' / f'{row["stem"]}.glb') if installed else \\
        (project / 'export' / f'{row["stem"]}.glb')
    tag = 'installed' if installed else 'candidate'
"""
new = """    installed = bool(row.get('installed'))
    src = (REPO / 'assets_source/engine/models' / f'{row["stem"]}.glb') if installed else \\
        (project / 'export' / f'{row["stem"]}.glb')
    tag = 'installed' if installed else 'candidate'
    # a family flagged before tiering shows its base model with the base's own skins
    tiers = [{'skin': t['skin'], 'label': t['label']} for t in row['tiers']]
    if row.get('viewer_source'):
        src = REPO / row['viewer_source']
        tag = 'base'
        tiers = [{'skin': s, 'label': label} for s, label in row['viewer_models']]
"""
assert old in t
t = t.replace(old, new, 1)
t = t.replace("    for tier in row['tiers']:\n        out = viewer", "    for tier in tiers:\n        out = viewer", 1)
t = t.replace("""f'<h1>{title}</h1><p>{"engine copy" if installed else "project export"} {row["stem"]}.glb, one model'""",
              """f'<h1>{title}</h1><p>{"base model " + src.name + " (not tiered)" if tag == "base" else ("engine copy" if installed else "project export") + " " + row["stem"] + ".glb"}, one model'""", 1)
assert "for tier in tiers:" in t and 'not tiered' in t
tmp = p.with_name('.rob_review_viewer.py.tmp')
tmp.write_text(t)
os.replace(tmp, p)

h = S.parent / 'viewer' / 'index.html'
u = h.read_text()
old = "  const source = f.installed ? `installed: engine copy assets_source/engine/models/${f.stem}.glb` : `candidate: project export ${f.dir}/export/${f.stem}.glb (not installed)`;"
assert old in u
u = u.replace(old, "  const source = f.viewer_source ? `the base model ${f.viewer_source} with its own skins (not tiered)` : f.installed ? `installed: engine copy assets_source/engine/models/${f.stem}.glb` : `candidate: project export ${f.dir}/export/${f.stem}.glb (not installed)`;", 1)
tmp = h.with_name('.index.html.tmp')
tmp.write_text(u)
os.replace(tmp, h)
print('patched')
