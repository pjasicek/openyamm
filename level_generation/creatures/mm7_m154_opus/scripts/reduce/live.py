#!/usr/bin/env python3
"""live.py: the INSTALLED mm7_m154 in the running game, nothing frozen, no extra mount. -> work/reduce/live/. Run 1 (motion): walk, shot, death side on at LOD2 size, the level first left to the game, then forced to 2. Run 2 (lod1, alone with -lod1): LOD1 at shadow quality 3. live.py <first actor number of run 1: 96> [-lod1]"""
import math, os, re, subprocess, shutil, sys, yaml; from pathlib import Path
P = Path(__file__).resolve().parents[2]; R = P.parents[2]; O = P / 'work/reduce/live'; O.mkdir(exist_ok=True); MAP, X, Y, Z = '7out01.odm', 12552., 1730., 193.; A = int(sys.argv[1]); DIST = 830
def run(name, tour, key, dist, extra):
    D = O / name; shutil.rmtree(D, ignore_errors=True); D.mkdir(); tour['output_dir'] = str(D); (D / 'tour.yml').write_text(yaml.safe_dump(tour, sort_keys=False))
    cmd = [str(P.parent / 'opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'm154-live-{name}', '--world', 'mm7', '--map', MAP, '--position', str(X), str(Y - dist), str(Z), '--yaw-radians', str(math.pi / 2), '--pitch-degrees', '-7', '--set', 'debug.immortal=true', '--set', f'debug.{key}={D / "tour.yml"}', '--warmup', '2', '--seconds', '120', '--set', 'video.vsync=true', '--set', 'video.shadows=true', '--set', 'video.model_shadow_quality=3', *extra]
    with open(D / 'run.log', 'w') as f: c = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=f, stderr=f).returncode
    m = re.search(r'^Isolated run: (.+)$', (D / 'run.log').read_text(), re.M); g = (Path(m[1]) / 'game.log').read_text(errors='replace') if m else ''; (D / 'game.log').write_text(g); print(name, 'exit', c, len(list(D.glob('*.png'))), 'pictures | actors', re.findall(r'Actor (\d+) immobile on', g), '|', [l[:160] for l in g.splitlines() if re.search(r'load failed|refused|mm7_m154.*(fail|error)|console.*error', l, re.I)][:5])
def summon(dx, i=202): return f'lua local c=evt.SummonMonstersById{{monster={i},count=1,radius=0,x={X + dx},y={Y},z={Z},yawDegrees=0,hostile=false}} assert(c==1)\nactor immobile last on'
def clip(k, n): return f'lua evt.PlayActorClip({A + k},[[{n}]],true) evt.FaceActorTo({A + k},{X + 5000},{Y})'
st = [{'wait': 2}, {'console': 'render hud off\nrender grass off'}, {'wait': .3}] + [{'console': summon(d)} for d in (-190, 0, 220)] + [{'wait': 1.}, {'console': clip(0, 'Walking') + '\n' + clip(1, 'Attack')}, {'wait': .05}]
for k in range(46):
    if k == 3: st.append({'console': 'actor damage last 99999'})
    if k == 23: st.append({'console': 'render lod 2'})
    st += [{'capture': f'm_{k:02d}'}, {'wait': .04}]
if '-lod1' not in sys.argv: run('motion', dict(exit=True, steps=st), 'menu_input_tour_path', DIST, ['--set', 'debug.time_scale=0.5'])
A, MAP, X, Y, Z = 142, 'out08.odm', -18200., 13400., 2400.; sh = [dict(name='lod1_wide', time='15:30', commands=['render hud off', 'render grass off', *summon(-120).split('\n'), *summon(120, 203).split('\n'), clip(0, 'Attack'), clip(1, 'Walking'), 'render shadows on', 'render lod 1'], settle_seconds=4.)] + [dict(name=f'lod1_{t[:2]}', time=t, commands=[], settle_seconds=1.5) for t in ('08:00', '15:30')]
sh.append(dict(name='lod1_15_no_shadows', time='15:30', commands=['render shadows off'], settle_seconds=1.5))
for s in sh: s.update(position=[X, Y - 340, Z], yaw=math.pi / 2, pitch=-.2)
run('lod1', dict(settle_seconds=1., exit=True, shots=sh), 'screenshot_tour_path', 340, [])
