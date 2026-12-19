"""Measure the lead's fixed crops and the individual surfaces available under those crops."""
from daylight import *
from scipy import ndimage as nd
def stats(tier,angle):
    im,ix=render3(parts(tier=tier),angle,size=(446,608),span=1930,stats=True)
    im=np.uint8(im+.5)
    Y=im@LUMA
    diff=Y-nd.convolve(Y,np.array([[0,.25,0],[.25,0,.25],[0,.25,0]]))
    labels=tags[ix.clip(0,len(T)-1)]
    valid=(ix>=0)&(ix<len(T))
    x,y,z=bind[T].mean(1)[ix.clip(0,len(T)-1)].transpose(2,0,1)
    results={}
    for name,m in [
        ('face',labels=='Face'),('shoulder',((labels=='Skin')|(labels=='Arm'))&(z>1320)),
        ('chest',labels=='Skin'),('hair',labels=='Hair'),('handL',(labels=='Hand')&(x>0)),
        ('handR',(labels=='Hand')&(x<0)),('feet',labels=='Foot'),('bodice',labels=='Bodice'),
        ('skirt',(labels=='Skirt')&(z>200)&(z<980)),('cloak',labels=='Cloak'),
        ('border',labels=='Border'),('gold',np.isin(labels,['Gold','Belt','Cuff','Chain']))]:
        use=nd.binary_erosion(valid&m)
        if use.sum()<24:continue
        rgb=im[use].mean(0)
        results[name]=[round(Y[use].mean(),2),round(diff[use].std()/Y[use].mean()*100,2),*rgb.round(1)]
    return results,Image.fromarray(im)
if __name__=='__main__':
    data={}
    for t in 'abc':
        data[t],im=stats(t,0)
        if t=='a':
            back,_=stats(t,180)
            data[t]['back']=back['cloak']
            print(data[t])
        else:print(t,data[t]['skirt'],data[t]['bodice'])
    (P/'review/s5/values.json').write_text(json.dumps(data,indent=2))
