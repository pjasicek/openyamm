"""Neutral mattes for the two ordered four-view jobs. Keep alpha masters for comparisons."""
from pathlib import Path
from PIL import Image
import json
P=Path(__file__).resolve().parents[1]
for job in ('head','body'):
    request=json.loads((P/f'requests/{job}_retexture.json').read_text())
    for item in request['multiview_image_urls']:
        path=P/item.removeprefix('@file:')
        im=Image.open(P/'references_hd'/path.name).convert('RGBA')
        matte=Image.new('RGB',im.size,(128,)*3)
        matte.paste(im,mask=im.getchannel('A'))
        matte.save(path)
        print(path.name,im.size)
