import json,sys
from pathlib import Path
f=Path(__file__).with_name('attack.json'); j=json.loads(f.read_text()); x=j['ax1']
for a in sys.argv[1:]: k,v=a.split('=',1); x[k]=json.loads(v)
f.write_text(json.dumps(j,indent=1))
