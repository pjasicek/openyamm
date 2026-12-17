"""Composite row for the installed r7 (2026-12-12): summary, numbers and look updated for the new AttackMelee; the
AttackMelee before/after sheets added to the pics. Writes work/row.json atomically (indent 1, UTF-8, newline)."""
import json
import os
from pathlib import Path

P = Path(__file__).resolve().parents[1]
path = P / 'work' / 'row.json'
row = json.loads(path.read_text(encoding='utf-8'))
row['summary'] = (
    'Installed 2026-12-11, body r7 2026-12-12, on the orchestrator\'s word as assets_source/engine/models/'
    'rob_wolf_raider.glb (sha256 16782ec3...) and rob_wolf_raider_scimitar.glb (10ea55e7..., unchanged). A goblin '
    'raider on a charcoal wolf at Maestro\'s size: the wolf walks, runs, bites (grounded, MM9 Hattack2, impact '
    '0.414 s), flinches and dies on the MM9 wolf\'s clips; the rider keeps his left hand on the saddle horn. '
    'AttackMelee r7: one wind-up with the scimitar cocked over the helmet and one arm-driven downward slash on the '
    'right of the wolf\'s head, blow at the bite, a short follow-through and back to the carry (the user\'s report on '
    'r6: "not a swing").')
row['numbers'] = row['numbers'].replace(
    'grip_audit_gate PASS 8/8.',
    'grip_audit_gate: every check passes except the front-cover rule added 2026-12-12 (24.8 < 35, the rider rig\'s '
    'fist, queued for lane F1).')
row['look'] = [x for x in row['look'] if not x.startswith("AttackMelee's upper-arm roll")]
row['look'].append('AttackMelee r7: hand rotation step 28.8 deg per 1/48 s and angular acceleration 27-45k deg/s2 '
                   'at the snap of the slash stay over the shared limits (r6: 35 deg, 47-56k).')
pics = [p for p in row['pics'] if 'attack_fix' not in p[0]]
pics += [['review/attack_fix/sheet_r7_quarter.png', 'AttackMelee r7, quarter (12 frames)'],
         ['review/attack_fix/sheet_r7_right.png', 'AttackMelee r7, right (12 frames)'],
         ['review/attack_fix/sheet_r7_front.png', 'AttackMelee r7, front (12 frames)'],
         ['review/attack_fix/tip_trace_before_r6.png', 'Blade-tip path r6 (before)'],
         ['review/attack_fix/tip_trace_after_r7.png', 'Blade-tip path r7 (after)'],
         ['review/forearm_r7/wr_a_sheet.png', 'AttackMelee r7 right forearm 0.30-0.50 s']]
row['pics'] = pics
tmp = path.with_suffix('.json.tmp')
tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
os.replace(tmp, path)
print('row', path)
