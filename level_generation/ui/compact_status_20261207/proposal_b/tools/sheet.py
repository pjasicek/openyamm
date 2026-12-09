from PIL import Image
import sys
art = '/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/proposal_b/art/'
out = '/tmp/claude-1000/s/220669977138/scratchpad/propb_'
names = ['obsidian_party_endcap_socket', 'obsidian_personal_buffs', 'obsidian_frame_tl', 'obsidian_frame_top',
         'obsidian_frame_left', 'obsidian_hud_buff_normal', 'obsidian_hud_buff_expiring', 'obsidian_hud_buff_hover',
         'obsidian_hud_buff_overflow', 'obsidian_hud_status_plate', 'obsidian_reading_surface']
x = 0
sheet = Image.new('RGBA', (2400, 700), (200, 60, 200, 255))
for n in names:
    im = Image.open(art + n + '.png').convert('RGBA')
    print(n, im.size)
    im.thumbnail((400, 640))
    if x + im.width > 2400:
        break
    sheet.alpha_composite(im, (x, 0))
    x += im.width + 10
sheet.save(out + 'sheet.png')
