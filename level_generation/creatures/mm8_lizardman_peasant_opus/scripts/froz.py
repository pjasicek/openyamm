"""froz.py <glb> <tag> <lods 0,1,2,3> <clip:second> ...: each moment becomes a clip Froz<k> of a test copy (all LODs as they are); one game run per LOD films them from the same places, HUD off, tiers A, B, C standing front, side
and turned 215 degrees -> review/ingame/fz_<tag>_L<lod>/froz<k>.png. The installed files are not touched (--extra-mount)."""
import json, math, os, struct, subprocess, sys; from pathlib import Path; import numpy as np, yaml
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm8_lizardman_peasant_opus'; M = 'worlds/mm8/models'; NAME = 'mm8_lizardman_peasant.glb'; os.environ['TMPDIR'] = str(P / 'work/tmp')
glb, tag, lods = sys.argv[1:4]; moments = [(c, float(t)) for c, t in (x.split(':') for x in sys.argv[4:])]; src = Path(glb).read_bytes(); n = struct.unpack('<I', src[12:16])[0]; doc = json.loads(src[20:20 + n]); b = bytearray(src[28 + n:]); NC = dict(SCALAR=1, VEC3=3, VEC4=4)
def arr(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and 'byteStride' not in v; return np.frombuffer(b, '<f4', a['count'] * NC[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, NC[a['type']]).copy()
def add(x, ty):
    while len(b) % 4: b.append(0)
    x = x.astype('<f4'); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes)); b.extend(x.tobytes()); doc['accessors'].append(dict(bufferView=len(doc['bufferViews']) - 1, componentType=5126, count=len(x), type=ty, min=x.min(0).tolist(), max=x.max(0).tolist())); return len(doc['accessors']) - 1
an = {x['name']: x for x in doc['animations']}; tm = add(np.array([[0.], [1.]]), 'SCALAR')
for k, (clip, sec) in enumerate(moments):
    sm = []
    for s in an[clip]['samplers']: t = arr(s['input'])[:, 0]; x = arr(s['output']); q = x[min(np.searchsorted(t, sec - 1e-4), len(x) - 1)]; sm.append(dict(input=tm, output=add(np.array([q, q]), doc['accessors'][s['output']]['type']), interpolation='LINEAR'))
    doc['animations'].append(dict(name=f'Froz{k}', samplers=sm, channels=json.loads(json.dumps(an[clip]['channels']))))
while len(b) % 4: b.append(0)
doc['buffers'][0]['byteLength'] = len(b); j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); c = P / f'work/bend/fz_{tag}'
for x in ('source', 'cooked'): (c / x / M).mkdir(parents=True, exist_ok=True)
(c / 'source' / M / NAME).write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x4e4942) + bytes(b))
subprocess.run([str(P / '../opus_wave/heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(c / 'source'), '--output', str(c / 'cooked'), '--only', f'{M}/{NAME}'], check=True, stdout=subprocess.DEVNULL)
x0, y0, z0, deg = 0., -4800., 81., 180.; yaw = math.radians(deg); say = lambda s: [{'console': s}, {'wait': .4}]
for l in lods.split(','):
    out = P / f'review/ingame/fz_{tag}_L{l}'; out.mkdir(parents=True, exist_ok=True); steps = [{'wait': 4}] + say('render hud off'); pin = []
    for k, (monster, side, turn) in enumerate(zip((1, 2, 3), (-190, 0, 190), (0, 90, 215))):
        x, y = round(x0 + math.cos(yaw) * 340 - math.sin(yaw) * side), round(y0 + math.sin(yaw) * 340 + math.cos(yaw) * side); f = round((math.degrees(math.atan2(y0 - y, x0 - x)) + turn) % 360)
        steps += say(f'lua local c=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z={z0:g},yawDegrees={f},hostile=false}} assert(c==1)') + say('actor immobile last on'); g = math.radians(f); pin.append(f'evt.FaceActorTo({261 + k}, {x + 1000 * math.cos(g):.0f}, {y + 1000 * math.sin(g):.0f}, 0)')      # index 261-263: the first free ones on out02 (the console names the last); a villager turns by himself
    for k in range(len(moments)): steps += say('lua ' + ' '.join(pin)) + say(f'lua for i=0,400 do evt.PlayActorClip(i, [[Froz{k}]], true) end') + [{'wait': 1.2}, {'capture': f'froz{k}'}, {'wait': .3}]
    (out / 'tour.yml').write_text(yaml.safe_dump(dict(output_dir=str(out), exit=True, steps=steps), sort_keys=False))
    cmd = [str(P / '../opus_wave/heavy3.sh'), '6', str(R / 'tools/run_game.sh'), '--isolated', f'mm8_lizardman_fz_{tag}_L{l}', '--world', 'mm8', '--map', 'out02.odm', '--position', str(x0), str(y0), str(z0), '--yaw-radians', str(yaw), '--pitch-degrees', '-14', '--set', 'debug.immortal=true',
           '--set', f'debug.menu_input_tour_path={out}/tour.yml', '--warmup', '2', '--seconds', '110', '--extra-mount', str(c / 'cooked'), '--set', 'video.vsync=true', '--set', f'debug.model_lod={l}']
    for a in range(3):
        with (out / 'render.log').open('w') as s: r = subprocess.run(cmd, cwd=R, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=s, stderr=s)
        if r.returncode == 0 and len(list(out.glob('froz*.png'))) >= len(moments): break
    print(tag, 'LOD', l, 'exit', r.returncode, len(list(out.glob('froz*.png'))), 'pictures', flush=True)
