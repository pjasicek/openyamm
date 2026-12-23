"""Head masters over the game mesh's head in the same views and scale: cmp_head.py out.png views.png (views.png from shot.py: front,left,back,right at 900 px each)"""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; H = 900; v = Image.open(P / sys.argv[2]).convert('RGB'); n = v.width // v.height; o = Image.new('RGB', (H * n, H * 2), (70, 75, 85))
for i, f in enumerate(('01_front', '02_left', '03_back', '04_right')[:n]):
    m = Image.open(P / f'references_head/{f}.png').convert('RGB'); s = H / m.height; m = m.resize((round(m.width * s), H), Image.LANCZOS); o.paste(m, (H * i + (H - m.width) // 2, 0)); o.paste(v.crop((i * v.height, 0, (i + 1) * v.height, v.height)).resize((H, H), Image.LANCZOS), (H * i, H))
o.save(P / sys.argv[1]); print('WROTE', o.size)
