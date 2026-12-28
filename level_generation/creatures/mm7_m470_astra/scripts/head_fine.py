"""The bake mesh (fine surface, what the normal map carries) of the head from six sides: head_fine.py"""
import sys; sys.argv=['x']
from claude_boards import *
q=mesh(W/'detail_surface.npz')
board('head6_fine',[(shot(q,(a,e,(0,.02,1.56),.62),900),f'bake mesh {a}/{e}') for a,e in ((0,0),(-40,0),(-90,0),(180,0),(140,10),(30,-22))],3)
