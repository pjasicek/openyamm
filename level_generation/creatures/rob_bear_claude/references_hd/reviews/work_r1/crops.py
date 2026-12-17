from PIL import Image

work = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_bear_claude/references_hd/reviews/work_r1/'
crops = {
    '00_three_quarter': [('head', (940, 180, 1290, 480)), ('frontpaws', (700, 760, 1130, 930)),
                         ('hindpaws', (260, 760, 680, 900))],
    '01_front': [('head', (600, 180, 940, 480)), ('paws', (460, 760, 1080, 900))],
    '02_back': [('rump', (560, 140, 980, 640)), ('paws', (540, 740, 1000, 880))],
    '03_left': [('head', (200, 220, 520, 480)), ('paws', (410, 760, 1250, 870))],
    '04_right': [('head', (1080, 190, 1390, 480)), ('paws', (220, 780, 1110, 910))],
}
for n, lst in crops.items():
    im = Image.open(work + n + '_grey.png')
    for tag, box in lst:
        c = im.crop(box)
        c = c.resize((c.width * 2, c.height * 2), Image.LANCZOS)
        c.save(work + 'crop_' + n + '_' + tag + '.png')
