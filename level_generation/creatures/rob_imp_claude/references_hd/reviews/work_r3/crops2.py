from PIL import Image

W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/reviews/work_r3/'
N = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1076/'

a = Image.open(N + 'attack_front.png').convert('RGBA')
bg = Image.new('RGBA', a.size, (200, 200, 200, 255))
bg.alpha_composite(a)
bg.crop((680, 30, 800, 130)).resize((960, 800), Image.NEAREST).convert('RGB').save(W + 'native_raised_hand.png')
bg.crop((480, 40, 560, 110)).resize((640, 560), Image.NEAREST).convert('RGB').save(W + 'native_raised_hand2.png')
sv = Image.open(N + 'standing_views.png').convert('RGBA')
bg2 = Image.new('RGBA', sv.size, (200, 200, 200, 255))
bg2.alpha_composite(sv)
bg2.crop((0, 120, 70, 200)).resize((560, 640), Image.NEAREST).convert('RGB').save(W + 'native_v0_rhand.png')
bg2.crop((120, 130, 180, 200)).resize((480, 560), Image.NEAREST).convert('RGB').save(W + 'native_v0_lhand.png')
bg2.crop((50, 55, 120, 120)).resize((560, 520), Image.NEAREST).convert('RGB').save(W + 'native_v0_head.png')
