#!/usr/bin/env python3
"""film.py: the shared one of the first reduction round, any gear file may be exchanged.
film.py <config.json> <run> --lod N [--size px] [--corpse px] name=body.glb[+weapon.glb][@level] ...: frozen poses of several builds of one creature in the game, one level forced, from the same camera.

Every build gets a copy whose clips hold one pose each (glb.py freeze), cooked into an own mount with an own actors.yml that binds borrowed monster ids to it; per shot three bodies (front, side, back) stand
on the same spot, all others are far away. Two passes: the world as it is (N-pose.png), and the body alone on the bare background without shadows (the outline and the numbers come from there).
$FILM_SPOT=map,x,y,z,degrees films elsewhere (ground shadows: 7out01.odm,11300,3300,97,270 with $FILM_DO="render grass off"; at the landing the bodies hang above the ground). The camera distance follows ModelLod.h: size = focal * diameter / (distance - diameter / 2), diameter of the posed joint boxes. --lod -1 lets the game choose. Output: <project>/work/reduce/film/<run>/, shots.json."""
import argparse, copy, hashlib, json, math, os, shutil, subprocess, sys
from pathlib import Path
import numpy as np, yaml
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'mm7_m170_opus/scripts/reduce')); from glb import Glb
R = Path(__file__).resolve().parents[5]; W = R / 'level_generation/creatures/opus_wave'
def borrowed():      # monsters of the MM8 rows, a few hundred: (descriptor, id)
    t = {c[2].strip(): int(c[0]) for l in (R / 'assets_dev/engine/data_tables/monster_data.txt').read_text(encoding='latin1').splitlines() if len(c := l.split('\t')) > 9 and c[0].isdigit()}
    y = yaml.load((R / 'assets_dev/worlds/mm8/models/actors.yml').read_text(), Loader=yaml.CSafeLoader)['actors']; return [(x['descriptor'], t[x['descriptor']]) for x in y if x['descriptor'] in t and 'Pirate' not in x['descriptor'] and 'Wimpy' not in x['descriptor']]
IDS = borrowed()
p = argparse.ArgumentParser(); p.add_argument('config', type=Path); p.add_argument('run'); p.add_argument('--lod', type=int, required=True); p.add_argument('--size', type=float); p.add_argument('--corpse', type=float); p.add_argument('--poses'); p.add_argument('--single', action='store_true'); p.add_argument('--target', type=float, default=None, help='aim at this height (metres) instead of the middle'); p.add_argument('--tiers', type=int, default=1); p.add_argument('--shadowtest', action='store_true'); p.add_argument('--keep', action='store_true'); p.add_argument('builds', nargs='+'); a = p.parse_args()
cfg = json.loads(a.config.read_text()); P = Path(cfg['project']); out = P / 'work/reduce/film' / a.run; shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True); mount = out / 'mount'; M = f"worlds/{cfg['world']}/models"; tmp = P / 'work/tmp'; tmp.mkdir(exist_ok=True); os.environ['TMPDIR'] = str(tmp)
size = a.size or {0: 900, 1: 550, 2: 220, 3: 88, -1: 220}[a.lod]; corpse = a.corpse or {0: 900, 1: 825, 2: 330, 3: 132, -1: 330}[a.lod]
poses = [x for x in cfg['poses'] if not a.poses or x[0] in a.poses.split(',')]; tiers = cfg['skins'] if a.tiers else cfg['skins'][:1]
cells = [(x, 0) for x in poses] + [(poses[0], k) for k in range(1, len(tiers))]
actors = yaml.load((R / 'assets_dev' / M / 'actors.yml').read_text(), Loader=yaml.CSafeLoader); base = next(x for x in actors['actors'] if x['descriptor'] == cfg['descriptor']); rows = []; todo = []; plan = []; ids = iter(IDS); bounds = {}; seen = {}
(mount / M).mkdir(parents=True); src = out / 'source' / M; src.mkdir(parents=True)
for b in a.builds:
    name, files = b.split('=', 1); files, _, lod = files.partition('@'); lod = int(lod) if lod else a.lod
    if files in seen and not name.startswith('again'): plan += [dict(q, build=name, lod=lod) for q in plan if q['build'] == seen[files]]; continue
    seen.setdefault(files, name); files = files.split('+'); g = Glb(files[0]); node = next(x for x in g.d['nodes'] if x.get('name') == cfg['node'] and 'mesh' in x); m = g.mesh(node['mesh'])
    for x in poses:
        if x[0] not in bounds: lo, hi = g.box(m, g.local(x[1], x[2]), node['skin']); s = cfg['scale']; bounds[x[0]] = dict(d=float(np.linalg.norm(hi - lo) * s), mid=float((lo[1] + hi[1]) / 2 * s), off=[float((lo[0] + hi[0]) / 2 * s), float((lo[2] + hi[2]) / 2 * s)], wide=float(max(hi[0] - lo[0], hi[2] - lo[2]) * s))
    g.freeze([('Z_' + x[0], x[1], x[2]) for x in poses]); g.save(src / f'r_{name}.glb'); todo.append(f'{M}/r_{name}.glb'); att = copy.deepcopy(base.get('attachments'))
    for w in files[1:]:      # name.glb of the gear says which attachment it replaces: *crossbow*, *bolt*, *quiver*
        k = next(k for k in ('crossbow', 'bolt', 'quiver') if k in Path(w).name); shutil.copy(w, src / f'r_{name}_{k}.glb'); todo.append(f'{M}/r_{name}_{k}.glb'); next(x for x in att if x['model'].endswith(f'_{k}.glb'))['model'] = f'{M}/r_{name}_{k}.glb'
    for c, (x, t) in enumerate(cells):
        d, i = next(ids); r = copy.deepcopy(base); z = 'Z_' + x[0]; r.pop('scale_reference', None); r.update(descriptor=d, model=f'{M}/r_{name}.glb', skin=tiers[t], scale=cfg['scale'], clips={k: z for k in base['clips']}, animation={k: v for k, v in base['animation'].items() if k == 'sockets'} | dict(cast=z, run=z, stride_length=1.0, run_stride_length=1.0))
        if att: r['attachments'] = att
        rows.append(r); plan.append(dict(build=name, pose=x[0], tier=t, id=i, lod=lod))
mine = {r['descriptor'] for r in rows}; actors['actors'] = [x for x in actors['actors'] if x['descriptor'] not in mine] + rows; (mount / M / 'actors.yml').write_text(yaml.dump(actors, sort_keys=False, Dumper=yaml.CSafeDumper))
for f in [f'{M}/r_*.glb']:
    q = subprocess.run([str(W / 'heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(out / 'source'), '--output', str(mount), '--only', f], capture_output=True, text=True)
    if q.returncode: sys.exit(q.stdout[-1500:] + q.stderr[-1500:])
map_file, x0, y0, z0, deg = os.environ['FILM_SPOT'].split(',') if 'FILM_SPOT' in os.environ else cfg.get('spot', ['7out01.odm', 12552.0, 900.0, 193.0, 90.0]); x0, y0, z0, deg = map(float, (x0, y0, z0, deg)); yaw = math.radians(deg); eye = 176.; focal = 450 / math.tan(math.radians(30)); FAR = 30000
ahead = lambda f, s=0.: (x0 + math.cos(yaw) * f - math.sin(yaw) * s, y0 + math.sin(yaw) * f + math.cos(yaw) * s); face = round((deg + 180) % 360)
shots = []; setup = ['render hud off', 'render freeze on', f'render lod {a.lod}'] + [x for x in os.environ.get('FILM_DO', '').split(';') if x]
for q in {q['id']: q for q in plan}.values():
    for v, turn in enumerate((0, 90, 180)): X, Y = ahead(200 + 40 * v, -FAR); setup += [f"lua local c=evt.SummonMonstersById{{monster={q['id']},count=1,radius=0,x={round(x0)},y={round(y0) + 500},z={z0:g},yawDegrees={(face + turn) % 360},hostile=false}} assert(c==1)", 'actor immobile last on']
def place(lst):      # positions of the three bodies of one monster id, everybody else of ours far away
    s = ' '.join(f'if m=={i} then k=k+1 local q=({{{",".join("{%.2f,%.2f}" % xy for xy in at)}}})[k] if q then evt.SetMapActorPosition(i,q[1],q[2],{z0:g}) end end' for i, at in lst); 
    return f'lua local k=0 for i=0,900 do local m=evt.GetMapActorMonsterId(i) if not m then break end evt.SetMapActorPosition(i,{x0 - 9000 * math.cos(yaw):.0f},{y0 - 9000 * math.sin(yaw):.0f},{z0:g}) {s} end'
BARE = ['terrain', 'bmodels', 'sky', 'water', 'grass', 'deco_models', 'deco_sprites', 'effects', 'foliage', 'shadows']
info = []
for bare in (0, 1):
    for q in plan:
        b = bounds[q['pose']]; px = corpse if q['pose'] == 'Dead' else size; D = float(os.environ.get('FILM_DIST', 0)) or b['d'] * (focal / px + .5); aim = b['mid'] if a.target is None else a.target * cfg['scale']; hor = math.sqrt(max(D * D - (eye - aim) ** 2, 1)); step = (b['wide'] + 25) if q['pose'].startswith('D') else b['wide'] * .9 + 15; three = not a.single and 3 * step * focal / hor < 1580
        for v in ([None] if three else range(3)):
            at = [ahead(hor, (1 - k) * step) for k in range(3)] if three else [ahead(hor) if k == v else ahead(-9000) for k in range(3)]; n = f"{q['build']}-{q['pose']}{'ABC'[q['tier']] if q['tier'] else ''}{'' if three else '_' + 'fsb'[v]}"
            shots.append(dict(name=n.replace('.', '_') + ('_x' if bare else ''), commands=(setup if not shots else []) + ([f'render {x} off' for x in BARE] if bare and not any(i['bare'] for i in info) else []) + [f"render lod {q['lod']}", place([(q['id'], at)])], position=[round(x0, 2), round(y0, 2), z0], yaw=yaw, pitch=-math.atan2(eye - aim, hor), settle_seconds=4.0 if not shots else .45, **({'time': os.environ.get('FILM_TIME', '10:00')} if not shots else {})))
            info.append(dict(bare=bare, view=None if three else 'fsb'[v], px=px, dist=D, step=step * focal / hor, wide=b['wide'] * focal / hor, eye=[focal, hor, eye - aim, b['mid'], b['d']], **q))
tour = out / 'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(out), settle_seconds=.45, exit=True, shots=shots), sort_keys=False, width=100000)); (out / 'shots.json').write_text(json.dumps([dict(file=f'{k + 1:02d}-{s["name"]}.png', **i) for k, (s, i) in enumerate(zip(shots, info))], indent=1))
cmd = [str(W / 'heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f"red-{cfg['stem']}-{a.run}", '--world', cfg['world'], '--map', map_file, '--position', str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', os.environ.get('FILM_PITCH', '0'), '--extra-mount', str(mount), '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={tour}', '--set', 'video.vsync=true', '--set', 'video.shadows=true', *[y for s in filter(None, os.environ.get('FILM_SET', '').split(',')) for y in ('--set', s)], '--warmup', '2', '--seconds', str(max(90, len(shots) * 2))]
with (out / 'run.log').open('w') as f: r = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=f, stderr=f)
import re; q = re.search(r'^Isolated run: (.+)$', (out / 'run.log').read_text(), re.M)
if q and (Path(q[1]) / 'game.log').exists(): shutil.copy2(Path(q[1]) / 'game.log', out / 'game.log'); [print(l[:300]) for l in (out / 'game.log').read_text(errors='replace').splitlines() if re.search(r'load failed|Usage|Lua error|assertion', l, re.I)][:10]
n = len(list(out.glob('*.png'))); print(a.run, 'exit', r.returncode, n, 'of', len(shots), 'pictures', {k: round(v['d']) for k, v in bounds.items()})
if q and not a.keep and Path(q[1]).is_relative_to(tmp): shutil.rmtree(q[1], ignore_errors=True)
shutil.rmtree(out / 'source', ignore_errors=True); sys.exit(0 if n == len(shots) else 1)
