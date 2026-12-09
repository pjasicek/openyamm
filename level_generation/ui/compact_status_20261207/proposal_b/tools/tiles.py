from PIL import Image
art = '/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/proposal_b/art/'
out = '/tmp/claude-1000/s/220669977138/scratchpad/propb_tiles.png'
names = ['obsidian_hud_buff_normal', 'obsidian_hud_buff_expiring', 'obsidian_hud_buff_hover',
         'obsidian_hud_buff_overflow', 'obsidian_hud_selection_diamond', 'obsidian_aggro_explore']
sheet = Image.new('RGBA', (6 * 260, 320), (90, 140, 90, 255))
for i, n in enumerate(names):
    im = Image.open(art + n + '.png').convert('RGBA')
    im = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
    sheet.alpha_composite(im, (i * 260, 0))
sheet.save(out)
