#!/usr/bin/env python3
"""The gate for world.yml backFaceCulling (devdocs/BACK_FACE_CULLING.md): which faces culling would hide.

    tools/back_face_culling/survey.py --output output/back_face_culling_survey [--world mm6 ...] [--map out01.odm ...]

For every map of the chosen worlds (default MM6, MM7, MM8; ODM and BLV) the game exports its faces with what the
renderer decides (`openyamm --headless-export-face-culling`, the same code the game runs), then Blender casts rays
behind every face `original` culls (rays.py). The report lists, per map, the faces with no coplanar opposite twin whose
back is visible from open space, sorted by the area seen from behind, with a camera pose behind each; and the faces
whose winding disagrees with their stored plane normal (culling would hide them from the front). Writes
<output>/exports/*.json, <output>/report.json, <output>/SURVEY.md and <output>/tours/<world>_<map>.yml (the top
entries of each map as an engine screenshot tour).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def locked(lock):
    return ['flock', str(lock)] if lock else []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--world', action='append')
    parser.add_argument('--map', action='append')
    parser.add_argument('--game-binary', type=Path, default=ROOT / 'build/game/openyamm')
    parser.add_argument('--assets', type=Path, default=ROOT / 'assets_dev')
    parser.add_argument('--skip-export', action='store_true', help='reuse the exports already in the output')
    parser.add_argument('--tour-entries', type=int, default=6)
    parser.add_argument('--lock', type=Path, help='a flock file each export and the ray pass hold while they run')
    args = parser.parse_args()
    worlds = args.world or ['mm6', 'mm7', 'mm8']
    exports_dir = args.output / 'exports'
    exports_dir.mkdir(parents=True, exist_ok=True)
    exports = []
    for world in worlds:
        maps = sorted(p for p in (args.assets / 'worlds' / world / 'maps').iterdir()
                      if p.suffix.lower() in ('.odm', '.blv') and (not args.map or p.name in args.map))
        wanted = [(path, exports_dir / f'{world}_{path.stem}.json') for path in maps]
        missing = [(path, export) for path, export in wanted if not args.skip_export or not export.exists()]
        if missing:
            # One game process per world exports all its maps after one load of the game data.
            listing = exports_dir / f'{world}.list'
            listing.write_text(''.join(f'{path.name} {export.resolve()}\n' for path, export in missing))
            result = subprocess.run(
                locked(args.lock) + [str(ROOT / 'tools/heavy.sh'), '8', str(args.game_binary), '--asset-root',
                                     str(args.assets), '--world', world, '--headless-export-face-culling',
                                     f'@{listing}', str(exports_dir)],
                cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            if result.returncode != 0:
                print('EXPORT FAILURES', world, result.stdout[-3000:], file=sys.stderr, flush=True)
        for path, export in wanted:
            if export.exists():
                exports.append(export)
            else:
                print('NO EXPORT', world, path.name, file=sys.stderr, flush=True)
    report = args.output / 'report.json'
    subprocess.run(locked(args.lock) + [str(ROOT / 'tools/heavy.sh'), '8', 'blender', '--background', '--factory-startup', '--python-exit-code', '1', '--python',
                    str(Path(__file__).with_name('rays.py')), '--', str(report)] + [str(e) for e in exports],
                   cwd=ROOT, check=True)
    results = json.loads(report.read_text())
    write_summary(args.output, results, args.tour_entries)


def write_summary(output, results, tour_entries):
    lines = ['# Back-face culling survey', '',
             'Faces `original` culling hides that have no coplanar opposite twin and whose back is visible from open '
             'space (tools/back_face_culling/survey.py). `visible`: square units seen from behind (area x openness).',
             '', '| World | Map | Faces | Culled | Twins | See-through twins | Flagged | Visible | Winding mismatches |',
             '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for result in sorted(results, key=lambda r: -r['flagged_visible']):
        lines.append(f"| {result['world']} | {result['map']} | {result['faces']} | {result['candidates']} | "
                     f"{result['twins']} | {result['see_through_twins']} | {result['flagged_count']} | "
                     f"{result['flagged_visible']} | {len(result['winding_mismatch'])} |")
    everything = [(result, entry) for result in results for entry in result['flagged']]
    everything.sort(key=lambda pair: -pair[1]['visible'])
    lines += ['', '## Top 80 faces by area seen from behind', '',
              '| World | Map | Face | Model | Texture | Area | Visible | Share | Centre |',
              '| --- | --- | --- | --- | --- | ---: | ---: | ---: | --- |']
    for result, entry in everything[:80]:
        owner = entry.get('model_name', f"sector {entry.get('sector')}/{entry.get('back_sector')}")
        lines.append(f"| {result['world']} | {result['map']} | {entry['id']} | {owner} | {entry['texture']} | "
                     f"{entry['area']} | {entry['visible']} | {entry['share']} | {entry['center']} |")
    mismatches = [(result, entry) for result in results for entry in result['winding_mismatch']]
    mismatches.sort(key=lambda pair: -pair[1]['area'])
    lines += ['', '## Faces whose winding disagrees with their stored normal (top 40 by area)', '',
              '| World | Map | Face | Model | Texture | Area | Centre |', '| --- | --- | --- | --- | --- | ---: | --- |']
    for result, entry in mismatches[:40]:
        lines.append(f"| {result['world']} | {result['map']} | {entry['id']} | {entry.get('model')} | "
                     f"{entry['texture']} | {entry['area']} | {entry['center']} |")
    (output / 'SURVEY.md').write_text('\n'.join(lines) + '\n')
    tours = output / 'tours'
    tours.mkdir(exist_ok=True)
    for result in results:
        shots = [entry for entry in result['flagged'][:tour_entries] if 'camera' in entry]
        if not shots:
            continue
        stem = f"{result['world']}_{Path(result['map']).stem}"
        tour = [f'output_dir: {(output / "shots" / stem).resolve()}', 'exit: true', 'settle_seconds: 2.0', 'shots:']
        for entry in shots:
            eye = entry['camera']['eye']
            # Tour positions are the party's feet; the eye is about 160 units above them.
            tour += [f"  - name: face{entry['id']}", f"    position: [{eye[0]}, {eye[1]}, {eye[2] - 160}]",
                     f"    yaw: {entry['camera']['yaw']}", f"    pitch: {entry['camera']['pitch']}"]
        (tours / f'{stem}.yml').write_text('\n'.join(tour) + '\n')
    print('wrote', output / 'SURVEY.md')


if __name__ == '__main__':
    main()
