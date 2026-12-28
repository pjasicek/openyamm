from PIL import Image; import sys; a=Image.open(sys.argv[1]); a.thumbnail((3000,3000)); a.save(sys.argv[1])
