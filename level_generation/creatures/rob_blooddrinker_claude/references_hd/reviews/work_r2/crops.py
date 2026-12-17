from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_blooddrinker_claude/references_hd/'
W = R + 'reviews/work_r2/'
im = Image.open(W + 'magenta_01_front.png')
im.crop((780, 580, 1024, 880)).save(W + 'crop_front_lhand.png')
im.crop((250, 1100, 520, 1400)).save(W + 'crop_front_shin.png')
im.crop((380, 40, 660, 300)).save(W + 'crop_front_face.png')
b = Image.open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m468_claude/references_hd/02_back.png')
b.crop((300, 180, 720, 600)).save(W + 'crop_base_back_vest.png')
