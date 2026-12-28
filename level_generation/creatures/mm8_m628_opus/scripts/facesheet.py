"""Face at 1 m: before | now, the head alone, and the sprite's head -> review/stopB/face_1m.png"""
from PIL import Image
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/review/'; b=(620,290,1000,740); L=[Image.open(P+f'ingame/{r}/01-face_1.png').convert('RGB').crop(b).resize((760,900),3) for r in ('face7','face8')]
s=Image.open(P+'lead_native/head.png').convert('RGB').crop((120,90,620,682)).resize((760,900),0); im=Image.new('RGB',(2280,900)); [im.paste(x,(760*i,0)) for i,x in enumerate([*L,s])]; im.save(P+'stopB/face_1m.png')
