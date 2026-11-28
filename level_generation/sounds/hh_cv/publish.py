"""Lane CV (the Blaster Cannon's energy shot and plasma blast): write the world install manifest from the picked
takes and append the paid calls to SPENDING.md (as hh_sd/publish.py, lane SD)."""
import fcntl
import json
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
SPENDING = REPO / 'level_generation/projects/hesper_hive/SPENDING.md'
LANE = 'CV'
SOUNDS = [{'name': 'hh_cannon_shot', 'id': 60312, 'file': 'out/hh_cannon_shot/hh_cannon_shot.wav',
           'comment': 'Blaster Cannon plasma shot (auto pick v2)'},
          {'name': 'hh_cannon_blast', 'id': 60313, 'file': 'out/hh_cannon_blast/hh_cannon_blast.wav',
           'comment': 'Blaster Cannon plasma blast (auto pick v2)'}]


def main():
    for entry in SOUNDS:
        if not (HERE / entry['file']).is_file():
            raise SystemExit(f"Missing {entry['file']}: run tools/run_elevenlabs.sh process jobs.yml")
    header = '# Lane CV (lanes/CV.md): written by publish.py from the picked takes.\n'
    temporary = HERE / 'install.yml.tmp'
    temporary.write_text(header + yaml.safe_dump({'sounds': SOUNDS}, sort_keys=False))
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
    print(f'{len(SOUNDS)} sounds; {added} ElevenLabs credits added, {eleven} in the Hesper ledger')


if __name__ == '__main__':
    main()
