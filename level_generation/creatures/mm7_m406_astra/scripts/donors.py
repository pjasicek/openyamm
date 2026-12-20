"""World-space source motion. All clip phase and retiming are expressed in seconds."""
from skin import *
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
roles=dict(Standing=60,Walking=30,Jog=19,Running=16,Sprint=14,Attack=44,Hit=26,Death=33,Dead=30,Fidget=68)
stride=dict(Walking=1700,Jog=2080,Running=2350,Sprint=2710)
clips=dict(Standing='Standing',Walking='Walking',Jog='Running',Running='Running',Sprint='Running',
           Attack='AttackMelee',Hit='Hit2',Fidget='Taunt',Death='Death2',Dead='Death2')
def smooth(u):
    v=np.clip(u,0,1)
    return v*v*(3-2*v)
def timing(role,t,d):
    e=roles[role]/30
    if role=='Attack':
        return PchipInterpolator([0,.42,.55,.68,.75,.81,.94,1.19,e],[0,.112,.14,.181,.245,.31,.369,.47,d])(t)
    if role=='Hit':
        return PchipInterpolator([0,.11,.25,.62,e],[0,.197,.34,.8,d])(t)
    if role=='Fidget':return d*(.57*t/e+.43*smooth(t/e))
    return t*d/e
def chop_clock(t):
    return PchipInterpolator([0,.27,.415,.51,.6,.69,.75,.83,.97,1.22,44/30],
                             [0,.084,.144,.186,.244,.273,.308,.396,.489,.652,.8])(t)
def track(model,role,clan=False):
    names=labels(model)
    clip=clips[role]
    d=max(model.clip_times(clip))
    t=np.arange(roles[role]*2+1)/60
    times=timing(role,t,d)
    if clan and role=="Attack":times=chop_clock(t)
    elif clan:
        # Match the plants, even if the donor begins on the other foot.
        ph=np.arange(60)/60
        def lead(src):
            q=labels(src)
            return np.array([w[q.index('L Foot')][2,3]-w[q.index('R Foot')][2,3]
                         for w in [src.world(src.sample(clip,f*max(src.clip_times(clip)))) for f in ph]])
        a,b=lead(m),lead(model)
        phase=np.argmax([a@np.roll(b,-i) for i in range(len(a))])/len(a)
        times=(times+d*phase)%d
    world=np.array([model.world(model.sample(clip,q)) for q in times])
    base=np.array(model.world({}))
    Q=C@world[:,:,:3,:3]@trans(C@base[:,:3,:3])
    pos=world[:,:,:3,3]@C.T*1000
    loop=role in stride or role=='Standing'
    def filt(x):
        if loop:
            v=gaussian_filter1d(x[:-1],.67,axis=0,mode='wrap')
            return np.concatenate([v,v[:1]])
        # Preserve the endpoint of each one-shot.
        y=gaussian_filter1d(x,.65,axis=0,mode='nearest')
        return y+(x[0]-y[0])*np.maximum(0,1-t/.1).reshape((-1,)+(1,)*(y.ndim-1))
    u,_,v=np.linalg.svd(filt(Q))
    np.savez(W/('donor_'+role+('_clan' if clan else '')+'.npz'),pos=filt(pos),rot=u@v,names=names,t=times)
if __name__=='__main__':
    clan=source('clansoldier')
    for role in roles:
        if role=='Dead':continue
        track(m,role)
        if role in stride or role=="Attack":track(clan,role,True)
        print(role,flush=True)
