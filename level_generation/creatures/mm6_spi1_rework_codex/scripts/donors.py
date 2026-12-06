"""Reconstruct every raw ABC key in world space before comparing or fitting a donor."""
from common import P, REPO, save, sha
import numpy as np
from scipy.interpolate import PchipInterpolator
import sys
sys.path.insert(0,str(REPO/'tools/mm9_import_discovery'))
from convert_abc_model import read_abc, matrix_from_transform

def trajectory(stem,clip):
    abc=read_abc(P/f'work/{stem}.abc')
    action=next(a for a in abc.animations if a.name.lower()==clip.lower())
    names=[n.name for n in abc.nodes]
    times=np.array([k.time_ms*.001 for k in action.keyframes])
    poses=[]
    for i in range(len(times)):
        world=[]
        for j,node in enumerate(abc.nodes):
            local=matrix_from_transform(action.node_transforms[j][i])
            world.append(local if node.parent_index is None else world[node.parent_index]@local)
        poses.append(np.array(world)[:,:3,3])
    return names,times,np.array(poses),[k.event for k in action.keyframes]

def landmarks(stem,clip):
    names,times,poses,events=trajectory(stem,clip)
    lookup={'Thorax':'Bone41','Head':'nodemouth','Abdomen':'Bone Body'} if stem=='SPIDER' else {'Thorax':'spider root','Head':'Bone10','Abdomen':'Abs_01'}
    for side,donor_side in [('L','Rt'),('R','Lft')]: # Donor +X is labelled right. The fitted +X chain is MM6 left.
        for pair in range(1,5):
            for segment,index in [('hip',1),('knee',2),('ankle',3),('tip',4)]:
                raw=f'Leg {pair} {donor_side}{index:02}' if stem=='SPIDER' else f'{donor_side[0]}leg{pair}_{index:02}'
                if raw not in names:raw='Bone41'
                lookup[f'{segment}_{side}{pair}']=raw
        lookup['Fang_'+side]=f'Mandible {donor_side}04' if stem=='SPIDER' else f'{donor_side[0]}mnd_03'
    tracks={k:poses[:,names.index(v)].astype(float) for k,v in lookup.items()}
    return times,tracks,events,lookup

if __name__=='__main__':
    data={}
    for stem,clips in [('SPIDER',['Hattack1','Walk','Wince1','Die1']),('SPIDER2',['Hattack1','walk','run','wince1','die1'])]:
        data[stem]={}
        for c in clips:
            times,tr,events,lookup=landmarks(stem,c)
            data[stem][c]=dict(times_s=times.tolist(),events=events,joints=lookup,
                raw_abc_world_positions={k:v.round(5).tolist() for k,v in tr.items()})
    save(P/'review/donor-landmarks.json',data)
