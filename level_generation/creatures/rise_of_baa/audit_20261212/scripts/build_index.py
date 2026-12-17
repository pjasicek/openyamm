#!/usr/bin/env python3
"""audit_20261212/INDEX.md: every sheet per family and tier, with the clips used, notes and run status."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
ORDER = ['head', 'hands', 'grip', 'feet', 'body', 'attack_strip', 'motion_misc']


def main():
    inv = json.loads((AUDIT / 'inventory.json').read_text())
    status = json.loads((AUDIT / 'run_status.json').read_text()) if (AUDIT / 'run_status.json').exists() else {}
    extra = (AUDIT / 'INDEX_NOTES.md').read_text() if (AUDIT / 'INDEX_NOTES.md').exists() else ''
    lines = ['# Rise of Baa close-up audit, 2026-12-12 (rob_audit)', '',
             'Captured from each family\'s review viewer (`<project>/review/viewer/`, the installed model with its '
             'props as bound), headless Chrome, 800x800 per shot. Raw shots: `<family>/<tier>/raw/*.jpg`; plan with '
             'every camera: `<family>/plan.json`. Scripts: `scripts/` (`run_all.py` reruns everything; '
             '`run_family.py <family>` one family; captures resume, delete a tier\'s `raw/` to redo it).', '',
             'Sheets per tier: head (front, quarter, right, back at Standing 0, 800 px panels), hands (both forearms '
             'front/left/right/back, each hand front/outer/back/top), grip (each held prop, each hand within 12 cm '
             'of it: sideA, sideB, distal, axial at Standing 0, Walking mid, Attack contact, Hit mid), feet (front and '
             'right, Standing 0 and Walking mid), body (front, quarter, back, right), attack_strip (8 even times, '
             'quarter and right, fixed camera), motion_misc (Death last frame, Dead, Walking 4 times from the right, '
             'then wings/tail/cloth/tentacles/cage at Standing 0 and the Attack contact). A label "turned N deg" means '
             'the planned view was blocked by another body part and the camera was turned round the subject.', '']
    if extra:
        lines += [extra.strip(), '']
    for fam in inv:
        st = status.get(fam, 'not run')
        lines.append(f'## {fam}')
        lines.append('')
        lines.append(f'Project `{inv[fam]["dir"]}`; run: {st}.')
        sj = AUDIT / fam / 'sheets.json'
        if not sj.exists():
            lines += ['', 'No sheets.', '']
            continue
        idx = json.loads(sj.read_text())
        for tier, topics in idx.items():
            c = topics.get('_clips', {})
            lines.append('')
            lines.append(f'- **{tier}** (attack {c.get("attack")} contact {c.get("impact")} s, {c.get("impact_note")}; '
                         f'walking {c.get("walking")}):')
            for t in ORDER:
                if t in topics:
                    e = topics[t]
                    miss = f', {len(e["missing"])} missing' if e['missing'] else ''
                    lines.append(f'  - {t}: `{e["path"]}` ({e["panels"]} panels{miss})')
            for n in topics.get('_notes', []):
                lines.append(f'  - note: {n}')
        lines.append('')
    (AUDIT / 'INDEX.md').write_text('\n'.join(lines) + '\n')
    print('INDEX', AUDIT / 'INDEX.md')


if __name__ == '__main__':
    main()
