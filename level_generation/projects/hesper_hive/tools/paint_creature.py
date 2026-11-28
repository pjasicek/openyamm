#!/usr/bin/env python3
"""Measure one frozen C2 upload, resume its named Meshy job and record the receipt in the slice ledger."""
import argparse
from datetime import date
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time

HESPER = Path(__file__).resolve().parents[1]
REPO = HESPER.parents[2]
CREATURES = REPO / 'level_generation/creatures'
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('family', choices=['kreegan', 'hound', 'ashkite'])
parser.add_argument('job', choices=['armour_retexture_v1', 'carbine_retexture_v1', 'retexture_body_v1',
                                    'retexture_addons_v1', 'body_retexture_v1'])
args = parser.parse_args()
project = CREATURES / f'hh_{args.family}_claude'
state = project / 'creature_3d_progress.json'
request = Path('requests') / (args.job + '.json')
spec = json.loads((project / request).read_text())
upload = project / spec['model_url'].removeprefix('@file:')
review = project / 'review' / (args.job + '_uv.json')
measure = project / 'work' / (args.job + '_measure.glb')
subprocess.run([sys.executable, CREATURES / 'uv_research_20261111/scripts/layout/glb_add_material.py',
                upload, measure], check=True)
subprocess.run([sys.executable, CREATURES / 'claude_shared/texture_quality.py', measure, '--json', review], check=True)
m = json.loads(review.read_text())[0]['materials'][0]
if m['atlas_pct'] < 65 or m['stretch_p90'] > 1.5 or m['fragment_surface_pct'] > 3:
    raise SystemExit(f"Adjust the frozen layout before submitting: {m['atlas_pct']}% coverage, "
                     f"{m['stretch_p90']} stretch, {m['fragment_surface_pct']}% fragmented")
if not os.environ.get('CREATURE_3D_TOKEN'):
    private = project / 'work' / ('LEASE.txt' if args.family == 'kreegan' else '.lease_token')
    os.environ['CREATURE_3D_TOKEN'] = private.read_text().strip()

def receipt():
    return json.loads(state.read_text())['meshy']['jobs'].get(args.job, {})

def service(*command):
    while True:
        result = subprocess.run([REPO / 'tools/run_creature_meshy.sh', '--project', project, *command],
                                cwd=REPO, text=True, capture_output=True)
        if result.returncode == 0:
            return
        if 'Another creature operation is running' in result.stderr:
            time.sleep(5)
            continue
        raise SystemExit(result.stderr.strip() or 'Meshy request failed')

job = receipt()
if not job:
    service('submit', '--job', args.job, '--kind', 'retexture', '--request', request, '--credits', '10')
    job = receipt()
if not job.get('task_id'):
    raise SystemExit(f"{args.family}/{args.job} has a pending receipt requiring reconciliation")
label = f'hh_{args.family} {args.job}'
ledger = HESPER / 'SPENDING.md'
with (REPO / 'output/hesper_hive/locks/spending.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    content = ledger.read_text()
    if f'| {label} (' not in content:
        last = next(l.split('|') for l in reversed(content.splitlines()) if l.startswith('| 20'))
        cost = int(job.get('consumed_credits', job.get('reserved_credits', 10)))
        with ledger.open('a') as stream:
            stream.write(f'| {date.today()} | C2 {args.family} | {label} (4K PBR) | {cost} | 0 | '
                         f'{int(last[6]) + cost} | {last[7].strip()} |\n')
while not (project / 'meshy' / args.job / 'texture_urls_0_normal.png').is_file():
    status = receipt()['status']
    if status in {'FAILED', 'CANCELED', 'EXPIRED'}:
        raise SystemExit(f'{args.family}/{args.job} is {status}')
    if status == 'SUCCEEDED':
        service('download', '--job', args.job)
    else:
        service('poll', '--job', args.job, '--wait-seconds', '20')
print(f'{label} downloaded')
