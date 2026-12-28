import sys; from PIL import Image
a=[Image.open(x).convert('RGB') for x in sys.argv[2:]]; c=Image.new('RGB',(max(x.width for x in a),sum(x.height for x in a))); y=0
for x in a: c.paste(x,(0,y)); y+=x.height
c.save(sys.argv[1])
