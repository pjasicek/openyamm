import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/reviews/work_r2')
from crops import pair, HB, P  # noqa: E402  (re-running crops.py is harmless)

pair('h01_bottom', '01_front', (250, 1050, 1050, 1230), 2, base=HB, new=P + 'head/')
pair('h02_bottom', '02_back', (250, 1050, 1050, 1230), 2, base=HB, new=P + 'head/')
pair('h03_bottom', '03_left', (350, 1000, 1150, 1220), 2, base=HB, new=P + 'head/')
pair('h02_full', '02_back', (200, 0, 1054, 1254), 1, base=HB, new=P + 'head/')
