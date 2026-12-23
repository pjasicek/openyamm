"""film.py <model> <tag> <lods, 3 or 0,1,2,3> <variant=glb> ... [--poses stand,walk,run,attack,death,dead] [--tiers] [--shadow] [--px 550]: old and new LODs in the game, in the same frozen frames from the same camera, the
level forced and the figure at the largest size at which the game shows that level (REDUCTION_BRIEF.md). One game run films every variant: each variant is a test copy of the model with one-pose
clips, each pair of variant and pose is bound to a monster row of the test mount, the tour puts one figure after the other on the same spot, time stopped. Shots front, side, back
and the empty place -> <project>/work/reduce/film/<tag>/. Installs nothing. metric.py measures the pictures, sheet.py lays them out."""
import argparse, json, math, os, re, shutil, struct, subprocess, sys; from pathlib import Path; import numpy as np, yaml
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb as G; from config import CFG
R = Path('/home/pjasicek/github/OpenYAMM'); O = R / 'level_generation/creatures/opus_wave'; M = 'worlds/mm8/models'; X0, Y0, Z0, YAW = 0., -4400., 81., math.pi; SPOT = 520; FOCAL = 450 / math.tan(math.radians(30)); EYE = 160
# --close: what the player sees from an arm's length: pose, turn of the figure in degrees, height as share of the body, sideways as share of the body, distance in units
CLOSE = dict(face=('stand', 0, .92, 0, 80), face34=('stand', 40, .92, 0, 80), hairside=('stand', 90, .92, 0, 80), hair=('stand', 180, .92, 0, 80), shoulders=('stand', 0, .8, 0, 95), back=('stand', 180, .76, 0, 100), belt=('stand', 0, .6, 0, 85), beltback=('stand', 180, .58, 0, 85), handR=('stand', 0, .47, -.17, 85), handL=('stand', 0, .6, .15, 85), legs=('stand', 60, .35, 0, 100), boots=('stand', 20, .12, 0, 110), attackfront=('attack', 0, .85, 0, 130), attackside=('attack', 90, .8, 0, 130), attackback=('attack', 180, .8, 0, 130), run=('run', 90, .4, 0, 130), dead=('dead', 90, .08, 0, 140))
a = argparse.ArgumentParser(); a.add_argument('--close', action='store_true'); a.add_argument('--quality', default='2'); a.add_argument('model'); a.add_argument('tag'); a.add_argument('lods'); a.add_argument('v', nargs='+'); a.add_argument('--poses'); a.add_argument('--tiers', action='store_true'); a.add_argument('--shadow', action='store_true'); a.add_argument('--px', type=float); a.add_argument('--above', help='variants filmed also at the level above, at the size of this one: how much the switch shows'); a.add_argument('--views', default='front,side,back'); a = a.parse_args()
c = CFG[a.model]; P = R / f'level_generation/creatures/{a.model}_opus'; D = P / 'work/reduce/film' / a.tag; shutil.rmtree(D, ignore_errors=True); os.environ['TMPDIR'] = str(P / 'work/tmp'); [(D / k / M).mkdir(parents=True) for k in ('source', 'cooked')]; (D / 'shots').mkdir()
poses = {k: v for k, v in c['poses'].items() if not a.poses or k in a.poses.split(',')}; V = dict(x.split('=', 1) for x in a.v); size = {}
for v, path in V.items():
    g = G.Glb(path)
    for k, (clip, sec) in poses.items(): size[k] = g.freeze(clip, sec, 'Fz_' + k) * c['scale']
    if a.shadow and '@' in v: g.only_shadow(int(v.split('@')[1]))
    g.save(D / 'source' / M / f'zz_{v.replace("@", "_")}.glb')
subprocess.run([str(O / 'heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(D / 'source'), '--output', str(D / 'cooked')], check=True, stdout=subprocess.DEVNULL)
live = (R / 'assets_dev' / M / 'actors.yml').read_text(); parts = re.split(r'(?m)^(?=- descriptor: )', live); at = {re.match(r'- descriptor: (.*)\n', p)[1].strip(): i for i, p in enumerate(parts) if p.startswith('- desc')}; base = yaml.safe_load(parts[at[c['row']]])[0]; base['animation'].pop('look', None); base['animation'].pop('events', None); base.pop('scale_reference', None)
hosts = []
for l in (R / 'assets_dev/engine/data_tables/monster_data.txt').read_text(encoding='latin1').splitlines():
    w = l.split('\t')
    if len(w) > 9 and w[0].isdigit() and int(w[0]) <= 198 and w[9] == 'N' and w[2].strip() in at: hosts.append((int(w[0]), w[2].strip()))
row = {}; need = [(v, k, c['skins'][0]) for v in V for k in poses] + ([(v, 'stand', s) for v in V for s in c['skins'][1:]] if a.tiers else [])
assert len(need) <= len(hosts), (len(need), len(hosts))
for (v, k, s), (i, name) in zip(need, hosts):
    e = dict(base, descriptor=name, model=f'{M}/zz_{v.replace("@", "_")}.glb', skin=s, clips={x: 'Fz_' + k for x in base['clips']}, animation=dict(base['animation'], run='Fz_' + k, cast='Fz_' + k)); parts[at[name]] = yaml.safe_dump([e], sort_keys=False); row[v, k, s] = i
(D / 'cooked' / M / 'actors.yml').write_text(''.join(parts)); yaml.safe_load(''.join(parts))
sx, sy = X0 + math.cos(YAW) * SPOT, Y0 + math.sin(YAW) * SPOT; shots = []; info = []; AWAY = lambda: f'lua for i={max(261, 257 + len(info))},{260 + len(info)} do evt.SetMapActorPosition(i,9000,-9000,300) end'      # every summoned one gets the next number from 261 on
def shot(name, px, k, cmd):
    d = FOCAL * size[k] / px + size[k] / 2; h = c['mid'].get(k, 100); dh = math.sqrt(max(d * d - (EYE - h) ** 2, 1)); shots.append(dict(name=name, commands=cmd, position=[round(sx - math.cos(YAW) * dh, 2), round(sy - math.sin(YAW) * dh, 2), Z0], yaw=YAW, pitch=-math.atan2(EYE - h, dh), settle_seconds=.25))
for l in a.lods.split(','):
    for k in poses:
        px = a.px or {'0': 900, '1': 550, '2': 220, '3': 88}[l] * (1.5 if k == 'dead' and l != '0' else 1); shot(f'L{l}_{k}_empty', px, k, [AWAY(), f'render lod {l}'])
        for v, k_, s in row:
            if k_ != k: continue
            for view, l_ in [(w, l) for w in a.views.split(',')] + ([(w, str(int(l) - 1)) for w in a.views.split(',')] if v in (a.above or '').split(',') and l != '0' and s == c['skins'][0] else []):
                yaw = round(math.degrees(YAW) + 180 + dict(front=0, side=90, back=180, front34=35)[view]) % 360
                shot(f'L{l}_{k}_{v}{"-up" if l_ != l else ""}_{s}_{view}', px, k, [AWAY(), f'render lod {l_}', f'lua local c=evt.SummonMonstersById{{monster={row[v, k_, s]},count=1,radius=0,x={sx:g},y={sy:g},z={Z0:g},yawDegrees={yaw},hostile=false}} assert(c==1)', 'actor immobile last on']); info.append(dict(shot=len(shots) - 1, lod=int(l), pose=k, variant=v + ('-up' if l_ != l else ''), skin=s, view=view, px=px))
if a.close:
    shots, info = [], []; H = c.get('height', 210)
    for n, (k, turn, hh, side, dist) in CLOSE.items():
        for v in V:
            i = len(shots); dh = max(math.sqrt(max(dist ** 2 - (EYE - hh * H) ** 2, 0)), 55); shots.append(dict(name=f'L0_{n}_{v}', commands=[AWAY(), 'render lod 0', f'lua local c=evt.SummonMonstersById{{monster={row[v, k, c["skins"][0]]},count=1,radius=0,x={sx:g},y={sy:g},z={Z0:g},yawDegrees={round(math.degrees(YAW) + 180 + turn) % 360},hostile=false}} assert(c==1)', 'actor immobile last on'], position=[round(sx - math.cos(YAW) * dh, 2), round(sy - math.sin(YAW) * dh + side * H, 2), Z0], yaw=YAW, pitch=-math.atan2(EYE - hh * H, dh), settle_seconds=.25)); info.append(dict(shot=i, lod=0, pose=k, variant=v, skin=c['skins'][0], view=n, px=0))
shots[0]['commands'] = ['render hud off', 'render grass off', 'render sky off', 'render water off', 'render deco_models off', 'render freeze on', f'render shadows {"on" if a.shadow else "off"}'] + shots[0]['commands']; shots[0]['settle_seconds'] = 4.
for s in shots[1:4]: s['settle_seconds'] = 2.
(D / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(D / 'shots'), settle_seconds=.35, exit=True, shots=shots), sort_keys=False)); (D / 'info.json').write_text(json.dumps(dict(model=a.model, sizes=size, info=info, shots=[s['name'] for s in shots]), indent=1))
cmd = [str(O / 'heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'reduce-{a.model}-{a.tag}', '--world', 'mm8', '--map', 'out02.odm', '--position', str(X0), str(Y0), str(Z0), '--yaw-radians', str(YAW), '--pitch-degrees', '0', '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={D}/tour.yml', '--warmup', '2',
       '--seconds', str(60 + int(len(shots) * 1.2)), '--extra-mount', str(D / 'cooked'), '--set', 'video.vsync=true', *(['--set', 'video.shadows=true', '--set', f'video.model_shadow_quality={a.quality}'] if a.shadow else [])]
for _ in range(3):
    with (D / 'render.log').open('w') as s: r = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=s, stderr=s)
    n = len(list((D / 'shots').glob('*.png')))
    if n >= len(shots): break
m = re.search(r'^Isolated run: (.+)$', (D / 'render.log').read_text(), re.M); bad = set(x[:200] for x in (Path(m[1]) / 'game.log').read_text(errors='replace').splitlines() if re.search('model load failed|screenshot tour shot|refused|assertion|Lua error', x)); [print('GAME', x) for x in bad]; n = 0 if bad else n; shutil.rmtree(m[1]) if n >= len(shots) else print('log kept', m[1])
print(a.tag, 'exit', r.returncode, n, 'of', len(shots), 'pictures', {k: round(v) for k, v in size.items()}); sys.exit(n < len(shots))
