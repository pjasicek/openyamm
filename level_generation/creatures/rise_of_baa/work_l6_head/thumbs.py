from PIL import Image
C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures'
ims = []
for f in ('servant', 'devotee', 'prophet'):
    for n in ('thumbnail_url.png', 'texture_urls_0_base_color.png'):
        ims.append(Image.open(f'{C}/rob_{f}_claude/meshy/retexture_head_a_v1/{n}').convert('RGB').resize((512, 512)))
sheet = Image.new('RGB', (1024, 1536))
for i, im in enumerate(ims):
    sheet.paste(im, ((i % 2) * 512, (i // 2) * 512))
sheet.save(f'{C}/rise_of_baa/work_l6_head/real_heads_a.png')
