"""F19 (flap at the inner thigh), F37 (studs of the crest drawn twice), F38 (rim of the helmet in the material map)."""
from posed import *
from tint import colours
O = P / 'review/claude/fixes'; WD = P / 'work/t'
def save(ims, name, h=460): ims = [i.convert('RGB') for i in ims]; ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; s = Image.new('RGB', (sum(i.width for i in ims), h)); [(s.paste(i, (sum(q.width for q in ims[:k]), 0))) for k, i in enumerate(ims)]; s.save(O / f'{name}.jpg', quality=82)
for k, f in (('before', 'work/c/M440_before_f19.npz'), ('after', 'work/c/M440.npz')):
    d = dict(np.load(P / f)); lab = d['parts'].astype(str)[d['f'][:, 0]]; ims = []
    for role, i, az, el in (('Running', 20, 20, -30), ('Attack', 30, 10, -35)):
        p, r = clip(role); v = fit.skinned(d['vb'] / 1000, d['j'], d['w'], p[i], r[i]) * 1000; fc = d['f'][~np.isin(lab, ['Rag', 'Skirt front'])]; n = fit.turned(d['n'], d['j'], d['w'], r[i]); ims.append(draw(v, fc, az, p[i][0] * 1000 + A([0, -120, 0]), 620, (560, 460), elev=el, frgb=colours(d['mat'][~np.isin(lab, ['Rag', 'Skirt front'])], .45), nrm=n))
    save(ims, 'F19_' + k)
