#!/usr/bin/env python3
"""Lane L6: draft bindings of the wave-1 R families in rise_of_baa/bindings_draft.yml, between "# >>> L6 <family>" /
"# <<< L6 <family>" markers (rerunnable), built with L8's bindings_l8.block(): the base's installed binding (clips,
events, look, attachments) with the descriptor, monster ids, model engine/models/rob_<family>.glb, skin, height and
radius of the Rise of Baa 2.0 MonList and the scale base x height / the base row's height. Monster id = MonList row
+ 1. Usage: l6_bindings.py <family> [...]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bindings_l8 as B  # noqa: E402

STATUS = 'Candidate 2026-12-11 with 1K head sets and grip fixes (export/, gated), not installed (waits for the coordinator\'s word).'
FAMILIES = {
    'servant': {'base': ('mm7', 'Mage A'), 'project': 'rob_servant_claude', 'route': 'R on mm7_m274',
                'status': STATUS, 'tiers': [('Servant of Baa', 685, 'rob_servant_a')]},
    'devotee': {'base': ('mm6', 'Sorcerer A'), 'project': 'rob_devotee_claude',
                'route': 'R on mm6_sor1, short-hair cap cut', 'status': STATUS,
                'tiers': [('Devotee of Baa', 686, 'rob_devotee_a'), ('Worshipper of Baa', 687, 'rob_devotee_a'),
                          ('Worshipper of Baa 2', 688, 'rob_devotee_a')]},
    'prophet': {'base': ('mm7', 'Cleric Sun A'), 'project': 'rob_prophet_claude',
                'route': 'R on mm7_m174, sun crown cut, halo attachment on B_Head', 'status': STATUS,
                'note': 'Monster ids 693, 697-699 (MonList rows 692, 696-698, picture Xm1021); 696 is Harbinger C '
                        '(Xm1017), not a Prophet. The halo replaces the base attachments (none on the Cleric).',
                'attachments': [{'model': 'engine/models/rob_prophet_halo.glb', 'node': 'B_Head'}],
                'tiers': [('Prophet of Baa', 693, 'rob_prophet_a'), ('Prophet of Baa 2', 697, 'rob_prophet_a'),
                          ('Prophet of Baa 3', 698, 'rob_prophet_a'), ('Prophet of Baa 4', 699, 'rob_prophet_a')]},
    'recruit': {'base': ('mm7', 'Fighter Leather A'), 'project': 'rob_recruit_claude', 'route': 'R on mm7_m226',
                'status': STATUS,
                'tiers': [('Recruit of Baa', 700, 'rob_recruit_a'), ('Footman of Baa', 701, 'rob_recruit_b'),
                          ('Militia of Baa', 702, 'rob_recruit_c')]},
    'crossbowman': {'base': ('mm7', 'Archer A'), 'project': 'rob_crossbowman_claude', 'route': 'R on mm7_m154',
                    'status': STATUS,
                    'note': 'Crossbow build 2026-12-11 (lane L6b): crossbow on Bow, clips from the humanoid set\'s '
                            '"2Hand Crossbow" (both hands gated), per-tier helmets, B\'s kite shield, C\'s plates; '
                            'attachments, impact and strides set by rob_crossbowman_claude/scripts/xb_binding.py.',
                    'tiers': [('Crossbowman of Baa', 706, 'rob_crossbowman_a'),
                              ('Veteran Crossbowman', 707, 'rob_crossbowman_b'),
                              ('Marksman of Baa', 708, 'rob_crossbowman_c')]},
}


def main():
    rows = B.monlist()
    text = B.DRAFT.read_text()
    # install state per family, written by l6_install.sh (sha256, date, installed files)
    ins_path = Path(__file__).resolve().parents[1] / 'work_l6_head' / 'installed.json'
    installed = json.loads(ins_path.read_text()) if ins_path.exists() else {}
    for fam in sys.argv[1:]:
        spec = dict(FAMILIES[fam])
        if fam in installed:
            ins = installed[fam]
            what = ('1K head set and crossbow build' if fam == 'crossbowman' else
                    '1K head set and grip fix' if fam in ('servant', 'devotee') else '1K head set')
            spec['status'] = (f'Installed {ins["date"]} with its {what} as ' + ', '.join(ins['files'])
                              + f' (rob_{fam}.glb sha256 {ins["sha256"][:8]}...).')
        new = B.block(fam, spec, rows).replace(f'# >>> L8 {fam}', f'# >>> L6 {fam}') \
            .replace(f'# <<< L8 {fam}', f'# <<< L6 {fam}').replace('(lane L8,', '(lane L6,', 1)
        start, end = f'# >>> L6 {fam}', f'# <<< L6 {fam}\n'
        if start in text:
            i = text.index(start)
            j = text.index(end, i) + len(end)
            text = text[:i] + new + text[j:]
        else:
            text = text.rstrip('\n') + '\n\n' + new
        print('BINDING', fam, len(FAMILIES[fam]['tiers']), 'descriptors')
    tmp = B.DRAFT.with_name('.bindings_draft.yml.tmp')
    tmp.write_text(text)
    import yaml
    yaml.safe_load(tmp.read_text())
    tmp.replace(B.DRAFT)
    print('WROTE', B.DRAFT)


if __name__ == '__main__':
    main()
