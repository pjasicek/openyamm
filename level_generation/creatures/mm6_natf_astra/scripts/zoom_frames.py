"""zoom_frames.py <clip> <out.png> <frames a,b,c> <x,y,z> <size> [azimuths...]: a row of frames per camera, large"""
from stage import *
import sys
clip, out, fr, at, size = sys.argv[1:6]; az = [float(x) for x in sys.argv[6:]] or [0, -90]; s = Stage(P / 'export/mm6_natf.glb', {'LeafShield': P / 'export/mm6_natf_shield_astra.glb', 'ForearmBlade': P / 'export/mm6_natf_blade_astra.glb'}).load(clip); fr = [int(x) for x in fr.split(',')]; at = [float(x) for x in at.split(',')]
board([s.pic(i, a, el=float(a == 0) * 0, at=at, size=float(size), res=460, wh=1, ss=2) for a in az for i in fr], len(fr), out, [f'{i}  az {a:.0f}' for a in az for i in fr])
