"""Puts the report pictures together: native, game mesh and detailed mesh at one height."""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; T = P / 'work/tmp'; R = P / 'review'; op = lambda n: Image.open(T / n).convert('RGB'); BG = (70, 70, 80)
nat = Image.open(P / 'work/lead_native.png').convert('RGB'); K = 900 / 1.9 * 1.72 / 590      # her 590 px in the enlarged sprite = 1.72 m in the renders
row = Image.new('RGB', (3600, 900), BG)
for i, (a, b) in enumerate(((0, 215), (600, 806), (1200, 1396), (1800, 2030))):
    q = nat.crop((a, 0, b, 591)); q = q.resize((round(q.width * K), round(q.height * K)), Image.LANCZOS); row.paste(q, (i * 900 + 450 - q.width // 2, 862 - q.height))
def stack(name, rows, labels):
    w = max(r.width for r in rows); s = Image.new('RGB', (w, sum(r.height for r in rows)), BG); y = 0; d = ImageDraw.Draw(s)
    for r, l in zip(rows, labels): s.paste(r, (0, y)); d.text((12, y + 10), l, fill=(255, 255, 255), font_size=30); y += r.height
    s.save(R / name); print(R / name, s.size)
stack('round4_turnaround.png', [row, op('r_game.png'), op('r_high.png')], ['native', 'game mesh, Standing', 'detailed mesh, rest pose'])
h = Image.new('RGB', (3600, 900), BG)
for i, box in enumerate(((45, 0, 175, 130), (625, 0, 755, 130), (1200, 0, 1330, 130), (1835, 0, 1965, 130))): h.paste(nat.crop(box).resize((900, 900), Image.LANCZOS), (i * 900, 0))
stack('round4_heads_sleeves.png', [h, op('r_hh.png'), op('r_hl.png'), op('r_s0.png'), op('r_s1.png')], ['native (last view: back, three-quarter)', 'detailed mesh (lips, brows and lid line are tinted, no paint yet)', 'game mesh (same tint)', 'game mesh, Standing: right sleeve from outside and above, left sleeve from outside and above', 'game mesh, the blow (Attack, frame 27): the same views'])
s = Image.new('RGB', (3600, 900), BG)
for i, box in enumerate(((0, 180, 200, 380), (600, 180, 800, 380), (1200, 180, 1400, 380), (1800, 180, 2000, 380))): s.paste(nat.crop(box).resize((900, 900), Image.LANCZOS), (i * 900, 0))
stack('round4_sleeves.png', [s, op('r_sh.png'), op('r_sl.png')], ['native', 'detailed mesh', 'game mesh'])
op('r_att.png').save(R / 'round4_attack.png'); print(R / 'round4_attack.png')
