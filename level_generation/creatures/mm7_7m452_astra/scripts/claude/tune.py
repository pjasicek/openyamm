"""tune.py <key> '<json>': writes numbers of one donor into attack.json"""
import json, sys
from pathlib import Path
f = Path(__file__).with_name('attack.json'); d = json.loads(f.read_text()); d.setdefault(sys.argv[1], {}).update(json.loads(sys.argv[2])); f.write_text('{' + ',\n'.join(f'"{k}": ' + '{' + ',\n '.join(f'"{a}": {json.dumps(b)}' for a, b in v.items()) + '}' for k, v in d.items()) + '}\n')
