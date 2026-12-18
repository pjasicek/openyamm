from pathlib import Path
from PIL import Image
p=Path(__file__).resolve().parents[1]
out=p/'review/s3b'
out.mkdir(exist_ok=True)
canvas=Image.new('RGB',(1254*3,1254*2),'#2c3138')
for i in range(6):
    im=Image.open(p/f'work/lit3b/raw_head_{6+i:02}.png').convert('RGBA')
    assert im.size==(1254,1254)
    canvas.paste(im,(i%3*1254,i//3*1254),im)
canvas.save(out/'raw_head.png')
