"""Lead's game check: mean Rec.709 luma and HSV saturation in the BRIEF.md crops. Usage: lead_luma.py <png> [<png> ...]"""
import re,sys
from pathlib import Path
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parents[1]
rows=[]
for line in (P/'BRIEF.md').read_text().splitlines():
    cells=[c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells)==7 and re.match(r'\**[ABC]\b',cells[0]):
        for name,crop in zip(('apron','bodice','sleeve'),cells[1::2]):
            rows.append((cells[0].strip('*')[0],name,[int(n) for n in re.findall(r'\d+',crop)][:4]))
assert len(rows)==9,rows
for path in sys.argv[1:]:
    im=Image.open(path).convert('RGB'); a=np.asarray(im,float); k=im.width/1600
    print(path,im.size)
    for tier,name,box in rows:
        x0,y0,x1,y1=[round(v*k) for v in box]; m=a[y0:y1,x0:x1].reshape(-1,3).mean(0)
        print(f'  {tier} {name:7s} Y {m@[.2126,.7152,.0722]:6.1f}  S {(m.max()-m.min())/m.max():.2f}  rgb {m.round()}')
