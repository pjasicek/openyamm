"""Use the S5 orthographic camera, JPEG quality and side colour box, without regenerating the sprite board."""
import io
from compare4 import frame,old,new,draw,load_mesh,p,P,Image,np,G
angle=-90
r,u,d=p.fast.view_axes(angle,0)
axes=np.stack([r,u],1)
v=frame(new,'Standing',0,0)
proj=np.vstack((frame(old,'Standing',0,0),v))@axes
at=axes@((proj.max(0)+proj.min(0))/2)
span=np.ptp(proj,axis=0).max()*1.04
for name,g in [('S5',G('',P/'work/s6/mm7_m430.glb')),('S6',p.body)]:
    rendering=draw(load_mesh(g,p.knife,0),v,angle,0,at,span,524,ss=2)
    # Align to the same JPEG blocks as the candidate cell at (708,574).
    cell=Image.new('RGB',(374,544),'#595f67')
    cell.paste(rendering.crop((85,0,439,524)),(708%16,574%16))
    buf=io.BytesIO()
    cell.save(buf,format='JPEG',quality=95)
    patch=np.array(Image.open(buf))[594-560:656-560,894-704:944-704]
    rgb=patch.mean((0,1))
    print(name,'50 x 62 side mean RGB',rgb.round(3), 'median luma',round(np.median(patch@[.299,.587,.114])))
    if name=='S5':
        assert np.array_equal(patch,np.array(Image.open(P/'review/stopB2/sprite.jpg'))[594:656,894:944])
    else:
        assert np.allclose(rgb,[140,144,132],atol=2)
