"""Average each mask channel separately. The fourth channel is gem coverage."""
from palette import *
m=np.asarray(Image.open(P/'textures/body_mask.png'))
mask=m.reshape(1024,2,1024,2,4).mean((1,3))
Image.fromarray(np.uint8(mask+.5)).save(P/'textures/runtime_mask.png')
