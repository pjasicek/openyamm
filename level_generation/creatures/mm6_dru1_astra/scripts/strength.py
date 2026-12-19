"""Run the lead's unchanged motion_strength on donor, evaluated action and installed motion."""
import io,sys,json
from contextlib import redirect_stdout
import numpy as np
from audition import takes,base,names,source,folder,palm,hands
from review import w,out
from glb_pose import Glb

sys.path.insert(0,str(out/'inputs'))
import motion_strength
def data(key,world):
    return base/world/'models'/f'{world}_{key}.glb'
def numbers(path,clip):
    result=io.StringIO()
    with redirect_stdout(result):motion_strength.run(path,[clip])
    text=result.getvalue().strip()
    assert 'shoulder twist' in text
    return text

def measure(q):
    def get(label):return q[:,names.index(label)]
    travel=np.ptp(get('B_Spine2'),axis=0)
    sh=get('B_L_UpperArm')-get('B_R_UpperArm')
    twist=np.ptp(np.unwrap(np.arctan2(sh[:,1],sh[:,0])))
    return np.linalg.norm(travel),np.degrees(twist)
def donor(m,clip):
    ids=[n['name'] for n in m.glb.json['nodes']]
    samp=np.linspace(0,m.clip_times(clip)[-1],61)
    q=np.zeros((61,len(names),3))
    raw=np.array([m.world(m.sample(clip,t))[:,[0,2,1],3]*[1,-1,1] for t in samp])
    for name in ['B_Spine2','B_L_UpperArm','B_R_UpperArm']:
        q[:,names.index(name)]=raw[:,ids.index(name.replace('B_','Bip01 ').replace('_',' '))]
    return measure(q)
def record(q,role,duration):
    # Diagnostic point tracks only, no game mesh or runtime export. Each node is in world space.
    g=Glb.__new__(Glb)
    g.json={'asset':{'version':'2.0'},'buffers':[{}],'nodes':[]}
    g.bin=bytearray()
    an={'name':role,'channels':[],'samplers':[]}
    times=g.append_accessor(np.linspace(0,duration,len(q)),'SCALAR')
    for i,k in enumerate(names):
        g.json['nodes'].append({'name':k})
        points=g.append_accessor(q[:,i][:,[0,2,1]]*[1,1,-1],'VEC3')
        an['samplers'].append({'input':times,'output':points,'interpolation':'LINEAR'})
        an['channels'].append({'target':{'node':i,'path':'translation'},'sampler':i})
    g.json['animations']=[an]
    file=w/(role+'_points.glb')
    g.write(file)
    return file

actions=np.load(w/'actions.npz')
text=['Ranges are X / up / depth in cm, followed by peak speed in m/s. 61 samples per clip.',
      'The denominator is the complete MM9 source. Its chest range vector is scaled by the leg length ratio.',
      'Original Bip01 clips without a recognised hips label have no hips column in motion_strength.']
result={}
for key,(clip,last,impact,_,leaders) in takes.items():
    role,actor=key.split('_')
    q=np.load(w/(key+'.npz'))['q']
    path=record(q,key,last/30)
    text+=['',key,'Donor      '+numbers(data(actor,'mm9'),clip),
           'Astra      '+numbers(path,key),'Installed  '+numbers(data('dru1','mm6'),role)]
    size,angle=donor(source(actor),clip)
    travel,twist=measure(q)
    scale=float(actions[key+'Scale'])
    a,b=travel/(size*scale),twist/angle
    print(key,'retention',round(a,3),round(b,3),flush=True)
    assert min(a,b)>=.85
    palm_dot=[]
    for l,s,side in hands:
        r=actions[key+'R'][impact,names.index('B_'+l+'_Hand')]
        palm_dot.append(float((r@palm(s)[1])@np.array([0,-1,0])))
    assert min(palm_dot)>.85
    feet=q[:,[names.index('B_'+l+'_Foot') for l in ['L','R']]]
    drift=float(np.linalg.norm(feet-feet[:1],axis=2).max()*1000)
    result[key]=dict(foot_drift_mm=drift,impact=impact/30,lead=leaders,last=last,leg_scale=scale,chest_m=travel,
                     source_m=size,twist_deg=twist,source_deg=angle,chest_ratio=a,twist_ratio=b,
                     forward_palm_dot=palm_dot)
    text.append(f'Leg scale {scale:.4f}    chest {a:.1%}    twist {b:.1%}    palm cosines {palm_dot[0]:.3f} / {palm_dot[1]:.3f}')
(folder/'motion_strength.txt').write_text('\n'.join(text)+'\n')
(folder/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
