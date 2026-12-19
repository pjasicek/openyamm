"""Sample covered texels in the delivery images, including a one-turn filter on the cord."""
import sys
from paint import Paint, s
from palette import Glb, P, R, W, Y, apply_ramp, get_image, hsv, json, linear, np, srgb
from texels import sample
from regions import channels

morning = '--4b' in sys.argv
folder = R/('s4b' if morning else 's4')

def cloth(g, before, image, old_image, a):
    def normal(glb):
        im = get_image(glb,glb.json['materials'][0]['normalTexture'])
        return np.asarray(im,dtype='f')[:,:,:2]-127.5
    new,old = normal(g),normal(before)
    f,p,inside = sample('body',len(new))
    zone = channels('body',f,p)
    assert np.array_equal(new[(zone==0)|(zone>2)],old[(zone==0)|(zone>2)])
    stats = {}
    for k,target in [(1,.4),(2,.5)]:
        m = (zone==k)&inside
        ratio = np.sqrt((new[m]**2).sum()/(old[m]**2).sum())
        assert abs(ratio-target)<.015
        stats[('mantle_cape','tunic')[k-1]+'_normal_RMS_ratio'] = round(float(ratio),4)
    for name in ['Cape','Mantle','Tunic']:
        m = a.mask(name)&a.inside
        if name == 'Tunic':
            m &= channels('body',a.f,a.p)==2
            assert np.array_equal(image[m],old_image[m])
            for i,gain in enumerate([1.07,1.05,1.10]):
                def resolve(glb):
                    ramp = glb.json['materials'][i]['extras']['openyamm_region_ramps'][1]
                    return apply_ramp(image[m],ramp).mean(0)
                c,d = resolve(before),resolve(g)
                ratio = (d@Y)/(c@Y)
                assert abs(ratio-gain)<.004
                stats['tunic_'+'ABC'[i]] = dict(gain=round(ratio,5),hue_before=round(hsv(c)[0],2),hue=round(hsv(d)[0],2))
        else:
            def residual(rgb):
                y = rgb@Y
                p = (np.roll(y,1,0)+np.roll(y,-1,0)+np.roll(y,1,1)+np.roll(y,-1,1))*.25
                return np.abs(y[m]-p[m]).mean()
            ratio = residual(image)/residual(old_image)
            stats[name+'_albedo_residual_ratio'] = round(float(ratio),4)
            assert .68<ratio<.72
    return stats

report = {}
for part in ['body','head','sword']:
    a = Paint(part)
    actor = 'mm6_nobl_sword_astra' if part == 'sword' else 'mm6_nobl_astra'
    g = Glb(P / 'export' / (actor + '.glb'))
    primitive = g.json['meshes'][0]['primitives'][int(part == 'head')]
    mat = g.json['materials'][primitive['material']]['pbrMetallicRoughness']
    image = np.asarray(get_image(g, mat['baseColorTexture']).convert('RGB'))
    assert image.shape[:2] == a.f.shape
    samples = report[part] = {}
    if morning:
        before = Glb(W/'before_4b/export'/(actor+'.glb'))
        old_image = np.asarray(get_image(before,mat['baseColorTexture']).convert('RGB'))
        if part=='body': samples['cloth']=cloth(g,before,image,old_image,a)
    for key in ['Face','Neck','Brow','Lash','Steel','Hair','Moustache','Iris','Gold','Hand','Cuff','Shoe','Boot','Inlay','Cord']:
        if key not in a.tags: continue
        j = a.mask(key) & a.inside
        if key == 'Gold':
            if part == 'body': j &= ~((abs(a.p[:,:,0]) > 220) & (a.p[:,:,2] > 965))
            if part == 'sword': j &= (a.t.max(1) >= 86)[a.f]
        if key == 'Iris':
            r = np.hypot(abs(a.p[:,:,0])-26.73, a.p[:,:,2]-1583.95)
            j &= (r > 2.6) & (r < 4)
        pixels = image[j]
        assert len(pixels)
        mean = pixels.mean(0)
        h, sat, value = hsv(mean)
        samples[key] = dict(rgb=mean.round(2).tolist(),hsv=hsv(mean).round(2).tolist(),Y=round(mean@Y,2))
        if morning:
            previous=old_image[j]
            y,prev = pixels@Y,previous@Y
            samples[key].update(before_Y=round(float(prev.mean()),2),ratio=round(float(y.mean()/prev.mean()),4))
            if key=='Face':
                samples[key]['linear_Y_ratio']=round(float((linear(pixels)@Y).mean()/(linear(previous)@Y).mean()),4)
                assert 122 <= mean@Y <=128 and 21<h<23
            if key=='Hair':
                samples[key]['contrast_ratio']=round(float(y.std()/prev.std()),4)
                assert 1.5<y.std()/prev.std()<1.7 and abs(y.mean()-prev.mean())<2
            if key=='Gold': assert 42<=h<=45 and 74<=sat<=83
            if key=='Steel': assert abs(y.mean()/prev.mean()-1.07)<.002
            if key in ['Hand','Cuff','Shoe','Boot','Inlay','Moustache']: assert np.array_equal(previous,pixels)
        elif key in ['Face','Neck']: assert 20 <= h <= 24 and 42 <= sat <= 48
        if key == 'Iris': assert sat <= 25
        if not morning and key == 'Gold': assert 44 <= h <= 48 and 60 <= sat <= 70
        if key == 'Inlay': assert 10 <= h <= 14 and 60 <= sat <= 70 and 45 <= value <= 55
        if key in ['Hand','Cuff']: assert 25 <= h <= 28
        if key == 'Cord':
            centre = a.v[s['rope']].mean(1)
            arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
            field = np.zeros((len(a.v),1),'f')
            field[s['rope'],0] = arc[:,None]
            for k in ['mantle','mantle_in']: field[s[k][-1],0] = arc
            d, = a.interpolate(j,field)
            turns = (d/19).astype(int)
            cover = np.bincount(turns)[:-1]
            y = srgb(np.bincount(turns,weights=linear(pixels)@Y)[:-1]/cover)
            dark = pixels@Y < 125
            samples[key].update(white_share=round(float(1-dark.mean()),3),
                charcoal_white_medians=[round(float(np.median(pixels[m]@Y)),1) for m in [dark,~dark]],
                full_turn_Y_p05_p50_p95=np.percentile(y,[5,50,95]).round(1).tolist())
            if morning: assert np.allclose(samples[key]['charcoal_white_medians'],[60,190],atol=2)
            assert .35 < dark.mean() < .45 and np.isfinite(y).all()
    del a
assert report['head']['Hair']['Y'] > report['head']['Moustache']['Y']
(folder/'grade.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
