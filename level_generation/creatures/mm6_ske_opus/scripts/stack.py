import sys
from PIL import Image
ims=[Image.open(f).convert('RGB') for f in sys.argv[2:]]; W=max(i.width for i in ims); o=Image.new('RGB',(W,sum(i.height for i in ims)))
y=0
for i in ims: o.paste(i,(0,y)); y+=i.height
o.save(sys.argv[1])
