from pathlib import Path
import numpy as np
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb

# The stage 2 donor: MM9's peasant woman with her own clips, a private file (devdocs/modding/MONSTERS.md, "Route B":
# this template is a worked record; audition.py and motion.py name its clips and Bip01 joint numbers).
DONOR=P.parent/'mm9_peasantf8_claude/source/mm9_lib/pfemale.glb'
if not DONOR.is_file():
    sys.exit(f'{DONOR} is missing: it is a private donor outside a public clone, so stage 2 of this template does '
             'not rerun there (devdocs/modding/MONSTERS.md, "Route B")')
source=Model(Glb(DONOR))
names=[n.get('name') for n in source.glb.json['nodes']]
