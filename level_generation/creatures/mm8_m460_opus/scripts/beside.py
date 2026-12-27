"""review/B_tiers_beside_sprites.png: the native sprite (front, three-quarter) and the model (front, three-quarter) for every tier, from stop_b.sh's turnaround; review/B_cast_compare.png: this Cast above the one accepted earlier, from the same game camera. beside.py <run>"""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review'; n = Image.open(R / 'lead_native/m460_tiers.png').convert('RGB'); t = Image.open(R / 'B_turnaround.png').convert('RGB'); w = t.width // 5; H = 1000; s = Image.new('RGB', (3 * 2030, H), (96, 100, 108))
for i in range(3):
    a = n.crop((820 * i, 0, 820 * i + 405, 762)); b = n.crop((820 * i + 470, 0, 820 * i + 760, 762)); x = 2030 * i
    for im in (a, b): im = im.resize((round(im.width * H / 762 * .92), round(H * .92)), 0); s.paste(im, (x, 40)); x += im.width + 5
    for k in (0, 1): m = t.crop((w * k + round(w * .22), w * i, w * k + round(w * .80), w * (i + 1))); m = m.resize((round(m.width * H / m.height), H), 3); s.paste(m, (x, 0)); x += m.width + 5
s.save(R / 'B_tiers_beside_sprites.png')
if len(sys.argv) > 1:
    g = lambda r: [Image.open(q).convert('RGB').crop((150, 150, 1450, 881)).resize((800, 450), 3) for q in sorted((R / 'ingame' / r).glob('clip_*.png'))[:12]]; A, B = g(sys.argv[1] + '_cast'), g('old_cast'); s = Image.new('RGB', (3200, 2700)); [s.paste(x, (k % 4 * 800, k // 4 * 450)) for k, x in enumerate(A[:12])]; [s.paste(x, (k % 4 * 800, 1350 + k // 4 * 450)) for k, x in enumerate(B[:12])]; s.save(R / 'B_cast_compare.png')
