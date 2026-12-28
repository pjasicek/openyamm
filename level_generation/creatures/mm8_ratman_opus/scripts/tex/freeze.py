"""freeze.py <n>: the panel folder review/panel<n>/{candidate,game} and ready/ from the final export and review/ingame/p_* (names as in panel 1)"""
import sys, shutil, hashlib, re
from pathlib import Path
P = Path(__file__).resolve().parents[2]; O = P / f'review/panel{sys.argv[1]}'; I = P / 'review/ingame'; g = O / 'game'; c = O / 'candidate'; g.mkdir(parents=True, exist_ok=True); c.mkdir(exist_ok=True)
def cp(a, b): shutil.copyfile(a, b)
def one(run, part): f = [x for x in sorted((I / run).glob('*.png')) if part in x.name]; assert f, (run, part); return f[0]
for r, n in (('p_day', 'day'), ('p_dark', 'tomb')):
    for t in 'abc': cp(one(r, f'02m_{t}'), g / f'{n}_02m_tier_{t}.png')
    for m in ('05', '10', '20'): cp(one(r, f'-{m}m'), g / f'{n}_{m}m_tiers.png')
for x in ('close', 'near', 'mid'): cp(one('p_back', x), g / f'day_back_{x}.png')
for k, t in enumerate('abc', 1): cp(one('p_face', f'face_{k}'), g / f'face_tier_{t}.png'); cp(one('p_arm', f'face_{k}'), g / f'arm_tier_{t}.png')
for r, n in (('p_corpse', 'day'), ('p_darkcorpse', 'tomb')):
    for x in ('front', 'behind', 'front_close', 'behind_close'): cp(next(f for f in sorted((I / r).glob('*.png')) if re.sub(r'^\d+-', '', f.stem) == x), g / f'corpse_{n}_{x}.png')
for k in range(1, 31): cp(I / f'p_strike/fight_{k:02d}.png', g / f'attack_{k:02d}.png')
W = sorted((I / 'p_walk').glob('walk_*.png'), key=lambda f: int(f.stem.split('_')[1]))
for k in range(14): cp(next(f for f in W if int(f.stem.split('_')[1]) == 60 + 8 * k), g / f'walk_{k + 1:02d}.png')
for k in range(18): cp(I / f'p_chase/chase_{6 + 2 * k:02d}.png', g / f'chase_{k + 1:02d}.png')
for k in range(1, 23): cp(I / f'p_fall/dead_{k:02d}.png', g / f'death_{k:02d}.png')
E_ = P / 'export'
for a in ('mm8_ratman_opus.glb', 'mm8_ratman_sword_opus.glb'): cp(E_ / a, c / a)
print(len(list(g.iterdir())), 'pictures')
