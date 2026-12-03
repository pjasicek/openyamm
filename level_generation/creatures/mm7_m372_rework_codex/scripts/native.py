"""Index the authoritative indexed bitmaps and frame holds for all six MM7 appearance palettes."""
from pathlib import Path
import numpy as np,yaml,json
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1];R=P.parents[2];dest=P/'review/viewer/native';dest.mkdir(exist_ok=True)
src=R/'assets_legacy/sprites_mm7_monsters_20261021/assets_dev/engine/sprites'
index={}
for p in range(373,379):
    pal=(R/f'assets_dev/worlds/mm7/textures/pal{p:03}.act').read_bytes()[:768]
    rows=yaml.safe_load((R/f'assets_dev/engine/rendering/sprite_frames/monsters/m{p}.yml').read_text())['sprites']
    for row in rows:
        mode=row['sprite_name'][-1];frames=[]
        for f in row['frames']:
            key=f['texture_name']
            views=[]
            for angle in range(5):
                name=key if key[-1].isdigit() else key+str(angle)
                file=src/(name+'.bmp')
                if not file.exists():file=R/'assets_legacy/sprites_monsters_remaining_20261021/assets_dev/engine/sprites'/(name+'.bmp')
                img=Image.open(file);alpha=np.asarray(img)!=0
                img.putpalette(pal);img=img.convert('RGBA');img.putalpha(Image.fromarray(alpha.astype('uint8')*255))
                out=dest/f'{p}_{name}.png'
                if not out.exists():img.save(out)
                views.append(out.name)
            frames.append(dict(views=views,hold=f['frame_length_raw']))
        index[f'{p}{mode}']=frames
(dest/'index.json').write_text(json.dumps(index))
body=P.parent/'mm7_m372_claude'
paths=[P.parent/'mm7_m372/native/m372sa0.png',*sorted((body/'references_hd').glob('0*.png')),*sorted((body/'references_head').glob('0*.png'))]
sheet=Image.new('RGB',(1000,470),'#444648')
for i,f in enumerate(paths):
 im=Image.open(f).convert('RGBA');im.thumbnail((198,208));x=(i%5)*200;y=i//5*235
 sheet.paste(im,(x+(200-im.width)//2,y),im);ImageDraw.Draw(sheet).text((x+3,y+210),f.stem,fill='white')
sheet.save(P/'review/source_study.jpg',quality=92)
