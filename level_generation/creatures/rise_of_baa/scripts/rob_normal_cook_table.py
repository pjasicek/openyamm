#!/usr/bin/env python3
"""Before/after table of rob_normal_cook_check.py's JSON reports: per model, its normal maps at full resolution (the
LOD0 ones: the largest source per material family) with the cooked desktop / android sizes before and after, and the
cooked normalTexture.scale values. Usage: rob_normal_cook_table.py <before.json> <after.json> [--all]"""
import json
import sys

before, after = (json.load(open(p)) for p in sys.argv[1:3])
show_all = '--all' in sys.argv
print('| model | normal maps (source px) | desktop before -> after | android before -> after | strength before -> after |')
print('|---|---|---|---|---|')
for name in sorted(before):
    b, a = before[name], after[name]
    rows_b = {r['name']: r for r in b['normals']}
    rows = [r for r in a['normals'] if show_all or 'lod' not in r['name'].lower()] or a['normals'][:1]
    src = ', '.join(f"{r['name'][:20]} {r['source'][0]}" for r in rows)
    desk = ', '.join(f"{rows_b[r['name']]['desktop']}->{r['desktop']}" for r in rows if r['name'] in rows_b)
    andr = ', '.join(f"{rows_b[r['name']]['android']}->{r['android']}" for r in rows if r['name'] in rows_b)
    sb = '/'.join(str(x) for x in b['scales']) or '-'
    sa = '/'.join(str(x) for x in a['scales']) or '-'
    print(f"| {name.removesuffix('.glb')} | {src} | {desk} | {andr} | {sb} -> {sa} |")
