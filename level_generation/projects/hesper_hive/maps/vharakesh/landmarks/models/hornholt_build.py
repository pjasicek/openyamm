"""Build every Hornholt kit GLB (intact pieces and razed twins) with models/hornholt_kit.py:

    tools/blend.sh models/hornholt_build.py            all pieces
    HH_PIECES="spire_a hall_dome_razed" tools/blend.sh models/hornholt_build.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hornholt_kit as kit  # noqa: E402
import vlm  # noqa: E402

vlm.BONE_DETAIL = 0.45  # V-L2: many small bones seen from afar (round bone faces kept in budget)

names = os.environ.get('HH_PIECES', '').split() or kit.all_names()
for name in names:
    kit.build(name)
