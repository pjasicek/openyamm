#!/usr/bin/env python3
"""Before/after proof of a fix lane: re-capture the audit's panels of one family on the fixed viewer model and put
each panel next to the audit's own shot.

    fix_capture.py <family> <lane> <audit tier id>=<viewer model id> [...] [--topics head,hands,...]
                   [--viewer <repo-relative viewer dir>] [--shots name,name,...]

The audit plan (<family>/plan.json) is copied to <family>/fix_<lane>/plan.json with the tier ids replaced (cameras,
clips and times unchanged), captured with capture.mjs into <family>/fix_<lane>/<model id>/raw/, and written as
<family>/fix_<lane>/<model id>_<topic>.jpg sheets: per panel the audit shot (left) and the new shot (right).
Delete fix_<lane>/<model id>/raw/ to re-capture. The family's lease must be held by the caller.
"""
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
REPO = AUDIT.parents[3]
sys.path.insert(0, str(HERE))
import sheets as SH  # noqa: E402


def main():
    argv = sys.argv[1:]
    fam, lane = argv[0], argv[1]
    opts = {}
    pairs = {}
    i = 2
    while i < len(argv):
        a = argv[i]
        if a.startswith('--'):
            opts[a[2:]] = argv[i + 1]
            i += 2
            continue
        old, new = a.split('=', 1)
        pairs[old] = new
        i += 1
    topics = opts['topics'].split(',') if 'topics' in opts else None
    names = opts['shots'].split(',') if 'shots' in opts else None
    plan = json.loads((AUDIT / fam / 'plan.json').read_text())
    if 'viewer' in opts:
        plan['viewer'] = opts['viewer']
    out = AUDIT / fam / f'fix_{lane}'
    out.mkdir(parents=True, exist_ok=True)
    tiers = []
    for t in plan['tiers']:
        if t['id'] not in pairs:
            continue
        t = dict(t)
        t['audit_id'] = t['id']
        t['id'] = pairs[t['id']]
        t['shots'] = [s for s in t['shots'] if (topics is None or s['topic'] in topics)
                      and (names is None or s['name'] in names)]
        tiers.append(t)
    plan['tiers'] = tiers
    (out / 'plan.json').write_text(json.dumps(plan, indent=1) + '\n')
    r = subprocess.run(['timeout', '--signal=TERM', '--kill-after=20', '3000', 'node', str(HERE / 'capture.mjs'),
                        str(out / 'plan.json'), str(out), '8912'], cwd=REPO)
    print('CAPTURE', fam, 'rc', r.returncode)
    size = 560
    for t in tiers:
        before, after = AUDIT / fam / t['audit_id'] / 'raw', out / t['id'] / 'raw'
        for topic in sorted({s['topic'] for s in t['shots']}):
            shots = [s for s in t['shots'] if s['topic'] == topic and (after / f"{s['name']}.jpg").exists()]
            if not shots:
                continue
            cols = 2
            rows = (len(shots) + cols - 1) // cols
            W, H = cols * 2 * size, SH.TITLE_H + rows * (size + SH.LABEL_H)
            sheet = Image.new('RGB', (W, H), (24, 26, 30))
            d = ImageDraw.Draw(sheet)
            d.text((8, 6), f'{fam} · fix_{lane} · {t["audit_id"]} (left, audit) vs {t["id"]} (right) · {topic}',
                   fill=(255, 220, 120), font=SH.font(20))
            for k, s in enumerate(shots):
                r_, c = divmod(k, cols)
                x, y = c * 2 * size, SH.TITLE_H + r_ * (size + SH.LABEL_H)
                for j, src in enumerate((before, after)):
                    p = src / f"{s['name']}.jpg"
                    if p.exists():
                        sheet.paste(Image.open(p).convert('RGB').resize((size, size), Image.Resampling.LANCZOS),
                                    (x + j * size, y + SH.LABEL_H))
                lab = f"{s['label']}   [{'audit' if True else ''} | fix]"
                d.text((x + 6, y + 10), lab, fill=(255, 255, 255), font=SH.fit(d, lab, 2 * size - 12))
            p = out / f"{t['id']}_{topic}.jpg"
            sheet.save(p, quality=90)
            print('SHEET', p)
    return r.returncode


if __name__ == '__main__':
    sys.exit(main())
