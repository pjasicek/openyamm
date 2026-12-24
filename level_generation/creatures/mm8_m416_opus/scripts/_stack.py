from PIL import Image
p='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m416_opus/review/inputs/'
i=[Image.open(p+x+'.png') for x in 'abcd']; o=Image.new('RGB',(max(x.width for x in i),sum(x.height for x in i))); y=0
for x in i: o.paste(x,(0,y)); y+=x.height
o.save(p+'h.png')
