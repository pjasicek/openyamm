"""Build the initial skinned Ancient actor LODs and their shared-geometry shadows."""

from pathlib import Path
import sys

p = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(p.parents[2] / 'tools'))
from build_actor_lods import generate

layout, mesh = sys.argv[sys.argv.index('--') + 1 :]
work = p / 'work' / layout
generate(work / 'prepared.glb', work / 'initial_lods.glb', mesh, ratios=(0.5, 0.25, 0.125), max_influences=4)
