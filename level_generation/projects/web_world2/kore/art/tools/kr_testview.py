#!/usr/bin/env python3
"""In-game look at Kore's face textures before lane D's maps exist (lane T check only, nothing installed).

Builds an overlay folder (output/kore/T/overlay_<set>) that puts the cooked kr_* textures and their surface maps in
place of MM6 Ancient ship textures under their MM6 names, then takes engine screenshots of MM6's sci-fi.blv through
tools/run_game.sh --isolated (minimized, silent, timed exit) with lane E's published binary, inside one of Kore's
heavy slots (orchestrator/heavy_slot.sh 6).

  kr_testview.py overlay [--set rime|glass|heartwood|comb|granary|rot|sunworks]          from the runtime tree kr_tex.py install wrote
  kr_testview.py tour [--set rime|glass|heartwood|comb|granary|rot|sunworks] [--count N] output/kore/T/tour_<set>/NN-<name>.png and a contact sheet

Only finished faces (a cooked .oytex) are swapped: a placeholder's x2 PNG would lose to MM6's own x4 texture.
"""
import argparse
import os
import shutil
import subprocess
import time
from pathlib import Path

import yaml
from PIL import Image

REPO = Path(__file__).resolve().parents[6]
KORE = REPO / 'level_generation/projects/web_world2/kore'
STAGE = KORE / 'art/textures/work/runtime/worlds/kore'
OUT = REPO / 'output/kore/T'
GAME = REPO / 'output/kore/bin/openyamm'
SLOT = KORE / 'orchestrator/heavy_slot.sh'

# MM6's Ancient ship (sci-fi.blv) faces and the Kore face each stands in for, by role: walls, floors, trims, lights.
SWAPS = {
    # By how many faces of sci-fi.blv use each (strings in the BLV): swll4dk 809, swfloor2b 396, swgirder 226,
    # swll5dk 220, swall5 200, swrdk2 107, swankdk 107, swall1 93, swr2dk 68, swr4dk 66.
    'rime': {'swll4dk': 'kr_rawall', 'swll5dk': 'kr_racalm', 'swall5': 'kr_racalm', 'swall1': 'kr_rawall',
             'swankdk': 'kr_rafrost', 'swwala': 'kr_rawall', 'swfloor2b': 'kr_rafloor', 'swflora': 'kr_rafloor',
             'swflorb': 'kr_rafloor', 'swgirder': 'kr_ratrim', 'swcirc2': 'kr_ragrate', 'swrdk2': 'kr_racool',
             'swr2dk': 'kr_radrawr', 'swr4dk': 'kr_radrawr', 'swceilge': 'kr_raslab', 'swceilf': 'kr_raslab',
             'swhorzad': 'kr_raslab', 'swdoora': 'kr_radoor', 'swdoorb': 'kr_radoor', 'swdoorc': 'kr_rahatch'},
    'glass': {'swll4dk': 'kr_ghtile', 'swll5dk': 'kr_ghcalm', 'swall5': 'kr_ghcalm', 'swall1': 'kr_ghtile',
              'swankdk': 'kr_ghdado', 'swwala': 'kr_ghtile', 'swfloor2b': 'kr_ghflag', 'swflora': 'kr_ghflag',
              'swflorb': 'kr_ghflag', 'swgirder': 'kr_ghtrim', 'swcirc2': 'kr_ghchan', 'swrdk2': 'kr_ghbed',
              'swr2dk': 'kr_ghtile', 'swr4dk': 'kr_ghtile', 'swceilge': 'kr_ghcalm', 'swceilf': 'kr_ghcalm',
              'swhorzad': 'kr_ghcalm', 'swdoora': 'kr_ghdoor', 'swdoorb': 'kr_ghdoor', 'swdoorc': 'kr_ghgate'},
    # Wave 2 (2026-12-05): the amber sap windows and the capped cells stand on swrdk2 (lit panels, 107 faces).
    'heartwood': {'swll4dk': 'kr_hwbark', 'swll5dk': 'kr_hwsap', 'swall5': 'kr_hwsap', 'swall1': 'kr_hwbark',
                  'swankdk': 'kr_hwbark', 'swwala': 'kr_hwbark', 'swfloor2b': 'kr_hwflor', 'swflora': 'kr_hwmoss',
                  'swflorb': 'kr_hwflor', 'swgirder': 'kr_hwtrim', 'swcirc2': 'kr_hwfung', 'swrdk2': 'kr_hwambr',
                  'swr2dk': 'kr_hwbark', 'swr4dk': 'kr_hwsap', 'swceilge': 'kr_hwsap', 'swceilf': 'kr_hwbark',
                  'swhorzad': 'kr_hwseam', 'swdoora': 'kr_hwdoor', 'swdoorb': 'kr_hwdoor', 'swdoorc': 'kr_hwgate'},
    'comb': {'swll4dk': 'kr_cbcell', 'swll5dk': 'kr_cbwax', 'swall5': 'kr_cbwax', 'swall1': 'kr_cbcell',
             'swankdk': 'kr_cbprop', 'swwala': 'kr_cbcell', 'swfloor2b': 'kr_cbflor', 'swflora': 'kr_cbflor',
             'swflorb': 'kr_cbflor', 'swgirder': 'kr_cbfram', 'swcirc2': 'kr_cbcap', 'swrdk2': 'kr_cbcap',
             'swr2dk': 'kr_cbroyl', 'swr4dk': 'kr_cbprop', 'swceilge': 'kr_cbwax', 'swceilf': 'kr_cbwax',
             'swhorzad': 'kr_cbwax', 'swdoora': 'kr_cbdoor', 'swdoorb': 'kr_cbdoor', 'swdoorc': 'kr_cbgate'},
    # Wave 3 (2026-12-05): the glowing vents stand on swrdk2 (lit panels), the chaff on swcirc2.
    'granary': {'swll4dk': 'kr_grflut', 'swll5dk': 'kr_grcalm', 'swall5': 'kr_grcalm', 'swall1': 'kr_grflut',
                'swankdk': 'kr_grpier', 'swwala': 'kr_grflut', 'swfloor2b': 'kr_grtile', 'swflora': 'kr_grseed',
                'swflorb': 'kr_grtile', 'swgirder': 'kr_grband', 'swcirc2': 'kr_grchaf', 'swrdk2': 'kr_grvent',
                'swr2dk': 'kr_grbelt', 'swr4dk': 'kr_grpier', 'swceilge': 'kr_grroof', 'swceilf': 'kr_grroof',
                'swhorzad': 'kr_grband', 'swdoora': 'kr_grdoor', 'swdoorb': 'kr_grdoor', 'swdoorc': 'kr_grgate'},
    # The glowing caps stand on swrdk2 and swcirc2; the veil (laid translucent by D10's map) is not tried here.
    'rot': {'swll4dk': 'kr_rtloam', 'swll5dk': 'kr_rtstone', 'swall5': 'kr_rtloam', 'swall1': 'kr_rtsacs',
            'swankdk': 'kr_rtstone', 'swwala': 'kr_rtloam', 'swfloor2b': 'kr_rtcomp', 'swflora': 'kr_rtcomp',
            'swflorb': 'kr_rtcomp', 'swgirder': 'kr_rttrim', 'swcirc2': 'kr_rtcaps', 'swrdk2': 'kr_rtcaps',
            'swr2dk': 'kr_rtroot', 'swr4dk': 'kr_rtsacs', 'swceilge': 'kr_rtroot', 'swceilf': 'kr_rtroot',
            'swhorzad': 'kr_rttrim', 'swdoora': 'kr_rtdoor', 'swdoorb': 'kr_rtdoor', 'swdoorc': 'kr_rtgate'},
    'sunworks': {'swll4dk': 'kr_swgold', 'swll5dk': 'kr_swcalm', 'swall5': 'kr_swcalm', 'swall1': 'kr_swmirr',
                 'swankdk': 'kr_swgril', 'swwala': 'kr_swgold', 'swfloor2b': 'kr_swdeck', 'swflora': 'kr_swdeck',
                 'swflorb': 'kr_swdeck', 'swgirder': 'kr_swring', 'swcirc2': 'kr_swseam', 'swrdk2': 'kr_swshut',
                 'swr2dk': 'kr_swcomb', 'swr4dk': 'kr_swgril', 'swceilge': 'kr_swcomb', 'swceilf': 'kr_swcomb',
                 'swhorzad': 'kr_swseam', 'swdoora': 'kr_swdoor', 'swdoorb': 'kr_swdoor', 'swdoorc': 'kr_swgate'},
}


def overlay_dir(name):
    return OUT / f'overlay_{name}'


def cmd_overlay(args):
    overlay = overlay_dir(args.set)
    if overlay.exists():
        shutil.rmtree(overlay)
    for folder in ('textures_x4', 'surface_materials_x4'):
        (overlay / 'worlds/mm6' / folder).mkdir(parents=True)
    swapped = []
    for mm6, kr in SWAPS[args.set].items():
        cooked = STAGE / 'textures_x4' / f'{kr}.oytex'
        if not cooked.exists():
            continue
        shutil.copy2(cooked, overlay / 'worlds/mm6/textures_x4' / f'{mm6}.oytex')
        for kind in 'nd':
            source = STAGE / 'surface_materials_x4' / f'{kr}_{kind}.oytex'
            if source.exists():
                shutil.copy2(source, overlay / 'worlds/mm6/surface_materials_x4' / f'{mm6}_{kind}.oytex')
        swapped.append(f'{mm6}={kr}')
    print('overlay', overlay, len(swapped), 'textures:', ' '.join(swapped))


def cmd_tour(args):
    scene = yaml.safe_load((REPO / 'assets_dev/worlds/mm6/maps/sci-fi.scene.yml').read_text())
    shots = []
    for spawn in scene.get('spawns', [])[:args.count]:
        p = spawn['position']
        for view, yaw in enumerate((0.0, 2.1, 4.2)):
            shots.append({'name': f's{spawn["spawn_index"]}_y{view}', 'position': [p['x'], p['y'], p['z'] + 4],
                          'yaw': yaw, 'pitch': 0.0})
    if shots:
        # Review shots have the HUD off; the ship's monsters stand in front of the walls: kill them once.
        shots[0]['commands'] = ['render hud off', 'actor kill 100000']
    out = OUT / f'tour_{args.set}'
    out.mkdir(parents=True, exist_ok=True)
    tour = OUT / f'tour_{args.set}.yml'
    tour.write_text(yaml.safe_dump({'output_dir': str(out), 'settle_seconds': 1.5, 'exit': True, 'shots': shots}))
    env = dict(os.environ, SDL_AUDIODRIVER='dummy')
    # --in-slot: called from a script that already holds one of Kore's heavy slots (no second slot while holding one).
    command = ([] if args.in_slot else [str(SLOT), '6']) + [
               str(REPO / 'tools/run_game.sh'), '--isolated', f'kore-T-{args.set}',
               '--binary', str(GAME), '--world', 'mm6', '--map', 'sci-fi.blv',
               '--extra-mount', str(overlay_dir(args.set)), '--warmup', '5', '--seconds', str(30 + 3 * len(shots)),
               '--set', f'debug.screenshot_tour_path={tour}', '--set', 'video.surface_materials=true',
               '--set', 'video.resolution=1600x900']
    started = time.time_ns()
    subprocess.run(command, env=env, check=True, cwd=REPO)
    paths = []
    for i, shot in enumerate(shots, 1):
        path = out / f'{i:02}-{shot["name"]}.png'
        if not path.exists() or path.stat().st_mtime_ns < started:
            raise SystemExit(f'missing capture: {path}')
        paths.append(path)
    cell = (480, 270)
    sheet = Image.new('RGB', (cell[0] * 3, cell[1] * ((len(paths) + 2) // 3)), (20, 20, 20))
    for i, path in enumerate(paths):
        sheet.paste(Image.open(path).convert('RGB').resize(cell, Image.LANCZOS), ((i % 3) * cell[0], (i // 3) * cell[1]))
    target = OUT.parent / 'review/T' / f'testview_{args.set}.jpg'
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target, quality=88)
    print(f'{len(shots)} captures in {out}; sheet {target}')


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest='command', required=True)
    overlay = sub.add_parser('overlay')
    overlay.add_argument('--set', choices=list(SWAPS), default='rime')
    tour = sub.add_parser('tour')
    tour.add_argument('--set', choices=list(SWAPS), default='rime')
    tour.add_argument('--in-slot', action='store_true')
    tour.add_argument('--count', type=int, default=3)
    args = parser.parse_args()
    {'overlay': cmd_overlay, 'tour': cmd_tour}[args.command](args)


if __name__ == '__main__':
    main()
