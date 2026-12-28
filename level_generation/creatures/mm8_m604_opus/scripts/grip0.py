from grip import *
M, p = sword_in((-.002, .022, .004, 26, 0)); ang = np.zeros((5, 5)); ang[1:, :2] = [(35, 44), (25, 98), (65, 68), (70, 56)]; ang[0] = [10, 40, 0, 0, 0]
(P / 'scripts/grip.json').write_text(json.dumps(dict(M=M.tolist(), p=p.tolist(), ang=ang.tolist(), found=[-.002, .022, 26])))
