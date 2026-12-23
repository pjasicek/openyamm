# enlarged heads: rows LOD0, LOD2, LOD3; columns a, b, c straight and three-quarter
from PIL import Image, ImageDraw; import glob, sys
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/'; run=sys.argv[1]
def g(m,n): return Image.open(glob.glob(f'{P}review/ingame/{run}_{m}/*-{n}.png')[0]).convert('RGB')
b=dict(head=(560,390,960,750),head34=(630,400,1030,760),hands=(430,430,1130,700))
S=Image.new('RGB',(6*600,3*540))
for j,m in enumerate(('near0','near2','near3')):
    for i,(n,t) in enumerate([(n,t) for t in 'abc' for n in ('head','head34')]): S.paste(g(m,f'{n}_{t}').crop(b[n]).resize((600,540),3),(i*600,j*540))
    ImageDraw.Draw(S).text((8,j*540+8),{'near0':'LOD0','near2':'LOD2','near3':'LOD3'}[m],fill='white',font_size=28)
S.save(P+'review/heads_lods_ingame.png')
H=Image.new('RGB',(2100,810*2))
for j,m in enumerate(('near0','near2')):
    for i,t in enumerate('abc'): H.paste(g(m,f'hands_{t}').crop((430,60,1130,870)),(i*700,j*810))
H.save(P+'review/hands_lod2_ingame.png')
