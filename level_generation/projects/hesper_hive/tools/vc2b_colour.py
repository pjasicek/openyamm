"""Lane V-C2b: the map-2 families' final colour check under Vharakesh's skies (H-82), through kc_capture's line-ups.

    vc2b_colour.py storm|eclipse     output/hesper_hive/V-C2/colour/<sky>/NN-<family>.png
    vc2b_colour.py sheet             output/hesper_hive/V-C2/colour/vharakesh_colours.jpg (storm | eclipse)

The camera stands at the Gap arrival on the Shelf (grid 34, 122; terrain about 1,440) looking east over flat crust.
Storm is the map's default theme (hh_vhar_storm); eclipse sets Ward III's QBit 120071 first (sky.yml when_qbit
hh_crown_eclipse; weather.yml's until_qbit). Families: lancers, harrowers, nobles, machines2, plus kreegan (map 1's
baseline next to them).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kc_capture as K  # noqa: E402

K.OUT = K.REPO / 'output/hesper_hive/V-C2/colour'
CAMERA = (-23552, -21504, 1600)
K.STAGES = {
    'storm': ('hh_vharakesh.odm', CAMERA, 0.0, (-23552, -24064)),
    'eclipse': ('hh_vharakesh.odm', CAMERA, 0.0, (-23552, -24064)),
}
FAMILIES = ['kreegan', 'lancers', 'harrowers', 'nobles', 'machines2']

_tour = K.tour


def tour(setting, families):
    path, shots = _tour(setting, families)
    if setting == 'eclipse':
        import yaml
        data = yaml.safe_load(path.read_text())
        data['shots'][0]['commands'] = ['qbit set 120071', 'sky theme hh_crown_eclipse'] + data['shots'][0]['commands']
        data['settle_seconds'] = 3.0
        path.write_text(yaml.safe_dump(data, sort_keys=False))
    return path, shots


K.tour = tour


def run(setting, families):
    """kc_capture.run through the lane gate (tools/vc2_heavy.sh) instead of slot.sh."""
    import os, re, shutil, subprocess, time
    map_name, camera, yaw, _ = K.STAGES[setting]
    path, shots = tour(setting, families)
    directory = path.parent
    record = directory / 'run.log'
    start = time.time_ns()
    with record.open('w') as stream:
        subprocess.run([K.PROJECT / 'tools/vc2_heavy.sh', '6', K.REPO / 'tools/run_game.sh', '--isolated',
                        f'vc2b_colour_{setting}_{int(time.time())}', '--binary', K.REPO / 'build-hesper/game/openyamm',
                        '--assets', K.ROOT, '--world', 'mm6', '--map', map_name, '--position', *map(str, camera),
                        '--yaw-radians', str(yaw), '--pitch-degrees', '0', '--set', 'debug.actor_models=true',
                        '--set', 'debug.immortal=true', '--set', f'debug.screenshot_tour_path={path}',
                        '--warmup', '3', '--seconds', str(35 + 8 * len(shots))],
                       check=True, cwd=K.REPO, env={**os.environ, 'SDL_AUDIODRIVER': 'dummy'}, stdout=stream,
                       stderr=stream)
    found = re.search(r'^Isolated run: (.+)$', record.read_text(), re.MULTILINE)
    if found:
        shutil.copy2(Path(found[1]) / 'game.log', directory / 'game.log')
    files = [directory / f'{index:02d}-{s["name"]}.png' for index, s in enumerate(shots, 1)]
    missing = [f.name for f in files if not f.exists() or f.stat().st_mtime_ns < start]
    print(setting, 'captured', len(shots) - len(missing), 'missing', missing, flush=True)

if __name__ == '__main__':
    action = sys.argv[1]
    if action == 'sheet':
        K.sheet(K.OUT / 'vharakesh_colours.jpg')
    else:
        run(action, FAMILIES)
