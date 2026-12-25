"""film.py <char> <tag> <model.glb> [weapon=<glb> ...] [levels=1,2,3] [views=sf,ss] [group=main|arm] [up=<units the camera looks higher>] [near=<units from the camera, instead of the size: close-ups>] [shots=LOD:PX[:view],...]: films frozen poses of a model in the game, level forced, at the largest size at which the
game shows the level (and the level above it at the same size) -> work/reduce/film/<tag>/<view>_<px>_L<lod>.png (the picture) and _m.png (alone on an empty scene: the outline). Runs in work/private_game (private_game.sh), rows from work/cand/actors_new.yml. Installs nothing."""
import json, os, re, shutil, subprocess, sys, math, time; from pathlib import Path; import numpy as np, yaml; from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); from glblib import Glb; from chars import CH, SPOT
R = Path('/home/pjasicek/github/OpenYAMM'); W = R / 'level_generation/creatures/opus_wave'; char, tag, model = sys.argv[1:4]; opt = [a.split('=', 1) for a in sys.argv[4:]]; o = dict(opt); c = CH[char]; P = Path(c['dir']) / 'work/reduce'; M = f"worlds/{c['world']}/models"; os.environ['TMPDIR'] = str(P / 'tmp'); (P / 'tmp').mkdir(parents=True, exist_ok=True)
CLS = {1: (550, 825, (0, 1)), 2: (220, 330, (1, 2)), 3: (88, 132, (2, 3)), 0: (1000, 1000, (0,))}; levels = [int(x) for x in o.get('levels', '1,2,3').split(',')]; ALL = c['sets'][o.get('group', 'main')]; views = {k: v for k, v in ALL.items() if 'views' not in o or k in o['views'].split(',')}; PRIV = Path(c['dir']) / 'work/private_game'
D = P / 'film' / tag; D.mkdir(parents=True, exist_ok=True); T = P / 'mount' / tag; [(T / k / M).mkdir(parents=True, exist_ok=True) for k in ('source', 'cooked')]; t0 = time.time()
g = Glb(model); g.freeze({v[0]: c['moments'][v[0]] for v in ALL.values()}); files = [f'{char}.glb']; g.write(T / 'source' / M / files[0])
for k, v in opt:
    if k == 'weapon': files.append(Path(v).name.replace('source_', '')); shutil.copy(v, T / 'source' / M / files[-1])
for f in files: subprocess.run([str(W / 'heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(T / 'source'), '--output', str(T / 'cooked'), '--only', f'{M}/{f}'], check=True, stdout=subprocess.DEVNULL)
shutil.copy(Path(c['dir']) / 'work/cand/actors_new.yml', T / 'cooked' / M / 'actors.yml')      # the candidate's own rows; assets_dev is only read
t1 = time.time(); omap, X0, Y0, Z0 = SPOT[c['world']]; omap, X0, Y0, Z0 = (lambda q: (q[0], *map(float, q[1:])))(o['spot'].split(',')) if 'spot' in o else (omap, X0, Y0, Z0); H = 900; F = H / 2 / math.tan(math.radians(30)); setup = ['render hud off', 'render grass off', 'render bmodels off', 'render deco_models off', 'render deco_sprites off', 'render effects off', *(['render shadows on'] if 'shadows' in o else []), *(['render terrain off', 'render water off'] if 'bright' in o else [])]; place = {}; full = Glb(model)
for k, (name, (mom, turn, tier, dead)) in enumerate(ALL.items()):      # every view has its own fixed place on the line, whatever is filmed
    if name not in views: continue
    x = X0 + (300 if len(ALL) < 14 else 280) * k; psi = math.radians(-90 + turn); fw = np.array([math.cos(psi), math.sin(psi), 0]); lf = np.array([-fw[1], fw[0], 0]); A = np.stack([lf, [0, 0, 1], fw], 1) * c['scale']; fr = full.frame(*c['moments'][mom]); S, _ = full.pose(fr); lo, hi = full.boxes(); q = np.concatenate([(np.array([[(lo[j], hi[j])[(b >> a) & 1][a] for a in range(3)] for b in range(8)]) @ S[j][:3, :3].T + S[j][:3, 3]) @ A.T for j in lo]) + [x, Y0, Z0]
    place[name] = ((q.min(0) + q.max(0)) / 2, float(np.linalg.norm(np.ptp(q, axis=0)))); setup += [f"lua local c=evt.SummonMonstersById{{monster={c['ids'][tier]},count=1,radius=0,x={x},y={Y0},z={Z0},yawDegrees={round(-90 + turn) % 360},hostile=false}} assert(c==1)", 'actor immobile last on', (name, mom, x + 1000 * fw[0], Y0 + 1000 * fw[1])]
def cam(name, px):
    m, d = place[name]; m = m + np.array([0, 0, float(o.get('up', 0))]); dist = float(o['near']) if 'near' in o else F * d / px + d / 2; eye = Z0 + 176; h = eye - m[2]; run = math.sqrt(max(dist ** 2 - h ** 2, 1)); return dict(position=[float(m[0]), float(m[1] - run), float(Z0)], yaw=math.pi / 2, pitch=-math.atan2(h, run))
jobs = []
if 'shots' in o:
    for s in o['shots'].split(','): l, px, *v = s.split(':'); jobs += [(n, int(px), int(l)) for n in views if not v or n in v]
else:
    for k in levels:
        for l in CLS[k][2]: jobs += [(n, CLS[k][1 if views[n][3] else 0], l) for n in views]
first = int(o.get('actor', c.get('actor', 0))); acts = []; n = 0
for s in setup:
    if isinstance(s, tuple): acts.append(f"lua evt.PlayActorClip({first + n},[[{s[1]}]],true) evt.FaceActorTo({first + n},{s[2]:.0f},{s[3]:.0f})"); n += 1
    else: acts.append(s)
shots = [dict(name='setup', time=o.get('time', '11:00'), commands=acts, settle_seconds=4.0, **cam(*jobs[0][:2]))]; last = None
for suffix in ('', '_m'):
    for i, (name, px, l) in enumerate(jobs):
        cmd = [f'render {x} off' for x in ('terrain', 'sky', 'water')] if suffix and not i else []; fresh = (l, suffix) != last
        if fresh: cmd.append(f'render lod {l}')
        shots.append(dict(name=f'{name}_{px}_L{l}{suffix}', commands=cmd, settle_seconds=1.2 if fresh else .25, **cam(name, px))); last = (l, suffix)
raw = D / 'raw'; shutil.rmtree(raw, ignore_errors=True); raw.mkdir(); tour = D / 'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(raw), settle_seconds=1.0, exit=True, shots=shots), sort_keys=False)); x, y, z = shots[0]['position']
cmd = [str(W / 'heavy3.sh'), '6', 'python3', '-B', str(PRIV / 'run_game.py'), '--binary', str(PRIV / 'openyamm'), '--assets', str(PRIV / 'assets'), '--settings', str(PRIV / 'settings.ini'), f'red-{char}-{tag}', '--world', c['world'], '--map', omap, '--position', str(x), str(y), str(z), '--yaw-radians', str(math.pi / 2), '--pitch-degrees', '0', '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={tour}', '--warmup', '2', '--seconds', '280', '--extra-mount', str(T / 'cooked'), '--set', 'video.vsync=true', *[a for k, v in opt if k == 'set' for a in ('--set', v)]]
with open(D / 'run.log', 'w') as s: r = subprocess.run(cmd, cwd=PRIV, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=s, stderr=s)
log = (D / 'run.log').read_text(); m = re.search(r'^Isolated run: (.+)$', log, re.M); game = (Path(m[1]) / 'game.log').read_text(errors='replace') if m else ''; (D / 'game.log').write_text(game)
found = [int(q) for q in re.findall(r'Actor (\d+) immobile on', game)]
if found and found[0] != first: print('WRONG ACTOR INDEX', found[0], 'given', first, '-> run again with actor=%d or set it in chars.py' % found[0])
for q in game.splitlines():
    if re.search(r'refus|model.*(fail|error)|Lua error|attempt to', q, re.I): print('LOG', q[:200])
if re.search(r'Actor model load failed', game): print('THE MODEL WAS NOT DRAWN: these pictures say nothing')
size = None
for i, s in enumerate(shots):
    f = raw / f"{i + 1:02d}-{s['name']}.png"
    if not f.exists(): print('MISSING', f.name); continue
    im = Image.open(f).convert('RGB'); size = im.size
    if i: px = int(s['name'].split('_')[1]); h = round(px * .62); a, b = im.width // 2, im.height // 2; im.crop((a - h, b - h, a + h, b + h)).save(D / (s['name'] + '.png'))
    else: im.save(D / 'setup.png')
    f.unlink()
print(tag, 'exit', r.returncode, 'picture', size, 'shots', len(shots), 'cook %.0f s run %.0f s' % (t1 - t0, time.time() - t1))
