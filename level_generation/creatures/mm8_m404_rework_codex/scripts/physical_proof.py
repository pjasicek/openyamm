"""Run the final project-local surface checks in one leased, four-thread Blender process."""
import runpy,sys
from pathlib import Path
base=Path(__file__).parent
for filename,args in [('release_check.py',['live','previous','revised']),('dense_grip.py',[]),('contact_witness.py',[]),('cloth_witness.py',[])]:
    sys.argv=[filename,'--',*args];runpy.run_path(str(base/filename),run_name='__main__')
