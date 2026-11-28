from pathlib import Path
import runpy
p=Path(__file__).resolve().parents[1]
runpy.run_path(str(p.parents[2]/'level_generation/projects/hesper_hive/tools/creature_seat_details.py'),run_name='__main__')
