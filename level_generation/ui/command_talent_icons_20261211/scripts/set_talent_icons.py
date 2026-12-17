#!/usr/bin/env python3
"""Points the nine Command talents of assets_dev/engine/data_tables/talents.yml at their own icons (icon_item:
talent_<id>) and drops the stand-in note. The table shares its inode with output/ mirrors, so it is written to a temp
file and renamed over the original, never edited in place. Line edits only, so the rest of the file stays as it is."""
import json
import os

STUDY = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
REPO = os.path.normpath(os.path.join(STUDY, '../../..'))
TABLE = os.path.join(REPO, 'assets_dev/engine/data_tables/talents.yml')
OLD_NOTE = ('  # Offered only to a hero with the Summoning skill; the tree\'s skill is Summoning. Icons are stand-ins from the\n'
            '  # earlier sets until phase 6 paints them.\n')
NEW_NOTE = '  # Offered only to a hero with the Summoning skill; the tree\'s skill is Summoning.\n'


def main():
    with open(os.path.join(STUDY, 'icons.json')) as f:
        ids = {e['id'] for e in json.load(f)}
    with open(TABLE) as f:
        text = f.read()
    if OLD_NOTE in text:
        text = text.replace(OLD_NOTE, NEW_NOTE)
    lines = text.split('\n')
    current = None
    changed = []
    for i, line in enumerate(lines):
        if line.startswith('  - id: '):
            current = line[len('  - id: '):].strip()
        elif current in ids and line.startswith('    icon_item: '):
            lines[i] = '    icon_item: talent_' + current
            changed.append(current)
    missing = ids - set(changed)
    if missing:
        raise SystemExit('no icon_item line for: ' + ', '.join(sorted(missing)))
    temp = TABLE + '.tmp_icons'
    with open(temp, 'w') as f:
        f.write('\n'.join(lines))
    os.chmod(temp, os.stat(TABLE).st_mode & 0o777)
    os.replace(temp, TABLE)
    print('set icon_item for', len(changed), 'talents')


if __name__ == '__main__':
    main()
