"""Lane KC: every tier of each Hesper family side by side, in game, at fighting distance.

    kc_capture.py outside|inside [--families kreegan hounds ...]

outside: Kreegfall's Ashgate square under its sky; inside: D04's Brood Nest. One screenshot per family: the
native actors are parked out of the way first, then the family's rows are summoned in a line across the view
(spaced by their radii, facing the party three-quarter, immobile, not hostile), shot, and parked before the next.
Shots land in output/hesper_hive/KC/ingame/<setting>/; kc_capture.py sheet joins both settings into
output/hesper_hive/KC/ingame_after.jpg.
"""
import argparse
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

from PIL import Image, ImageDraw, ImageFont
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
ROOT = REPO / 'output/hesper_hive/root'
OUT = REPO / 'output/hesper_hive/KC/ingame'
# map, camera (x, y, z), yaw (radians), far parking spot
STAGES = {
    'outside': ('hh_kreegfall.odm', (-2700, -7168, 1352), 1.5708, (-2048, -12500)),
    'inside': ('hh_d04.blv', (0, 5800, -96), 1.5708, None),
}
FAMILIES = {
    'kreegan': [10010, 10011, 10012, 10019],
    'pitlords': [10140, 10141, 10142, 10149, 10148],
    'hounds': [10020, 10021, 10022, 10029, 10023, 10028],
    'cinderlings': [10030, 10031, 10032, 10039],
    'pyregogs': [10040, 10041, 10042, 10049],
    'brood': [10080, 10081, 10082, 10083, 10089, 10100],
    'bloats': [10110, 10111, 10112, 10119],
    'crawlers': [10090, 10091, 10092],
    'gloamers': [10130, 10131, 10132],
    'ashkites': [10060, 10061, 10062],
    'lancers': [10160, 10161, 10162, 10169],        # V-C2-demon (map 2)
    'harrowers': [10170, 10171, 10172, 10179],      # V-C2-demon (map 2)
    'machines2': [10190, 10191, 10192, 10193, 10200, 10201],  # V-C2-machine (map 2)
    'nobles': [10180, 10181, 10182],                # V-C2-noble (map 2)
}


def descriptors():
    rows = {}
    table = ROOT / 'worlds/hesper/data_tables/monster_descriptors.txt'
    for line in table.read_text().splitlines():
        cells = line.split('\t')
        if cells and cells[0].isdigit():
            rows[int(cells[0])] = (cells[1], int(cells[2]), int(cells[3]))
    return rows


def tour(setting, families):
    _, camera, yaw, park = STAGES[setting]
    if park is None:
        # Indoors an actor moves only within reach of where it stands: park it just behind the camera.
        park = (round(camera[0] - math.cos(yaw) * 420), round(camera[1] - math.sin(yaw) * 420))
    table = descriptors()
    forward = (math.cos(yaw), math.sin(yaw))
    side = (-math.sin(yaw), math.cos(yaw))
    directory = OUT / setting
    directory.mkdir(parents=True, exist_ok=True)
    shots = []
    clear = ('lua for i=0,2000 do local x,y,z=evt.GetMapActorPosition(i) if x then '
             f'local fz=evt.FloorHeight({park[0]},{park[1]},{camera[2] + 120}) or z '
             f'evt.SetMapActorPosition(i,{park[0]},{park[1]},fz) '
             'evt.SetActorImmobile(i,true) end end')
    for number, family in enumerate(families):
        ids = FAMILIES[family]
        heights = [table[m][1] for m in ids]
        # Footprint, not collision radius: the scaled Brood D and Mother spread their legs far past theirs.
        radii = [max(table[m][2], table[m][1] * 0.45) for m in ids]
        width = sum(2 * r for r in radii) + 90 * (len(ids) - 1)
        small = max(heights) < 120
        distance = max(620 if small else 750, width / 1.25, max(heights) * 2.2)
        if setting == 'inside':
            distance = min(distance, 1050)  # the Brood Nest is 2,500 deep
        commands = [clear] if number == 0 else []
        commands.append(f'lua for k=1,8 do local v=evt.GetMapVar(\'kc_\'..k) if v and v>0 then '
                        f'local fz=evt.FloorHeight({park[0]},{park[1]},{camera[2] + 120}) or 0 '
                        f'evt.SetMapActorPosition(v-1,{park[0]},{park[1]},fz) evt.SetMapVar(\'kc_\'..k,0) end end')
        offset = -width / 2
        for slot, (monster, radius) in enumerate(zip(ids, radii)):
            lateral = offset + radius
            offset += 2 * radius + 90
            x = round(camera[0] + forward[0] * distance + side[0] * -lateral)
            y = round(camera[1] + forward[1] * distance + side[1] * -lateral)
            facing = round((math.degrees(yaw) + 200) % 360)
            commands.append(
                f'lua local z=evt.FloorHeight({x},{y},{camera[2] + 120}) or {camera[2]} '
                f'local n,ids=evt.SummonMonstersById{{monster={monster},count=1,radius=0,x={x},y={y},z=z,'
                f'yawDegrees={facing},hostile=false}} assert(n==1) evt.SetActorImmobile(ids[1],true) '
                f'evt.SetMapVar(\'kc_{slot + 1}\',ids[1]+1)')
        # Looking down a little lifts the line-up above the portrait frame at the bottom of the HUD.
        pitch = (-0.22 if max(heights) < 250 else -0.12) if setting == 'outside' else -0.07
        if small:
            pitch -= 0.12
        shots.append(dict(name=family, position=list(camera), yaw=yaw, pitch=pitch,
                          commands=commands))
    path = directory / 'tour.yml'
    path.write_text(yaml.safe_dump(dict(output_dir=str(directory), settle_seconds=1.5, exit=True, shots=shots),
                                   sort_keys=False))
    return path, shots


def run(setting, families):
    map_name, camera, yaw, _ = STAGES[setting]
    path, shots = tour(setting, families)
    directory = path.parent
    record = directory / 'run.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run([PROJECT / 'tools/slot.sh', '6', REPO / 'tools/run_game.sh', '--isolated',
                        f'kc_{setting}_{int(time.time())}', '--binary', os.environ.get('KC_BINARY', REPO / 'build-hesper/game/openyamm'),
                        '--assets', ROOT, '--world', 'mm6', '--map', map_name, '--position', *map(str, camera),
                        '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'debug.actor_models=true',
                        '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={path}',
                        '--warmup', '3', '--seconds', str(30 + 8 * len(shots))],
                       check=True, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream,
                       stderr=stream)
    found = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    if found:
        shutil.copy2(Path(found[1]) / 'game.log', directory / 'game.log')
    files = [directory / f'{index:02d}-{s["name"]}.png' for index, s in enumerate(shots, 1)]
    missing = [f.name for f in files if not f.exists() or f.stat().st_mtime_ns < start]
    print(setting, 'captured', len(shots) - len(missing), 'missing', missing, flush=True)


def font(size):
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
    except OSError:
        return ImageFont.load_default()


def sheet(out):
    settings = list(STAGES)
    columns = []
    for setting in settings:
        files = sorted((OUT / setting).glob('[0-9][0-9]-*.png'))
        columns.append({f.stem.split('-', 1)[1]: f for f in files})
    families = [f for f in FAMILIES if any(f in c for c in columns)]
    width, height = 800, 450
    image = Image.new('RGB', (width * len(settings), height * len(families) + 30), (12, 10, 10))
    draw = ImageDraw.Draw(image)
    for column, setting in enumerate(settings):
        draw.text((column * width + 8, 6), {'outside': 'Kreegfall, Ashgate square',
                                            'inside': 'D04, the Brood Nest'}[setting], fill=(235, 220, 200),
                  font=font(18))
        for row, family in enumerate(families):
            if family in columns[column]:
                shot = Image.open(columns[column][family]).convert('RGB')
                # Crop the HUD-free middle band where the line-up stands.
                w, h = shot.size
                # The middle band where the line-up stands, above the portrait frame.
                top = int(h * (0.22 if setting == 'outside' else 0.14))
                shot = shot.crop((int(w * 0.08), top, int(w * 0.92), top + int(w * 0.84 * 9 / 16)))
                image.paste(shot.resize((width, height), Image.LANCZOS), (column * width, 30 + row * height))
            draw.rectangle((column * width, 30 + row * height, column * width + 260, 30 + row * height + 26),
                           fill=(0, 0, 0))
            draw.text((column * width + 6, 33 + row * height), family, fill=(240, 235, 225), font=font(18))
    image.save(out, quality=88)
    print('SHEET', out, image.size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('setting', choices=list(STAGES) + ['sheet'])
    parser.add_argument('--families', nargs='*', default=list(FAMILIES))
    args = parser.parse_args()
    if args.setting == 'sheet':
        sheet(REPO / 'output/hesper_hive/KC/ingame_after.jpg')
    else:
        run(args.setting, args.families)
