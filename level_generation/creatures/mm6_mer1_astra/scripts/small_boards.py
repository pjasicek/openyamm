"""Compact contact sheets of the saved review boards for local inspection."""
from PIL import Image,ImageOps
from pathlib import Path
p=Path(__file__).resolve().parents[1]
a=p/'review/stopB3'
for filename in a.glob('*.jpg'):
    im=Image.open(filename)
    im.thumbnail((1150,995))
    im.save(p/'work/tmp'/('small_'+filename.name),quality=91)
