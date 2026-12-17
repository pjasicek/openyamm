"""Insert a text file into a README before a heading line: readme_insert.py <readme> <heading line> <text file>.
The heading must occur exactly once; the text goes before it, followed by a blank line."""
import sys
from pathlib import Path

readme, heading, text = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]).read_text().rstrip('\n') + '\n\n'
lines = readme.read_text().splitlines(keepends=True)
hits = [i for i, ln in enumerate(lines) if ln.rstrip('\n') == heading]
if len(hits) != 1:
    sys.exit(f'{readme}: heading {heading!r} found {len(hits)} times')
lines.insert(hits[0], text)
readme.write_text(''.join(lines))
print(f'{readme}: inserted before line {hits[0] + 1}')
