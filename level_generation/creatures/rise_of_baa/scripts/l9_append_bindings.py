#!/usr/bin/env python3
"""Lane L9: append a block file to bindings_draft.yml (atomic write; refuses a block whose '# >>> ' markers are already
there), then check the whole file still parses as YAML. Usage: l9_append_bindings.py <block.yml>"""
import os
import sys
from pathlib import Path

import yaml

PATH = Path(__file__).resolve().parents[1] / 'bindings_draft.yml'
block = Path(sys.argv[1]).read_text()
text = PATH.read_text()
for line in block.splitlines():
    if line.startswith('# >>> ') and line in text.splitlines():
        raise SystemExit(f'already there: {line}')
new = text.rstrip('\n') + '\n' + block
yaml.safe_load(new)
tmp = PATH.with_suffix('.yml.tmp')
tmp.write_text(new)
os.replace(tmp, PATH)
rows = yaml.safe_load(new)
print('entries', len(rows), 'appended', sum(1 for r in yaml.safe_load(block)))
