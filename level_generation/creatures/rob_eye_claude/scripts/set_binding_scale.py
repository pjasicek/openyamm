"""Rewrite the L5 eye binding block (in work/binding_draft.yml and rise_of_baa/bindings_draft.yml): installed, scale from
the measured height. Usage: set_binding_scale.py <file>..."""
import sys

OLD_HEAD = """# --- Rise of Baa Eye (lane L5, V on MM9's Eye mm9_eye; project level_generation/creatures/rob_eye_claude/). Not
#     installed: export/rob_eye_a.glb (tier A, the stalks removed) and export/rob_eye.glb (tiers B and C, variants
#     eye_b and eye_c) wait for the coordinator."""
NEW_HEAD = """# --- Rise of Baa Eye (lane L5, V on MM9's Eye mm9_eye; project level_generation/creatures/rob_eye_claude/).
#     Installed 2026-12-11: assets_source/engine/models/rob_eye_a.glb (tier A, the stalks removed) and
#     assets_source/engine/models/rob_eye.glb (tiers B and C, variants eye_b and eye_c)."""
OLD_SCALE = "#   2562 get-hit, 2563 fidget. Scale 100 as the MM9 Eye (MONSTERS.txt Scale 1): check the height report."
NEW_SCALE = """#   2562 get-hit, 2563 fidget. Scale 46.75 from the measured height (scripts/measure_height.py, Standing): the
#   brain dome's top hovers 3.294 model units above the floor, so 154 / 3.294 = 46.75 puts it 154 game units up, as
#   Maestro's figure (whose tentacles hang to the floor). One scale for all three tiers: B and C's stalks reach 3.628
#   (170 units). The MM9 Eye's scale 100 is for the MM9 world. Tentacle tips hover 1.551 up (73 units; accepted)."""

for path in sys.argv[1:]:
    s = open(path).read()
    a = s.index('# >>> L5 eye')
    b = s.index('# <<< L5 eye', a)
    block = s[a:b]
    for old, new in ((OLD_HEAD, NEW_HEAD), (OLD_SCALE, NEW_SCALE)):
        assert old in block, (path, old[:40])
        block = block.replace(old, new)
    n = block.count('  scale: 100.0\n')
    assert n == 3, (path, n)
    block = block.replace('  scale: 100.0\n', '  scale: 46.75\n')
    open(path, 'w').write(s[:a] + block + s[b:])
    print('updated', path)
