#!/usr/bin/env python3
"""One Meshy job of a Kore body (lane C), with the ledger row written BEFORE the job starts (PLAN.md section 4):

    python3 level_generation/creatures/kr_shared/meshy_job.py <project dir> <job key> <kind> <request json> \
        <credits> "<what, for the ledger>"

1. Under output/kore/locks/spending.lock (flock): appends the row to kore/SPENDING.md unless the job key is already
   in it (date, lane C, Meshy, what, credits, lane C's running total, Meshy's grand total). Stops if lane C would pass
   four fifths of its 2,300 split (1,840) without the orchestrator's word (KORE_C_OVER_FOUR_FIFTHS=1 after it).
2. Submits once through tools/run_creature_meshy.sh (tools/creature_meshy.py: both accounts, receipts in the
   project's creature_3d_progress.json), polls every 30 s, downloads into <project>/meshy/<job key>/.
Rerunning resumes: no second row, no second submit.
"""
import datetime
import fcntl
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
LEDGER = REPO / 'level_generation/projects/web_world2/kore/SPENDING.md'
LOCK = REPO / 'output/kore/locks/spending.lock'
SPLIT, FOUR_FIFTHS = 2300, 1840


def totals(text):
    lane, grand = 0, 0
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 7 or not re.match(r'\d{4}-\d{2}-\d{2}', cells[0]) or cells[2] != 'Meshy':
            continue
        credits = int(re.sub(r'[^\d]', '', cells[4]) or 0)
        grand += credits
        if cells[1] == 'C':
            lane += credits
    return lane, grand


def log_row(key, credits, what):
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    with LOCK.open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        text = LEDGER.read_text()
        if f'`{key}`' in text:
            return
        lane, grand = totals(text)
        if lane + credits > FOUR_FIFTHS and os.environ.get('KORE_C_OVER_FOUR_FIFTHS') != '1':
            raise SystemExit(f'lane C at {lane} of {SPLIT}: {key} ({credits}) passes four fifths; ask the orchestrator')
        row = (f'| {datetime.date.today()} | C | Meshy | `{key}`: {what} | {credits} | {lane + credits} | '
               f'{grand + credits} |\n')
        LEDGER.write_text(text.rstrip('\n') + '\n' + row)
        print('ledger:', row.strip())


def main():
    project, key, kind, request, credits, what = sys.argv[1:7]
    project = Path(project).resolve()
    credits = int(credits)
    state = project / 'creature_3d_progress.json'
    token = json.loads((project / 'work/LEASE.txt').read_text())['token']

    def job():
        return json.loads(state.read_text()).get('meshy', {}).get('jobs', {}).get(key, {})

    def provider(*args):
        for _ in range(250):
            result = subprocess.run([str(REPO / 'tools/run_creature_meshy.sh'), '--project', str(project), '--state',
                                     'creature_3d_progress.json', '--token', token, *args], cwd=REPO, text=True,
                                    capture_output=True)
            out = (result.stdout + '\n' + result.stderr).strip()
            if 'Another creature operation is running' in out:
                time.sleep(5)
                continue
            if result.returncode:
                raise RuntimeError(out[-2000:])
            return out
        raise TimeoutError('project busy')

    log_row(key, credits, what)
    if not job().get('task_id'):
        print(provider('submit', '--job', key, '--kind', kind, '--request', request, '--credits', str(credits))[-800:])
    if not job().get('task_id'):
        raise RuntimeError('Meshy has not registered the job')
    destination = project / 'meshy' / key
    while True:
        status = job().get('status', '')
        if status in ('FAILED', 'CANCELED', 'EXPIRED'):
            raise RuntimeError(f'{key}: {status}')
        if status == 'SUCCEEDED':
            if not destination.is_dir() or not any(destination.iterdir()):
                print(provider('download', '--job', key)[-800:])
            break
        provider('poll', '--job', key, '--wait-seconds', '30')
    print('downloaded', key, destination, sorted(p.name for p in destination.iterdir()))


if __name__ == '__main__':
    main()
