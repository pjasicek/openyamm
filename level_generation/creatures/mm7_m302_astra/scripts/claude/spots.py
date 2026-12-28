"""spots.py <glb> <out.jpg>: the small places of the STOP B2 review from near by"""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent / 'tex')]
from texren import *
g = Tex(Path(sys.argv[1]), 'm302_b1', [(P / 'export/mm7_m302_club_p.glb', 'Sword')]); M = g.at('Standing', 0); s = (560, 560)
def at(j, o, a, e, h, n, clip='Standing', k=0): m = g.at(clip, k / 30); c = m[j]; p = c[:3, 3] + c[:3, :3] @ np.array(o); return label(g.shot(clip, k / 30, cam(a, e, p, h, 1.), s), n)
sheet([[at('B_Spine2', (0, .11, -.10), 180, 12, .30, 'collar and seam 180'), at('B_Spine2', (0, .11, -.10), 135, 12, .30, 'collar and seam 135'), at('B_Spine2', (0, .11, -.10), -135, 12, .30, 'collar and seam -135'), at('B_Head', (-.09, -.0, .09), -45, 0, .16, 'temple -45')],
       [at('B_Head', (0, -.0, .19), 0, -8, .09, 'under the nose'), at('B_Head', (.13, -.10, .05), 0, 0, .16, 'beside the lock, left'), at('B_Head', (-.13, -.10, .05), 0, 0, .16, 'beside the lock, right'), at('B_Head', (.07, .05, -.10), 135, 0, .20, 'cap behind the tail 135')],
       [at('B_Head', (-.07, .05, -.10), -135, 0, .20, 'cap behind the tail -135'), at('Sword', (0, -.10, 0), 180, 10, .12, 'end of the haft'), at('B_L_Hand', (0, .0, 0), -90, 0, .16, 'L hand -90'), at('B_R_Hand', (0, .0, 0), 180, 0, .16, 'R hand 180')],
       [at('B_R_UpperArm', (0, -.06, 0), -90, 0, .34, 'armhole -90'), at('B_R_UpperArm', (0, -.05, 0), -150, 0, .34, 'armhole -150'), at('B_R_UpperArm', (0, .0, 0), -90, 0, .36, 'armhole Attack 14', 'Attack', 14), at('B_L_UpperArm', (0, .0, 0), 60, 0, .36, 'armhole Attack 20', 'Attack', 20)]], Path(sys.argv[2]))
