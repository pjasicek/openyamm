import json,sys,numpy as np; from pathlib import Path; from PIL import Image
D=Path(sys.argv[1]); J=json.loads((D/'info.json').read_text()); I=J['info']; L=lambda i: np.asarray(Image.open(next((D/'shots').glob(f"{i+1:02d}-{J['shots'][i]}.png"))).convert('RGB')).astype(int); r=[]
for x in I:
    if x['variant']!='old': continue
    y=next(z for z in I if z['variant']=='new' and all(z[k]==x[k] for k in ('lod','pose','view','skin'))); d=np.abs(L(x['shot'])-L(y['shot'])).max(2); r.append((float((d>40).mean()*100),float((d>15).mean()*100),x['view']))
print(D.parts[-5],'share of pixels over 40 / over 15, worst first:',[(v,round(a,3),round(b,2)) for a,b,v in sorted(r,reverse=True)])
