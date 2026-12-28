from pathlib import Path
import numpy as np, json
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial.transform import Rotation
from fk import G
P=Path(__file__).resolve().parents[1]
src=json.loads((P/'work/source.json').read_text())
maps={}
for code in 'DKX':
    g=G('',P.parents[2]/'anim_library/rigs'/(src[code]+'.glb'))
    for role in (['Attack'] if code=='X' else ['Standing','Walk2','Running','Hit','Death','Fidget']):
        t,w=g.world(src[role])
        w={k[6:]:m[:,[0,2,1],3]*1000 for k,m in w.items() if k and k.startswith('Bip01 ')}
        w['hip']=(w['L Thigh']+w['R Thigh'])/2
        w['shoulder']=(w['L UpperArm']+w['R UpperArm'])/2
        w['yaw']=np.rad2deg(np.unwrap(np.arctan2(*(w['L UpperArm']-w['R UpperArm'])[:,[1,0]].T)))
        w['lean']=np.rad2deg(np.unwrap(np.arctan2(*(w['shoulder']-w['hip'])[:,[1,2]].T)))
        w['turn']=np.rad2deg(np.unwrap(np.arctan2(*(w['L Thigh']-w['R Thigh'])[:,[1,0]].T)))
        w['phase']=t/t[-1]
        maps[code,role]={k:CubicSpline(w['phase'],v) for k,v in w.items()}
        if __name__=='__main__':
            print(code,role,'phase hipXYZ yaw lean turn RfootXYZ RhandXYZ')
            print(np.c_[w['phase']*100,w['hip'],w['yaw'],w['lean'],w['turn'],w['R Foot']-w['hip'],w['R Hand']-w['shoulder']].round().astype(int))
