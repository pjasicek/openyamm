"""film.py <config.json> <tag> [lods=0,1,2,3] [tiers=0] [ground] [poses=...] <label=body.glb[+weapon.glb]> ...
Old and new in the game, level forced (`render lod`), as debug models with the real clips held on one frame: front, side and back beside each other, every candidate in turn at exactly the same place, at the LARGEST size
at which the game shows that level (engine/render/ModelLod.h; Dead at the size of a frozen corpse). Default: terrain, sky and grass off, so the outline is exact; `ground` keeps the world. One run films everything.
-> work/reduce/film/<tag>/<label>_T<tier>_L<lod>_<pose>.png and film.json (boxes of the figures). Installs nothing."""
import json, math, os, subprocess, sys
from pathlib import Path
import numpy as np, yaml
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb
R = Path('/home/pjasicek/github/OpenYAMM'); cfg = json.loads(Path(sys.argv[1]).read_text()); P = R / 'level_generation/creatures' / cfg['project']; W = P / 'work/reduce'; tag = sys.argv[2]
opt = dict(a.split('=', 1) for a in sys.argv[3:] if a.split('=')[0] in ('lods', 'tiers', 'poses', 'close')); LODS = [int(x) for x in opt.get('lods', '0,1,2,3').split(',')]; TIERS = [int(x) for x in opt.get('tiers', '0').split(',')]
ground = 'ground' in sys.argv[3:]; cand = [a.split('=', 1) for a in sys.argv[3:] if '=' in a and a.split('=')[0] not in ('lods', 'tiers', 'poses', 'close')]
POSES = [p for p in cfg['poses'] if 'poses' not in opt or p[0] in opt['poses'].split(',')]
SIZE = {0: (float(opt.get('close', cfg.get('close', 760))), 1100 if 'close' not in opt else float(opt['close'])), 1: (550, 825), 2: (220, 330), 3: (88, 132)}; FOCAL = 450 / math.tan(math.radians(cfg.get('fov', 60)) / 2); S = cfg['scale']
MAP, x0, y0, z0, deg = '7out01.odm', 12552.0, 900.0, 193.0, float(cfg.get("yaw", 270)); yaw = math.radians(deg); EYE = z0 + 176
out = W / 'film' / tag; out.mkdir(parents=True, exist_ok=True); mnt = out / 'mount'; M = f'worlds/{cfg["world"]}/models'; os.environ['TMPDIR'] = str(P / 'work/tmp'); (P / 'work/tmp').mkdir(exist_ok=True)
names = []
for label, spec in cand:
    a = spec.split('+'); d, B = glb.load(a[0])
    if len(a) > 1: d, B = glb.hang(d, B, *glb.load(a[1]), cfg['weapon_node'])
    for k in TIERS: n = f'rd_{tag}_{label}_t{k}'.lower(); glb.save(mnt / 'source' / M / f'{n}.glb', glb.tier(d, k), B); names.append((label, k, n))
(mnt / 'cooked').mkdir(exist_ok=True)
H = str(P / '../opus_wave/heavy3.sh')
r = subprocess.run([H, '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(mnt / 'source'), '--output', str(mnt / 'cooked'), '--only', f'{M}/rd_{tag.lower()}_*.glb'], capture_output=True, text=True)
if r.returncode: sys.exit(r.stdout[-1500:] + r.stderr[-1500:])
d, B = glb.load(cand[0][1].split('+')[0]); held = glb.load(cand[0][1].split('+')[1]) if '+' in cand[0][1] else None; body = next(m for m in d['meshes'] if 'openyamm_lods' in m.get('extras', {})); wn = next((i for i, x in enumerate(d['nodes']) if x.get('name') == cfg.get('weapon_node')), None)
say = lambda *s: {'console': '\n'.join(s)}; steps = [{'wait': 2}, say('actor kill 100000'), {'wait': 6}, say('render hud off', 'render freeze on', *([] if ground else [f'render {k} off' for k in ('terrain', 'bmodels', 'sky', 'water', 'grass', 'foliage', 'deco_models', 'deco_sprites')]))]; boxes = []; warm = 1.5
for lod in LODS:
    for name, clip, t in POSES:
        po = glb.Pose(d, B, clip, t); X = np.concatenate([glb.skin(d, B, p, po) for p in body['primitives']]) * S; size = SIZE[lod][clip == 'Dead']; diam = float(np.linalg.norm(np.ptp(X, axis=0))); dist = size and FOCAL * diam / size + diam / 2; mid = (X.min(0) + X.max(0)) / 2; Y = X
        if held is not None: m = po.M[wn]; Y = np.r_[X, (np.concatenate([glb.acc(*held, p['attributes']['POSITION']) for p in held[0]['meshes'][0]['primitives']]) @ m[:3, :3].T + m[:3, 3]) * S]
        turns = [math.radians(a) for a in (0, 90, 180)]; V = [np.c_[Y[:, 0] * math.cos(a) + Y[:, 2] * math.sin(a), Y[:, 1], -Y[:, 0] * math.sin(a) + Y[:, 2] * math.cos(a)] for a in turns]      # x to the right of the picture, as a first guess; the boxes are widened below
        half = [float(np.abs(v[:, 0]).max()) for v in V]; gap = .06 * diam; cx = [-(half[0] + 2 * half[1] / 2 + gap) - 0, 0, half[1] + half[2] + gap]; cx[0] = -(half[1] + half[0] + gap)
        groups = [(0, 1, 2)] if lod or clip == 'Dead' and False else [(0,), (1,), (2,)]
        for g in groups:
            z = EYE - float(mid[1]) if not ground else z0; lines = []; pos = {k: (cx[k] if len(g) > 1 else 0.) for k in g}
            for j, (label, tr, n) in enumerate(names):
                for q, k in enumerate(g):
                    x = x0 + math.cos(yaw) * dist + math.sin(yaw) * pos[k]; y = y0 + math.sin(yaw) * dist - math.cos(yaw) * pos[k]; i = j * len(g) + q
                    lines += [f'model spawn {M}/{n}.glb {x:.2f} {y:.2f} {z:.2f} {S} {yaw + math.pi / 2 + turns[k]:.5f}', f'model play {i} {clip}', f'model scrub {i} {t}', f'model pause {i}', f'model visible {i} off']
            steps += [say('model stop all', f'render lod {lod}', *lines), {'wait': warm}]; warm = .1
            for j, (label, tr, n) in enumerate(names):
                on = [f'model visible {j * len(g) + q} on' for q in range(len(g))]; off = [f'model visible {i} off' for i in range((j - 1) * len(g), j * len(g))] if j else []
                for up in (0, 1) if 'up' in sys.argv[3:] and lod else (0,):      # up: the level above, at the size where this one takes over
                    shot = f'{label}{"^" * up}_T{tr}_L{lod}_{name}' + ('' if len(g) > 1 else '_' + 'fsb'[g[0]])
                    steps += [say(*([] if up else off + on), f'render lod {lod - up}'), {'capture': shot}]
                    boxes.append(dict(shot=shot, label=label + '^' * up, tier=tr, lod=lod, pose=name, view=''.join('fsb'[k] for k in g), size=size, diam=diam, dist=dist, place=[pos[k] * FOCAL / dist + 800 for k in g], half=[half[k] * FOCAL / dist for k in g]))
(out / 'film.json').write_text(json.dumps(boxes, indent=0)); (out / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=steps), sort_keys=False, width=100000))
secs = sum(s.get('wait', .4) for s in steps) + 60
cmd = [H, '6', str(R / 'tools/run_game.sh'), '--isolated', f'rd_{cfg["project"]}_{tag}'[:60], '--world', cfg['world'], '--map', MAP, '--position', str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--extra-mount', str(mnt / 'cooked'), '--warmup', '2', '--seconds', str(round(secs))]
for k, v in dict(cfg.get('settings', {}), **{'video.vsync': 'true', 'video.shadows': 'true', **({'video.model_shadow_quality': '3'} if ground else {}), 'video.window_mode': 'windowed', 'video.resolution': '1600x900', 'video.field_of_view': cfg.get('fov', 60), 'debug.immortal': 'true', 'debug.menu_input_tour_path': str(out / 'tour.yml')}).items(): cmd += ['--set', f'{k}={v}']
with (out / 'render.log').open('w') as s: r = subprocess.run(['timeout', '900'] + cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=s, stderr=s)
L = next((l[14:].strip() for l in (out / 'render.log').read_text().splitlines() if l.startswith('Isolated run: ')), ''); bad = [l for l in Path(L, 'game.log').read_text(errors='replace').splitlines() if 'load failed' in l]; print('\n'.join(sorted(set(bad))[:4])); print('exit', r.returncode, len(list(out.glob('*.png'))), 'pictures of', len(boxes), out)
