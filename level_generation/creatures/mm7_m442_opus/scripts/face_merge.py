import json, sys
from pathlib import Path
a, b, o = sys.argv[1:]; d = json.loads(Path(a).read_text())
for k, v in (json.loads(Path(b).read_text()) if Path(b).exists() else {}).items():
    for n in ([k.replace('L:', 'l-'), k.replace('L:', 'r-')] if k.startswith('L:') else [k]):
        base = n.rsplit('-', 1)[0]
        for x in [x for x in d if x.rsplit('-', 1)[0] == base and x.rsplit('-', 1)[1] in ('incr', 'decr', 'up', 'down', 'in', 'out', 'forward', 'backward') and n.rsplit('-', 1)[1] in ('incr', 'decr', 'up', 'down', 'in', 'out', 'forward', 'backward')]: d.pop(x)
        if v: d[n] = v
        else: d.pop(n, None)
Path(o).write_text(json.dumps(d, indent=1))
