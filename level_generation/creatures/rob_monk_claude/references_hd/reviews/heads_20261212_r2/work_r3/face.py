from PIL import Image

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
WORK = ROOT + 'reviews/heads_20261212_r2/work_r3/'
tiles = []
for p in (ROOT + 'head/01_front.png', ROOT + 'head/tier_c/01_front.png'):
    tiles.append(Image.open(p).convert('RGB').crop((480, 420, 780, 760)).resize((600, 680), Image.LANCZOS))
s = Image.new('RGB', (1210, 680))
s.paste(tiles[0], (0, 0))
s.paste(tiles[1], (610, 0))
s.save(WORK + 'faces_AC.png')
