#!/usr/bin/env python3
"""T -> R phase, lane B1: rebuild a family's review viewer (<project>/review/viewer/) from its project export (the R
candidate) while the composite row (viewer/families.json) still says "installed" for the T version. Same build as
rob_review_viewer.py, from a copy of the row with "installed": false; the composite is not touched.

    t2r_viewer.py <family id> [...]"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rob_review_viewer as RV  # noqa: E402

rows = {r['id']: r for r in json.loads((RV.ROB / 'viewer/families.json').read_text())['families']}
for fid in sys.argv[1:]:
    row = dict(rows[fid])
    row['installed'] = False
    row['status'] = 'candidate'
    RV.build(row)
