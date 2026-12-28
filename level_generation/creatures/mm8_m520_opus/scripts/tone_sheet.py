"""tone_sheet.py: the lead's picture for the lighter skin: sprite, installed, panel 2, now at 2 m and 5 m by day, 5 m in the dungeon -> work/sheets_panel3/skin.png"""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; I = P / 'review/ingame'; O = P / 'review/panel2/game'
col = [('sprite', I / 'sprite_day', I / 'sprite_dungeon', ''), ('installed', I / 'old_day', I / 'old_dungeon', ''), ('panel 2', O, O, 'x'), ('now', I / 'g_day', I / 'g_dungeon', '')]; W, H = 760, 560; S = Image.new('RGB', (W * 4, H * 3)); d = ImageDraw.Draw(S)
for x, (n, a, b, k) in enumerate(col):
    for y, (f, nm, t) in enumerate(((a, '01-02m_a', 'day 2 m'), (a, '04-05m', 'day 5 m'), (b, '04-05m', 'dungeon 5 m'))):
        im = Image.open(f / ((('day_' if y < 2 else 'dungeon_') if k else '') + nm + '.png')).convert('RGB'); w, h = im.size; cw = h * W / H; cx = w * (.5 if y == 0 else .5); im = im.crop((int(cx - cw / 2), 0, int(cx + cw / 2), h)).resize((W, H), Image.LANCZOS); S.paste(im, (x * W, y * H)); d.text((x * W + 8, y * H + 6), f'{n}, {t}', fill='white', font_size=22)
S.save(P / 'work/sheets_panel3/skin.png')
