import sys, numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter1d, shift
D='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/review/ingame/'
for run in sys.argv[1:]:
    for d in ('10m','20m'):
        i={'10m':('01-10m','02-10m_step'),'20m':('03-20m','04-20m_step')}[d]; A=[np.asarray(Image.open(D+f'{run}/{n}.png').convert('L')).astype(float) for n in i]; b=dict([('10m',(792,452,810,508)),('20m',(0,0,0,0))])[d]
        if d=='20m': b=(798,447,806,470)
        c=[a[b[1]:b[3],b[0]:b[2]] for a in A]; hp=[x-uniform_filter1d(x,7,axis=0) for x in c]; best=min(np.std(c[0][3:-3]-shift(A[1],(dy,dx),order=1)[b[1]:b[3],b[0]:b[2]][3:-3]) for dy in np.arange(-1.5,1.6,.25) for dx in np.arange(-1,1.1,.25))
        print(run,d,'row contrast',round(float(np.std(hp[0])/c[0].mean()),3),'change between the steps after alignment',round(float(best/c[0].mean()),3))
