"""Identify both surfaces that produced the arm check's signed estimate."""
from pathlib import Path
import numpy as np
import csv,sys
P=Path(__file__).resolve().parents[1]
folder=P/'work/tmp'
parts=np.load(P/'work/M440.npz')['parts'][np.load(P/'work/M440_order.npy')]
out=P/'review/stopB2'
probe=(folder/'arm_in_body.py').read_text()
probe=probe[:probe.index('    M=P[k]')]+"""
    sel=inn & (own[a]=='B_R_UpperArm') & (parts[tf[i,0]]=='Barrel')
    if sel.any():
        hits.append((round(-100*sg[sel].min(),2),k,clip))
    if abs(t-frame/30)<1.e-6 and inn.any():
        j0=np.argmin(np.where(inn,sg,1))
        m0=np.flatnonzero(a)[j0]
        dest=tf[i[j0]]
        measured=-sg[j0]*100
        assert abs(measured-depth)<.051,(clip,measured,depth)
        writer.writerow([clip,frame,parts[m0],own[m0],parts[dest[0]],own[dest[0]],round(measured,2),round(d[j0]*100,2)])
"""
with (out/'arm_parts.csv').open('w') as stream, (out/'arm_barrel.txt').open('w') as estimate:
    print("Signed estimate cm, frame at 30 Hz, clip. Right upper arm vs barrel.", file=estimate)
    writer=csv.writer(stream)
    writer.writerow(['clip','frame30','arm_part','arm_joint','nearest_part','nearest_joint','projected_cm','centre_distance_cm'])
    for row in csv.DictReader((out/'joint_summary.csv').open()):
        frame=round(float(row['worst_second'])*30)
        depth=float(row['arm_signed_estimate_cm'])
        if depth==0:continue
        sys.argv=['locate',row['clip'],'.955']
        hits=[]
        exec(probe,dict(parts=parts,writer=writer,frame=frame,depth=depth,hits=hits))
        print(max(hits,default=(0,0,row['clip'])),file=estimate)
