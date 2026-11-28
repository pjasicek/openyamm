"""Build the skinned colour and shadow LOD chain before the far levels get their own maps."""
from pathlib import Path
import runpy
import sys
p=Path(__file__).resolve().parents[1]
script=p.parents[2]/"tools/build_actor_lods.py"
sys.argv=[str(script),"--",str(p/"work/body_lod0.glb"),str(p/"work/body_standard_lods.glb"),"--mesh-node","Body"]
runpy.run_path(str(script),run_name="__main__")
