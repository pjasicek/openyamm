"""game.py cook | shoot <day|dark|day_back|dark_back|old_day|old_dark|day_free|fight|levels> ... (free = not held in place, they settle on the ground): the painted candidate (export/t) in a private overlay, never in assets_dev; pictures by day and in a dungeon, each place with the model and with the original sprite.
All levels as exported. -> review/claude/game/<name>/"""
import math, os, re, shutil, subprocess, sys, yaml
from pathlib import Path
P = Path(__file__).resolve().parents[2]; repo = P.parents[2]; D = Path('worlds/mm8/models'); C = P / 'work/t/cand'; OUT = P / 'review/claude/game'
def cook():
    s = (repo / 'assets_dev' / D / 'actors.yml').read_text(); assert s.count('mm8_m440_club.glb') == 3; (C / 'cooked' / D).mkdir(parents=True, exist_ok=True); (C / 'source' / D).mkdir(parents=True, exist_ok=True); (C / 'cooked' / D / 'actors.yml').write_text(s.replace('mm8_m440_club.glb', 'mm8_m440_club_astra.glb'))
    for a, b in (('mm8_m440.glb',) * 2, ('mm8_m440_club.glb', 'mm8_m440_club_astra.glb')):
        shutil.copyfile(P / 'export/t' / a, C / 'source' / D / b); subprocess.run([sys.executable, '-B', repo / 'tools/cook_models.py', '--profile', 'desktop', '--source', C / 'source', '--output', C / 'cooked', '--only', D / b], check=True)
def command(name, w, m, x, y, z, yaw, setting, t):
    return [str(repo / 'tools/run_game.sh'), '--isolated', 'mm8_m440_t_' + name, '--world', w, '--map', m, '--position', str(x), str(y), str(z), '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'video.model_shadow_quality=3', '--set', 'video.shadows=true', '--set', 'debug.immortal=true', '--set', 'video.vsync=true', '--set', f'{setting}={t}', '--warmup', '2', '--seconds', '80'] + ([] if name.startswith('old') else ['--extra-mount', str(C / 'cooked')])
def shoot(name):
    dark = 'dark' in name; f = OUT / name; f.mkdir(parents=True, exist_ok=True); m, w, x, y, z, yaw = ('6t5.blv', 'mm6', 0, -2135, 125, math.pi / 2) if dark else ('out02.odm', 'mm8', 0, -4800, 81, math.pi)
    c = ['render hud off', 'render grass off'] if not dark else ['render hud off']
    for k in range(3):
        px, py, face = ((k - 1) * 218, y + 695, 270) if dark else (-832, -4528 - 272 * k, 0)
        if 'back' in name: face = (face + 180) % 360
        c += [f'lua local c=evt.SummonMonstersById{{monster={31 + k},count=1,radius=0,x={px},y={py},z={z},yawDegrees={face},hostile=false}} assert(c==1)'] + ([] if 'free' in name else ['actor immobile last on'])
    P0 = dict(close=[0, y + 120, z] if dark else [-230, -4800, z], near=[0, y, z] if dark else [0, -4800, z], one=[-110, y + 420, z] if dark else [-560, -4610, z]); sh = []
    for spr in ('off', 'x1') if not name.startswith('old') else ('off',):
        for n, p in P0.items(): sh.append(dict(name=n + ('_sprite' if spr == 'x1' else ''), commands=(c if not sh else []) + ([f'render original_sprites {spr}'] if n == 'close' and spr == 'x1' else []), position=p, yaw=yaw, pitch=.018 if n == 'close' else -.04, settle_seconds=3 if n == 'close' else 1.5))
    t = f / 'tour.yml'; t.write_text(yaml.safe_dump(dict(output_dir=str(f), settle_seconds=1.5, exit=True, shots=sh), sort_keys=False))
    cmd = command(name, w, m, x, y, z, yaw, 'debug.screenshot_tour_path', t)
    r = subprocess.run(cmd, cwd=repo, env=dict(os.environ, SDL_AUDIODRIVER='dummy', OPENYAMM_START_MINIMIZED='1'), stdout=(f / 'render.log').open('w'), stderr=subprocess.STDOUT); print(name, r.returncode, sorted(q.name for q in f.glob('*.png')))
def fight():
    """fight: tier A walks up and strikes (a picture every .07 s), tier B lies dead beside the party -> review/claude/game/fight"""
    f = OUT / 'fight'; f.mkdir(parents=True, exist_ok=True); [q.unlink() for q in f.glob('*.png')]; spawn = lambda k, x, y, h: f'lua local c=evt.SummonMonstersById{{monster={k},count=1,radius=0,x={x},y={y},z=81,yawDegrees=0,hostile={h}}} assert(c==1)'
    st = [dict(wait=4), dict(console='render hud off'), dict(console='render grass off'), dict(wait=.3), dict(console=spawn(32, -330, -4610, 'false')), dict(wait=.4), dict(console='actor damage last 99999')]
    for k in range(8): st += [dict(capture=f'death_{k:02d}'), dict(wait=.2)]
    st += [dict(wait=1.5), dict(capture='corpse'), dict(console=spawn(31, -640, -4800, 'true')), dict(wait=.5)]
    for k in range(56): st += [dict(capture=f'fight_{k:02d}'), dict(wait=.07)]
    t = f / 'tour.yml'; t.write_text(yaml.safe_dump(dict(output_dir=str(f), exit=True, steps=st), sort_keys=False)); cmd = command('fight', 'mm8', 'out02.odm', 0, -4800, 81, math.pi, 'debug.menu_input_tour_path', t); cmd[cmd.index('--pitch-degrees') + 1] = '-12'
    r = subprocess.run(cmd + ['--set', 'video.keep_corpses=true'], cwd=repo, env=dict(os.environ, SDL_AUDIODRIVER='dummy', OPENYAMM_START_MINIMIZED='1'), stdout=(f / 'render.log').open('w'), stderr=subprocess.STDOUT); print('fight', r.returncode, len(list(f.glob('*.png'))))
def levels():
    """levels: green ogre by day, front and back, at the three distances where the level changes; each distance with the nearer and the farther level forced, and probes with the game's own choice -> review/claude/game/levels, plan.json"""
    import json; import numpy as np; sys.path[:0] = [str(P / 'scripts/lod')]; from texren import Tex
    g = Tex(P / 'ready/mm8_m440.glb', 'm440_a'); M = g.at('Standing', 0.); A = np.array([M[k] for k in g.names]) @ g.ib; lo, hi = np.full(3, 9e9), np.full(3, -9e9)
    for j in np.unique(g.b.j[g.b.w > 0]):          # the engine's bounds: one box per bone, turned with the bone
        v = g.b.v[((g.b.j == j) & (g.b.w > 0)).any(1)]; c = np.array([[(v.min(0), v.max(0))[i >> a & 1][a] for a in range(3)] for i in range(8)]); q = c @ A[j][:3, :3].T + A[j][:3, 3]; lo, hi = np.minimum(lo, q.min(0)), np.maximum(hi, q.max(0))
    S = 154.31227443749754; dia = float(np.linalg.norm(hi - lo) * S); mid = float((hi + lo)[1] / 2 * S); focal = 450 / math.tan(math.radians(30)); eye = 176; f = OUT / 'levels'; f.mkdir(parents=True, exist_ok=True); [q.unlink() for q in f.glob('*.png')]
    X, Y, Z = -20224, -8960, 192; spawn = lambda x, a: [f'lua local c=evt.SummonMonstersById{{monster=31,count=1,radius=0,x={x},y={Y},z={Z},yawDegrees={a},hostile=false}} assert(c==1)', 'actor immobile last on']; sh, plan = [], []; c = ['render hud off', 'render grass off'] + spawn(X + 115, 90) + spawn(X - 115, 270)
    def shot(name, px, lod): r = focal * dia / px + dia / 2; d = math.sqrt(max(r * r - (mid - eye) ** 2, 1)); sh.append(dict(name=name, commands=(c if not sh else []) + [f'render lod {lod}'], position=[X, round(Y + d), Z], yaw=-math.pi / 2, pitch=-math.atan((eye - 110) / d), settle_seconds=3 if len(sh) == 0 else .8)); plan.append(dict(name=name, px=px, distance=round(d), lod=lod))
    for i, T in enumerate((500, 200, 80)):
        for k in (1.0, .94, .86, .80): shot(f'L{i}{i + 1}_{round(k * 100):03d}_auto', T * k, -1)
        for k in (.94, .86, .80):
            for l in (i, i + 1): shot(f'L{i}{i + 1}_{round(k * 100):03d}_lod{l}', T * k, l)
        shot(f'L{i}{i + 1}_reset', T * .80, -1)
    (f / 'plan.json').write_text(json.dumps(dict(diameter=dia, focal=focal, shots=plan), indent=1)); t = f / 'tour.yml'; t.write_text(yaml.safe_dump(dict(output_dir=str(f), settle_seconds=.8, exit=True, shots=sh), sort_keys=False)); cmd = command('levels', 'mm8', 'out03.odm', X, Y + 700, Z, -math.pi / 2, 'debug.screenshot_tour_path', t); cmd[cmd.index('--seconds') + 1] = '170'
    r = subprocess.run(cmd, cwd=repo, env=dict(os.environ, SDL_AUDIODRIVER='dummy', OPENYAMM_START_MINIMIZED='1'), stdout=(f / 'render.log').open('w'), stderr=subprocess.STDOUT); print('levels', r.returncode, len(list(f.glob('*.png'))), 'of', len(sh), 'diameter', round(dia), [(q['name'], q['distance']) for q in plan if q['name'].endswith('auto')])
if sys.argv[1] == 'cook': cook()
else: [fight() if n == 'fight' else levels() if n == 'levels' else shoot(n) for n in sys.argv[2:]]
