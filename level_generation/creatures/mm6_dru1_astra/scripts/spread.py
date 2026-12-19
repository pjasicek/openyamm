"""Equal pixel rectangles in the master and rendered halves of the comparison sheets."""
from studio import *
import colorsys

def measure(q):
    c=q.mean((0,1))
    hsv=colorsys.rgb_to_hsv(*(c/255))
    l=q@rv.LUMA
    return dict(mean_Y=round(float(l.mean()),2),spread=round(float(l.std()),2),
                hue=round(float(360*hsv[0]),2),saturation=round(float(hsv[1]),3))

results={'method':'Rec.709 on 8-bit sRGB. Population standard deviation. Same rectangles in each half, shifted horizontally on boot and belt to match the leather. Pixel boxes in each labelled PNG, excluding the right and bottom bounds.'}
for key,stem,ref,model,wh in [
    ('scales','panel',(342,249),(342,249),(119,231)),
    ('thigh','panel',(125,567),(125,567),(75,220)),
    ('boot','boots',(175,329),(263,329),(55,332))]:
    im=Image.open(folder/(stem+'.png'))
    half={'panel':810,'boots':892,'belt':936}[stem]
    data=dict(sheet=stem+'.png')
    for label,(x,y) in [('master',ref),('model',model)]:
        if label=='model':x+=im.width-half
        y+=54
        b=(x,y,x+wh[0],y+wh[1])
        q=np.array(im.crop(b))
        data[label]=dict(box=b,**measure(q))
    results[key]=data
    print(key,data)
assert results['thigh']['model']['spread']>=5
(folder/'spread.json').write_text(json.dumps(results,indent=2))
