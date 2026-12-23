"""lod_sheet.py <run> <out prefix>: the forced LODs from the game, enlarged: <out>_heads.png (LOD0 to 3; one column per tier) and <out>_body.png (whole figures)."""
import sys; from pathlib import Path; from PIL import Image
P = Path(__file__).resolve().parents[1] / 'review/ingame'; n, out = sys.argv[1:3]; L = [Image.open(P / f'{n}{k}/01-close.png').convert('RGB') for k in ('', '_lod1', '_lod2', '_lod3')]; X = (345, 802, 1258)
h = Image.new('RGB', (1800, 500 * len(L))); [h.paste(im.crop((x - 90, 350, x + 90, 500)).resize((600, 500), 3), (600 * k, 500 * r)) for r, im in enumerate(L) for k, x in enumerate(X)]; h.save(out + '_heads.png')
b = Image.new('RGB', (2400, 500 * len(L))); [b.paste(im.crop((x - 160 + d, 440, x + 160 + d, 640)).resize((800, 500), 3), (800 * k, 500 * r)) for r, im in enumerate(L) for k, (x, d) in enumerate(zip(X, (0, 0, 20)))]; b.save(out + '_body.png')
