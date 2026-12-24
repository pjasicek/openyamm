import sys; from PIL import Image
R='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m226_opus/review/ingame/'; n,ls,out=sys.argv[1],sys.argv[2],sys.argv[3]
im=[Image.open(R+f'{n}_face{l}/0{i}-face_{i}.png').convert('RGB').crop((640,520,900,840)).resize((520,640),3) for l in ls for i in (1,2,3)]
s=Image.new('RGB',(1560,640*len(ls))); [s.paste(x,(k%3*520,k//3*640)) for k,x in enumerate(im)]; s.save(out)
