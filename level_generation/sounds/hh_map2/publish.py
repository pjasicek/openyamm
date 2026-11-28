"""Lane V-AU (Hesper map 2): write the world install manifest from the processed picks and append the paid calls to
SPENDING.md (as hh_slice1/publish.py, lane AU)."""
import fcntl
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SPENDING = REPO / 'level_generation/projects/hesper_hive/SPENDING.md'
LANE = 'V-AU'

# Sounds a family needs that reuse another job's file (no generation): name, id, the job whose file it plays.
ALIASES = [
    ('hh_cannon_wince', 60270, 'hh_turret_wince'),
    ('hh_cannon_fidget', 60271, 'hh_turret_fidget'),
    ('hh_capacitor_attack', 60272, 'hh_capacitor_fidget'),  # no attack (a pylon); the build wants every part
    ('hh_conduit_attack', 60273, 'hh_conduit_fidget'),
]


def main():
    manifest = {'sounds': [], 'music': []}
    for job in yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']:
        name = job['id']
        music = job['kind'] == 'music'
        path = Path('out') / name / (name + ('.mp3' if music else '.wav'))
        if not (HERE / path).is_file():
            raise SystemExit(f'Missing processed file {path}')
        if music:
            manifest['music'].append({'track': job['track'], 'file': str(path)})
        else:
            manifest['sounds'].append({'name': name, 'id': job['sound_id'], 'file': str(path)})
    for name, sound_id, source in ALIASES:
        manifest['sounds'].append({'name': name, 'id': sound_id, 'file': f'out/{source}/{source}.wav'})
    temporary = HERE / 'install.yml.tmp'
    temporary.write_text(yaml.safe_dump(manifest, sort_keys=False))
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
    print(f"{len(manifest['sounds'])} sounds, {len(manifest['music'])} tracks; {added} ElevenLabs credits added, "
          f"{eleven} in the Hesper ledger")


if __name__ == '__main__':
    main()
