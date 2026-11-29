"""Lane VO: write the world install manifest of the Lantern's clips (the picked take of each derived job) and append
the paid TTS calls to SPENDING.md (as hh_map2/publish.py)."""
import fcntl
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SPENDING = REPO / 'level_generation/projects/hesper_hive/SPENDING.md'
LANE = 'VO'


def main():
    manifest = {'sounds': [], 'music': []}
    for job in yaml.safe_load((HERE / 'jobs.yml').read_text())['jobs']:
        if job['kind'] != 'derived':
            continue
        path = Path('out') / job['id'] / (job['id'] + '.wav')
        if not (HERE / path).is_file():
            raise SystemExit(f'Missing processed file {path}')
        manifest['sounds'].append({'name': job['id'], 'id': job['sound_id'], 'file': str(path),
                                   'comment': 'The Lantern: ' + job['title']})
    temporary = HERE / 'install.yml.tmp'
    temporary.write_text('# Written by publish.py (lane VO); the picks are in picks.yml (pick.py).\n'
                         + yaml.safe_dump(manifest, sort_keys=False, width=120))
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
