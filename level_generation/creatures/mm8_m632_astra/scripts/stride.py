from pathlib import Path
import sys
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'scripts/checks/postprocess'))
import stride_audit as sa
model=sa.glb_pose.Model(sa.glb_pose.Glb(p/__import__('os').environ.get('M632_DIR','export')/'mm8_m632.glb'))
for c in ('Walking','Walk2','Running','Sprint'):
    print(c,sa.measure(model,c),sa.measure_feet(model,c))
