#!/usr/bin/env python3
"""kc_apply.py build_body for hh_cerberus.glb on a GLB of this project, written into this project (kc_apply.py has no
output option). Usage: kc_build_local.py <export dir holding hh_cerberus.glb> <out dir>
The logic is kc_apply.py's own (imported, not copied); only its input and output folders are redirected."""
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'level_generation/projects/hesper_hive/tools'))
import kc_apply  # noqa: E402

src_dir, out_dir = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
# CREATURES / SOURCES[name] / 'export' / name
kc_apply.CREATURES = src_dir.parent.parent
kc_apply.SOURCES['hh_cerberus.glb'] = src_dir.parent.name
assert src_dir.name == 'export', src_dir
kc_apply.OUT = out_dir
report = {}
kc_apply.build_body('hh_cerberus.glb', report)
print('KC_BUILT', out_dir / 'hh_cerberus.glb', json.dumps(report))
