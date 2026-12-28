"""Corpse: lowest point (mm over the floor) of every part group in the last frame of Death and in Dead"""
import sys; sys.argv=[sys.argv[0],'none']
src=open(__file__.replace('corpse.py','panel.py')).read().rsplit('main()',1)[0]; exec(compile(src,'panel.py','exec'))
for c in ('Death','Dead'):
    d=np.load(P/f'work/fin_{c}.npz'); q=skin(d['R'],d['p'],d['s'])[-1]
    print(c,{n:round(float(q[np.unique(fs(n))][:,2].min()*1000),1) for n in ('Mail','Skull','Jaw','Coat.body','Coat.skirt','Breeches','Boot','Glove.arm','Glove.hand','Bone.humerus','Bone.ulna','Bone.tibia','Bow')}, 'hood behind the head (points of the head only):',round(float(q[(W[:,IX['B_Head']]>.9)][:,2].min()*1000),1),'peak',round(float(q[(W[:,IX['CoifPeak']]>.5)][:,2].min()*1000),1))
