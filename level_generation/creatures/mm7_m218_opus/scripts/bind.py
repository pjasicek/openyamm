"""bind.py <actors.yml in> <out>: the three rows Elf Spearman A, B, C for the new model: clip names, strides, blow time, spear. A text edit of those rows only."""
import re, sys
s = open(sys.argv[1]).read(); parts = re.split(r'(?m)^(?=- descriptor: )', s); n = 0
E = [(r'(?m)^    run: Jog$', '    run: Running', 1), (r'(?m)^    stride_length: 1\.9505$', '    stride_length: 1.6995', 1), (r'(?m)^    run_stride_length: 3\.4574$', '    run_stride_length: 3.1027', 1), (r'(?m)^    sprint_stride_length: 4\.4418$', '    sprint_stride_length: 3.7969', 1),
     (r'(?m)^        impact: 0\.731$', '        impact: 0.767', 2), (r'(?m)^    walking: Walk2$', '    walking: Walking', 1), (r'mm7_m218_spear\.glb', 'mm7_m218_spear_opus.glb', 1)]
for i, b in enumerate(parts):
    if not re.match(r'- descriptor: Elf Spearman [ABC]\n  model: worlds/mm7/models/mm7_m218\.glb\n', b): continue
    for a, c, want in E: b, k = re.subn(a, c, b); assert k == want, (a, k)
    parts[i] = b; n += 1
assert n == 3, n; open(sys.argv[2], 'w').write(''.join(parts)); print('bound', n)
