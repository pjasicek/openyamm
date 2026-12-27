from pathlib import Path; from PIL import Image
T = Path(__file__).resolve().parents[1] / 'work/tmp'; a = [Image.open(T / f'L{i}.png').convert('RGB') for i in (1, 2, 3)]; w, h = a[0].size; o = Image.new('RGB', (w, h * 3)); [o.paste(x, (0, h * i)) for i, x in enumerate(a)]; o.save(T / 'Lall.png')
