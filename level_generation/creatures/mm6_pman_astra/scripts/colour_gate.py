"""Calibrate S4b using game observations, measuring the ratio on matching bind-space patches."""
import colorsys
import json
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from texels import P, sample, regions

work = P/'work'
old = work/'before_s4b'
L = np.array([.2126, .7152, .0722])
report = {}
def colour(rgb):
    h, s, _ = colorsys.rgb_to_hsv(*rgb)
    return dict(Y=rgb@L, H=360*h, S=s)

def patch(name, mask):
    m = mask & valid
    row = report[name] = dict(texels=int(m.sum()), paint_Y=paint[m].mean(0)@L, ao=ao[m].mean(), ao_min=ao[m].min())
    for key, rgb, normals in sources:
        pixels = rgb[m]
        stats = row[key] = colour(pixels.mean(0))
        y_values = pixels@L
        stats['percentiles_Y'] = np.percentile(y_values, [1,99]).tolist()
        stats['range_Y'] = [y_values.min(), y_values.max()]
        if normals is not None:
            n = normals[m]
            tilt = np.degrees(np.arctan2(np.linalg.norm(n[:,:2],axis=1), n[:,2]))
            stats['normal_deg_p99'] = np.percentile(tilt,99)
    return row

def ratio(row, key):
    return row['new'][key]/row['old'][key]

for part, prefix, size in [('head','pman_head',1024), ('body','pman',2048)]:
    f, xyz, valid = sample(part,size)
    x,y,z = xyz.transpose(2,0,1)
    a = abs(x)
    tag = regions(np.load(work/f'{part}_uv.npz'))[f]
    paint = np.asarray(Image.open(old/f'{part}_base.png'))
    ao = gaussian_filter(np.asarray(Image.open(work/f'{part}_ao.png').convert('L'))/255.,2)
    sources = []
    for key, folder in [('old',old), ('new',P)]:
        def image(kind):
            return np.asarray(Image.open(folder/f'textures/{prefix}_{kind}.png'))
        sources.append((key, image('basecolor'), image('normal')/127.5-1 if part=='head' else None))
    if part=='body':
        seam = patch('groove',(a<1)&(y<-60)&(z>1140)&(z<1360))
        patch('neighbour',(a>9)&(a<16)&(y<-60)&(z>1140)&(z<1360))
        lining = patch('lining',(tag=='Return')&(a<35)&(y<-55)&(z>1360))
        assert min(ratio(row,'Y') for row in [seam,lining])>1.3
        for label in ('Neck','Arm','Hand'):
            row = patch(label, tag==label)
            assert abs(ratio(row,'Y')-1.115)<.002
        continue
    cheek = patch('cheek',(tag=='Face')&(a>22)&(a<47)&(y<-76)&(z>1580)&(z<1610))
    forehead = patch('forehead',(tag=='Face')&(a<39)&(y<-75)&(z>1645)&(z<1675))
    assert ratio(forehead,'Y')>ratio(cheek,'Y') and abs(cheek['new']['H']-cheek['old']['H'])<.1
    for start in range(1515,1545,5):
        patch('jaw_'+str(start),np.isin(tag,['Face','Neck'])&(a<58)&(y<-42)&(z>=start)&(z<start+5))
    hair = tag=='Hair'
    crown = patch('hair',hair)
    assert crown['new']['normal_deg_p99']<4 and crown['new']['percentiles_Y'][1]<crown['old']['percentiles_Y'][1]
    orm = image('orm')[hair&valid]
    assert not orm[:,0].any() and orm[:,1].min()>=239
    # The hair triangles include bare skin behind the ears. Exclude it from strand statistics.
    solid = valid & hair & (np.asarray(Image.open(work/'hair_coverage.png'))==255)
    highlights = patch('bright_strands',solid&(sources[0][1]@L>110))
    strokes = sources[1][1][solid]
    bright = strokes[strokes@L>95]
    highlights['min_S_above_Y95'] = (1-bright.min(1)/bright.max(1)).min()
    assert highlights['min_S_above_Y95']>.60 and (strokes@L).max()<123
    assert highlights['new']['S']>highlights['old']['S']
    game = np.asarray(Image.open(P/'review/ingame/after/01-close.png').convert('RGB'))
    for t,c,cx,top in [('A',-50,1262,421),('B',0,800,421),('C',50,340,407)]:
        lock = patch('locks_'+t,hair&(abs(x-c)<22)&(z>1698)&(z<1734)&(y<-32))
        src = colour(game[top+5:top+12,cx-12:cx+12].mean((0,1)))
        src['S'] = .34 if t=='A' else .39
        lock['game'] = src
        pred = lock['estimate'] = dict(Y=src['Y']*ratio(lock,'Y'),S=src['S']*ratio(lock,'S'),
                                      H=src['H']+lock['new']['H']-lock['old']['H'])
        assert .45<=pred['S']<=.50 and 18<=pred['H']<=21 and abs(ratio(lock,'Y')-1)<.05, pred

cheek['estimate_Y'] = [v*ratio(cheek,'Y') for v in [148,149,78]]
cheek['estimate_S'] = [v*ratio(cheek,'S') for v in [.40,.40,.36]]
neck = report['Neck']
neck['estimate_Y'] = [v*ratio(neck,'Y') for v in [117,102,89]]
assert all(163<=v<=168 for v in cheek['estimate_Y'][:2]) and 86<=cheek['estimate_Y'][2]<=91
assert all(.38<=v<=.42 for v in cheek['estimate_S'][:2])
(P/'review/s4b/colour.json').write_text(json.dumps(report,indent=2)+'\n')
print('Game estimates',cheek['estimate_Y'],neck['estimate_Y'],[report['locks_'+t]['estimate'] for t in 'ABC'])
