#!/usr/bin/env python3
"""kc_apply.py build_armour (lane KC tier variants: pl_a/pl_b/pl_c, plate mask, ramps) run unchanged on this folder's
export/ into work/kc_install/ (the real step reads the creature project's export and writes output/hesper_hive/KC/install).
    kc_build.py [<export dir>] [<out dir>]"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[2] / 'level_generation/projects/hesper_hive/tools'))
import kc_apply  # noqa: E402

src = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE / 'export'
out = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else HERE / 'work/kc_install'
kc_apply.CREATURES = src.parent.parent
kc_apply.OUT = out
report = {}
for name in kc_apply.PIT_ARMOUR:
    kc_apply.SOURCES[name] = src.parent.name   # CREATURES / SOURCES[name] / 'export' / name
    kc_apply.build_armour(name, report)
    print('BUILT', name, report[name])
(out / 'report.json').write_text(json.dumps(report, indent=1))
