"""game.py <run> [--spot dark] [--ids 325,322,326] [--clip Attack] [--turn a,b,c] [--sprites] [--old]: isolated game run (minimized, silent, VSync on, HUD off) with the candidate mounted over the private copy of the assets
(scripts/private_game.sh). close, near and mid, or a film of one clip. Pictures: work/film/<run>/. Only through lane_e.sh local."""
import argparse, math, os, re, shutil, subprocess, sys, yaml
from pathlib import Path
P = Path(__file__).resolve().parents[3]; PRIV = P / 'work/private_game'; CAND = P / 'work/cand/cooked'
SPOT = dict(day=('mm7', '7out01.odm', 12552., 900., 193., 90.), dark=('mm6', '6t5.blv', 0., -2135., 125., 90.))
a = argparse.ArgumentParser(); a.add_argument('run'); a.add_argument('--spot', default='day'); a.add_argument('--ids', default='325,322,326'); a.add_argument('--clip'); a.add_argument('--turn', default='0,0,0'); a.add_argument('--gap', type=float, default=110); a.add_argument('--sprites', action='store_true'); a.add_argument('--old', action='store_true'); a.add_argument('--hours', type=int); a.add_argument('--frames', type=int, default=12); a = a.parse_args()
world, mp, x0, y0, z0, deg = SPOT[a.spot]; yaw = math.radians(deg); ids = [int(i) for i in a.ids.split(',')]; turn = [float(t) for t in a.turn.split(',')] + [0] * 9; out = P / 'work/film' / a.run; out.mkdir(parents=True, exist_ok=True); [f.unlink() for f in out.glob('*.png')]
ahead = lambda d, s=0.: (x0 + math.cos(yaw) * d - math.sin(yaw) * s, y0 + math.sin(yaw) * d + math.cos(yaw) * s); n = len(ids); con = ['render hud off', 'render lod ' + os.environ.get('LOD', '0')] + (['render original_sprites x1'] if a.sprites else [])
for i, m in enumerate(ids): x, y = ahead(250, -(i - (n - 1) / 2) * a.gap); con += [f'lua local c=evt.SummonMonstersById{{monster={m},count=1,radius=0,x={x:.0f},y={y:.0f},z={z0:.0f},yawDegrees={(deg + 180 + turn[i]) % 360:.0f},hostile=false}} assert(c==1)', 'actor immobile last on']
if a.clip:
    con += [f'lua for i=1,160 do evt.PlayActorClip(i,[[{a.clip}]],true,true) end']; steps = [dict(wait=4), dict(console='\n'.join(con)), dict(wait=.6)]
    for i in range(a.frames): steps += [dict(wait=.1), dict(capture=f'clip_{i + 1:02d}')]
    tour, key = dict(output_dir=str(out), exit=True, steps=steps), 'debug.menu_input_tour_path'
else:
    shots = []
    for name, d, pitch in (('1_close', 125, -.24), ('2_near', 20, -.14), ('3_mid', -260, -.06)): x, y = ahead(d if d < 100 or n == 1 else 60); shots.append(dict(name=name, commands=con if not shots else [], position=[x, y, z0], yaw=yaw, pitch=pitch, settle_seconds=1.8 if not shots else .7))
    for i in range(n): x, y = ahead(140, -(i - (n - 1) / 2) * a.gap); shots.append(dict(name=f'4_face{i + 1}', commands=[], position=[x, y, z0], yaw=yaw, pitch=-.36, settle_seconds=.7))
    tour, key = dict(output_dir=str(out), exit=True, shots=shots), 'debug.screenshot_tour_path'
t = out / 'tour.yml'; t.write_text(yaml.safe_dump(tour, sort_keys=False)); x, y = ahead(0)
c = ['python3', '-B', str(PRIV / 'run_game.py'), '--binary', str(PRIV / 'openyamm'), '--assets', str(PRIV / 'assets'), '--settings', str(PRIV / 'settings.ini'), 'm302-' + a.run, '--world', world, '--map', mp, '--position', str(x), str(y), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-12', '--set', 'debug.immortal=true', '--set', f'{key}={t}', '--warmup', '2', '--seconds', '90', '--set', 'video.vsync=true', '--set', 'video.resolution=1600x900', '--set', 'gameplay.combat_text=false']
if a.clip: c += ['--set', 'debug.time_scale=0.25']
if not a.old: c += ['--extra-mount', str(CAND)]
with (out / 'render.log').open('w') as f: r = subprocess.run(c, cwd=PRIV, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy', 'TMPDIR': str(P / 'work/tmp')}, stdout=f, stderr=f)
m = re.search(r'^Isolated run: (.+)$', (out / 'render.log').read_text(), re.M); g = Path(m[1]) / 'game.log' if m else None
if g and g.exists():
    shutil.copy2(g, out / 'game.log')
    for l in g.read_text(errors='replace').splitlines():
        if re.search(r'Lua event error|tour console.*(fail|error)|model.*(refus|fail|error)|\berror\b', l, re.I): print(l[:220])
print('exit', r.returncode, len(list(out.glob('*.png'))), 'pictures in', out)
