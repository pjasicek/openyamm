"""Print each animation's name and length in seconds. Usage: clip_lengths.py <glb>"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glb import Glb  # noqa: E402

G = Glb(sys.argv[1])
for a in G.doc.get('animations', []):
    t = max(float(G.doc['accessors'][s['input']]['max'][0]) for s in a['samplers'])
    print(a.get('name'), round(t, 3))
