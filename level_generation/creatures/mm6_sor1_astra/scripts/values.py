"""Measure the same four-neighbour grain and sRGB luma as review/inputs/luma.py."""
from daylight import *
from scipy import ndimage as nd
from colorsys import rgb_to_hsv
g=load_clip('Standing')[0]
def shots(tier,save=False):
    im,ix=render3(parts(g,tier),size=(410,552),span=1840,stats=True)
    im=np.uint8(im+.5)
    Y=im@LUMA
    diff=Y-nd.convolve(Y,np.array([[0,.25,0],[.25,0,.25],[0,.25,0]]))
    labels=tags[ix.clip(0,len(tri)-1)]
    valid=(ix>=0)&(ix<len(tri))
    p=V[tri].mean(1)[ix.clip(0,len(tri)-1)]
    x,y,z=p.transpose(2,0,1)
    results={}
    for name,m in [
        ('chest',(labels=='Robe')&(z>1175)&(z<1380)),('sleeve',labels=='Sleeve'),
        ('skirt',(labels=='Robe')&(z>200)&(z<1020)),('face',labels=='Face'),
        ('hair',labels=='Hair'),('handL',(labels=='Hand')&(x>0)),('handR',(labels=='Hand')&(x<0)),
        ('bracer',labels=='Cuff'),('belt',(labels=='Gold')&(z>1098)&(z<1158)&(abs(x)<155))]:
        use=nd.binary_erosion(valid&m,iterations=1)
        rgb=im[use].mean(0)
        h=rgb_to_hsv(*rgb)[0]*360
        results[name]=[round(Y[use].mean(),2),round(diff[use].std()/Y[use].mean()*100,2),round(h,1),*rgb.round(1)]
        print(name,*results[name],len(Y[use]))
    if save:image(im.astype(float)).save(review/f'meter_{tier}.png')
    return results

if __name__=='__main__':
    data={t:shots(t,True) for t in 'abc'}
    (review/'values.json').write_text(json.dumps(data,indent=2))
