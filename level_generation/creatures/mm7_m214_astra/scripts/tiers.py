"""Beside the appropriate run of native palette entries, no HD masters."""
from review import *
from studio import photo
from paint import bitmap
v=frames('Standing')[0][0]
def native(palette,angle,portrait):
    im=bitmap(palette,angle)
    im=im.crop(im.getbbox())
    if portrait:
        # Smallest rectangle containing the head, keeping a little of the quiver in.
        im=im.crop((18,0,47,29))
    spr=im.resize((round(im.width*700/im.height),700),Image.Resampling.NEAREST)
    tile=Image.new('RGB',(705 if portrait else 545,740),(64,70,78))
    tile.paste(spr,((tile.width-spr.width)//2,20),spr)
    return tile
for k,tier in enumerate('abc'):
    for portrait in (False,True):
        angle=0
        center=.5*(v[tags=='Head'].max(0)+v[tags=='Head'].min(0))
        tile=native(215+k,angle,portrait)
        model=photo(v,0,tile.width,740,center if portrait else [0,0,.864],.274 if portrait else 1.832,
                    ss=2,tier=k,visible=mask('Head','Neck','Chest','Collar') if portrait else active)
        if portrait:
            extra=photo(v,-43,tile.width,740,center,.274,tier=k,visible=mask('Head','Neck','Chest','Collar'))
            sheet([tile,model,extra],3).save(OUT/f'face_{tier}.png')
        else:
            extra=photo(v,159,tile.width,740,[0,0,.864],1.832,tier=k)
            sheet([tile,model,extra],3).save(OUT/f'body_{tier}.png')
