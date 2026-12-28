"""review/panel3/candidate (frozen model, sword, rows, checksums), review/panel3/game (game pictures without HUD) and ready/ from export/, actors_rows.patch and review/ingame/panel_*."""
import hashlib, shutil
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; C, G, Y, I = P / 'review/panel3/candidate', P / 'review/panel3/game', P / 'ready', P / 'review/ingame'
for d in (C, G, Y): d.mkdir(parents=True, exist_ok=True)
SRC = [P / 'export/mm8_m604.glb', P / 'export/mm8_m604_sword_opus.glb', P / 'actors_rows.patch']; H = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
for d in (C, Y):
    for f in SRC: (d / f.name).unlink(missing_ok=True); shutil.copyfile(f, d / f.name)
    (d / 'sha256.txt').write_text(''.join(f'{H(d / f.name)}  {f.name}\n' for f in SRC))
cooked = sorted((P / 'work/cand/cooked').rglob('*.glb')); print([(f.name, f.stat().st_size) for f in cooked])
n = 0
def put(src, name):
    global n; m = Image.open(src).convert('RGB'); m.save(G / f'{name}.jpg', quality=93, subsampling=0); n += 1
for d, o in (('panel_day', 'day'), ('panel_dark', 'tomb')):
    for f in sorted((I / d).glob('*.png')):
        if not (o == 'day' and '20m' in f.name): put(f, f'{o}_{f.stem[3:]}')
put(next((I / 'panel_day20').glob('*.png')), 'day_20m')
for d, o in (('panel_back', 'back_day'), ('panel_backdark', 'back_tomb'), ('panel_corpse', 'corpse_day'), ('panel_corpsedark', 'corpse_tomb')):
    for f in sorted((I / d).glob('*.png')): put(f, f'{o}_{f.stem[3:]}')
for d, o in (('panel_face', 'face_day'), ('panel_facedark', 'face_tomb')):
    for f, t in zip(sorted((I / d).glob('*.png')), ('A_ether_knight', 'B_champion', 'C_lord')): put(f, f'{o}_{t}')
num = lambda f: int(f.stem.rsplit('_', 1)[1])
def film(d, o, pick):
    for k, f in enumerate(sorted((I / d).glob('dead_*.png' if o == 'death' else '*.png'), key=num)[pick], 1): put(f, f'{o}_{k:02d}')
film('panel_attack', 'attack_from_victim', slice(8, 48)); film('panel_dead', 'death', slice(0, 24)); film('panel_walk', 'walk', slice(10, 82)); film('panel_chase', 'chase', slice(0, 40)); film('panel_look', 'head_turn', slice(0, 4))
print(n, 'pictures'); print((C / 'sha256.txt').read_text())
