"""restore.py <actors.yml now> <actors.yml from work/before_install> <out>: only the rows of mm8_m620.glb go back to the old ones, everything else stays as it is now.
Undo of the install, through opus_wave/shared.sh: tools/install_model.py work/before_install/source/mm8_m620.glb --world mm8, then this for mm8 and xeen (write a new file, rename it)."""
import re, sys
MODEL = 'model: worlds/mm8/models/mm8_m620.glb'; cut = lambda p: re.split(r'(?m)^(?=- descriptor: )', open(p).read()); key = lambda b: b.split('\n', 1)[0]
END = r'(?ms)^(- descriptor: .*?)(?=^#|^\s*\n|\Z)'                                  # a row ends before the next comment or empty line
row = lambda b: re.match(END, b)[1]; now, old = cut(sys.argv[1]), {key(b): row(b) for b in cut(sys.argv[2]) if MODEL in b}; n = 0
for i, b in enumerate(now):
    if MODEL in b and key(b) in old: now[i] = old[key(b)] + b[len(row(b)):]; n += 1
assert n == len(old), (n, len(old)); open(sys.argv[3], 'w').write(''.join(now)); print('rows put back', n)
