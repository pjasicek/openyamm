"""After the bake shards: join, repair the normals, plain colours of the paint views."""
import subprocess, sys
from pathlib import Path
S = Path(__file__).parent
for c in (['bake_join.py', 'Body', '2'], ['clean_normal.py', 'Body'], ['clean_normal.py', 'Head'], ['matcol.py', 'Body'], ['matcol.py', 'Head']): subprocess.run([sys.executable, '-W', 'ignore', S / c[0], *c[1:]], check=True)
