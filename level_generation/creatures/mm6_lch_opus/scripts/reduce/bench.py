#!/usr/bin/env python3
"""bench.py <project> <glb> <tag> [--levels 0,1,2,3] [--poses a,b] [--views front,side,back] [--px 3=88,2=220,...] [--forced 3=1] [--mult 1]
Films frozen frames of a creature in the game, one creature alone per picture, always at the same place, light and camera, LOD forced, at the largest size at which the game shows that level.
Work: <project>/work/reduce/bench/<tag>/ : s_<level>_<pose>_<view>.png (scene), m_... (land, sky and sea off, for outline and numbers), bg_<level>.png.
--forced 3=1 shows mesh level 1 at the distance of level 3. Reads <project>/work/reduce/bench.json: world, model, row (descriptor whose row is copied), poses file. Installs nothing."""
import argparse, json, math, os, re, shutil, subprocess, sys; from pathlib import Path; import yaml
p = argparse.ArgumentParser(); p.add_argument('project', type=Path); p.add_argument('glb', type=Path); p.add_argument('tag'); p.add_argument('--levels', default='3,2,1,0'); p.add_argument('--poses'); p.add_argument('--views', default='front,side,back'); p.add_argument('--px', default=''); p.add_argument('--forced', default=''); p.add_argument('--recook', action='store_true'); p.add_argument('--settle', type=float, default=.35); p.add_argument('--noscene', action='store_true'); p.add_argument('--close', help='LOD0 close to the camera instead of the levels: name:pose:view:camera distance:height looked at (game units);...'); p.add_argument('--lod', type=int, default=0, help='level shown by --close'); p.add_argument('--msq', type=int, help='video.model_shadow_quality'); p.add_argument('--up', action='store_true', help='also mesh level L-1 at the distance of L (u_<L>_...): the switch between levels'); p.add_argument('--weapon', type=Path, help='held model: this GLB instead of the installed one of the same place, as <runtime name>=<glb>'); a = p.parse_args()
P = a.project.resolve(); R = P.parents[2]; W = P / 'work/reduce'; C = json.loads((W / 'bench.json').read_text()); os.environ['TMPDIR'] = str(P / 'work/tmp'); H = Path(__file__).resolve().parent; M = f"worlds/{C['world']}/models"; D = W / 'mounts' / a.tag; O = W / 'bench' / a.tag; O.mkdir(parents=True, exist_ok=True)
name = Path(C['model']).name; src, cooked = D / 'source' / M / name, D / 'cooked' / M
if a.recook or not (cooked / 'actors.yml').exists() or src.stat().st_mtime < a.glb.stat().st_mtime:
    src.parent.mkdir(parents=True, exist_ok=True); cooked.mkdir(parents=True, exist_ok=True); subprocess.run([sys.executable, '-B', str(H / 'poses.py'), str(a.glb), str(src), str(W / 'poses.json')], check=True, stdout=subprocess.DEVNULL)
    subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(D / 'source'), '--output', str(D / 'cooked'), '--only', f'{M}/{name}'], check=True, stdout=subprocess.DEVNULL)
    if a.weapon:
        wn, wg = str(a.weapon).split('=', 1); shutil.copyfile(wg, src.with_name(wn)); subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(D / 'source'), '--output', str(D / 'cooked'), '--only', f'{M}/{wn}'], check=True, stdout=subprocess.DEVNULL)
    text = (R / 'assets_dev' / M / 'actors.yml').read_text(); parts = re.split(r'(?m)^(?=- descriptor: )', text); rows = {x.split('\n')[0][14:].strip(): i for i, x in enumerate(parts) if x.startswith('- descriptor')}; base = {t: parts[rows[d]] for t, d in C['tiers'].items()}; first = next(iter(base))
    for pose, (mid, desc) in C['actors'].items():
        tier = pose.split('-')[1] if '-' in pose else first; q = re.sub(r'(?m)^- descriptor: .*$', '- descriptor: ' + desc, base[tier], count=1); q = re.sub(r'(?m)^    standing: .*$', '    standing: P_' + pose.split('-')[0], q); q = re.sub(r'(?m)^    fidget: .*$', '    fidget: P_' + pose.split('-')[0], q); parts[rows[desc]] = q
    (cooked / 'actors.yml').write_text(''.join(parts))
px = {0: 900, 1: 550, 2: 220, 3: 88}; px.update({int(k): float(v) for k, v in (x.split('=') for x in a.px.split(',') if x)}); forced = {int(k): v for k, v in (x.split('=') for x in a.forced.split(',') if x)}
x0, y0, z0, deg = C.get('spot', (-3718.0, 3246.0, 1.0, 192.456)); yaw = math.radians(deg); f, eye = C.get('focal', 779.4), C.get('eye', 160.); ahead = lambda d, s=0.: (x0 + math.cos(yaw) * d - math.sin(yaw) * s, y0 + math.sin(yaw) * d + math.cos(yaw) * s); stage = ahead(C.get('ahead', 520))
poses = a.poses.split(',') if a.poses else list(C['actors']); views = a.views.split(','); turn = dict(front=180, side=90, back=0, quarter=140); setup, parked, k = ['render hud off', 'render shadows on', 'render ao on'], {}, 0
for pose in poses:
    for v in views:
        X = ahead(-3000 - 160 * (k // 12), (k % 12 - 6) * 160); parked[pose, v] = (k, X); mid_ = C['actors'][pose][0]
        setup += [f'lua assert(evt.SummonMonstersById{{monster={mid_},count=1,radius=0,x={X[0]:.0f},y={X[1]:.0f},z={z0:g},yawDegrees={round(deg + turn[v]) % 360},hostile=false}}==1)', 'actor immobile last on']; k += 1
move = lambda i, X: f'lua assert(evt.SetMapActorPosition({C.get("first_actor", 255) + i},{X[0]:.2f},{X[1]:.2f},{z0:g}))'
OFF = [f'render {x} off' for x in ('terrain', 'bmodels', 'sky', 'water', 'grass', 'deco_models', 'deco_sprites', 'effects')]; ON = [x.replace(' off', ' on') for x in OFF]; shots, last = [], None
SIZE = json.loads((W / 'sizes.json').read_text())      # diameter and middle height per pose; the corpse is shown 1.5 times as large
def shot(n, L, cmds, settle=None, pose='stand'): (diam, mid), big = SIZE[pose.split('-')[0]], 1.5 if pose == 'dead' and L else 1; d = f * diam / px[L] / big + diam / 2; X = ahead(C.get('ahead', 520) - d); shots.append(dict(name=n, commands=cmds, position=[round(X[0], 2), round(X[1], 2), z0], yaw=yaw, pitch=math.atan2(mid - eye, d), settle_seconds=settle or a.settle))
levels = [int(x) for x in a.levels.split(',')]
if a.close:
    for q in a.close.split(';'):
        n, pose, v, d, h = q.split(':'); d, h = float(d), float(h); i, X = parked[pose, v]; c = ([move(*last)] if last and last != (i, X) else []) + [move(i, stage)]; X0 = ahead(C.get('ahead', 520) - d); shots.append(dict(name='c_' + n, commands=(setup + [f'render lod {a.lod}'] if not shots else []) + c, position=[round(X0[0], 2), round(X0[1], 2), z0], yaw=yaw, pitch=math.atan2(h - eye, d), settle_seconds=3. if not shots else 1.2)); last = (i, X)
    levels = []
for kind in [*([] if a.noscene else ['s']), 'm', *(['u'] if a.up else [])]:
    for L in levels:
        if kind == 'u' and not L: continue
        pre = [f"render lod {L - 1 if kind == 'u' else forced.get(L, L)}"] + (OFF if kind == 'm' and L == levels[0] else [])
        for pose in poses:
            for v in views:
                i, X = parked[pose, v]; c = pre + ([move(*last)] if last and last != (i, X) else []) + [move(i, stage)]; pre = []; shot(f'{kind}_{L}_{pose}_{v}', L, (setup if not shots else []) + c, 3. if not shots else 1.2 if len(c) > 2 else None, pose); last = (i, X)
        if kind == 'm': [shot(f'bg_{L}_{q}', L, [move(*last)] if last else [], None, q) or (last := None) for q in dict.fromkeys(x.split('-')[0] for x in poses)]
for x in O.glob('*.png'): x.unlink()
(O / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(O), settle_seconds=a.settle, exit=True, shots=shots), sort_keys=False))
cmd = ['timeout', '420', str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'{P.name}-rd-{a.tag}', '--world', C.get('map_world', C['world']), '--map', C.get('map', 'oute3.odm'), '--position', str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'debug.immortal=true', '--set', f"debug.screenshot_tour_path={O / 'tour.yml'}", '--warmup', '2', '--seconds', str(int(60 + len(shots) * 1.5)), '--extra-mount', str(D / 'cooked'), '--set', 'video.vsync=true', '--set', 'debug.model_lod=0'] + (['--set', f'video.model_shadow_quality={a.msq}'] if a.msq is not None else [])
with (O / 'render.log').open('w') as s: r = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=s, stderr=s)
m = re.search(r'^Isolated run: (.+)$', (O / 'render.log').read_text(), re.M); log = Path(m[1]) / 'game.log' if m else None
if log and log.exists(): shutil.copy2(log, O / 'game.log'); [print(x[:260]) for x in (O / 'game.log').read_text(errors='replace').splitlines() if re.search(r'load failed|model.*(refus|fail)|Screenshot tour console: .*(Lua failed|rror)', x, re.I)][:8]
for x in O.glob('[0-9]*-*.png'): x.rename(O / x.name.split('-', 1)[1])
print('exit', r.returncode, len(list(O.glob('*.png'))), 'of', len(shots), O); sys.exit(0 if len(list(O.glob('*.png'))) == len(shots) else 1)
