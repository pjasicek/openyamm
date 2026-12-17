#!/usr/bin/env python3
"""One family of the close-up audit: claim its lease (owner rob_audit), plan, capture every tier, release, sheets.

    run_family.py <family> [--tier <viewer model id> ...] [--no-sheets] [--no-lease]
Exit 0 when every shot exists; a held lease is reported as SKIPPED (exit 5) and nothing is captured.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent
REPO = AUDIT.parents[3]
CREATURES = REPO / 'level_generation/creatures'
LEASE_FREE = {'dire_wolf'}  # reuse of mm8_wolf: no progress file or lease of its own


def main():
    argv = sys.argv[1:]
    fam = argv[0]
    tiers = [argv[i + 1] for i, a in enumerate(argv) if a == '--tier']
    inv = json.loads((AUDIT / 'inventory.json').read_text())[fam]
    project = CREATURES / inv['dir'].split('/')[0]
    token = None
    if '--no-lease' not in argv and fam not in LEASE_FREE:
        r = subprocess.run(['python3', str(REPO / 'tools/creature_workspace.py'), 'claim', '--project', str(project),
                            '--identity', f'engine:rob_{fam}', '--owner', 'rob_audit'], capture_output=True, text=True,
                           cwd=REPO)
        if r.returncode:
            print('SKIPPED', fam, r.stderr.strip()[-300:])
            return 5
        token = json.loads(r.stdout)['token']
        print('LEASE', fam, token)
    rc = 1
    try:
        subprocess.run(['python3', str(HERE / 'plan.py'), fam], check=True, cwd=REPO)
        if '--fresh' in argv:  # drop earlier raw shots of this family (captured with frustum culling on)
            for tier in json.loads((AUDIT / fam / 'plan.json').read_text())['tiers']:
                raw = AUDIT / fam / tier['id'] / 'raw'
                if raw.is_dir() and (not tiers or tier['id'] in tiers):
                    shutil.rmtree(raw)
        t0 = time.time()
        r = subprocess.run(['timeout', '--signal=TERM', '--kill-after=20', '5700', 'node', str(HERE / 'capture.mjs'),
                            str(AUDIT / fam / 'plan.json'), str(AUDIT / fam), '8912', *tiers], cwd=REPO)
        print('CAPTURE', fam, 'rc', r.returncode, f'{time.time() - t0:.0f}s')
        rc = r.returncode
    finally:
        if token:
            rr = subprocess.run(['python3', str(REPO / 'tools/creature_workspace.py'), 'release', '--project',
                                 str(project), '--token', token], capture_output=True, text=True, cwd=REPO)
            print('RELEASE', fam, rr.returncode, rr.stderr.strip()[-200:])
    if '--no-sheets' not in argv:
        subprocess.run(['python3', str(HERE / 'sheets.py'), fam], cwd=REPO)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
