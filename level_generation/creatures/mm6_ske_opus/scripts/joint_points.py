from skel import *
f = lambda p: ','.join(f'{x:.4f}' for x in p)
print(f(SH), f(EL), f(WR + HF * .062), f(HI), f(KN), f(AN + [.01, -.06, -.02]))
