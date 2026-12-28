from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1]
im=Image.new("RGB",(1620,8*164),'#26313e')
d=ImageDraw.Draw(im)
for row,(key,c) in enumerate([('g',0),('w',0),('w',1),('g',2),('g',3),('b',0),('g',4),('b',1)]):
 a=np.load(P/f'work/{key}.npz')
 J={n.split(':')[1][6:]:a[n][:,:3,3] for n in a if n.startswith(f'{c}:Bip01 ')}
 t=a[f'{c}:t']
 s=135/J["Head"][0,1]
 print(key,c,t.round(3))
 print(np.round(np.c_[J['L Hand'],J['R Hand']] if row<3 else J["L Foot"],2))
 for k,i in enumerate(np.linspace(0,len(t)-1,12).round().astype(int)):
    def xy(q):return 65+135*k+s*q[0],row*164+150-s*q[1]
    for side,color in [('L','#efb25c'),('R','#8bdcd0')]:
        for path in [['Head',side+' UpperArm',side+' Forearm',side+' Hand'],[side+' UpperArm',side+' Thigh',side+' Calf',side+' Foot']]:
            d.line([xy(J[n][i]) for n in path],color,5)
    d.text((5+k*135,row*164),f'{key}{c} {i}')
im.save(P/'review/study.png')
