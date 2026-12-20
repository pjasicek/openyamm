"""Close the front edge of the hair shell without losing the curve of its return."""
from smooth import work, groups, np, subprocess, sys, json, fairing
s=np.load(work/'surface.npz')
v=np.load(work/'sculpt.npy')
parts=json.loads((work/'sections.json').read_text())
x,y,z=v[:parts['skin_end']].T
z+=1.27*np.exp(-((abs(x)-33)/9)**2-((z-1615)/4)**2-((y+91)/16)**2)
t=s['tri'];labels=groups(s['tag'])
use=np.isin(labels,['Hair','Skin'])
np.savez(work/'form.npz',v=v,tri=t[use],tags=labels[use],sharp=s['sharp'],
         free=np.flatnonzero((v[:,2]>1606)&(np.arange(len(v))<parts['head'])))
subprocess.run([sys.executable,fairing.__file__,work/'form.npz',work/'fair.npy'],check=True,timeout=100)
