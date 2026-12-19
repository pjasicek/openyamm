"""Verify the stored 1K head against the accepted skin and installed close shot."""
from paint_detail import *
import colorsys

f,xyz,inside=sample('head',1024)
labels=np.load(w/'head_uv.npz')['tags']
base=np.asarray(Image.open(tex/'dru1_head_basecolor.png'))
assert not np.asarray(Image.open(tex/'dru1_head_orm.png'))[:,:,2].any()
old=json.loads((folder/'installed.json').read_text())['hair']
outpath=out
out={}
for part in ['Face','Neck','Skin','Hair','Eye','Iris','Pupil']:
    m=inside&(labels==part)[f]
    c=base[m]
    y=c@Y
    avg=c.mean(0)
    hue,sat,_=colorsys.rgb_to_hsv(*avg)
    result=dict(mean=avg.round(3).tolist(),Y=round(float(y.mean()),3),sat=round(float(sat),4),hue=round(float(hue*360),2))
    if part in ('Face','Neck','Skin'):
        assert abs(y.mean()/168.6-1)<.03 and abs(sat/(.491 if part=='Face' else .475)-1)<.03
    if part=='Face':
        ref=json.loads((folder/'installed.json').read_text())['face']
        screen=np.array(Image.open(outpath/'ingame/before/01-close.png'))[428:452,1250:1272,:3].mean((0,1))
        result.update(factor=ref['factor'],prediction=round(float(y.mean()*ref['factor']),2),
                      game_sat=round(float(sat*(1-screen.min()/screen.max())/(1-min(ref['mean'])/max(ref['mean']))),3))
        assert 128<=result['prediction']<=140 and .36<=result['game_sat']<=.42,result
    if part=='Hair':
        assert 18<=result['hue']<=22
        result.update(highlights=round(float(np.percentile(y,99)/y.mean()),3),
                      factor=old['factor'],prediction=round(float(y.mean()*old['factor']),2),
                      game_sat=round(float(sat*.37/(1-min(old['mean'])/max(old['mean']))),3))
        assert 80<=result['prediction']<=92 and .34<=result['game_sat']<=.40
        assert 1.3<=result['highlights']<=1.5
    if part=='Eye':
        result.update(max_RGB=c.max(0).tolist())
        white=c[y>142]
        assert c.max()<=204 and (white[:,0]>=white[:,2]).all() and .65<=np.mean(white@Y)/255<=.72
    if part=='Iris':assert avg.argmax()==1
    if part=='Pupil':
        centroids=[]
        for side in (-1,1):
            q=m&(xyz[:,:,0]*side>0)
            glint=q&(base@Y>156)
            assert glint.any()
            centroids.append(xyz[q].mean(0))
        left,right=centroids
        assert abs(left[2]-right[2])<.45 and abs(left[0]+right[0])<.45
        result.update(centers_mm=np.asarray(centroids,float).round(2).tolist())
    out[part]=result
    print(part,result)
(folder/'head_prediction.json').write_text(json.dumps(out,indent=2))
