#!/usr/bin/env python3
"""Set the new m342 animation values on every actor row that binds mm7_m342.glb.

Rows are edited as text (the files keep their own formatting) and written through a temporary file and a rename,
since assets_dev files may share inodes with output mirrors.
"""
import os
import re
import sys

ROOT = '/home/pjasicek/github/OpenYAMM/assets_dev/worlds'
FILES = [f'{ROOT}/mm7/models/actors.yml', f'{ROOT}/xeen/models/actors.yml']
MODEL = 'worlds/mm7/models/mm7_m342.glb'
VALUES = {
    'stride_length': '1.28',
    'run_stride_length': '1.799',
    'max_yaw_degrees': '45',
    'max_pitch_degrees': '20',
}


def update(path: str, check: bool) -> int:
    lines = open(path, encoding='utf-8').read().split('\n')
    rows = 0
    changes = 0
    i = 0
    while i < len(lines):
        if lines[i].startswith('- descriptor:'):
            end = i + 1
            while end < len(lines) and not lines[end].startswith('- descriptor:'):
                end += 1
            block = lines[i:end]
            if any(line.strip() == f'model: {MODEL}' for line in block):
                rows += 1
                for k in range(i, end):
                    m = re.match(r'^(\s+)(\w+): (\S+)\s*$', lines[k])
                    if m and m.group(2) in VALUES and m.group(3) != VALUES[m.group(2)]:
                        lines[k] = f'{m.group(1)}{m.group(2)}: {VALUES[m.group(2)]}'
                        changes += 1
            i = end
        else:
            i += 1
    print(f'{path}: {rows} rows, {changes} values changed')
    if not check and changes:
        tmp = path + '.m342tmp'
        with open(tmp, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        os.chmod(tmp, os.stat(path).st_mode & 0o777)
        os.replace(tmp, path)
    return rows


if __name__ == '__main__':
    check = '--check' in sys.argv
    total = sum(update(p, check) for p in FILES)
    print(f'total rows {total}')
