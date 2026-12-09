#!/usr/bin/env python3
"""Dump the current hunks (HEAD -> working tree) of the modified code files and carry over lane HR's hunk tags where a
hunk's removed and added lines are the same as one HR tagged. Writes work/hunks/hunks.json and work/tags_seed.tsv
(id, tag or NEW, HR's note). Never touches the git index."""
import json, sys, subprocess
from pathlib import Path
R = Path('/home/pjasicek/github/OpenYAMM/level_generation/projects/hesper_hive/lanes/R36')
HR = Path('/home/pjasicek/github/OpenYAMM/level_generation/projects/hesper_hive/lanes/HR/commits/work')
sys.path.insert(0, str(R / 'tools'))
import hunks
paths = [p for p in (R / 'work/code_mod.txt').read_text().split('\n') if p]
hunks.dump(str(R / 'work/hunks'), paths)
cur = json.load(open(R / 'work/hunks/hunks.json'))
old = json.load(open(HR / 'hunks_all.json'))
tags = {}
for name in ('tags_A.tsv', 'tags_B.tsv', 'tags_C.tsv', 'tags_docs.tsv'):
    for line in open(HR / name):
        parts = line.rstrip('\n').split('\t')
        if len(parts) >= 2:
            tags[parts[0]] = (parts[1], parts[2] if len(parts) > 2 else '')
bykey = {}
for path, hs in old.items():
    for h in hs:
        bykey[(path, tuple(h['minus']), tuple(h['plus']))] = h['id']
out = open(R / 'work/tags_seed.tsv', 'w')
stats = {}
for path, hs in cur.items():
    for h in hs:
        oid = bykey.get((path, tuple(h['minus']), tuple(h['plus'])))
        tag, note = tags.get(oid, ('NEW', '')) if oid else ('NEW', '')
        stats[tag] = stats.get(tag, 0) + 1
        out.write(f"{h['id']}\t{tag}\t{note}\n")
print(stats)
