from pathlib import Path
import numpy as np
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Model,Glb

source=Model(Glb(P.parent/'mm9_peasantf8_claude/source/mm9_lib/pfemale.glb'))
names=[n.get('name') for n in source.glb.json['nodes']]
