"""close.py <config.json> <tag> <shots.json> [shadow=3] [ground] <label=body.glb+weapon.glb> ...: close-ups in the game at LOD0, old and new from exactly the same place.
shots: [{"name", "at": node or [node, dx, dy, dz in metres], "turn": degrees (0 front, 90 side, 180 back), "px": pixels per 1.8 m of body, "clip", "t", "tier", "lod": colour level, "labels": only these files}]. The camera stands still; the model is moved so that `at` is in the middle of the picture.
-> work/reduce/film/<tag>/<label>_<name>.png and sheet <name>.png: old left, new right."""
import json, math, os, subprocess, sys; from pathlib import Path; import numpy as np, yaml; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); import glb
R = Path('/home/pjasicek/github/OpenYAMM'); cfg = json.loads(Path(sys.argv[1]).read_text()); P = R / 'level_generation/creatures' / cfg['project']; tag = sys.argv[2]; shots = json.loads(Path(sys.argv[3]).read_text()); ground = 'ground' in sys.argv; quality = next((a[7:] for a in sys.argv if a.startswith('shadow=')), '0')
cand = [a.split('=', 1) for a in sys.argv[4:] if '=' in a and not a.startswith('shadow=')]; S = cfg['scale']; FOCAL = 450 / math.tan(math.radians(60) / 2); MAP, x0, y0, z0, deg = '7out01.odm', 12552.0, 900.0, 193.0, float(cfg.get('yaw', 270)); yaw = math.radians(deg); EYE = z0 + 176
out = P / 'work/reduce/film' / tag; out.mkdir(parents=True, exist_ok=True); mnt = out / 'mount'; M = f'worlds/{cfg["world"]}/models'; os.environ['TMPDIR'] = str(P / 'work/tmp'); tiers = sorted({s.get('tier', 0) for s in shots}); names = {}
for l, spec in cand:
    a = spec.split('+'); d, B = glb.load(a[0]); d, B = glb.hang(d, B, *glb.load(a[1]), cfg['weapon_node']) if len(a) > 1 else (d, B)
    for k in tiers: names[l, k] = f'rd_{tag}_{l}_t{k}'.lower(); glb.save(mnt / 'source' / M / f'{names[l, k]}.glb', glb.tier(d, k), B)
(mnt / 'cooked').mkdir(exist_ok=True); H = str(P / '../opus_wave/heavy3.sh'); r = subprocess.run([H, '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(mnt / 'source'), '--output', str(mnt / 'cooked'), '--only', f'{M}/rd_{tag.lower()}_*.glb'], capture_output=True, text=True); assert not r.returncode, r.stderr[-1500:]
d, B = glb.load(cand[0][1].split('+')[0]); node = {n.get('name'): i for i, n in enumerate(d['nodes'])}; say = lambda *s: {'console': '\n'.join(s)}
steps = [{'wait': 2}, say('actor kill 100000'), {'wait': 6}, say('render hud off', 'render freeze on', *([] if ground else [f'render {k} off' for k in ('terrain', 'bmodels', 'sky', 'water', 'grass', 'foliage', 'deco_models', 'deco_sprites')])), say('render lod 0')]
for s in shots:
    po = glb.Pose(d, B, s.get('clip', 'Standing'), s.get('t', .65)); at = s['at'] if isinstance(s['at'], list) else [s['at'], 0, 0, 0]; p = (po.M[node[at[0]]][:3, 3] + np.array(at[1:], float)) * S; a = math.radians(s.get('turn', 0)); right = p[0] * math.cos(a) + p[2] * math.sin(a); near = -p[0] * math.sin(a) + p[2] * math.cos(a); dist = FOCAL * 1.8 * S / s['px'] + near      # near: how far the place stands towards the camera
    x = x0 + math.cos(yaw) * dist + math.sin(yaw) * -right; y = y0 + math.sin(yaw) * dist - math.cos(yaw) * -right; z = z0 if ground else EYE - p[1]; lines = ['model stop all']
    mine = [c for c in cand if c[0] in s.get('labels', [c[0]])]
    for i, (l, _) in enumerate(mine): lines += [f'model spawn {M}/{names[l, s.get("tier", 0)]}.glb {x:.2f} {y:.2f} {z:.2f} {S} {yaw + math.pi / 2 + a:.5f}', f'model play {i} {s.get("clip", "Standing")}', f'model scrub {i} {s.get("t", .65)}', f'model pause {i}', f'model visible {i} off']
    steps += [say(*lines), {'wait': .8}]
    for i, (l, _) in enumerate(mine): steps += [say(*([f'model visible {i - 1} off'] if i else []), f'model visible {i} on', f'render lod {s.get("lod", 0)}'), {'wait': .15}, {'capture': f'{l}_{s["name"]}'}]
(out / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=steps), sort_keys=False, width=100000)); secs = sum(s.get('wait', .4) for s in steps) + 60
cmd = [H, '6', str(R / 'tools/run_game.sh'), '--isolated', f'rd_{cfg["project"]}_{tag}'[:60], '--world', cfg['world'], '--map', MAP, '--position', str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--extra-mount', str(mnt / 'cooked'), '--warmup', '2', '--seconds', str(round(secs))]
for k, v in {'video.vsync': 'true', 'video.shadows': 'true', 'video.model_shadow_quality': quality, 'video.window_mode': 'windowed', 'video.resolution': '1600x900', 'video.field_of_view': 60, 'debug.immortal': 'true', 'debug.menu_input_tour_path': str(out / 'tour.yml')}.items(): cmd += ['--set', f'{k}={v}']
with (out / 'render.log').open('w') as f: r = subprocess.run(['timeout', '900'] + cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=f, stderr=f)
print('exit', r.returncode)
for s in shots:
    I = [Image.open(out / f'{l}_{s["name"]}.png').convert('RGB').crop((350, 0, 1250, 900)) for l, _ in cand if l in s.get('labels', [l])]; o = Image.new('RGB', (len(I) * 906 - 6, 900)); [o.paste(q, (i * 906, 0)) for i, q in enumerate(I)]; o.save(out / f'{s["name"]}.png'); A = [np.asarray(q).astype(int) for q in I]; D = np.abs(A[0] - A[-1]).mean(-1); print(s['name'], 'mean difference', round(float(D.mean()), 3), 'pixels over 30:', int((D > 30).sum()), 'over 80:', int((D > 80).sum()))
