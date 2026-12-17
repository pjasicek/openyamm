import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
NATIVE = C / 'rise_of_baa/native'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

FAM = {
    'drake': ('rob_drake_claude', 'mm8_m560_claude/references_hd', {'': 'xm1226'}, ['xm1226', 'xm1227', 'xm1228']),
    'dragon': ('rob_dragon_claude', 'mm7_m182_claude/references_hd_v3', {'': 'xm1025'},
               ['xm1025', 'xm1026', 'xm1027', 'xm1431', 'xm1432', 'xm1262']),
    'earth': ('rob_earth_elemental_claude', 'mm8_m504_claude/references_hd', {'': 'xm1037', 'tier_c': 'xm1039'},
              ['xm1037', 'xm1038', 'xm1039']),
}


def on_grey(im, grey=(128, 128, 128)):
    bg = Image.new('RGBA', im.size, grey + (255,))
    bg.alpha_composite(im.convert('RGBA'))
    return bg.convert('RGB')


def main():
    fam = sys.argv[1]
    proj, base, tiers, sets = FAM[fam]
    work = C / proj / 'references_hd/reviews/work_r3'
    work.mkdir(parents=True, exist_ok=True)
    # Maestro sheets upscaled
    rows = []
    for s in sets:
        sv = Image.open(NATIVE / s / 'standing_views.png').convert('RGBA')
        sv = sv.resize((sv.width * 2, sv.height * 2), Image.NEAREST)
        at = Image.open(NATIVE / s / 'attack_front.png').convert('RGBA')
        at = at.resize((at.width * 2, at.height * 2), Image.NEAREST)
        w = sv.width + at.width + 10
        h = max(sv.height, at.height)
        row = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        row.alpha_composite(sv, (0, 0))
        row.alpha_composite(at, (sv.width + 10, 0))
        on_grey(row).save(work / f'maestro_{s}.png')
    report = {}
    for sub, s in tiers.items():
        tdir = C / proj / 'references_hd' / sub if sub else C / proj / 'references_hd'
        for v in VIEWS:
            m = Image.open(tdir / f'{v}.png')
            b = Image.open(C / base / f'{v}.png')
            ma = np.array(m.convert('RGBA'))
            ba = np.array(b.convert('RGBA'))
            info = {'mode': m.mode, 'size': m.size, 'base_size': b.size}
            if ma.shape == ba.shape:
                am = ma[..., 3]
                ab = ba[..., 3]
                info['alpha_equal'] = bool((am == ab).all())
                info['alpha_diff_px'] = int((np.abs(am.astype(int) - ab.astype(int)) > 16).sum())
                info['alpha_semi_px'] = int(((am > 0) & (am < 255)).sum())
                zero = am == 0
                info['rgb_nonzero_under_a0'] = int((ma[zero][:, :3].sum(axis=1) > 0).sum())
                # bright halo near edge: semi alpha with very light rgb
                semi = (am > 0) & (am < 200)
                light = ma[..., :3].min(axis=2) > 220
                info['light_semi_px'] = int((semi & light).sum())
                # border check
                info['opaque_on_border'] = int((am[0, :] > 0).sum() + (am[-1, :] > 0).sum() + (am[:, 0] > 0).sum()
                                               + (am[:, -1] > 0).sum())
                inside = am > 128
                info['mean_rgb'] = [round(float(x), 1) for x in ma[inside][:, :3].mean(axis=0)]
                info['std_lum'] = round(float(ma[inside][:, :3].mean(axis=1).std()), 1)
                info['base_mean_rgb'] = [round(float(x), 1) for x in ba[ab > 128][:, :3].mean(axis=0)]
            report[f'{sub or "A"}/{v}'] = info
            # side by side base | master | master on black
            gm = on_grey(m)
            gb = on_grey(b)
            dk = on_grey(m, (20, 20, 20))
            w, h = gm.size
            sbs = Image.new('RGB', (w * 3, h), (0, 0, 0))
            sbs.paste(gb, (0, 0))
            sbs.paste(gm, (w, 0))
            sbs.paste(dk, (2 * w, 0))
            sbs.save(work / f'sbs_{sub or "A"}_{v}.png')
            gm.save(work / f'full_{sub or "A"}_{v}.png')
    (work / 'report.json').write_text(json.dumps(report, indent=1))
    print(json.dumps(report, indent=1))


main()
