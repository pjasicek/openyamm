#!/usr/bin/env python3
"""T -> R phase, lane B1: the "before" shots of a family's installed T version, from its current review viewer
(built from the engine copy), every skin, into work/before_t2r/shots/ with one sheet per skin
(work/before_t2r/shots_sheet_t_<letter>.png). The same shot list (t2r_shot_specs) is used for the R candidate, so
the before/after sheet compares identical cameras.
Run only while no Blender job of the project runs (the viewer capture takes the lease's write lock).
The old review/shots/ and review/shots_sheet_*.png are copied to work/before_t2r/review_t/ first (once).
"after" mode: the R candidate's shots with the same specs and the before/after sheets (see after()).

    t2r_before_shots.py <family> [after]"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
CREATURES = REPO / 'level_generation' / 'creatures'
SCRIPTS = CREATURES / 'rise_of_baa' / 'scripts'


def shot_specs(manifest_clips, standing):
    """name -> (clip, seconds, view, focus), clamped to the clip lengths."""
    def at(clip, s):
        return min(s, manifest_clips[clip])
    walk = 'Walking'
    return [('standing_front', standing, 0, 'front', 'body'), ('standing_quarter', standing, 0, 'quarter', 'body'),
            ('standing_right', standing, 0, 'right', 'body'), ('walk_quarter', walk, at(walk, 0.5), 'quarter', 'body'),
            ('attack_quarter', 'Attack', at('Attack', 0.6), 'quarter', 'body'),
            ('hit_quarter', 'Hit', at('Hit', 0.3), 'quarter', 'body'),
            ('die_quarter', 'Death', at('Death', 1.0), 'quarter', 'body'),
            ('head_quarter', standing, 0, 'quarter', 'head'), ('head_front', standing, 0, 'front', 'head')]


def pair_sheet(before, after, out, label):
    """Before (T) above after (R) for each shot, side by side columns of shots."""
    from PIL import Image, ImageDraw
    pairs = [(Image.open(b).convert('RGB'), Image.open(a).convert('RGB')) for b, a in zip(before, after)]
    w = 520
    h = max(int(im.height * w / im.width) for p in pairs for im in p)
    cols = len(pairs)
    sheet = Image.new('RGB', (cols * w, 2 * (h + 18) + 22), (30, 30, 30))
    dr = ImageDraw.Draw(sheet)
    dr.text((6, 4), label, fill=(255, 255, 255))
    for i, (b, a) in enumerate(pairs):
        for j, (im, tag) in enumerate(((b, 'T (installed)'), (a, 'R candidate'))):
            y = 22 + j * (h + 18)
            dr.text((i * w + 4, y + 2), f'{tag}: {Path(before[i]).stem}', fill=(255, 255, 140))
            sheet.paste(im.resize((w, int(im.height * w / im.width))), (i * w, y + 18))
    sheet.save(out)
    print('WROTE', out)


def after(family):
    """R candidate shots (review/viewer built by t2r_viewer.py) with the before shots' specs into review/t2r/shots/,
    a sheet per skin (review/t2r/shots_sheet_<letter>.png) and before/after sheets (review/t2r/before_after_<letter>_
    {body,head}.png)."""
    P = CREATURES / f'rob_{family}_claude'
    tok = (P / 'work' / 'before_t2r' / 'lease_t2r.txt').read_text().split()[4]
    man = json.loads((P / 'review' / 'viewer' / 'manifest.json').read_text())
    specs = json.loads((P / 'work' / 'before_t2r' / 'shots' / 'shot_specs.json').read_text())['specs']
    out = P / 'review' / 't2r' / 'shots'
    out.mkdir(parents=True, exist_ok=True)
    for model in man['models']:
        m = re.match(rf'rob_{family}_([a-z])_candidate$', model['id'])
        letter = m.group(1) if m else model['id']
        args = [f'{family}_{letter}_{n}:{c}:{s:g}:{v}:{f}' for n, c, s, v, f in specs]
        rc = subprocess.run(['python3', str(REPO / 'tools' / 'run_creature_review.py'), '--project', str(P),
                             '--token', tok, '--tier', model['id'], 'shots', *args], cwd=REPO).returncode
        print(model['id'], 'shots exit', rc)
        files = []
        for n, *_ in specs:
            dst = out / f'{family}_{letter}_{n}.png'
            shutil.move(str(P / 'review' / 'shots' / f'{family}_{letter}_{n}.png'), dst)
            files.append(str(dst))
        subprocess.run(['python3', str(SCRIPTS / 'shots_sheet.py'), str(P / 'review' / 't2r' / f'shots_sheet_{letter}.png'),
                        '3', '520', *files], check=True)
        before = [str(P / 'work' / 'before_t2r' / 'shots' / Path(f).name) for f in files]
        body = [i for i, s in enumerate(specs) if s[4] == 'body' and s[0] in ('standing_front', 'standing_quarter',
                                                                              'standing_right', 'attack_quarter')]
        head = [i for i, s in enumerate(specs) if s[4] == 'head']
        for tag, idx in (('body', body), ('head', head)):
            if all(Path(before[i]).exists() for i in idx):
                pair_sheet([before[i] for i in idx], [files[i] for i in idx],
                           P / 'review' / 't2r' / f'before_after_{letter}_{tag}.png',
                           f'rob_{family} skin {letter}: T (installed, top) vs R candidate (bottom), same cameras')


def main():
    family = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == 'after':
        after(family)
        return
    P = CREATURES / f'rob_{family}_claude'
    tok = (P / 'work' / 'before_t2r' / 'lease_t2r.txt').read_text().split()[4]
    man = json.loads((P / 'review' / 'viewer' / 'manifest.json').read_text())
    clips = {k: v['duration'] for k, v in man['clips'].items()}
    standing = 'Standing' if 'Standing' in clips else man['default_clip']
    keep = P / 'work' / 'before_t2r' / 'review_t'
    if not keep.exists():
        keep.mkdir(parents=True)
        if (P / 'review' / 'shots').exists():
            shutil.copytree(P / 'review' / 'shots', keep / 'shots')
        for s in (P / 'review').glob('shots_sheet_*.png'):
            shutil.copy2(s, keep / s.name)
    out = P / 'work' / 'before_t2r' / 'shots'
    out.mkdir(parents=True, exist_ok=True)
    specs = shot_specs(clips, standing)
    for model in man['models']:
        m = re.match(rf'rob_{family}_([a-z])_installed$', model['id'])
        letter = m.group(1) if m else model['id']
        args = [f'{family}_{letter}_{n}:{c}:{s:g}:{v}:{f}' for n, c, s, v, f in specs]
        rc = subprocess.run(['python3', str(REPO / 'tools' / 'run_creature_review.py'), '--project', str(P),
                             '--token', tok, '--tier', model['id'], 'shots', *args], cwd=REPO).returncode
        print(model['id'], 'shots exit', rc)
        files = []
        for n, *_ in specs:
            src = P / 'review' / 'shots' / f'{family}_{letter}_{n}.png'
            dst = out / f'{family}_{letter}_{n}.png'
            shutil.move(str(src), dst)
            files.append(str(dst))
        sheet = P / 'work' / 'before_t2r' / f'shots_sheet_t_{letter}.png'
        subprocess.run(['python3', str(SCRIPTS / 'shots_sheet.py'), str(sheet), '3', '520', *files], check=True)
        print('sheet', sheet)
    (out / 'shot_specs.json').write_text(json.dumps({'standing': standing, 'specs': specs}, indent=1))


if __name__ == '__main__':
    main()
