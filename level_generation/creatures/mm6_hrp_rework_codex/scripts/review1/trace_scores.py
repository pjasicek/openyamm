"""Associate native screenshot requests with the body's immediately preceding colour and cascade draws."""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path
import numpy as np

project=Path(__file__).resolve().parents[2]
review=project/'review/review1'
names='handle variant cascade forced previous selected diameter_px bounds_world focal texels_per_world center_x center_y center_z camera_x camera_y camera_z'.split()
def captures(folder):
    latest={}
    batch={}
    for line in (folder/'game.log').open():
        if line.startswith('Menu tour:') and ' console lua ' in line:
            latest={}
        if line.startswith('HRP_DRAW '):
            row=dict(zip(names,map(float,line.split()[1:]),strict=True))
            for key in names[:6]:row[key]=int(row[key])
            batch[row['cascade']]=row
            if row['cascade']==-1:
                latest=batch
                batch={}
        m=re.match(r'Menu tour: \d+ capture (\S+)',line)
        if m:
            assert -1 in latest,(folder,m[1])
            # A cascade outside its last receiver/caster intersection has no draw in this frame.
            yield m[1],dict(latest)
            latest={}
if __name__=='__main__':
    data={}
    for project_root in ['after','before']:
        folder=review/'game'/f'{project_root}-556-q2-held-probe'
        refs=[]
        for tag,layers in captures(folder):
            row=layers[-1];dist=int(tag.split('-')[-1])
            dx,dy,dz=[row[f'center_{i}']-row[f'camera_{i}'] for i in 'xyz']
            refs.append([row['bounds_world'],row['focal'],dx**2+dz**2,dy-dist])
        vals=np.median(refs,axis=0)
        data[project_root]=dict(zip(['diameter','focal','cross2','along'],vals))
        data[project_root]['observations']=refs
    data['mobile']=data['after']
    (review/'calibration.json').write_text(json.dumps(data,indent=2))
