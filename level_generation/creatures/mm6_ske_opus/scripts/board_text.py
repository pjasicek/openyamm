"""Writes the labels that board.py left beside its sheet (Blender's Python has no PIL)."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw
f = Path(sys.argv[1]); t = f.with_suffix('.txt.json'); i = Image.open(f).convert('RGB'); d = ImageDraw.Draw(i)
for x, y, s in json.loads(t.read_text()): d.text((x, y), s, (255, 220, 120))
i.save(f); t.unlink(); print(f, i.size)
