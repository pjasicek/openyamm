import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/reviews/work_r3')
from crops import pair, PROJ, BASE

pair('front_wing', PROJ + '/01_front.png', BASE + '/01_front.png', (40, 200, 540, 430), 1)
pair('back_wing', PROJ + '/02_back.png', BASE + '/02_back.png', (1000, 200, 1500, 450), 1)
pair('back_legs', PROJ + '/02_back.png', BASE + '/02_back.png', (540, 600, 1000, 980), 1)
