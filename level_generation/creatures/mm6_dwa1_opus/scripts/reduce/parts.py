"""parts.py <build log> ...: triangles per part and level of several builds side by side"""
import re, sys, ast
L = {}
for f in sys.argv[1:]:
    for m in re.finditer(r'^(LOD[123]|S[0-3]) (\d+) (\{.*\})$', open(f).read(), re.M): L.setdefault(m[1], []).append((int(m[2]), ast.literal_eval(m[3])))
for k, v in L.items():
    print(k, [n for n, _ in v]); print('  ' + '  '.join(f"{p} {'/'.join(str(d.get(p, 0)) for _, d in v)}" for p in sorted({p for _, d in v for p in d})))
