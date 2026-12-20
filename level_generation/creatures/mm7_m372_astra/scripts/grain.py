"""High-frequency luma energy on matching texels, in linear dimensions of one final texel."""
from scipy import ndimage as nd
from dyes import *
from texels import sample

def measures(part,raw):
    f,xyz,inside=sample(part,parts[part])
    tag=layout(part)['tags'][f]
    x,y,z=xyz.transpose(2,0,1)
    if part=='body':
        regions={'gown':np.isin(tag,['Skirt','Bodice','Sleeve','Seam','Hem']),
                 'bodice':tag=='Bodice','skirt':tag=='Skirt','veil':tag=='Veil'}
    else:
        face=(tag=='Face')&(y<-42)
        regions={'face':face|np.isin(tag,['Brow','Lash','Eye','Pupil','Iris','Lip','Limbus','Nostril']),
                 'cheek':face&(abs(x)>16)&(abs(x)<44)&(z>1544)&(z<1568),
                 'nose':face&(abs(x)<13)&(z>1540)&(z<1575),
                 'temple':face&(abs(x)>46)&(z>1567)&(z<1596),
                 'lids':face&(abs(x)>16)&(abs(x)<45)&(z>1573)&(z<1590),
                 'lip':tag=='Lip','fringe':(tag=='Hair')&(y<-48)&(z>1618)}
    regions={k:nd.binary_erosion(m&inside,iterations=2) for k,m in regions.items()}
    for key,m in regions.items():
        assert m.sum()>100,key
    def energy(img):
        light=img@LUMA.astype('f')
        high=light-nd.gaussian_filter(light,1)
        return {key:float(np.mean(high[m]**2)) for key,m in regions.items()}
    raw_energy=energy(raw)
    metrics={k:{'texels':int(m.sum()),'mean_square':{'raw':raw_energy[k]},'percent':{}} for k,m in regions.items()}
    def record(name,img):
        for k,e in energy(img).items():
            metrics[k]['mean_square'][name]=e
            metrics[k]['percent'][name]=round(100*e/raw_energy[k],2)
    record('base',np.asarray(Image.open(tex/f'm372_{part}_base_color.png')))
    for look in targets():
        record(look,np.load(temp/f'm372_{look}_{part}.npy'))
    for k,data in metrics.items():
        values=data['percent']
        print(k,data['texels'],round(raw_energy[k],3),values['base'],min(values.values()),flush=True)
    return metrics

if __name__=='__main__':
    data={}
    for part,raw in load_raw().items():
        data.update(measures(part,raw))
    (plates/'energy.json').write_text(json.dumps(data,indent=2)+'\n')
    for k in ['face','cheek','nose','temple','lids','lip','gown','veil']:
        assert min(data[k]['percent'].values())>=85,(k,data[k])
