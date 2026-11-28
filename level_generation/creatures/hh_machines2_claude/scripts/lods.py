"""Initial skinned LODs and shadow meshes. -- <model> <layout>"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from machines import MODELS, PROJECT, REPO
sys.path.insert(0, str(REPO / 'tools'))
from build_actor_lods import generate

model, layout = sys.argv[sys.argv.index('--') + 1:][:2]
work = PROJECT / 'work' / layout
generate(work / 'prepared.glb', work / 'initial_lods.glb', MODELS[model]['mesh'], ratios=(0.5, 0.25, 0.125),
         max_influences=4)
