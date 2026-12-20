"""Hand picks on the supplied 1254 square portraits. R is the man's right."""
import numpy as np
picks={
6:dict(tip=(628,9),base0=(627,274),base7=(579,280),base1=(688,278),plate9_0=(628,357),
       plate10_0=(628,418),plate12_0=(628,501),band0=(628,571),band1=(771,578),band15=(498,579),
       band4=(938,634),band12=(313,634),frontRim=(628,623),frontRoll=(628,526),
       browR=(500,668),brow=(751,668),brow_mid=(709,670),brow_midR=(546,670),
       inner=(669,705),innerR=(587,705),eye=(721,696),eyeR=(537,696),outer=(768,697),outerR=(491,700),
       lid_top=(721,685),lid_topR=(537,685),lid_low=(721,706),lid_lowR=(537,707),
       nose=(628,811),alar=(681,818),alarR=(576,818),nostril=(657,827),nostrilR=(601,827),
       columella=(629,837),corner=(700,900),cornerR=(556,900),seam=(629,899),
       upper=(629,888),lower=(629,914),cupid=(646,881),cupidR=(610,881),
       chin=(630,1071),opening=(808,721),cheekline=(797,839),hem=(628,1226)),
7:dict(tip=(636,35),base0=(696,286),base7=(621,284),base6=(567,295),
       upperL=(335,630),lowerL=(341,706),upperR=(944,553),lowerR=(948,644),
       spikeL=(615,135),spikeR=(659,135),band0=(847,566),footL=(583,268),footR=(692,265),band11=(361,650),
       browR=(693,656),brow_midR=(746,657),brow_lowerR=(784,664),brow_endR=(643,669),
       eyeR=(736,684),innerR=(770,692),outerR=(690,688),lid_topR=(734,674),lid_lowR=(734,695),
       eye=(866,687),lid_top=(864,676),lid_low=(863,699),outer=(882,694),
       nose=(849,793),supratip=(845,780),nostrilR=(803,799),alarR=(770,789),wingR=(784,789),
       columella=(828,811),seam=(830,875),cornerR=(750,874),cupidR=(816,859),upper=(833,866),
       lower=(829,888),chin=(798,1043),hem=(811,1216)),
10:dict(tip=(617,27),spikeL=(594,125),spikeR=(645,125),footL=(565,278),footR=(690,272),
        base5=(579,306),base7=(686,299),
        
        upperL=(303,668),lowerL=(305,748),upperR=(976,565),lowerR=(978,654),
        band7=(324,680),band6=(406,650),band5=(521,629),band4=(648,611),band3=(769,598),
        band2=(879,595),band1=(950,596),band0=(975,617),
        browR=(864,683),brow_innerR=(911,691),brow_midR=(894,682),
        outerR=(819,716),eyeR=(854,711),lid_topR=(851,700),lid_lowR=(850,722),
        radix=(940,704),root=(930,717),dorsum=(957,767),supratip=(973,803),
        nose=(974,817),nostrilR=(920,829),alarR=(880,829),cornerR=(868,905),
        seam=(932,903),upper=(936,891),lower=(928,921),chin=(889,1081),chin_tip=(938,1047),
        hemRear=(258,1101),hem=(891,1227))}
# The lead mirrored 10 to create 08. Reflect the image, the selected side and the rivet indices together.
def opposite(k):
    if k.startswith('band'):return 'band'+str(-int(k[4:])%16)
    if k.startswith('base'):return 'base'+str(-int(k[4:])%8)
    if k.startswith('plate'):return k[:-1]+str(-int(k[-1])%8)
    if k[:-1] in ('upper','lower','spike','foot') and k[-1] in 'LR':return k[:-1]+('R' if k[-1]=='L' else 'L')
    return k[:-1] if k.endswith('R') else k
picks[8]={opposite(k):(1253-x,y) for k,(x,y) in picks[10].items()}
def project_marks(raw,project):
    out={k:project(v)[:2] for k,v in raw.items()}
    for j,key in [(1,'spike'),(5,'foot'),(13,'upper'),(18,'lower')]:
        pts=[out[k] for k in out if k.startswith(f'row{j}_')]
        out[key+'L']=min(pts,key=lambda v:v[0])
        out[key+'R']=max(pts,key=lambda v:v[0])
        if j>5:out['frontRoll' if j==13 else 'frontRim']=np.mean([pts[0],pts[1]],0)
    return out
