from pathlib import Path

R = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_archdevil_claude/scripts')


def sub(p, old, new):
    s = p.read_text()
    assert s.count(old) == 1, (p, old)
    p.write_text(s.replace(old, new))


t = R / 'tabard_keys.py'
if 'TABARD_CLIPS' not in t.read_text():
    sub(t, '''rep = {}
new_ch = {}
for an_i, an in enumerate(doc.get('animations', [])):
    clip = an.get('name')
''', '''rep = {}
new_ch = {}
# TABARD_CLIPS=Death,Dead (audit lane F2, 2026-12-12, after corpse_fix.sh): only those clips; default every clip
ONLY = set(filter(None, __import__('os').environ.get('TABARD_CLIPS', '').split(',')))
for an_i, an in enumerate(doc.get('animations', [])):
    clip = an.get('name')
    if ONLY and clip not in ONLY:
        continue
''')

h = R / 'half_keys.py'
if 'HALF_CLIPS' not in h.read_text():
    s = h.read_text()
    i = s.index('"""', s.index('"""') + 3)
    s = s[:i] + ('\nHALF_CLIPS=Death,Dead (audit lane F2, 2026-12-12) re-keys only those clips (after corpse_fix.sh); default '
                 'every clip.') + s[i:]
    s = s.replace('\nimport sys\n', '\nimport os\nimport sys\n', 1)
    old = "for an in g.animations:\n"
    assert s.count(old) == 1
    s = s.replace(old, "ONLY = set(filter(None, os.environ.get('HALF_CLIPS', '').split(',')))\nfor an in g.animations:\n"
                  "    if ONLY and an.name not in ONLY:\n        continue\n")
    h.write_text(s)

b = R / 'build_runtime_ad.sh'
if 'corpse_fix.sh' not in b.read_text():
    sub(b, '''[[ "${LADDER_SKIP:-0}" == 1 ]] || bash "$here/scripts/lods_ladder_ad.sh"
''', '''[[ "${LADDER_SKIP:-0}" == 1 ]] || bash "$here/scripts/lods_ladder_ad.sh"
# audit lane F2 (2026-12-12): the corpse on the floor (scripts/corpse_fix.sh: Death/Dead keys, helpers, tabard); after
# the ladder, which keeps the clips
mv export/${n}.glb work/ad_pre_corpse.glb
bash scripts/corpse_fix.sh work/ad_pre_corpse.glb export/${n}.glb
''')
    sub(b, '-> bone audit -> far LOD ladder.', '-> bone audit -> far LOD ladder -> corpse fix.')
print('ok')
