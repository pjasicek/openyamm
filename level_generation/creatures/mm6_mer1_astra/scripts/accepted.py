"""Preserve the accepted local animation channels even if cloth or weapon vertices move."""
from parts import *
import os
archive=Path(os.environ.get('CLIPS') or (P/'work/clips_claude.npz' if (P/'work/clips_claude.npz').exists() else P/'work/approved.npz'))
def motion(g):
    return {f"{a['name']}_{i}":g.acc(s['output']) for a in g.d['animations'] for i,s in enumerate(a['samplers'])}
def reuse(g):
    with np.load(archive) as source:
        for role in dict.fromkeys(k.split('_')[0] for k in source):
            anim=dict(name=role,samplers=[],channels=[])
            time_=np.arange(len(source[role+'_0']))[:,None]/30
            time=g.add(time_,'SCALAR',mm=True)
            dense=np.load(P/'work/club_keys.npz') if role=='Attack' and (P/'work/club_keys.npz').exists() and 'CLIPS' not in os.environ else None      # final review 2: the held club has four keys a frame, laid on the hand as the game moves it between its keys
            tc=g.add(dense['t'][:,None],'SCALAR',mm=True) if dense is not None else None
            for i,k in enumerate(names):
                for prop,typ in [('translation','VEC3'),('rotation','VEC4')]:
                    j=len(anim['samplers'])
                    key=f'{role}_{j}'  # a joint newer than the archive stays at rest
                    rest=(pos[k]-pos[par[k]])@C*.001 if par[k] and prop=='translation' else np.array([0,0,0,1.])
                    own=dense is not None and k=='Club'; output=g.add(dense[prop] if own else source[key] if key in source.files else np.tile(rest,(len(time_),1)),typ)
                    anim['channels'].append(dict(target=dict(node=i,path=prop),sampler=j))
                    anim['samplers'].append(dict(input=tc if own else time,output=output,interpolation='LINEAR'))
            g.d['animations'].append(anim)
if __name__=='__main__':
    g=Glb(P/'export/mm6_mer1.glb')
    assert not archive.exists()
    np.savez_compressed(archive,**motion(g))
