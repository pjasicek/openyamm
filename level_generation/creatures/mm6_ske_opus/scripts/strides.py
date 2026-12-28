"""prints <clip>:<stride> of the gaits for toe_drag.py"""
import json
from pathlib import Path
print(*(f"{k}:{v['stride']}" for k, v in json.loads((Path(__file__).resolve().parents[1] / 'work/gaits.json').read_text()).items()))
