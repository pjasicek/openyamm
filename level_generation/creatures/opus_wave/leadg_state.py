#!/usr/bin/env python3
"""leadg_state.py <model> <state text>: rewrite lead G's row in HANDOFF.md, re-reading the shared file and replacing it in one step."""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(HERE, 'HANDOFF.md')
model, state = sys.argv[1], ' '.join(sys.argv[2:])
lines = open(path, encoding='utf-8').read().split('\n')
start = next(i for i, line in enumerate(lines) if line.startswith('**Lead G, started'))
row = next(i for i in range(start, start + 20) if lines[i].startswith(f'| `{model}_opus` |'))
lines[row] = f'| `{model}_opus` | {state} |'
handle, temp = tempfile.mkstemp(dir=HERE, prefix='.leadg_')
with os.fdopen(handle, 'w', encoding='utf-8') as out:
    out.write('\n'.join(lines))
os.chmod(temp, os.stat(path).st_mode & 0o777)
os.replace(temp, path)
print(lines[row])
