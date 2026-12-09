from PIL import Image, ImageDraw
art = '/home/pjasicek/github/OpenYAMM/level_generation/ui/compact_status_20261207/proposal_b/art/'
out = '/tmp/claude-1000/s/220669977138/scratchpad/propb_'
for n, box in (('obsidian_party_endcap_socket', (156, 104, 745, 1430)),
               ('obsidian_party_endcap_compact', (330, 103, 722, 1429))):
    im = Image.open(art + n + '.png').convert('RGBA').crop(box)
    bg = Image.new('RGBA', im.size, (200, 60, 200, 255))
    bg.alpha_composite(im)
    d = ImageDraw.Draw(bg)
    for i in range(0, im.width, 50):
        d.line([(i, 0), (i, 15)], fill=(255, 255, 255, 255))
    for i in range(0, im.height, 100):
        d.line([(0, i), (15, i)], fill=(255, 255, 255, 255))
    bg.thumbnail((400, 700))
    bg.save(out + n + '.png')
    print(n, im.size, bg.size)
