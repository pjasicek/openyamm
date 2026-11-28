"""In-game line-ups of the Hellwyrm tiers and the Cinder Matriarch (after tools/kc_capture.py, lane KC): the stage's
native actors are parked, the rows are summoned at fighting distance (immobile, not hostile), shot; then a model clip
strip (`model spawn` + `model play` of Bite, Cast, Walking, TakeOff, Death) of a whelp in front of the camera.

    capture.py outside|warrens|roost|clips      shots in output/hesper_hive/V-C1/wyrm/ingame/<stage>/
    capture.py sheet                            joins them into output/hesper_hive/V-C1/wyrm/ingame_sheet.jpg
"""
import math, os, re, shutil, subprocess, sys, time
from pathlib import Path
import yaml
from PIL import Image, ImageDraw

P = Path(__file__).resolve().parents[1]
REPO = P.parents[2]
ROOT = REPO / 'output/hesper_hive/root'
OUT = REPO / 'output/hesper_hive/V-C1/wyrm/ingame'
SLOT = REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'
# map, camera (x, y, z), yaw, pitch, groups [(name, ids, distance)]
STAGES = {
    'outside': ('hh_kreegfall.odm', (-2700, -7168, 1352), 1.5708, -0.10,
                [('tiers', [10220, 10221, 10222], 1150), ('matriarch', [10229], 1900)]),
    'warrens': ('hh_d09.blv', (-4256, 2900, -100), 1.5708, -0.10, [('tiers', [10220, 10221, 10222], 850)]),
    'roost': ('hh_d09.blv', (-4750, 0, -300), 3.1416, -0.05, [('matriarch', [10229], 1150)]),
}


def descriptors():
    rows = {}
    for line in (ROOT / 'worlds/hesper/data_tables/monster_descriptors.txt').read_text().splitlines():
        cells = line.split('\t')
        if cells and cells[0].isdigit():
            rows[int(cells[0])] = (cells[1], int(cells[2]), int(cells[3]))
    return rows


def lineup_tour(stage):
    map_name, camera, yaw, pitch, groups = STAGES[stage]
    park = (round(camera[0] - math.cos(yaw) * 420), round(camera[1] - math.sin(yaw) * 420))
    table = descriptors()
    fwd, side = (math.cos(yaw), math.sin(yaw)), (-math.sin(yaw), math.cos(yaw))
    clear = ('lua for i=0,2000 do local x,y,z=evt.GetMapActorPosition(i) if x then '
             f'local fz=evt.FloorHeight({park[0]},{park[1]},{camera[2] + 120}) or z '
             f'evt.SetMapActorPosition(i,{park[0]},{park[1]},fz) evt.SetActorImmobile(i,true) end end')
    shots = []
    for number, (name, ids, distance) in enumerate(groups):
        radii = [max(table[m][2], table[m][1] * 0.45) for m in ids]
        width = sum(2 * r for r in radii) + 90 * (len(ids) - 1)
        cmds = [clear] if number == 0 else []
        cmds.append(f'lua for k=1,8 do local v=evt.GetMapVar(\'hw_\'..k) if v and v>0 then '
                    f'local fz=evt.FloorHeight({park[0]},{park[1]},{camera[2] + 120}) or 0 '
                    f'evt.SetMapActorPosition(v-1,{park[0]},{park[1]},fz) evt.SetMapVar(\'hw_\'..k,0) end end')
        offset = -width / 2
        for slot, (monster, radius) in enumerate(zip(ids, radii)):
            lateral = offset + radius
            offset += 2 * radius + 90
            x = round(camera[0] + fwd[0] * distance - side[0] * lateral)
            y = round(camera[1] + fwd[1] * distance - side[1] * lateral)
            facing = round((math.degrees(yaw) + 200) % 360)
            cmds.append(f'lua local z=evt.FloorHeight({x},{y},{camera[2] + 120}) or {camera[2]} '
                        f'local n,ids=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z=z,'
                        f'yawDegrees={facing},hostile=false}} assert(n==1) evt.SetActorImmobile(ids[1],true) '
                        f'evt.SetMapVar(\'hw_{slot + 1}\',ids[1]+1)')
        shots.append(dict(name=name, position=list(camera), yaw=yaw, pitch=pitch, commands=cmds))
    return map_name, camera, yaw, shots


def run(stage, map_name, camera, yaw, shots, extra=()):
    directory = OUT / stage
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / 'tour.yml'
    path.write_text(yaml.safe_dump(dict(output_dir=str(directory), settle_seconds=1.5, exit=True, shots=shots),
                                   sort_keys=False))
    record = directory / 'run.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run([SLOT, '6', REPO / 'tools/run_game.sh', '--isolated', f'vc1wyrm_{stage}_{int(time.time())}',
                        '--binary', REPO / 'build-hesper/game/openyamm', '--assets', ROOT, '--world', 'mm6',
                        '--map', map_name, '--position', *map(str, camera), '--yaw-radians', str(yaw),
                        '--pitch-degrees', '0', '--set', 'debug.actor_models=true', '--set', 'debug.immortal=true',
                        '--set', f'debug.screenshot_tour_path={path}', '--warmup', '3',
                        '--seconds', str(40 + 8 * len(shots)), *extra],
                       cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream, stderr=stream)
    found = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    if found and (Path(found[1]) / 'game.log').exists():
        shutil.copy2(Path(found[1]) / 'game.log', directory / 'game.log')
    files = [directory / f'{i:02d}-{s["name"]}.png' for i, s in enumerate(shots, 1)]
    print(stage, 'captured', sum(f.exists() and f.stat().st_mtime_ns >= start for f in files), 'of', len(files))


def clips_tour():
    """A whelp model (scale 0.143 of the model = 260 units) played through its clips in front of the camera."""
    map_name, camera, yaw = 'hh_d09.blv', (-4256, 2900, -100), 1.5708
    x, y = camera[0], camera[1] + 520
    glb = 'worlds/hesper/models/hh_hellwyrm.glb'
    shots = []
    for clip, times in (('Bite', [0.2, 0.45]), ('Cast', [0.5, 0.9]), ('Walking', [0.3]), ('TakeOff', [0.9, 1.6]),
                        ('Death', [1.2, 3.4])):
        for t in times:
            cmds = ['model stop all', f'model spawn {glb} {x} {y} -256 14.3 3.5', f'model play 0 {clip}',
                    'model pause 0', f'model scrub 0 {t}']
            shots.append(dict(name=f'{clip}_{str(t).replace(".", "p")}', position=list(camera), yaw=yaw, pitch=-0.15, commands=cmds))
    return map_name, camera, yaw, shots


def sheet():
    rows = []
    for stage in ('outside', 'warrens', 'roost', 'clips'):
        for f in sorted((OUT / stage).glob('[0-9][0-9]-*.png')):
            rows.append((f'{stage}: {f.stem[3:]}', f))
    w, h = 640, 360
    cols = 3
    img = Image.new('RGB', (w * cols, h * ((len(rows) + cols - 1) // cols)), (10, 8, 8))
    d = ImageDraw.Draw(img)
    for i, (label, f) in enumerate(rows):
        im = Image.open(f).convert('RGB')
        im.thumbnail((w, h))
        img.paste(im, ((i % cols) * w, (i // cols) * h))
        d.rectangle(((i % cols) * w, (i // cols) * h, (i % cols) * w + 260, (i // cols) * h + 20), fill=(0, 0, 0))
        d.text(((i % cols) * w + 4, (i // cols) * h + 4), label, fill=(240, 230, 220))
    out = OUT.parent / 'ingame_sheet.jpg'
    img.save(out, quality=88)
    print('SHEET', out)


if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'sheet':
        sheet()
    elif what == 'clips':
        run('clips', *clips_tour())
    else:
        run(what, *lineup_tour(what))
