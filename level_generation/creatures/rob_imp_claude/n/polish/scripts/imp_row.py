#!/usr/bin/env python3
"""The Imp's composite row after the texture polish (rob_POLISH, 2026-12-11): the published row of
rise_of_baa/viewer/families.json with the polish in its summary and numbers and the before/after sheet first among
its pictures, written to rob_imp_claude/work/row.json for publish_row.py. Usage: imp_row.py <installed sha256>"""
import json
import sys
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
sha = sys.argv[1]
fam = json.loads((C / 'rise_of_baa/viewer/families.json').read_text())
row = next(r for r in fam['families'] if r['id'] == 'imp')
row['summary'] = (
    'Installed 2026-12-11 (user approved r8; r9 is r8 with the arm specks out of the paint) as '
    'assets_source/engine/models/rob_imp.glb; texture polish installed the same day (sha256 ' + sha[:8] + '...): the '
    'compose keeps Meshy\'s pebbled hide, veins and wrinkles in the base colour, uses its normal map at full strength '
    'and bakes AO and cavity into the colour, at Maestro\'s value; the membrane is orange-red with its veins, and the '
    'dark blots Meshy painted into the wing skin are filled. A squat winged gargoyle Imp (Meshy Smart Topology from '
    'the HD masters) on the LoMM gargoyle\'s skeleton and flight clips: it flies, so standing, walking and running '
    'play the hover and the Flap cycle; Death falls and the corpse lies on the floor. Fire Bolt from the left hand. '
    'Replaces L8\'s superseded T candidate (MM6 flying demon recoloured).')
row['numbers'] = (
    'LOD0 11,029 triangles (LODs 5,512 / 1,963 / 630); atlas 66.1 % body / 70.4 % head, stretch p90 1.19 / 1.23; '
    'motion vs the donor\'s own clips: Standing 1.07, Flap 1.16, AttackMelee 1.14, AttackRanged 1.05; run_gates 709 '
    'FAIL over all LODs (donor 923). Texture polish, rendered: median luminance 0.013 three-quarter (r9 0.013), local '
    'contrast band 0.36 (r9 0.26, HD master 0.36).')
pics = [['review/polish_before_after.png', 'texture polish: r9, polish, HD master'],
        ['review/polish_stand.png', 'polish: standing']]
row['pics'] = pics + [p for p in row['pics'] if p[0] not in {q[0] for q in pics}]
out = C / 'rob_imp_claude/work/row.json'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
print('ROW', out)
