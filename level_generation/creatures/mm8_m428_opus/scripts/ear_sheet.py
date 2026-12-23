"""ear_sheet.py: heads on LOD1 to LOD3, before | after the ear spikes, from the front, the side and the back, out of the game (ear_shots.sh) -> review/lod_ears_before_after.png"""
from pathlib import Path; from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1] / 'review'; BOX = [(1325, 290, 1525, 490), (705, 290, 905, 490), (65, 290, 265, 490)]; Z = 360; S = Image.new('RGB', (6 * Z + 20, 3 * (Z + 6)), (20, 20, 22)); D = ImageDraw.Draw(S); F = ImageFont.load_default(26)
for r in range(3):
    for h, w in enumerate(('before', 'after')):
        im = Image.open(P / f'ingame/ears_{w}_lod{r + 1}/01-close.png').convert('RGB')
        for k, b in enumerate(BOX): S.paste(im.crop(b).resize((Z, Z), 3), ((3 * h + k) * Z + 20 * h, r * (Z + 6)))
        D.text((3 * h * Z + 20 * h + 8, r * (Z + 6) + 6), f'LOD{r + 1} {w}' + (' (unchanged)' if r == 0 and h else ''), font=F, fill='white', stroke_width=2, stroke_fill='black')
S.save(P / 'lod_ears_before_after.png'); print(S.size)
