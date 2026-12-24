"""live_film.py <tag> [mount folder]: the installed model (or the one in the mount) in the running, unfrozen game: three vampires from behind and from both rear sides, colour LOD1 forced at about 550 px, shadow quality 3, clips Walking, Attack,
Death in a loop, then a real kill. Pictures: work/reduce/film/<tag>/."""
import math, os, re, shutil, subprocess, sys; from pathlib import Path; import yaml
R = Path('/home/pjasicek/github/OpenYAMM'); P = Path(__file__).resolve().parents[2]; tag = sys.argv[1]; D = P / 'work/reduce/film' / tag; shutil.rmtree(D, ignore_errors=True); D.mkdir(parents=True)
X, Y, Z = 9000, 2700, 160; FIRST = 255; TURN = (150, 90, 30); set_ = ['render hud off', 'weather clear', 'render grass off', 'render bmodels off', 'render deco_models off', 'render deco_sprites off', 'render lod 1', 'lua for i=0,254 do pcall(evt.SetMapActorPosition,i,-20000,-20000,0) end']
for k, t in enumerate(TURN):
    x = X + (k - 1) * 175
    set_ += [f'lua local c=evt.SummonMonstersById{{monster=415,count=1,radius=0,x={x},y={Y},z={Z},yawDegrees={t},hostile=false}} assert(c==1)', 'actor immobile last on']
play = lambda c: '\n'.join(f'lua evt.PlayActorClip({FIRST + k},[[{c}]],true) evt.FaceActorTo({FIRST + k},{X + (k - 1) * 175 + 1000 * math.cos(math.radians(t)):.0f},{Y + 1000 * math.sin(math.radians(t)):.0f})' for k, t in enumerate(TURN))
face = '\n'.join(f'lua evt.FaceActorTo({FIRST + k},{X + (k - 1) * 175 + 1000 * math.cos(math.radians(t)):.0f},{Y + 1000 * math.sin(math.radians(t)):.0f})' for k, t in enumerate(TURN))
steps = [{'wait': 5}, {'console': '\n'.join(set_)}, {'wait': 2}]
for c, n, w in (('Walking', 24, .07), ('Attack', 30, .09), ('Death', 30, .11)):
    steps += [{'console': play(c)}, {'wait': .8}]
    for k in range(n): steps += [{'console': face}, {'wait': .02}, {'capture': f'{c}_{k + 1:02d}'}, {'wait': w}]
steps += [{'console': '\n'.join(f'lua evt.StopActorClip({FIRST + k})' for k in range(3)) if '--stop' in sys.argv else play('Standing')}, {'wait': .5}, {'console': 'actor damage last 99999'}, {'wait': .2}]
for k in range(12): steps += [{'capture': f'kill_{k + 1:02d}'}, {'wait': .25}]
tour = D / 'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(D), exit=True, steps=steps), sort_keys=False, width=100000))
mount = ['--extra-mount', sys.argv[2]] if len(sys.argv) > 2 and Path(sys.argv[2]).is_dir() else []
cmd = [str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'red-m422-{tag}', '--world', 'mm7', '--map', 'oute3.odm', '--position', str(X), str(Y - 285), str(Z), '--yaw-radians', str(math.pi / 2), '--pitch-degrees', '-11',
       '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={tour}', '--set', 'video.vsync=true', '--set', 'video.shadows=true', '--set', 'video.model_shadow_quality=3', '--warmup', '2', '--seconds', '150', *mount]
with open(D / 'run.log', 'w') as s: r = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=s, stderr=s)
m = re.search(r'^Isolated run: (.+)$', (D / 'run.log').read_text(), re.M); g = (Path(m[1]) / 'game.log').read_text(errors='replace') if m else ''; (D / 'game.log').write_text(g)
for q in g.splitlines():
    if re.search(r'refus|model.*(fail|error)|Lua error|attempt to|immobile on', q, re.I): print('LOG', q[:200])
print(tag, 'exit', r.returncode, len(list(D.glob('*.png'))), 'pictures')
