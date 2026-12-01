#!/usr/bin/env python3
"""Exact, counted text replacements in one file (temp file + rename): each `old` must occur exactly once.

    edit_text.py <file> <edits.yml>      edits.yml: {"edits": [{"old": "...", "new": "..."}, ...]}"""
import sys
from pathlib import Path

import yaml


def main():
    path = Path(sys.argv[1])
    edits = yaml.safe_load(open(sys.argv[2]))['edits']
    text = path.read_text()
    for e in edits:
        n = text.count(e['old'])
        if n != 1:
            raise SystemExit(f'{path.name}: {n} matches for {e["old"][:80]!r}')
        text = text.replace(e['old'], e['new'])
    tmp = path.with_name(path.name + '.tmp')
    tmp.write_text(text)
    tmp.chmod(path.stat().st_mode & 0o777)
    tmp.replace(path)
    print('EDITED', path, len(edits))


if __name__ == '__main__':
    main()
