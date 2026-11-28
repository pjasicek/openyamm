#!/usr/bin/env python3
"""In-game look at the Hesper face textures before lane D's maps exist (lane T check only, nothing installed).

Builds an overlay folder (output/hesper_hive/T/overlay) that puts the cooked hh_* textures and their surface maps in
place of MM6 Hive / Ancient ship textures under their MM6 names, then takes engine screenshots of MM6's hive.blv and
sci-fi.blv through tools/run_game.sh --extra-mount (isolated, minimized, silent, timed exit).

  hh_testview.py overlay --stage DIR [--set map2]   DIR = a root hh_tex.py install wrote (worlds/hesper/...)
  hh_testview.py tour hive|scifi [--set map2]       writes output/hesper_hive/T (map2: V-T)/tour_<map>/NN-<name>.png
"""
import argparse
import os
import shutil
import subprocess
import time
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[5]
OUT = REPO / 'output/hesper_hive/T'
OVERLAY = OUT / 'overlay'

SWAPS = {
    # MM6 Hive (hive.blv)
    'hvwl3a': 'hh_flesh_wall', 'hvwl3': 'hh_flesh_wall', 'hvwl1a': 'hh_chitin_panel', 'hvwl2a': 'hh_flesh_floor',
    'swfloor2b': 'hh_chitin_floor', 'hvflora': 'hh_obsidian_floor', 'hvflorb': 'hh_flesh_floor',
    'hvflori': 'hh_lava_crust', 'hvceilb': 'hh_basalt_rough', 'hvceila': 'hh_membrane', 'hvwl5a': 'hh_bone',
    'hvwl4a': 'hh_scorched_iron', 'hvwl6': 'hh_basalt_dressed', 'd1smbw': 'hh_basalt_dressed',
    'hvtrim1': 'hh_chitin_girder', 'hvtrim2': 'hh_chitin_girder', 'hvflorf': 'hh_ember_grate',
    'hvdore': 'hh_door_jaw', 'hvdorf': 'hh_door_iris', 'd5colum': 'hh_horn',
    # MM6 Ancient ship (sci-fi.blv)
    'swqur3': 'hh_alloy_wall', 'swankdk': 'hh_alloy_wall', 'swflorc': 'hh_alloy_floor', 'swll4dk': 'hh_alloy_light',
    'swcirc2': 'hh_alloy_floor', 'swall5': 'hh_alloy_wall', 'swwala': 'hh_alloy_wall', 'swgirder': 'hh_alloy_trim',
}

# Map 2's faces (lane V-T), on the same two MM6 maps: Hornholt, the court and the forge in the Hive, the Ruins of the
# Eaten in the Ancient ship (`overlay --set map2`, output/hesper_hive/V-T/overlay_faces).
SWAPS_MAP2 = {
    'hvwl3a': 'hh_spire_vent', 'hvwl3': 'hh_glass_cliff', 'hvwl1a': 'hh_forge_iron', 'hvwl2a': 'hh_resin_floor',
    'swfloor2b': 'hh_obsidian_gilt', 'hvflora': 'hh_resin_floor', 'hvflorb': 'hh_sulphur_crust',
    'hvflori': 'hh_molten_flow', 'hvceilb': 'hh_glass_cliff', 'hvceila': 'hh_forge_iron', 'hvwl5a': 'hh_bonegilt',
    'hvwl4a': 'hh_forge_iron', 'hvwl6': 'hh_bonegilt', 'hvdore': 'hh_portal', 'hvdorf': 'hh_portal',
    'swqur3': 'hh_alloy_overgrown', 'swankdk': 'hh_alloy_overgrown', 'swflorc': 'hh_alloy_floor_overgrown',
    'swcirc2': 'hh_hull_buried', 'swall5': 'hh_alloy_overgrown', 'swwala': 'hh_alloy_overgrown',
    'swgirder': 'hh_alloy_window',
}

MAPS = {'hive': 'hive.blv', 'scifi': 'sci-fi.blv'}


def overlay_dir(name):
    return REPO / 'output/hesper_hive/V-T/overlay_faces' if name == 'map2' else OVERLAY


def cmd_overlay(args):
    stage = Path(args.stage).resolve() / 'worlds/hesper'
    overlay = overlay_dir(args.set)
    if overlay.exists():
        shutil.rmtree(overlay)
    for folder in ('textures_x4', 'surface_materials_x4'):
        (overlay / 'worlds/mm6' / folder).mkdir(parents=True)
    for mm6, hh in (SWAPS_MAP2 if args.set == 'map2' else SWAPS).items():
        shutil.copy2(stage / 'textures_x4' / f'{hh}.oytex', overlay / 'worlds/mm6/textures_x4' / f'{mm6}.oytex')
        for kind in 'nd':
            source = stage / 'surface_materials_x4' / f'{hh}_{kind}.oytex'
            if source.exists():
                shutil.copy2(source, overlay / 'worlds/mm6/surface_materials_x4' / f'{mm6}_{kind}.oytex')
    swaps = SWAPS_MAP2 if args.set == 'map2' else SWAPS
    print('overlay', overlay, len(swaps), 'textures')


def cmd_tour(args):
    stem = MAPS[args.map]
    scene = yaml.safe_load((REPO / f'assets_dev/worlds/mm6/maps/{Path(stem).stem}.scene.yml').read_text())
    shots = []
    for spawn in scene.get('spawns', [])[:args.count]:
        p = spawn['position']
        for view, yaw in enumerate((0.0, 2.1, 4.2)):
            shots.append({'name': f's{spawn["spawn_index"]}_y{view}', 'position': [p['x'], p['y'], p['z'] + 4],
                          'yaw': yaw, 'pitch': 0.0})
    base = OUT.parent / 'V-T' if args.set == 'map2' else OUT
    out = base / f'tour_{args.map}'
    if args.set == 'map2' and shots:
        # The map's monsters stand in front of the walls; kill them once (corpses stay on the floor).
        shots[0]['commands'] = ['actor kill 100000']
    out.mkdir(parents=True, exist_ok=True)
    tour = base / f'tour_{args.map}.yml'
    tour.write_text(yaml.safe_dump({'output_dir': str(out), 'settle_seconds': 1.5, 'exit': True, 'shots': shots}))
    env = dict(os.environ, SDL_AUDIODRIVER='dummy')
    command = [str(REPO / 'level_generation/projects/hesper_hive/tools/slot.sh'), '6', str(REPO / 'tools/run_game.sh'),
               '--isolated', f'hhT_{args.map}', '--world', 'mm6', '--map', stem, '--extra-mount', str(overlay_dir(args.set)),
               '--warmup', '5', '--seconds', str(30 + 3 * len(shots)),
               '--set', f'debug.screenshot_tour_path={tour}', '--set', 'video.surface_materials=true']
    started = time.time_ns()
    subprocess.run(command, env=env, check=True)
    for i, shot in enumerate(shots, 1):
        path = out / f'{i:02}-{shot["name"]}.png'
        if not path.exists() or path.stat().st_mtime_ns < started:
            raise SystemExit(f'missing capture: {path}')
    print(f'{len(shots)} captures in {out}')


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='command', required=True)
    overlay = sub.add_parser('overlay')
    overlay.add_argument('--stage', required=True)
    overlay.add_argument('--set', choices=['slice1', 'map2'], default='slice1')
    tour = sub.add_parser('tour')
    tour.add_argument('map', choices=list(MAPS))
    tour.add_argument('--set', choices=['slice1', 'map2'], default='slice1')
    tour.add_argument('--count', type=int, default=4)
    args = parser.parse_args()
    {'overlay': cmd_overlay, 'tour': cmd_tour}[args.command](args)


if __name__ == '__main__':
    main()
