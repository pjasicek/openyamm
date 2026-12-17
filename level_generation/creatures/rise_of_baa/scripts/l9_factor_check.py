#!/usr/bin/env python3
"""Lists materials whose baseColorFactor is not white in the given GLBs (a base's tier tint left on a new paint).
Usage: l9_factor_check.py <glb> [<glb> ...]"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rob_troglodyte_claude' / 'scripts'))
from glb import Glb  # noqa: E402

for path in sys.argv[1:]:
    doc = Glb(path).doc
    odd = [(m['name'], m.get('pbrMetallicRoughness', {}).get('baseColorFactor')) for m in doc['materials']
           if any(abs(c - 1) > 1e-3 for c in m.get('pbrMetallicRoughness', {}).get('baseColorFactor', [1, 1, 1, 1])[:3])]
    print(Path(path).name, odd if odd else 'all white')
