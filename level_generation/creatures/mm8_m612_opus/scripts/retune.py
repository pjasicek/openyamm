"""small helper: retune.py <json> <path.to.key>=<json value> ..."""
import json, sys
from pathlib import Path
f = Path(__file__).resolve().parent / sys.argv[1]; d = json.loads(f.read_text())
for a in sys.argv[2:]:
    k, v = a.split('=', 1); q = d; ks = k.split('.')
    for x in ks[:-1]: q = q[int(x)] if isinstance(q, list) else q[x]
    kk = int(ks[-1]) if isinstance(q, list) else ks[-1]; print(k, q[kk] if isinstance(q, list) or kk in q else None, '->', v); q[kk] = json.loads(v)
f.write_text(json.dumps(d, indent=1))
