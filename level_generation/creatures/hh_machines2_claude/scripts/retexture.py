"""Submit (once), log in SPENDING.md (once, under the lock) and download one machine's 4K retexture. -- <model>
Request: requests/<model>_retexture_v1.json (written here from the frozen layout and the selected masters)."""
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
model, layout = sys.argv[1:3]
key = 'hm2_' + model + '_retex_v1'
state = PROJECT / 'creature_3d_progress.json'
lease = json.loads((PROJECT / 'work/LEASE.txt').read_text())['token']
request = PROJECT / 'requests' / (model + '_retexture_v1.json')
if not request.exists():
    request.write_text(json.dumps({
        'model_url': f'@file:work/{layout}/paint.glb', 'ai_model': 'meshy-7', 'enable_original_uv': True,
        'enable_pbr': True, 'texture_resolution': '4k', 'target_formats': ['glb'],
        'multiview_image_urls': [f'@file:references_hd/{model}/{v}.png' for v in ('01_front', '03_left', '02_back', '04_right')],
    }, indent=2) + '\n')


def job():
    return json.loads(state.read_text()).get('meshy', {}).get('jobs', {}).get(key, {})


def provider(*args):
    for _ in range(250):
        r = subprocess.run([REPO / 'tools/run_creature_meshy.sh', '--project', PROJECT, '--state',
                            'creature_3d_progress.json', '--token', lease, *args], cwd=REPO, text=True, capture_output=True)
        out = (r.stdout + '\n' + r.stderr).strip()
        if 'Another creature operation is running' in out:
            time.sleep(5)
            continue
        if r.returncode:
            raise RuntimeError(out[-1600:])
        return out
    raise TimeoutError('project busy')


if not job().get('task_id'):
    provider('submit', '--job', key, '--kind', 'retexture', '--request', str(request.relative_to(PROJECT)),
             '--credits', '10')
if not job().get('task_id'):
    raise RuntimeError('Meshy has not registered the paint')
ledger = HESPER / 'SPENDING.md'
with (REPO / 'output/hesper_hive/locks/spending.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    content = ledger.read_text()
    if key not in content:
        last = [line.split('|') for line in content.splitlines() if line.startswith('| 20')][-1]
        total = int(last[6].strip() or 0) + 10
        with ledger.open('a') as f:
            f.write(f'| {date.today()} | V-C2 | hh_machines2_claude {key}: {model} retexture meshy-7 4K PBR on new '
                    f'uv_atlas layout | 10 |  | {total} | {last[7].strip() or 0} |\n')
destination = PROJECT / 'meshy' / key
while not (destination / 'texture_urls_0_normal.png').is_file():
    status = job().get('status', '')
    if status in ('FAILED', 'CANCELED'):
        raise RuntimeError(f'{model} paint {status}')
    if status == 'SUCCEEDED':
        provider('download', '--job', key)
    else:
        provider('poll', '--job', key, '--wait-seconds', '30')
print('paint downloaded', model, destination)
