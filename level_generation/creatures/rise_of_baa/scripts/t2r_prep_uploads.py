#!/usr/bin/env python3
"""T -> R phase, lane B1: cleaned upload copies of a family's accepted masters and the Meshy request files
(T2R_PLAN_20261212.md build step 3).
- Body: references_hd/{01_front,02_back,03_left,04_right}.png (tiers b, c: references_hd/tier_<t>/) -> requests/masters_<tier>/;
  head (when references_hd/head/ (tiers b, c: head/tier_<t>/) has the four views): -> requests/head_masters_<tier>/.
- Cleaning: alpha >= 240 -> 255, alpha < 8 -> 0, RGB 0 under alpha 0. Nothing else changes.
- Checks each source's sha256 against creature_3d_progress.json references_hd.selected (refuses on a mismatch).
- Writes requests/retexture_body_<tier>.json and requests/retexture_head_<tier>.json (meshy-7, original UV, PBR, 4K,
  multiview front, left, back, right; uploads texturing/uv_rob1_body_upload.glb and uv_head1_body_upload.glb) and
  requests/uploads_<tier>.json (source and upload sha256 per view, for creature_3d_progress.json and the report).
Usage: t2r_prep_uploads.py <family> [tier a] [--kinds body,head] [--tag v2] [--swap-lr]
  --tag: request files and upload folders get the suffix _<tag> (a re-run keeps the files of the sent job)."""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CREATURES = Path(__file__).resolve().parents[2]
VIEWS = ('01_front', '02_back', '03_left', '04_right')
ORDER = ('01_front', '03_left', '02_back', '04_right')    # multiview order: front, left, back, right


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def clean(src, dst):
    im = np.array(Image.open(src).convert('RGBA'))
    a = im[..., 3]
    a[a >= 240] = 255
    a[a < 8] = 0
    im[a == 0, :3] = 0
    dst.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(im).save(dst)
    return {'alpha_partial_px': int(((a > 0) & (a < 255)).sum()), 'size': list(im.shape[1::-1])}


def option(name, default=None):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else default


def main():
    pos = [a for i, a in enumerate(sys.argv[1:], 1)
           if not a.startswith('--') and sys.argv[i - 1] not in ('--kinds', '--tag')]
    family = pos[0]
    tier = pos[1] if len(pos) > 1 else 'a'
    kinds = option('--kinds', 'body,head').split(',')
    tag = option('--tag', '')
    suffix = f'_{tag}' if tag else ''
    # --swap-lr: the masters' 03_left/04_right show the creature's other side against the request's wording (the
    # djinn and storm elemental bases, orchestrator 2026-12-12): 04_right goes in the multiview "left" slot and
    # 03_left in "right", the base's own camera assignment
    order = ('01_front', '04_right', '02_back', '03_left') if '--swap-lr' in sys.argv else ORDER
    P = CREATURES / f'rob_{family}_claude'
    sel = json.loads((P / 'creature_3d_progress.json').read_text()).get('references_hd', {}).get('selected', {})
    selected = {k: v for d in sel.values() for k, v in d.items()}
    record = {}
    sets = []
    # tier a: references_hd/ and references_hd/head/; tiers b, c: references_hd/tier_<t>/ and references_hd/head/tier_<t>/
    body_dir = P / 'references_hd' if tier == 'a' else P / 'references_hd' / f'tier_{tier}'
    head_dir = P / 'references_hd' / 'head' if tier == 'a' else P / 'references_hd' / 'head' / f'tier_{tier}'
    if 'body' in kinds:
        sets.append(('body', body_dir, f'masters_{tier}{suffix}', 'uv_rob1_body_upload.glb'))
    if 'head' in kinds and all((head_dir / f'{v}.png').exists() for v in VIEWS):
        sets.append(('head', head_dir, f'head_masters_{tier}{suffix}', 'uv_head1_body_upload.glb'))
    for kind, src_dir, req_dir, upload in sets:
        for v in VIEWS:
            src = src_dir / f'{v}.png'
            rel = src.relative_to(P).as_posix()
            want = selected.get(rel)
            got = sha(src)
            if want is None or want != got:
                sys.exit(f'{rel}: sha256 {got[:12]} is not the selected {str(want)[:12]}; refusing')
            dst = P / 'requests' / req_dir / f'{v}.png'
            dst.parent.mkdir(parents=True, exist_ok=True)
            info = clean(src, dst)
            record[f'requests/{req_dir}/{v}.png'] = {'source': rel, 'source_sha256': got, 'sha256': sha(dst), **info}
        req = {'model_url': f'@file:texturing/{upload}',
               'multiview_image_urls': [f'@file:requests/{req_dir}/{v}.png' for v in order],
               'ai_model': 'meshy-7', 'enable_original_uv': True, 'enable_pbr': True, 'texture_resolution': '4k',
               'target_formats': ['glb']}
        (P / 'requests' / f'retexture_{kind}_{tier}{suffix}.json').write_text(json.dumps(req, indent=1) + '\n')
        print('wrote', P / 'requests' / f'retexture_{kind}_{tier}{suffix}.json')
    (P / 'requests' / f'uploads_{tier}{suffix}.json').write_text(json.dumps(record, indent=1) + '\n')
    for k, r in record.items():
        print(k, r['sha256'][:16], 'from', r['source_sha256'][:16], 'partial alpha px', r['alpha_partial_px'], r['size'])


if __name__ == '__main__':
    main()
