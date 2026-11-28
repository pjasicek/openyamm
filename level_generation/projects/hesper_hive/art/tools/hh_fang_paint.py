"""Render the five guides, register the approved paintings, and project the Fang with the ground-item tools.

Use Blender -- prep and -- bake, and ordinary Python with register between them.
"""
from pathlib import Path
import sys

art = Path(__file__).resolve().parents[1]
root = art / 'ui/work/fang'

if sys.argv[1:] == ['register']:
    from PIL import Image

    path = root / 'views/hh_fang'
    sheet = Image.open(art / 'ui/finished/hh_fang_painted_views.png').convert('RGBA')
    width, height = sheet.size
    for i, view in enumerate(('front', 'back', 'left', 'right', 'top')):
        x, y = i % 3, i // 3
        panel = sheet.crop((x * width // 3, y * height // 2, (x + 1) * width // 3, (y + 1) * height // 2))
        guide = Image.open(path / f'guide_{view}.png').convert('RGBA')
        bounds = guide.getchannel('A').point(lambda a: 255 if a > 127 else 0).getbbox()
        source = panel.getchannel('A').point(lambda a: 255 if a > 127 else 0).getbbox()
        size = (bounds[2] - bounds[0], bounds[3] - bounds[1])
        registered = Image.new('RGBA', guide.size)
        registered.paste(panel.crop(source).resize(size, Image.Resampling.LANCZOS), bounds[:2])
        registered.save(path / f'paint_{view}.png')
else:
    sys.path.insert(0, str(art.parents[3] / 'level_generation/props/items_claude/scripts'))
    import codex_texture as paint

    paint.MESHY = root / 'meshy'
    paint.WORK = root / 'bake'
    paint.PAINT = root / 'views'
    paint.DESIGNS = {'hh_fang': {'tris': 1500, 'metallic': .15, 'rough': [.68, .34], 'normal': 2.0}}
    command = sys.argv[sys.argv.index('--') + 1]
    {'prep': paint.prep, 'bake': paint.bake}[command]('hh_fang')
