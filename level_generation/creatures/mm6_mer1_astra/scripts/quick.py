from measures import *
for role in ['Attack','Walk2','Jog','Death','Hit','Fidget','Standing']:
    M=matrices(role)
    print(role)
    for b in ('L_','R_'):
        axis=unit(joint(M,b+'Hand')-joint(M,b+'Forearm'))
        wrist=np.degrees(np.arcsin((axis*M[:,ids.index(name(b+'Hand')),:3,1]).sum(1)))
        print(b,'side',round(abs(wrist).max()),abs(wrist).argmax(), 'step',round(spins(M,b+'Hand').max()))
        if b=='R_' and role=='Attack':
            print('by frame',np.round(wrist).astype(int))
            print('spin',np.round(spins(M,b+'Forearm')).astype(int))
            print('club',np.round(spins(M,'Club')).astype(int))
            for i in [3,5,7,10,14,18,20,21,22,23,24,25,29,39,45,50,53,55,57]:
                m=M[i]; w=scene(m)
                arm0=joint(m,b+'Forearm')
                print(i,'wrist',np.rint(joint(m,b+'Hand')).astype(int),'elbow',np.rint(arm0).astype(int),'dir',(m[ids.index('Club'),:3,2]).round(2), 'shaft closest',
                    round(gap(w,Tree(w[len(v):]*.001,D),arm[b]&sleeve),2))
