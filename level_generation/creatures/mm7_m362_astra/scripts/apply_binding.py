"""Set the new walk and run strides on the nine mm7_m362 rows of assets_dev/worlds/mm7/models/actors.yml.

Only rows whose model is worlds/mm7/models/mm7_m362.glb change, and only their two stride lines.
Writes through a temporary file and a rename, because assets_dev files can be hard links to mirrors.
"""
import os
import sys

PATH = sys.argv[1] if len(sys.argv) > 1 else '/home/pjasicek/github/OpenYAMM/assets_dev/worlds/mm7/models/actors.yml'
WALK = '1.33'
RUN = '1.9433333'

lines = open(PATH).read().split('\n')
inside = False
changed = 0
rows = 0
for i, line in enumerate(lines):
    if line.startswith('- descriptor:'):
        inside = False
    if line.strip() == 'model: worlds/mm7/models/mm7_m362.glb':
        inside = True
        rows += 1
    if inside and line.strip().startswith('stride_length:'):
        lines[i] = line[:line.index('stride_length:')] + 'stride_length: ' + WALK
        changed += 1
    elif inside and line.strip().startswith('run_stride_length:'):
        lines[i] = line[:line.index('run_stride_length:')] + 'run_stride_length: ' + RUN
        changed += 1
if rows != 9 or changed != 18:
    sys.exit(f'unexpected: {rows} rows, {changed} lines')
tmp = PATH + '.tmp_m362'
with open(tmp, 'w') as f:
    f.write('\n'.join(lines))
os.chmod(tmp, os.stat(PATH).st_mode & 0o777)
os.replace(tmp, PATH)
print(f'{rows} rows, {changed} lines changed')
