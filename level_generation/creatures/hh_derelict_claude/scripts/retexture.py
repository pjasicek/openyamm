"""Resume one registered Derelict retexture and record the actual provider job once in the Hesper ledger."""

from datetime import date
import fcntl
import json
from pathlib import Path
import subprocess
import sys
import time

PROJECT = Path(__file__).resolve().parents[1]
REPO = PROJECT.parents[2]
HESPER = REPO / 'level_generation/projects/hesper_hive'
model = sys.argv[1]
if model not in ('custodian', 'drone', 'sentinel'):
    raise ValueError(model)
key = 'hh_derelict_' + model + '_retex_v1'
state = PROJECT / 'creature_3d_progress.json'
lease = json.loads((PROJECT / 'work/LEASE.txt').read_text())['token']
request = PROJECT / 'requests' / (model + '_retexture_v1.json')


def job():
    return json.loads(state.read_text()).get('meshy', {}).get('jobs', {}).get(key, {})


def provider(*args):
    for _ in range(250):
        r = subprocess.run(
            [REPO / 'tools/run_creature_meshy.sh', '--project', PROJECT, '--token', lease, *args],
            cwd=REPO,
            text=True,
            capture_output=True,
        )
        output = (r.stdout + '\n' + r.stderr).strip()
        if 'Another creature operation is running' in output:
            time.sleep(5)
            continue
        if r.returncode:
            raise RuntimeError(output[-1600:])
        return
    raise TimeoutError('Derelict project was busy')


if not job().get('task_id'):
    provider(
        'submit',
        '--job',
        key,
        '--kind',
        'retexture',
        '--request',
        str(request.relative_to(PROJECT)),
        '--credits',
        '10',
    )
if not job().get('task_id'):
    raise RuntimeError('Meshy has not registered the paint')
ledger = HESPER / 'SPENDING.md'
with (REPO / 'output/hesper_hive/locks/spending.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    content = ledger.read_text()
    if key not in content:
        last = [line.split('|') for line in content.splitlines() if line.startswith('| 20')][-1]
        cost = int(last[6].strip() or 0) + 10
        with ledger.open('a') as f:
            f.write(
                f'| {date.today()} | C2 Derelict | {key} (4K machine and graft paint) | 10 | 0 | {cost} | {last[7].strip() or 0} |\n'
            )
destination = PROJECT / 'meshy' / key
while not (destination / 'texture_urls_0_normal.png').is_file():
    status = job().get('status', '')
    if status in ('FAILED', 'CANCELED'):
        raise RuntimeError(f'{model} paint {status}')
    if status == 'SUCCEEDED':
        provider('download', '--job', key)
    else:
        provider('poll', '--job', key, '--wait-seconds', '20')
print('paint downloaded', model)
