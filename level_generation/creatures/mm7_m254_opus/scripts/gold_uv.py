"""Throw-away UVs for the gold material test at STOP A (xatlas; NOT the final UVs): run with claude_shared/xatlas_venv. work/rig.npz -> work/gold_uv.npz"""
import numpy as np, xatlas
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); at = xatlas.Atlas(); at.add_mesh(g['v'].astype('f4'), g['f'].astype('u4'), g['n'].astype('f4')); po = xatlas.PackOptions(); po.resolution = 2048; po.padding = 6; po.bilinear = True; at.generate(pack_options=po); vm, f, uv = at[0]
np.savez(P / 'work/gold_uv.npz', vm=vm, f=f, uv=uv); print('charts', at.chart_count, at.width, at.height, 'fill', at.utilization, len(vm), uv.min(0), uv.max(0))
