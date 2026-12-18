from pathlib import Path
import sys
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p.parent/'claude_shared'))
from region_variants import apply_variants
apply_variants(p/'work/shadow.glb',p/'work/mapped.glb',p/'textures/fmp_ramps.json')
