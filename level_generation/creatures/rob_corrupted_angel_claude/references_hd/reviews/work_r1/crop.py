from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/reviews/work_r1/'
Image.open(W + 'headov_01_front.png').crop((250, 1000, 1050, 1254)).save(W + 'crop_neck.png')
im = Image.open(W + 'body_01_front_grey.png')
im.crop((400, 450, 1130, 620)).resize((1460, 340)).save(W + 'crop_hands.png')
im.crop((640, 60, 900, 260)).resize((780, 600)).save(W + 'crop_face.png')
Image.open(W + 'body_02_back_grey.png').crop((560, 680, 1000, 1010)).save(W + 'crop_backlegs.png')
