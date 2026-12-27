"""before_after.py: the six corrections asked for after STOP A2, STOP A2 above, now below -> review/stopB/before_after.png. Crops of the same boards of both passes."""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1] / 'review'; W = Image.new('RGB', (6 * 520, 2 * 540)); d = ImageDraw.Draw(W)
C = (('1 holes (back faces magenta)', '13_culled_glb', 2.418, (80, 385, 270, 575)), ('2 leggings', '1_turnaround', 3.583, (72, 672, 152, 752)), ('3 hip fur', '1_turnaround', 3.583, (80, 595, 160, 675)), ('4 eyes, lips, cheeks', '2_head', 4.667, (15, 470, 135, 590)), ('5 little finger', '4_hands', 2.505, (248, 0, 495, 247)), ('6 collar from behind', '2_head', 4.667, (450, 600, 600, 750)))
for i, (t, n, k, b) in enumerate(C):
    for r, s in enumerate(('stopA2', 'stopB/shape')):
        m = Image.open(P / s / f'{n}.png').convert('RGB').crop(tuple(int(x * k) for x in b)).resize((516, 516), 3); W.paste(m, (i * 520, r * 540 + 20)); d.text((i * 520 + 6, r * 540 + 5), ('before: ' if r == 0 else 'after: ') + t, fill=(255, 230, 120))
W.save(P / 'stopB/before_after.png')
