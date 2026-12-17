"""Lane B2: check the master files on disk against the accepted sha256 set in creature_3d_progress.json
(references_hd.selected.t2r_tier_<t>). Usage: check_masters.py <project>"""
import hashlib
import json
import sys
from pathlib import Path

proj = Path(sys.argv[1])
sel = json.loads((proj / 'creature_3d_progress.json').read_text())['references_hd']['selected']
bad = 0
for tier, files in sel.items():
    for rel, sha in files.items():
        got = hashlib.sha256((proj / rel).read_bytes()).hexdigest()
        ok = got == sha
        bad += not ok
        print(tier, rel, 'OK' if ok else f'MISMATCH {got}')
sys.exit(1 if bad else 0)
