"""Publish the selected ElevenLabs outputs and append new receipts to the slice ledger."""
import fcntl
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SPENDING = REPO / 'level_generation/projects/hesper_hive/SPENDING.md'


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
    temporary = HERE / 'install.yml.tmp'
    temporary.write_text(yaml.safe_dump(manifest, sort_keys=False))
    temporary.replace(HERE / 'install.yml')

    lock = REPO / 'output/hesper_hive/locks/spending.lock'
    lock.parent.mkdir(parents=True, exist_ok=True)
    with lock.open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        history = SPENDING.read_text()
        rows = [line.split('|') for line in history.splitlines() if line.startswith('| 20')]
        meshy, eleven = int(rows[-1][6]), int(rows[-1][7])
        with SPENDING.open('a') as destination:
            for request in json.loads((HERE / 'ledger.json').read_text())['requests']:
                name = f"{request['job']} v{request['variant']} ({request['hash']}, {request['credits_source']})"
                if f'| AU | {name} |' in history:
                    continue
                cost = request['credits']
                eleven += cost
                destination.write(f"| {request['time'][:10]} | AU | {name} | 0 | {cost} | {meshy} | {eleven} |\n")
    print(f"{len(manifest['sounds'])} sounds, {len(manifest['music'])} tracks, {eleven} ElevenLabs credits")


if __name__ == '__main__':
    main()
