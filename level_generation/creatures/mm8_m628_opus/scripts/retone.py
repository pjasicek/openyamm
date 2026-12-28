"""28 December: darker grade after the measurement against the original sprite in the game (scripts/tone.py)"""
import json
f=__file__.replace('retone.py','tune.json'); t=json.load(open(f)); m=t['mats']
for k,c,x in (('mail',(56,42,31),dict(metal=.32,contrast=1.2,wear=.3)),('coat',(53,37,27),{}),('glove',(25,24,28),{}),('boot',(28,27,32),{}),('belt',(27,26,29),{}),('steel',(62,63,70),dict(wear=.6)),('steeldark',(58,58,62),{}),('plate',(112,112,107),{}),('brass',(152,108,47),{}),('limb',(118,49,23),{}),('redwood',(96,33,19),{}),('shaft',(140,113,78),{}),('feather',(152,143,121),{}),('cloth',(48,80,54),{})): m[k].update(target=list(c),**x)
t['rust']['tone']=[.8,.88,1.05]; t['families']['Coat.skirt']=[54,39,29]; t['blood']['target']=[66,14,10]; t['string']=[82,62,42]; t['cloth_tiers']['gain']=1.0
s=json.dumps(t).replace(', "mats"',',\n "mats"').replace('}, "','},\n "'); open(f,'w').write(s)
