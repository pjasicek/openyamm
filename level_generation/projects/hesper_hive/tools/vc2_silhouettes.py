"""Lane V-C2: the H-73 silhouette sheet. Every Hesper boss (map 1 and map 2) side by side in game, then as black
outlines.

    vc2_silhouettes.py capture outside|inside   line-ups on the live root (output/hesper_hive/root; read only)
    vc2_silhouettes.py sheet                     output/hesper_hive/V-C2/sheet/silhouettes.jpg
    vc2_silhouettes.py root                      (old route) scratch root rebinding host rows, before map-2 rows existed

Since V-W's map-2 rows exist (2026-11-26), every boss is summoned by its own row id (`evt.SummonMonstersById`) on the
live root: nothing is rebound. Each group is captured twice from the same camera (empty, then the line-up); the
silhouettes are the pixels that differ (morphological cleanup), drawn black on pale grey with the bosses' names.
"""
import argparse
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import yaml

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
CREATURES = REPO / 'level_generation/creatures'
LIVE = REPO / 'output/hesper_hive/root'
OUT = REPO / 'output/hesper_hive/V-C2/sheet'
ROOT = OUT / 'root'
ACTORS = 'worlds/hesper/models/actors.yml'

# label, project, descriptor (the projects' binding.yml); bosses first, then the family references.
BOSSES = [
    ('Forgemaster', 'hh_lancer_claude', 'HH Forgemaster'),
    ('Conductor', 'hh_noble_bosses_claude', 'HH Conductor'),
    ('Gatekeeper', 'hh_nobles_claude', 'HH Gatekeeper'),
    ('Ssekh', 'hh_nobles_claude', 'HH Lady Ssekh'),
    ('Mraal', 'hh_nobles_claude', 'HH Lord Mraal'),
    ('Xith', 'hh_nobles_claude', 'HH Lord Xith'),
    ('Hierarch', 'hh_noble_bosses_claude', 'HH Hierarch'),
    ('Vreth', 'hh_harrower_claude', 'HH Huntmaster Vreth'),
]
FAMILY = [
    ('Noble A', 'hh_nobles_claude', 'HH Noble A'),
    ('Lancer A', 'hh_lancer_claude', 'HH Lancer A'),
    ('Harrower A', 'hh_harrower_claude', 'HH Harrower A'),
]
# Existing rows lent to the line-up (their own models are unbound in the scratch root only).
HOSTS = [10010, 10011, 10012, 10019, 10020, 10021, 10022, 10023, 10028, 10029, 10140]
# Live route (rows exist): label -> row id, line-up groups (labels, spacing).
ROWS = {
    'Forgemaster': 10169, 'Conductor': 10185, 'Gatekeeper': 10189, 'Ssekh': 10186, 'Mraal': 10187, 'Xith': 10188,
    'Hierarch': 10184, 'Vreth': 10179, 'Matriarch': 10229, 'Hive Queen': 10239,
    'Vharg': 10019, 'Three-Jaws': 10028, 'Ashjaw': 10029, 'Crucible Mother': 10039, 'High Pyre': 10049,
    'Custodian': 10059, 'Brood Mother': 10089, 'Swollen': 10119, 'Gullet Maw': 10129, 'Sin-Harvester': 10148,
    'Ossuary Tyrant': 10149,
    'Noble A': 10180, 'Lancer A': 10160, 'Harrower A': 10170, 'Kreegan A': 10010, 'Pit Lord A': 10140,
}
LIVE_GROUPS = [
    ('map2', ['Forgemaster', 'Conductor', 'Gatekeeper', 'Ssekh', 'Mraal', 'Xith', 'Hierarch', 'Vreth'], 290, 200),
    ('map2_side', ['Forgemaster', 'Conductor', 'Gatekeeper', 'Ssekh', 'Mraal', 'Xith', 'Hierarch', 'Vreth'], 290, 270),
    ('map1', ['Vharg', 'Three-Jaws', 'Ashjaw', 'Crucible Mother', 'High Pyre', 'Custodian', 'Sin-Harvester',
              'Ossuary Tyrant'], 290, 200),
    ('giants', ['Brood Mother', 'Swollen', 'Gullet Maw', 'Matriarch', 'Hive Queen'], 620, 200),
    ('families', ['Kreegan A', 'Noble A', 'Lancer A', 'Harrower A', 'Pit Lord A', 'Gatekeeper', 'Forgemaster',
                  'Vreth'], 300, 200),
]
STAGES = {
    'outside': ('hh_vharakesh.odm', (-23552, -21504, 1600), 0.0, (-23552, -24064)),  # the Shelf at the Gap arrival, open crust to the east
    'kreegfall': ('hh_kreegfall.odm', (-2700, -7168, 1352), 1.5708, (-2048, -12500)),
    'inside': ('hh_d04.blv', (0, 5800, -96), 1.5708, None),
}
SPACING = 300


def descriptor_rows(root):
    rows = {}
    for line in (root / 'worlds/hesper/data_tables/monster_descriptors.txt').read_text().splitlines():
        cells = line.split('\t')
        if cells and cells[0].isdigit():
            rows[int(cells[0])] = cells[1]
    return rows


def binding(project, descriptor):
    data = yaml.safe_load((CREATURES / project / 'binding.yml').read_text()) or {}
    entries = data if isinstance(data, list) else data.get('actors') or []
    for entry in entries:
        if entry.get('descriptor') == descriptor:
            return entry
    raise SystemExit(f'{project}/binding.yml has no {descriptor}')


def make_root():
    if ROOT.exists():
        shutil.rmtree(ROOT)
    OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run(['cp', '-al', str(LIVE), str(ROOT)], check=True)
    names = descriptor_rows(ROOT)
    actors = yaml.safe_load((ROOT / ACTORS).read_text())
    cast = BOSSES + FAMILY
    hosts = {}
    entries = []
    for (label, project, descriptor), host in zip(cast, HOSTS):
        entry = dict(binding(project, descriptor))
        model = entry.get('model', '')
        if not (ROOT / model).exists():
            print('not installed, skipped:', label, model)
            continue
        entry['descriptor'] = names[host]
        entries.append(entry)
        hosts[label] = host
    taken = {e['descriptor'] for e in entries}
    actors['actors'] = [e for e in actors['actors'] if e['descriptor'] not in taken] + entries
    target = ROOT / ACTORS
    target.unlink()  # a hard link: never write through it into the live root
    target.write_text(yaml.safe_dump(actors, sort_keys=False))
    (OUT / 'hosts.yml').write_text(yaml.safe_dump(hosts, sort_keys=False))
    print('root', ROOT, hosts)


def lineup_commands(labels, hosts, camera, yaw, distance, park, turn=200, spacing=SPACING):
    forward = (math.cos(yaw), math.sin(yaw))
    side = (-math.sin(yaw), math.cos(yaw))
    commands = [f'lua for k=1,12 do local v=evt.GetMapVar(\'vc2_\'..k) if v and v>0 then '
                f'local fz=evt.FloorHeight({park[0]},{park[1]},{camera[2] + 120}) or 0 '
                f'evt.SetMapActorPosition(v-1,{park[0]},{park[1]},fz) evt.SetMapVar(\'vc2_\'..k,0) end end']
    width = spacing * (len(labels) - 1)
    for slot, label in enumerate(labels):
        lateral = -width / 2 + slot * spacing
        x = round(camera[0] + forward[0] * distance - side[0] * lateral)
        y = round(camera[1] + forward[1] * distance - side[1] * lateral)
        facing = round((math.degrees(yaw) + turn) % 360)
        commands.append(
            f'lua local z=evt.FloorHeight({x},{y},{camera[2] + 120}) or {camera[2]} '
            f'local n,ids=evt.SummonMonstersById{{monster={hosts[label]},count=1,radius=0,x={x},y={y},z=z,'
            f'yawDegrees={facing},hostile=false}} assert(n==1) evt.SetActorImmobile(ids[1],true) '
            f'evt.SetMapVar(\'vc2_{slot + 1}\',ids[1]+1)')
    return commands


def capture(setting):
    hosts = yaml.safe_load((OUT / 'hosts.yml').read_text())
    map_name, camera, yaw, park = STAGES[setting]
    if park is None:
        park = (round(camera[0] - math.cos(yaw) * 420), round(camera[1] - math.sin(yaw) * 420))
    directory = OUT / setting
    directory.mkdir(parents=True, exist_ok=True)
    clear = ('lua for i=0,2000 do local x,y,z=evt.GetMapActorPosition(i) if x then '
             f'local fz=evt.FloorHeight({park[0]},{park[1]},{camera[2] + 120}) or z '
             f'evt.SetMapActorPosition(i,{park[0]},{park[1]},fz) '
             'evt.SetActorImmobile(i,true) end end')
    bosses = [b[0] for b in BOSSES if b[0] in hosts]
    family = [f[0] for f in FAMILY if f[0] in hosts]
    groups = [('bosses', bosses, 200), ('bosses_side', bosses, 270), ('bosses_left', bosses[:4], 200),
              ('bosses_right', bosses[4:], 200),
              ('families', family + [b for b in ('Gatekeeper', 'Forgemaster', 'Vreth') if b in hosts], 200)]
    shots = [dict(name='empty', position=list(camera), yaw=yaw, pitch=-0.10, commands=[clear])]
    for name, labels, turn in groups:
        if not labels:
            continue
        distance = max(900, SPACING * len(labels) / 1.1)
        if setting == 'inside':
            distance = min(distance, 1300)
        commands = lineup_commands(labels, hosts, camera, yaw, distance, park, turn)
        shots.append(dict(name=f'{name}_empty', position=list(camera), yaw=yaw, pitch=-0.10,
                          commands=commands[:1]))
        shots.append(dict(name=name, position=list(camera), yaw=yaw, pitch=-0.10, commands=commands[1:]))
    (directory / 'labels.yml').write_text(yaml.safe_dump({n: l for n, l, _ in groups}, sort_keys=False))
    tour = directory / 'tour.yml'
    tour.write_text(yaml.safe_dump(dict(output_dir=str(directory), settle_seconds=2.0, exit=True, shots=shots),
                                   sort_keys=False))
    record = directory / 'run.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run([PROJECT / 'tools/vc2_heavy.sh', '6', REPO / 'tools/run_game.sh', '--isolated',
                        f'vc2_sheet_{setting}_{int(time.time())}', '--binary', REPO / 'build-hesper/game/openyamm',
                        '--assets', ROOT, '--world', 'mm6', '--map', map_name, '--position', *map(str, camera),
                        '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'debug.actor_models=true',
                        '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={tour}',
                        '--warmup', '3', '--seconds', str(40 + 8 * len(shots))],
                       check=True, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream,
                       stderr=stream)
    found = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    if found:
        shutil.copy2(Path(found[1]) / 'game.log', directory / 'game.log')
        log = (directory / 'game.log').read_text()
        problems = [l for l in log.splitlines() if 'model load failed' in l.lower() or 'not found' in l]
        print('problems', problems[:8])
    for index, shot in enumerate(shots, 1):
        path = directory / f'{index:02d}-{shot["name"]}.png'
        print(path.name, path.exists() and path.stat().st_mtime_ns > start)


def capture_live(setting):
    """Line-ups by row id on the live root (rows exist since 2026-11-26): LIVE_GROUPS, one empty frame per group."""
    map_name, camera, yaw, park = STAGES[setting]
    if park is None:
        park = (round(camera[0] - math.cos(yaw) * 420), round(camera[1] - math.sin(yaw) * 420))
    directory = OUT / setting
    directory.mkdir(parents=True, exist_ok=True)
    clear = ('lua for i=0,2000 do local x,y,z=evt.GetMapActorPosition(i) if x then '
             f'local fz=evt.FloorHeight({park[0]},{park[1]},{camera[2] + 120}) or z '
             f'evt.SetMapActorPosition(i,{park[0]},{park[1]},fz) '
             'evt.SetActorImmobile(i,true) end end')
    shots = [dict(name='empty', position=list(camera), yaw=yaw, pitch=-0.10, commands=[clear])]
    for name, labels, spacing, turn in LIVE_GROUPS:
        distance = max(900, spacing * len(labels) / 1.9)   # V-C2b: closer, the first pass left 70 px figures
        if setting == 'inside':
            distance = min(distance, 1300)
        commands = lineup_commands(labels, ROWS, camera, yaw, distance, park, turn, spacing)
        shots.append(dict(name=f'{name}_empty', position=list(camera), yaw=yaw, pitch=-0.10, commands=commands[:1]))
        shots.append(dict(name=name, position=list(camera), yaw=yaw, pitch=-0.10, commands=commands[1:]))
    (directory / 'labels.yml').write_text(yaml.safe_dump({n: l for n, l, _, _ in LIVE_GROUPS}, sort_keys=False))
    tour = directory / 'tour.yml'
    tour.write_text(yaml.safe_dump(dict(output_dir=str(directory), settle_seconds=2.5, exit=True, shots=shots),
                                   sort_keys=False))
    record = directory / 'run.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run([PROJECT / 'tools/vc2_heavy.sh', '6', REPO / 'tools/run_game.sh', '--isolated',
                        f'vc2b_sheet_{setting}_{int(time.time())}', '--binary', REPO / 'build-hesper/game/openyamm',
                        '--assets', LIVE, '--world', 'mm6', '--map', map_name, '--position', *map(str, camera),
                        '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'debug.actor_models=true',
                        '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={tour}',
                        '--warmup', '3', '--seconds', str(40 + 8 * len(shots))],
                       check=True, cwd=REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream,
                       stderr=stream)
    found = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    if found:
        shutil.copy2(Path(found[1]) / 'game.log', directory / 'game.log')
        log = (directory / 'game.log').read_text()
        problems = [l for l in log.splitlines() if 'model load failed' in l.lower() or 'not found' in l]
        print('problems', problems[:8])
    for index, shot in enumerate(shots, 1):
        path = directory / f'{index:02d}-{shot["name"]}.png'
        print(path.name, path.exists() and path.stat().st_mtime_ns > start)



def font(size):
    try:
        return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', size)
    except OSError:
        return ImageFont.load_default()


def silhouette(full, empty):
    a = np.asarray(full.convert('RGB'), np.int16)
    b = np.asarray(empty.convert('RGB'), np.int16)
    diff = np.abs(a - b).max(-1) > 18
    mask = Image.fromarray((diff * 255).astype(np.uint8))
    mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.MaxFilter(3))
    # Embers, lava shimmer and the HUD's animated bits differ too: keep only figure-sized blobs.
    from scipy import ndimage
    labels, count = ndimage.label(np.asarray(mask) > 127)
    sizes = ndimage.sum(np.ones_like(labels), labels, range(1, count + 1))
    keep = np.isin(labels, 1 + np.flatnonzero(sizes >= 600))
    # Sky and cloud drift differ too: keep only blobs that reach down to the ground band.
    lowest = ndimage.maximum(np.indices(labels.shape)[0], labels, range(1, count + 1))
    keep &= np.isin(labels, 1 + np.flatnonzero(np.asarray(lowest) >= labels.shape[0] * 0.45))
    keep[:int(keep.shape[0] * 0.4), int(keep.shape[1] * 0.84):] = False  # the HUD's minimap and buttons (top right)
    mask = Image.fromarray((keep * 255).astype(np.uint8))
    out = Image.new('RGB', full.size, (214, 208, 200))
    out.paste((10, 8, 8), mask=mask)
    return out


def sheet():
    labels = {}
    rows = []
    for setting in STAGES:
        directory = OUT / setting
        if not directory.exists():
            continue
        labels = yaml.safe_load((directory / 'labels.yml').read_text())
        files = {f.stem.split('-', 1)[1]: f for f in directory.glob('[0-9][0-9]-*.png')}
        for name in labels:
            if name in files and f'{name}_empty' in files:
                shot = Image.open(files[name]).convert('RGB')
                sil = silhouette(shot, Image.open(files[f'{name}_empty']))
                w, h = shot.size
                box = (0, int(h * 0.12), w, int(h * 0.80))
                rows.append((f'{setting}: {name}  ({", ".join(labels[name])}, left to right)',
                             shot.crop(box), sil.crop(box)))
    if not rows:
        raise SystemExit('no captures')
    width = 960
    tiles = []
    for title, shot, sil in rows:
        scale = width / shot.size[0]
        size = (width, round(shot.size[1] * scale))
        tiles.append((title, shot.resize(size, Image.LANCZOS), sil.resize(size, Image.LANCZOS)))
    height = sum(t[1].size[1] + 34 for t in tiles)
    image = Image.new('RGB', (width * 2, height), (12, 10, 10))
    draw = ImageDraw.Draw(image)
    y = 0
    for title, shot, sil in tiles:
        draw.text((8, y + 6), title, fill=(240, 232, 220), font=font(18))
        image.paste(shot, (0, y + 34))
        image.paste(sil, (width, y + 34))
        y += shot.size[1] + 34
    out = OUT / 'silhouettes.jpg'
    image.save(out, quality=88)
    print('SHEET', out, image.size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['root', 'capture', 'capture_hosts', 'sheet'])
    parser.add_argument('setting', nargs='?', choices=list(STAGES))
    args = parser.parse_args()
    if args.action == 'root':
        make_root()
    elif args.action == 'capture':
        for setting in [args.setting] if args.setting else list(STAGES):
            capture_live(setting)
    elif args.action == 'capture_hosts':
        for setting in [args.setting] if args.setting else list(STAGES):
            capture(setting)
    else:
        sheet()
