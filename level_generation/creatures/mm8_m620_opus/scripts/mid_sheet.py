from PIL import Image, ImageDraw; import glob, numpy as np
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/review/'
g=lambda m,n: Image.open(glob.glob(f'{P}ingame/{m}/*-{n}.png')[0]).convert('RGB')
for n,box in (('far1',(740,455,860,600)),('far2',(745,460,850,570)),('far3',(750,460,845,555)),('far4',(755,460,840,545))):
    a=np.asarray(g('r_near',n).crop(box),float); print(n,{m:round(float(np.abs(a-np.asarray(g(m,n).crop(box),float)).mean()),3) for m in ('r_near2','r_near3')})
S=Image.new('RGB',(1600,900+620)); S.paste(g('r_near','far2'),(0,0)); d=ImageDraw.Draw(S); d.text((10,8),"LOD2 as the engine starts it, full 1600 x 900 picture; below: enlarged 3.3x",fill='white',font_size=26)
for j,(n,w,t) in enumerate((('far1',240,'LOD1, last distance before'),('far2',240,'LOD2'))): S.paste(g('r_near',n).crop((795-w//2,400,795+w//2,400+186)).resize((800,620),0),(j*800,900)); d.text((j*800+8,908),t,fill='white',font_size=26)
S.save(P+'mid_lod2_ingame.png')
