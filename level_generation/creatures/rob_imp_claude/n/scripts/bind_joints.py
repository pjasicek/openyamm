"""Print chosen joints from a donor_probe BIND line. Args: <probe log> <prefix filter: garg|imp9 order index 0|1>
<joint> ..."""
import json, sys
lines = [l for l in open(sys.argv[1]) if l.startswith('BIND ')]
J = json.loads(lines[int(sys.argv[2])][5:])
for n in sys.argv[3:]:
    print('JOINT', n, J.get(n))
