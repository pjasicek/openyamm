#!/usr/bin/env python3
"""Lane L6: fill a wave-1 family's pending composite row (work/row.json, l6_rows.py) with its numbers (review/
facts.json), a summary, the open look notes and the vs-Maestro pictures. Usage: l6_row_fill.py <family> [...]"""
import json
import os
import sys
from pathlib import Path

C = Path(__file__).resolve().parents[2]
# install state per family, written by l6_install.sh (sha256, date, installed files)
INSTALLED_JSON = C / 'rise_of_baa' / 'work_l6_head' / 'installed.json'
MAESTRO = {'servant': {'a': 'xm1094'}, 'devotee': {'a': 'xm1019'}, 'prophet': {'a': 'xm1021'},
           'recruit': {'a': 'xm1059', 'b': 'xm1058', 'c': 'xm1060'},
           'crossbowman': {'a': 'xm1004', 'b': 'xm1005', 'c': 'xm1006'}}
LOOK = {
    'servant': ['The left hand closes round the staff in every clip (grip fix: finger weights, turned hand, solved '
                'fist; 129 joints).',
                'In Walking the staff passes 5.4 cm through a robe flap (the base: 4.8 cm; accepted).'],
    'devotee': ['The face is a little blotchy (light nose spot, darker cheek in profile).',
                'Head paint touch: no gold left on the nose tip, lips or round the eyes; the irises are brown.'],
    'prophet': ['Maestro\'s prophet wears no gold mask: the face paint lies on the base\'s face.',
                'Hair painted on the smooth skull; the halo is a flat disc on B_Head, no glow.',
                'The eyes stare a little (large irises; the sclera is already darker than the Servant\'s).'],
    'recruit': ['C keeps the base\'s open helmet (Maestro: closed face plate).',
                'The sword hand\'s thumb sits 0.83 cm off the grip (gate limit 0.8; accepted).'],
    'crossbowman': ['Maestro holds the crossbow hanging at his side; ours holds it in the set\'s two-handed '
                    'ready idle (accepted).',
                    'No bolt case on B and C: a case rigid on the pelvis meets an arm or the thigh wherever it '
                    'hangs on the right hip (skip accepted).',
                    'B\'s shield griffin is stand-in paint cut from the tier B master.'],
}


def main():
    installed = json.loads(INSTALLED_JSON.read_text()) if INSTALLED_JSON.exists() else {}
    for f in sys.argv[1:]:
        P = C / f'rob_{f}_claude'
        facts = json.loads((P / 'review' / 'facts.json').read_text())
        row = json.loads((P / 'work' / 'row.json').read_text())
        tris = facts['triangles']
        names = list(tris)
        vals = ', '.join(f'{t} {v:.2f}' for t, v in facts['value_ratio_maestro_over_ours'].items())
        row['numbers'] = (f'LOD0 {tris[names[0]]:,} triangles (LODs ' + ' / '.join(f'{tris[n]:,}' for n in names[1:])
                          + f'); atlas {facts["atlas_pct"]} %, stretch p90 {facts["stretch_p90"]}, fragments '
                          f'{facts["fragments_pct"]} %; '
                          + (f'head set {facts["head_px"]} px: atlas {facts["head_atlas_pct"]} %, stretch p90 '
                             f'{facts["head_stretch_p90"]}, fragments {facts["head_fragments_pct"]} %; '
                             if 'head_px' in facts else '')
                          + f'winding 0 inverted; shared gates: '
                          f'{facts.get("vs_base", "pending")}; value vs Maestro {vals}. Meshy {facts["credits"]} '
                          f'credits ({len(facts["meshy_jobs"])} body retexture(s)'
                          + (f', {len(facts["meshy_head_jobs"])} head retexture(s)' if 'head_px' in facts else '')
                          + ').')
        if 'head_px' in facts:
            row['summary'] = (f'Candidate 2026-12-11 (lane L6, R route): the installed base retextured, one 4K Meshy '
                              f'paint per tier on one new body layout ({facts["body_px"]} px after one downsample) and '
                              f'a separate head set per head paint (head-only 4K Meshy retexture on its own layout, '
                              f'{facts["head_px"]} px, skin matched to the body in Lab), region masks and ramps from '
                              f'the masters, graded to Maestro\'s values; far LODs repaired. Not installed.')
        else:
            row['summary'] = (f'Candidate 2026-12-11 (lane L6, R route): the installed base retextured, one 4K Meshy '
                              f'paint per tier on one new body layout (2K after one downsample), region masks and '
                              f'ramps from the masters, graded to Maestro\'s values; far LODs repaired. Not installed.')
        if f in installed:
            ins = installed[f]
            row['installed'] = True
            row['status'] = 'installed'
            # an own prop installed with the family is shown from its installed source
            by_name = {Path(x).name: x for x in ins['files']}
            for tier in row['tiers']:
                if tier.get('prop') and Path(tier['prop'][0]).name in by_name:
                    tier['prop'][0] = by_name[Path(tier['prop'][0]).name]
            row['summary'] = (f'Installed {ins["date"]} on the coordinator\'s word as '
                              + ', '.join(ins['files']) + f' (rob_{f}.glb sha256 {ins["sha256"][:8]}...). '
                              + row['summary'].split(': ', 1)[1].replace(' Not installed.', '')
                              .replace('the installed base retextured', 'The installed base retextured', 1))
        row['look'] = LOOK[f]
        row['pics'] = [[f'review/vs_maestro_{t}.png', f'Tier {t.upper()} against Maestro\'s {m}']
                       for t, m in MAESTRO[f].items()]
        tmp = P / 'work' / '.row.json.tmp'
        tmp.write_text(json.dumps(row, indent=1, ensure_ascii=False) + '\n')
        os.replace(tmp, P / 'work' / 'row.json')
        print('ROW', f, row['numbers'][:100])


main()
