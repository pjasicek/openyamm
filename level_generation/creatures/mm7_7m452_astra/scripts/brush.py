"""Rasterize the two original brush drawings with the system SVG library."""
from pathlib import Path
import cairo,gi
gi.require_version("Rsvg","2.0")
from gi.repository import Rsvg
s=Path(__file__).resolve().parent
for name in ['face','locks']:
    doc=Rsvg.Handle.new_from_file(str(s/(name+'.svg')))
    ok,w,h=doc.get_intrinsic_size_in_pixels()
    assert ok and w>0 and h>0
    surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,int(w),int(h))
    vp=Rsvg.Rectangle()
    vp.width=w
    vp.height=h
    assert doc.render_document(cairo.Context(surf),vp)
    surf.write_to_png(str(s.parent/'work'/(name+'.png')))
