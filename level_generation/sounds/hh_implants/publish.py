"""Hesper implants (hh_implant_fit, hh_implant_remove): write the world install manifest from finish.py's picks and
append the paid calls to SPENDING.md (as hh_map2/publish.py, lane V-AU)."""
import fcntl
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SPENDING = REPO / 'level_generation/projects/hesper_hive/SPENDING.md'
LANE = 'implant sounds'
# The world's event-sound range 60300-60319 (lanes/V-AU.md); 60310-60311 are lane KX's.
SOUNDS = [('hh_implant_fit', 60308, 'fitting an implant into a socket (Party::fitImplant)'),
          ('hh_implant_remove', 60309, 'taking an implant out of a socket (Party::takeImplant)')]


def main():
    manifest = {'sounds': []}
    for name, sound_id, _use in SOUNDS:
        path = Path('final') / f'{name}.wav'
        if not (HERE / path).is_file():
            raise SystemExit(f'Missing finished file {path} (run finish.py)')
        manifest['sounds'].append({'name': name, 'id': sound_id, 'file': str(path)})
    temporary = HERE / 'install.yml.tmp'
    temporary.write_text('# Hesper implants: the picks of finish.py (PICKS), installed by build.py; the implants table\n'
                         '# names them per implant (fit_sound, remove_sound, lanes/KI2/sound_patch).\n'
                         + yaml.safe_dump(manifest, sort_keys=False))
    temporary.replace(HERE / 'install.yml')

    lock = REPO / 'output/hesper_hive/locks/spending.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        history = SPENDING.read_text()
        rows = [line.split('|') for line in history.splitlines() if line.startswith('| 20')]
        meshy = int(rows[-1][6])
        eleven = max(int(row[7]) for row in rows if row[7].strip())
        added = 0
        with SPENDING.open('a') as destination:
            for request in json.loads((HERE / 'ledger.json').read_text())['requests']:
                name = f"{request['job']} v{request['variant']} ({request['hash']}, {request['credits_source']})"
                if f'| {LANE} | {name} |' in history:
                    continue
                cost = request['credits']
                eleven += cost
                added += cost
                destination.write(f"| {request['time'][:10]} | {LANE} | {name} | 0 | {cost} | {meshy} | {eleven} |\n")
    print(f"{len(manifest['sounds'])} sounds; {added} ElevenLabs credits added, {eleven} in the Hesper ledger")


if __name__ == '__main__':
    main()
