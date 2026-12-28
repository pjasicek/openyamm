"""Strip of frames of one clip: frames.py <out.png> <clip> <frame,frame,..> <az/el> [cx,cy,cz:size] [res] [cols]."""
import sys, subprocess
from pathlib import Path
o, c, fr, v = sys.argv[1:5]; b = sys.argv[5] if len(sys.argv) > 5 else '0,-.15,1:2.3'; r = sys.argv[6] if len(sys.argv) > 6 else '420'; k = sys.argv[7] if len(sys.argv) > 7 else '7'
subprocess.run([sys.executable, str(Path(__file__).with_name('strip.py')), o, *[f'{c}:{int(f) / 30}:{v}:{b}' for f in fr.split(',')], f'res={r}', f'cols={k}'], check=True)
