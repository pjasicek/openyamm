#!/usr/bin/env python3
"""Run the close-up audit over families serially (one headless Chrome at a time), then the index.

    run_all.py [family ...]     (default: every family of inventory.json)
Writes audit_20261212/run_status.json: family -> ok | skipped (lease) | failed rc.
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AUDIT = HERE.parent


def main():
    inv = json.loads((AUDIT / 'inventory.json').read_text())
    flags = [a for a in sys.argv[1:] if a.startswith('--')]
    fams = [a for a in sys.argv[1:] if not a.startswith('--')] or list(inv)
    status_path = AUDIT / 'run_status.json'
    status = json.loads(status_path.read_text()) if status_path.exists() else {}
    for fam in fams:
        if not inv.get(fam, {}).get('viewer'):
            status[fam] = 'no review viewer'
            continue
        r = subprocess.run(['python3', str(HERE / 'run_family.py'), fam, *flags], capture_output=True, text=True)
        log = (r.stdout + r.stderr)
        (AUDIT / fam).mkdir(exist_ok=True)
        (AUDIT / fam / 'run.log').write_text(log)
        status[fam] = 'ok' if r.returncode == 0 else ('skipped: lease held' if r.returncode == 5 else
                                                      f'failed rc {r.returncode}')
        print(fam, status[fam], flush=True)
        status_path.write_text(json.dumps(status, indent=1) + '\n')
    subprocess.run(['python3', str(HERE / 'build_index.py')])


if __name__ == '__main__':
    main()
