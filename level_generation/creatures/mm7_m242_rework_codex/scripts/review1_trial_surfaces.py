from pathlib import Path
import sys,json
p=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(p/'scripts'))
from cloth_contacts import arms,examine
model=p/'work/chart-trial/final.glb'
for name,fn in [('arms',arms),('hem',examine)]:
    (model.parent/(name+'.json')).write_text(json.dumps(fn(model),indent=2)+'\n')
