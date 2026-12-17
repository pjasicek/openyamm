from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_eye_claude/references_hd/reviews/work_r2/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
ims = [Image.open(W + f'overlay_A_r_C_g_base_b_{v}.png').resize((512, 768)) for v in VIEWS]
sheet = Image.new('RGB', (512 * 5, 768))
for i, im in enumerate(ims):
    sheet.paste(im, (512 * i, 0))
sheet.save(W + 'overlay_sheet.png')
