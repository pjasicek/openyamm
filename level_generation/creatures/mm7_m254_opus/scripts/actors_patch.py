"""Proposed binding of the three golems as a patch against the installed actors.yml (read only) -> actors_rows.patch."""
import difflib, re
from pathlib import Path
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; F = 'assets_dev/worlds/mm7/models/actors.yml'; a = (R / F).read_text(); b = a
for m in re.finditer(r'- descriptor: Golem [ABC]\n(?:[ ].*\n)+', a):
    s = m.group(0); n = s
    for x, y in (('run: Walking', 'run: Running'), ('stride_length: 1.1923', 'stride_length: 1.38'), ('run_stride_length: 1.678', 'run_stride_length: 2.0'), ('sprint_stride_length: 3.1567', 'sprint_stride_length: 2.45'), ('max_pitch_degrees: 20', 'max_pitch_degrees: 12'), ('attack_melee: {impact: 0.968}', 'attack_melee: {impact: 0.8}'), ('attack_ranged: {impact: 0.968}', 'attack_ranged: {impact: 0.8}')): assert n.count(x) == 1, x; n = n.replace(x, y)
    b = b.replace(s, n)
d = ''.join(difflib.unified_diff(a.splitlines(1), b.splitlines(1), 'a/' + F, 'b/' + F)); (P / 'actors_rows.patch').write_text(d); print(d.count('\n-  '), 'lines changed')
