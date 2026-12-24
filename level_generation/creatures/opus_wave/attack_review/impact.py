"""impact.py <actors.yml> <model glb path in the row> <old> <new>: changes `impact` in the events of that model's rows only; writes beside and renames (assets_dev files can share an inode)."""
import os, sys
f, model, old, new = sys.argv[1:]; L = open(f).read().split('\n'); n = 0; mine = False
for i, x in enumerate(L):
    if x.startswith('- descriptor:'): mine = L[i + 1].strip() == 'model: ' + model
    if mine and x.strip() == 'impact: ' + old: L[i] = x.replace(old, new); n += 1
assert n == 6, n
open(f + '.tmp_a', 'w').write('\n'.join(L)); os.chmod(f + '.tmp_a', os.stat(f).st_mode & 0o777); os.replace(f + '.tmp_a', f); print('changed', n)
