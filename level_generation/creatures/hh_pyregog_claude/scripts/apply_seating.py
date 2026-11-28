from pathlib import Path
import runpy,sys
p=Path(__file__).resolve().parents[1]
common=p.parents[2]/'level_generation/projects/hesper_hive/tools/creature_apply_seating.py'
sys.argv=[str(common),'--',str(p)]
runpy.run_path(str(common),run_name='__main__')
