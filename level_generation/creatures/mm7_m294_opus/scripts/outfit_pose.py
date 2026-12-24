"""outfit_pose.py <run> <azimuth offsets and poses>: single poses of the purple tier in the game, from any side: the candidate is spawned as a paused debug model, set to one moment of a clip and circled.
    outfit_pose.py o3 cast=Cast:0.62:30:5:260 feet=Dead:0:0:12:240:0:0:.2      name=clip:seconds:azimuth:elevation:distance[:height | :left:front:height]   (the point looked at, metres; azimuth 0 = from the front, 90 = her left, 180 = back; degrees and map units)
Pictures: review/ingame/<run>/<name>.png. The candidate of outfit_candidate.sh is mounted (MOUNT for another)."""
import math, os, subprocess, sys
from pathlib import Path
import yaml
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; run, *poses = sys.argv[1:]; out = P / 'review/ingame' / run; out.mkdir(parents=True, exist_ok=True); mount = os.environ.get('MOUNT') or str(P / 'work/outfit/cand/cooked')
x, y, z, scale = 12552., 2000., 60., 120.; EYE = float(os.environ.get('EYE', 186))      # EYE: height of the party's eye on this flat ground, map units
steps = [{'wait': 5}, {'console': 'render hud off'}]
for p in poses:
    name, v = p.split('='); clip, t, az, el, d, *at = v.split(':'); d, e, a = float(d), math.radians(float(el)), math.radians(270 + float(az)); r, u, h = (float(q) for q in at) if len(at) == 3 else (0., 0., float(at[0]) if at else .9)
    ex, ey = x + math.cos(a) * math.cos(e) * d, y + math.sin(a) * math.cos(e) * d; mx, my = x - r * scale, y + u * scale      # r: the point looked at, metres to her left; u: metres towards her front; h: height
    steps += [{'console': 'model stop all'}, {'console': f'model spawn worlds/mm7/models/mm7_m294.glb {mx:.1f} {my:.1f} {EYE - math.sin(e) * d - h * scale:.1f} {scale} {math.pi:.4f}'}, {'console': f'model play 0 {clip}'}, {'console': 'model pause 0'}, {'console': f'model scrub 0 {t}'},
              {'console': f'tp {ex:.1f} {ey:.1f} {z:.1f} {(a + math.pi) % (2 * math.pi):.4f} {-float(el):.2f}'}, {'wait': 1.2}, {'capture': name}]
t = out / 'tour.yml'; t.write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=steps), sort_keys=False)); log = out / 'render.log'
c = [str(R / 'tools/heavy.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'm294-{run}', '--world', 'mm7', '--map', '7out01.odm', '--position', str(x), str(y - 300), str(z), '--yaw-radians', str(math.radians(90)), '--pitch-degrees', '0', '--set', 'debug.immortal=true', '--set', f'debug.menu_input_tour_path={t}', '--warmup', '2', '--seconds', '200', '--extra-mount', mount, '--set', 'video.vsync=true', '--set', 'debug.model_lod=0']
with log.open('w') as s: r = subprocess.run(c, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=s, stderr=s).returncode
import re; m = re.search(r'^Isolated run: (.+)$', log.read_text(), re.M); g = (Path(m[1]) / 'game.log').read_text(errors='replace') if m else ''
print('exit', r, len(list(out.glob('*.png'))), 'pictures'); print('\n'.join(l[:900] for l in g.splitlines() if re.search(r'Screenshot tour console|model.*(fail|error)', l, re.I))[:2500])
