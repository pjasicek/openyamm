from PIL import Image
from pathlib import Path
D = Path(__file__).resolve().parents[1] / 'work/film'; a = [Image.open(D / f'gear_lo_{n}.png').convert('RGB') for n in ('head', 'boot', 'hips', 'body')]
s = Image.new('RGB', (3000, 1375)); [s.paste(i.resize(z), p) for i, z, p in zip(a, ((1500, 1000), (1500, 1000), (1500, 375), (1500, 375)), ((0, 0), (1500, 0), (0, 1000), (1500, 1000)))]; s.save(D / 'all.png')
